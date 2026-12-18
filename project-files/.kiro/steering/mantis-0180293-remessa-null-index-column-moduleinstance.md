---
inclusion: manual
---
# Mantis 0180293 - Remessa 1G -> 2G: "null index column for collection: ProcessInstance.instances"

Status: correção de dado proposta, aguardando validação do usuário. Nenhuma alteração de código feita.

## Problema

Na tarefa "Remeter para instância superior" a remessa falha com:

```
org.hibernate.HibernateException: null index column for collection: org.jbpm.graph.exe.ProcessInstance.instances
  at ProcessInstance.getTaskMgmtInstance
  at ProcessoJudicialService.gravarVariavelTarefaTodasTarefas
  at AbstractIntercomunicacaoHome.posEnviarProcesso
```

Processos reportados: `0053156-26.2024.8.17.2001`, `0003717-58.2022.8.17.3410`, `0000243-10.2024.8.17.2990`.
Os `AuthorizationException ... checkPageMovimentar` e o `NullPointerException` em
`TaskInstanceHome.liberarTaskInstanceFluxo:1200` que aparecem depois são consequência.

## Causa

- O mapa `ProcessInstance.instances` do jBPM usa `jbpm_moduleinstance.name_` como índice
  (`org.jbpm.context.exe.ContextInstance` para `class_ = 'C'`, `org.jbpm.taskmgmt.exe.TaskMgmtInstance`
  para `class_ = 'T'`). Com `name_` nulo o Hibernate lança a exceção ao ler o mapa.
- `posEnviarProcesso` chama `gravarVariavelTarefaTodasTarefas`, que percorre TODOS os fluxos ativos do
  processo e chama `pi.getTaskMgmtInstance()`. Um único fluxo corrompido derruba a remessa.
- A entrega ao 2G já foi concluída nesse ponto; o 1G sofre rollback. Verificar duplicidade no 2G
  antes de repetir a remessa.
- É dado corrompido (gravação parcial na criação do fluxo), não problema de sessão. `class_` está
  preenchido, só `name_` está nulo; por isso a consulta precisa incluir `name_`.
- Origem da gravação parcial NÃO identificada. A janela coincide com alguma mudança de ambiente
  (repositório sem commits entre abril e julho/2026). Pendente: histórico de deploy da 1G de
  13/05 e 26/05/2026, versões de `hibernate-core`/`jbpm-jpdl`/`seam` e log do servidor dessas datas.

## Alcance (produção 1G)

| Item | Valor |
|---|---|
| Janela dos registros | 13/05/2026 11:10 até 26/05/2026 19:44 (ids 7200334130 a 7273232215) |
| Módulos com `name_` nulo | 1.371 (691 fluxos) |
| Processos com fluxo ativo afetado | 67 |
| Fluxos só com `name_` nulo (vivos) | 326 |
| Fluxos nunca inicializados (token raiz órfão, `version_ = 0`, sem tarefa) | 365 |
| Ocorrências depois da janela | 4 linhas isoladas, 2 fluxos inativos (ids 7888269934 a 8061563230) |

Mais afetados: "Avaliar decisão proferida", "Avaliar processo julgado", "CRI Avaliar ...",
"Preparar comunicação com controle de prazo", "Preparar ato de comunicação" (fluxos disparados
automaticamente). Ocorrência intermitente (~0,05% dos fluxos criados no período).

Só varri ids >= 7.100.000.000; antes disso não há confirmação (varredura completa dá timeout).

## Diagnóstico

Sempre filtrar por processo ou por faixa de `id_` (a tabela inteira dá timeout).

Por processo (lista de NPUs):

```sql
select m.id_, m.class_, m.name_,
       case m.class_ when 'C' then 'org.jbpm.context.exe.ContextInstance'
                     when 'T' then 'org.jbpm.taskmgmt.exe.TaskMgmtInstance' end as name_novo,
       m.processinstance_
  from jbpm_moduleinstance m
 where m.name_ is null
   and m.processinstance_ in (
         select pi.id_proc_inst
           from tb_processo p
           join tb_processo_instance pi on pi.id_processo = p.id_processo
          where p.nr_processo in ('<NPU1>', '<NPU2>'))
 order by 5, 2;
```

