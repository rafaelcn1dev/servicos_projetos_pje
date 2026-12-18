---
inclusion: manual
---
# Fix: NPE em `adicionarVariaveis` na Intercomunicação MNI (remessa 1G→2G e retorno 2G→1G)

Documento unificado. Cobre dois casos com a mesma causa raiz:
- **Retorno** 2G→1G (processo `0002297-04.2022.8.17.2380`), investigado primeiro.
- **Mantis 0180297** — remessa 1G→2G (processo `0076306-36.2024.8.17.2001`, `id_processo = 6407876`).

## Sintoma
Em remessa ou retorno via MNI, o usuário recebe: `Ocorreu um erro no sistema, contacte o administrador!`. A mensagem não indica a causa.
O erro visível na ponta que envia é só o reflexo: `AbstractIntercomunicacaoHome.enviarProcesso` faz `throw new Exception(resposta.getMensagem())` quando `sucesso=false`
(chamado por `IntercomunicacaoRemessaHome.enviarProcesso` ou `IntercomunicacaoRetornoHome.retornar`).
A falha real ocorre em quem **recebe** a manifestação.

```
IntercomunicacaoAbstract: A entrega do processo <NPU> falhou
java.lang.NullPointerException
  at ProcessoJbpmManager.lambda$adicionarVariaveis$0(ProcessoJbpmManager.java:91)
  at ProcessoJbpmManager.adicionarVariaveis(:87)
  at IntercomunicacaoPJEAdapter.adicionarParametrosNoFluxo(:446)
  at IntercomunicacaoPJEAdapter.onAfterEntregarManifestacaoProcessual(:147)
  at IntercomunicacaoService.atualizarProcesso(:601) / entregarManifestacaoProcessual(:355)
```

## Causa raiz
`getBusinessProcessIds(processo)` retorna todas as `ProcessoInstance` com `ativo = true`. Para cada `idPi` o código faz `bp.resumeProcess(idPi)` e
`org.jboss.seam.bpm.ProcessInstance.instance()`. Quando a instância não resolve, `pi == null` e `pi.getContextInstance()` estoura o NPE, abortando o `forEach` e toda a entrega.

Cenários em que `pi` é nulo:
1. **Subprocesso jBPM ativo durante a remessa** (caso do mantis 0180297). Estado legítimo: o pai fica parado num `ProcessState` e o subprocesso (`superprocesstoken_` preenchido) fica ativo em paralelo.
   Ex.: pai 4509607724 (nó "Subprocesso Remeter para instância superior [B]", `node.class_ = C`) e subprocesso 7756899509 (nó `K`, fluxo "Remeter para instância superior").
2. **Instância em limbo, encerrada ou id órfão** (caso do retorno). Ver `problemas-recorrentes`.

Não é problema de usuário, perfil ou segredo de justiça.

## Mensagem genérica
`IntercomunicacaoAbstract.gerarMensagemDeErro(Throwable)` percorre a cadeia de causas; NPE puro tem `getMessage() == null`, cai no fallback fixo e a causa some.

## Correção aplicada (código atual no working tree)
`pje-web/.../infox/pje/manager/ProcessoJbpmManager.java`, dentro do lambda do `forEach`:
```java
ProcessInstance pi = org.jboss.seam.bpm.ProcessInstance.instance();
if (pi == null) {
    return; // pula só esta instância, sem abortar o forEach nem a entrega
}
ContextInstance contextInstance = pi.getContextInstance();
```
Correção mínima (sem logger, sem imports novos), validada no código em 27/11/2026.

## Melhorias propostas na versão anterior (NÃO estão aplicadas)
Eram parte da primeira investigação (retorno) e não constam no código atual:
1. **Log do fluxo ignorado** em `ProcessoJbpmManager`: `@Logger private Log log;` (imports `org.jboss.seam.annotations.Logger` e `org.jboss.seam.log.Log`) e, dentro do `if (pi == null)`,
   `log.warn("... ProcessInstance [#0] não encontrada no jBPM para o processo [#1]. Fluxo ignorado.", idPi, processo.getNumeroProcesso());`
