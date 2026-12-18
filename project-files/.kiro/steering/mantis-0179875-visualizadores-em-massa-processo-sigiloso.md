---
inclusion: manual
---
# Mantis 0179875 - Processos sigilosos com número grande de visualizadores (1G e 2G)

Investigação concluída em 03/12/2026. Somente leitura nos bancos (nada foi alterado, nenhum código foi mudado).

## Resumo

Os visualizadores em excesso entram pela opção **"Liberar visualização para todos os servidores do órgão julgador"**
(ou **"...órgão julgador colegiado"**), no menu Segredo/sigilo dos autos digitais. Ela grava como visualizador
todo servidor vinculado ao OJ/colegiado, sem confirmação e sem mostrar a quantidade.

| Grau | Processo | id_processo | OJ | Situação |
|---|---|---|---|---|
| 1G | 0010709-83.2026.8.17.3090 | 7929106 | 978 | 845 visualizadores (lote de 843) |
| 1G | 0015010-82.2026.8.17.2990 | 7931829 | 888 | 842 visualizadores (lote de 840) |
| 2G | 0025764-95.2026.8.17.9000 | 1058746 | 199 (colegiado 59) | 7 (já limpo) |
| 2G | 0027322-05.2026.8.17.9000 | 1066316 | 199 (colegiado 59) | 8 (já limpo) |

O mantis trazia os NPUs do 2G incompletos ("25764-95.2026", "27322-05.2026").

## Resultado

- **2G (confirmado pelo log):** usuário `313507` (Kilza de Oliveira Maranhão, Chefe de Gabinete na 3ª Câmara Criminal)
  incluiu ~311 pessoas por processo em 04/11/2026 17:34-17:51 (página `detalheProcessoVisualizacao.seam`) e removeu
  em 06/11/2026 14:44-15:05 (`listAutosDigitais.seam`). Os 6 nomes da Setic do mantis estavam nesse lote.
- **1G (autor NÃO identificado):** log 1G não cobre as datas. Datas estimadas pelo `xmin`: lote do 7929106 em
  ~19/08/2026 13h-14h; lote do 7931829 em ~08-09/09/2026. Visualizadores continuam gravados.
- **1G, vínculo:** OJ 978 tem 804 servidores vinculados e 770 viraram visualizadores; no OJ 888, 771 de 840.
- **Não explicado:** 69-73 visualizadores por processo no 1G sem vínculo atual com o OJ (admins SETIC/Cemando,
  Consulta Geral, Jus Postulandi). Hipótese não confirmada: tinham vínculo na hora e depois perderam.
- Pendente para fechar o 1G: log HTTP do WildFly de 19/08 (tarde) e 08-09/09 (POST nos autos digitais desses processos).

## Código envolvido

- Menu: `listAutosDigitais.xhtml` / `listAutosDigitaisFrame.xhtml`.
- `ProcessoJudicialAction.liberarVisualizacaoOrgaoJulgador()` e `liberarVisualizacaoColegiado()`
  -> `ProcessoJudicialService.liberarVisualizacaoOrgaoJulgador` -> `acrescentaVisualizadores` -> `acrescentaVisualizador`.
- Lista de pessoas: `PessoaFisicaDAO.getServidores(OrgaoJulgador | OrgaoJulgadorColegiado)` (`tb_usu_local_mgtdo_servdor`).
- Permissão: `ProcessoJudicialService.manipulavel` = papel `pje:manipulaSigiloso` (id 5866) + pertencer ao juízo do processo.
  **Não exige ser magistrado.** No 2G o papel "Chefe de Gabinete" (5901) inclui o 5866.
- Descartado: não há trigger em `tb_proc_visibilida_segredo`; `client.fn_atualiza_dados_visibilidade` só atualiza procuradoria.
- Outros inseridores (`acrescentaVisualizador` em partes, advogados, magistrado logado, fiscal da lei) incluem 1 ou poucas pessoas.

## Correção sugerida (não implementada)

Confirmação com a quantidade de pessoas; considerar só vínculos ativos e papéis adequados (excluir importação,
administração, consulta); avaliar restringir a opção ao magistrado; registrar autor, data e quantidade da ação;
rever retenção do `tb_log` do 1G.

## Como investigar caso parecido (método)

1. Sistema: NPU -> `id_processo` (`core.tb_processo` + `client.tb_processo_trf`).
2. `client.tb_proc_visibilida_segredo` não tem data nem autor. Agrupar por `xmin::text` para achar lotes (mesma transação).
3. Data aproximada: comparar o `xmin` com `client.tb_processo_segredo` (tem `dt_alteracao`), usando `xmin::text::bigint`.
4. Autor: banco de log (`public.tb_log` + `tb_log_detalhe`), `ds_entidade = 'ProcessoVisibilidadeSegredo'`,
   `nm_atributo = 'processo'` com o id. **Sempre filtrar `dt_log`** (tabela enorme, senão dá timeout).
   Muitos registros por minuto = liberação em massa; 1 por vez = inclusão manual.
5. Cobertura do log: 1G só tem 21/08/2026 e a partir de 22/10/2026; 2G a partir de 22/10/2026. Conferir antes com
   `select id_log, dt_log from public.tb_log order by dt_log asc limit 1`.
6. `run_query` aceita um comando por chamada e rejeita `;`. Evitar `string_agg(..., '; ')`.