Total na janela:

```sql
select count(*) qtd, count(distinct processinstance_) instancias, min(id_), max(id_)
  from jbpm_moduleinstance
 where id_ between 7200000000 and 7273233000 and name_ is null;
```

Processos com fluxo ativo afetado e tipo de dano (juntar `tb_processo` para obter o NPU):

```sql
select p.nr_processo, tpi.id_proc_inst, pd.name_ as fluxo,
       (t.processinstance_ is null) as token_orfao, pi.version_
  from (select distinct processinstance_ as id_proc_inst
          from jbpm_moduleinstance
         where id_ between 7200000000 and 7273233000 and name_ is null) x
  join tb_processo_instance tpi on tpi.id_proc_inst = x.id_proc_inst and tpi.in_ativo
  join tb_processo p            on p.id_processo = tpi.id_processo
  join jbpm_processinstance pi  on pi.id_ = x.id_proc_inst
  join jbpm_processdefinition pd on pd.id_ = pi.processdefinition_
  join jbpm_token t             on t.id_ = pi.roottoken_
 order by p.nr_processo;
```

Detecção de novos casos: repetir o total acima em faixa de ids recente (maiores que o último id
conhecido) e comparar com zero.

## Correção de dado

Executar em transação, com backup, e conferir a contagem de `UPDATE n` com o diagnóstico:

```sql
begin;

create table bkp_m180293_moduleinstance as
select * from jbpm_moduleinstance m
 where m.name_ is null
   and m.processinstance_ in (
         select pi.id_proc_inst from tb_processo p
           join tb_processo_instance pi on pi.id_processo = p.id_processo
          where p.nr_processo in ('<NPU1>', '<NPU2>'));

update jbpm_moduleinstance m
   set name_ = case m.class_ when 'C' then 'org.jbpm.context.exe.ContextInstance'
                             when 'T' then 'org.jbpm.taskmgmt.exe.TaskMgmtInstance' end
 where m.name_ is null
   and m.class_ in ('C','T')
   and m.processinstance_ in (
         select pi.id_proc_inst from tb_processo p
           join tb_processo_instance pi on pi.id_processo = p.id_processo
          where p.nr_processo in ('<NPU1>', '<NPU2>'));

commit;  -- ou rollback;
```

Validação: repetir a consulta de diagnóstico; deve retornar 0 linhas. Se o erro persistir, reiniciar
o pod (cache do Hibernate). Reverter: `update ... set name_ = null` pelos ids do backup.

Caso dos 3 processos do chamado: 23 linhas (inclui fluxos inativos).

## Cuidados

- O UPDATE só destrava a remessa. Os 365 fluxos nunca inicializados (token raiz órfão, sem tarefa)
  seguem ativos e incompletos; a área funcional deve avaliar se alguma comunicação ("Preparar
  comunicação"/"Preparar ato de comunicação") nunca foi preparada. Tratar via tela de limbo
  (`ProcessoJbpmLimboAction`) ou desativando o fluxo.
- Fluxo `7269823280` (processo `0000243-10.2024.8.17.2990`) tem só o módulo `T` (sem `C`): instância
  incompleta, tratar como morta.
- Antes de repetir a remessa, conferir no 2G se o processo já foi gravado.

## Melhoria de código sugerida (não implementada)

`ProcessoJudicialService.gravarVariavelTarefaTodasTarefas`: ignorar `ProcessInstance` encerrado e tratar
`HibernateException` por instância (log), para que um dado ruim não derrube uma remessa já entregue.
A variável `pje:fluxo:mni:aguardaRemessa` é só sinalização. Não substitui a correção de dado.
Edição via programa Java auxiliar em ISO-8859-1 (ver `editar-arquivos-iso8859`).