2. **Mensagem de erro enriquecida** em `v222/IntercomunicacaoAbstract` e `v223/IntercomunicacaoAbstract`: no fallback de `gerarMensagemDeErro`, trocar o texto fixo por
   `"Ocorreu um erro no sistema (<Tipo> em <Classe>.<método>:<linha>). Contacte o administrador!"`, via método auxiliar `identificarOrigemErro(Throwable)` que desce até a causa raiz e usa `getStackTrace()[0]`.
   Mensagens de negócio (`NegocioException`, `PJeBusinessException`, `LoginException`, mensagem não nula) permanecem intactas.
Se o sintoma reaparecer sem causa clara, aplicar a melhoria 2 (diagnóstico direto na resposta SOAP) e a 1 (rastro em log).

## Por que não resolver só por dado
Encerrar/desativar o subprocesso destrói o fluxo da remessa e deixa o pai travado esperando retorno (limbo). Desativar o pai quebra a relação pai→filho. O NPE ocorre **durante** a entrega, com as duas instâncias ativas; nenhum contorno por dado resolve sem efeito colateral.

## Queries de diagnóstico (banco do 1G)
Coluna correta em `core.tb_processo_instance`: `id_proc_inst`.
```sql
-- 1) Panorama das instâncias do processo
SELECT count(*) total,
  count(*) FILTER (WHERE pi.id_ IS NULL) orfas_sem_jbpm,
  count(*) FILTER (WHERE pi.id_ IS NOT NULL AND pi.end_ IS NULL) jbpm_ativas,
  count(*) FILTER (WHERE sp.in_ativo AND pi.end_ IS NOT NULL) ativa_pje_mas_encerrada_jbpm
FROM core.tb_processo_instance sp
LEFT JOIN public.jbpm_processinstance pi ON pi.id_ = sp.id_proc_inst
WHERE sp.id_processo = (SELECT id_processo FROM core.tb_processo WHERE nr_processo = :npu);

-- 2) Instâncias ativas, nó e fluxo
SELECT sp.id_proc_inst, n.name_ node_name, n.class_ node_class, pd.name_ fluxo, pd.version_
FROM core.tb_processo_instance sp
LEFT JOIN public.jbpm_processinstance pi ON pi.id_ = sp.id_proc_inst
LEFT JOIN public.jbpm_token rt ON rt.id_ = pi.roottoken_
LEFT JOIN public.jbpm_node n ON n.id_ = rt.node_
LEFT JOIN public.jbpm_processdefinition pd ON pd.id_ = pi.processdefinition_
WHERE sp.in_ativo AND sp.id_processo = (SELECT id_processo FROM core.tb_processo WHERE nr_processo = :npu);

-- 3) Relação pai -> subprocesso (superprocesstoken_ preenchido = subprocesso)
SELECT pi.id_, pi.superprocesstoken_, st.processinstance_ AS proc_inst_pai
FROM public.jbpm_processinstance pi
LEFT JOIN public.jbpm_token st ON st.id_ = pi.superprocesstoken_
WHERE pi.id_ IN (<ids ativos>);
```
Caso 0180297: 420 instâncias no histórico, 2 ativas, 0 órfãs; 7756899509 tem `superprocesstoken_ = 4509607725` (root token de 4509607724).
Para o retorno: se o `id_proc_inst` apontar para `jbpm_processinstance` com `end_` preenchido ou inexistente, é o mesmo caso.

## Validação
- Rebuild do `pje-web` e redeploy no **1G** (onde o NPE ocorre; se a melhoria 2 for aplicada, também no 2G).
- Repetir a remessa/retorno do processo que falhava: deve concluir sem o erro genérico.
- Compilação: `mvn -o -q -DskipTests compile -pl pje-web -am` (BUILD SUCCESS na época).

## Processo
- `.java` em ISO-8859-1/CRLF: editar via programa Java com `Charset.forName("ISO-8859-1")` (ver `editar-arquivos-iso8859`).
- Sem commit/push automático (ver `git-regras`).