Esquemas úteis: `core.tb_processo`, `core.tb_usuario_localizacao` (`id_usuario_localizacao`, `id_papel`,
`id_localizacao_fisica`), `client.tb_usu_local_mgtdo_servdor` (`id_usu_local_mgstrado_servidor` = `id_usuario_localizacao`,
`id_orgao_julgador`), `acl.tb_usuario_login`, `acl.tb_papel` (`ds_identificador`, `ids_papeis_inferiores`).

## Queries-base (trocar NPUs/ids; rodar no banco do sistema do grau correspondente)

```sql
-- 1. NPU -> id
select p.id_processo, p.nr_processo, t.cd_nivel_acesso, t.id_orgao_julgador, t.id_orgao_julgador_colegiado
from core.tb_processo p join client.tb_processo_trf t on t.id_processo_trf = p.id_processo
where p.nr_processo in ('<NPU1>', '<NPU2>')

-- 2. Lotes (cada transacao = uma inclusao em massa)
select p.nr_processo, v.xmin::text as transacao, count(*) total,
       min(v.id_proc_visibilidade_segredo) id_min, max(v.id_proc_visibilidade_segredo) id_max
from core.tb_processo p join client.tb_proc_visibilida_segredo v on v.id_processo_trf = p.id_processo
where p.nr_processo in ('<NPU1>', '<NPU2>') group by 1, 2 order by 1, 4

-- 3. Data estimada da transacao (ID_APROXIMADO: 1G ~1132000 a 1143000 em ago-set/2026; 2G ~47000 em nov/2026)
select id_processo_segredo, xmin::text::bigint as xm, dt_alteracao, id_usuario_cadastro
from client.tb_processo_segredo
where id_processo_segredo >= <ID_APROXIMADO>
  and xmin::text::bigint between <TRANSACAO> - 1500000 and <TRANSACAO> + 1500000
order by xm limit 60

-- 4. Visualizadores vinculados ao OJ do processo
select p.nr_processo, t.id_orgao_julgador, count(distinct v.id_pessoa) as visualizadores,
       count(distinct v.id_pessoa) filter (where exists (
         select 1 from client.tb_usu_local_mgtdo_servdor s
         join core.tb_usuario_localizacao ul on ul.id_usuario_localizacao = s.id_usu_local_mgstrado_servidor
         where ul.id_usuario = v.id_pessoa and s.id_orgao_julgador = t.id_orgao_julgador)) as vinculados_ao_oj
from core.tb_processo p
join client.tb_processo_trf t on t.id_processo_trf = p.id_processo
join client.tb_proc_visibilida_segredo v on v.id_processo_trf = p.id_processo
where p.nr_processo in ('<NPU1>', '<NPU2>') group by 1, 2

-- 5. Quem marcou o sigilo (nao e quem liberou)
select p.nr_processo, s.dt_alteracao, s.id_usuario_cadastro, u.ds_nome
from core.tb_processo p join client.tb_processo_segredo s on s.id_processo_trf = p.id_processo
left join acl.tb_usuario_login u on u.id_usuario = s.id_usuario_cadastro
where p.nr_processo in ('<NPU1>', '<NPU2>') order by s.dt_alteracao
```

Banco de log (1G ou 2G):

```sql
-- Autor, data e forma (qt alto por minuto = liberacao em massa)
select l.tp_operacao, l.id_usuario, d.ds_valor_atual as id_processo, date_trunc('minute', l.dt_log) as minuto,
       substr(l.id_pagina, 40) as pagina, l.ds_ip, count(*) as qt
from public.tb_log l join public.tb_log_detalhe d on d.id_log = l.id_log
where l.dt_log >= '<DATA_INICIAL>' and l.dt_log < '<DATA_FINAL>'
  and l.ds_entidade = 'ProcessoVisibilidadeSegredo' and d.nm_atributo = 'processo'
  and d.ds_valor_atual in ('<ID_PROCESSO1>', '<ID_PROCESSO2>')
group by 1, 2, 3, 4, 5, 6 order by 4

-- Pessoas especificas incluidas/removidas por um usuario
select l.tp_operacao, l.dt_log, l.id_usuario, p.ds_valor_atual as pessoa, d.ds_valor_atual as processo
from public.tb_log l
join public.tb_log_detalhe p on p.id_log = l.id_log and p.nm_atributo = 'pessoa'
join public.tb_log_detalhe d on d.id_log = l.id_log and d.nm_atributo = 'processo'
where l.dt_log >= '<DATA_INICIAL>' and l.dt_log < '<DATA_FINAL>'
  and l.ds_entidade = 'ProcessoVisibilidadeSegredo' and l.id_usuario = <ID_USUARIO>
  and p.ds_valor_atual in ('<ID_PESSOA1>', '<ID_PESSOA2>') and d.ds_valor_atual in ('<ID_PROCESSO1>', '<ID_PROCESSO2>')
order by l.dt_log
```

Papéis que concedem `pje:manipulaSigiloso` (testado no 2G):

```sql
select id_papel, ds_nome, ds_identificador from acl.tb_papel
where ds_identificador = 'pje:manipulaSigiloso'
   or (ids_papeis_inferiores like '%:5866:%' and ds_nome in ('Chefe de Gabinete', 'Secretário de Gabinete', 'Assessor'))
```

Valores usados nesta análise: transações 1G `4112397732` (7929106) e `4149687727` (7931829); 2G `943665010`,
`943665534`, `944523343` (1058746) e `943677688`, `943678213`, `944530683` (1066316); ids Setic no 2G:
17472, 812383, 836310, 1033048, 1040249, 1040331; usuário do log 2G: 313507.
