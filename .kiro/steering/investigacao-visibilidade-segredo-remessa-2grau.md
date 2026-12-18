---
inclusion: manual
---
# Visibilidade de partes em processo em segredo remetido ao 2º grau

Investigação feita em 04/12/2026 com o processo 0001779-10.2024.8.17.2100 (`id_processo_trf` 964019, 2G produção).

## Pergunta

Na remessa 1º → 2º grau de processo em segredo, as partes do 1G são criadas no 2G, mas só o polo ativo recebe visibilidade (`tb_proc_visibilida_segredo`). O polo passivo depende de ação do servidor. É o comportamento esperado? O passivo deveria herdar?

## Resposta

O comportamento é intencional. Só polo ativo e fiscal da lei recebem visibilidade automática. Não há tratamento especial por polo na carga. O código cita a "NR 451" como origem da regra. Não recomendado estender ao passivo: a regra de segredo pressupõe que o réu só veja o processo após ato do juízo. Decisão final de negócio fica com o TJPE.

## Fluxo da carga (MNI v223)

Arquivo: `pje-web/.../intercomunicacao/v223/servico/IntercomunicacaoService.java` (a v222 tem o mesmo padrão).

| Etapa | Método | Linha aprox. | O que faz |
|---|---|---|---|
| 1 | `criarProcessoJudicial` | 1737 | Monta o `ProcessoTrf`. Na linha 1848 chama `carregarPartesProcessuais`. |
| 2 | `carregarPartesProcessuais` | 1929 | Percorre todos os polos (A, P, T) com o mesmo código. |
| 3 | `carregarParteProcessual` / `gerenciarProcessoParte` | 2114 / 2157 | Cria `ProcessoParte` com `inParticipacao = carregarPolo(...)`. Só trata `parteSigilosa`. Não cria visibilidade. |
| 4 | `configurarSigiloProcesso` | 4585 | Segredo se `nivelSigilo > 0`. Em remessa entre instâncias, eleva `nivelAcesso` ao do cabeçalho. |
| 5 | `isDistribuir` | 1237 | Retorna `false` só se o parâmetro MNI `distribuir` vier com valor `"0"`. |
| 6A | `ProcessoTrfHome.protocolar()` → `protocolar(boolean)` | 7592 / 7336 | Caminho padrão. No fim (linhas 7394-7396), se segredo, chama `habilitarVisibilidadePartesPoloAtivoFiscalLei`. |
| 6B | `persistSemDistribuir` | 985 | Caminho com `distribuir=0`. Não cria visibilidade para nenhum polo. |

## Métodos de visibilidade

Arquivo: `pje-web/.../nucleo/service/ProcessoJudicialService.java`.

| Método | Linha aprox. | Alcance |
|---|---|---|
| `habilitarVisibilidadePartesPoloAtivoFiscalLei(ProcessoTrf)` | 1859 | Fiscal da lei + `getListaParteAtivo()`. Ponto de mudança se a regra for alterada. |
| `habilitarVisibilidadeSePartePoloAtivoFiscalLei(...)` | 1879 | Usado no cadastro posterior de parte. Só libera se a pessoa for do polo A ou fiscal da lei. |
| `habilitarVisibilidadeFiscalDaLei` (privado) | 1890 | Procura o fiscal da lei em `getListaParteTerceiro()`. |
| `acrescentaVisualizador(processo, pessoa, procuradoria, flush)` | 2049 | Grava `ProcessoVisibilidadeSegredo` se for segredo e a pessoa ainda não for visível. |
| `liberarVisualizacaoTodasPartes` | 1965 | Todos os polos. Só roda por ação manual (`ProcessoJudicialAction.liberarVisualizacaoPartes`, linha ~715). |

`ProcessoTrf.getListaParteAtivo()` (pje-comum, linha 1148) é `getListaPartePoloObj(A)`. `getListaParteTerceiro()` é o mesmo com `T`.

Chamadores do `habilitarVisibilidadePartesPoloAtivoFiscalLei`: `ProcessoTrfHome.protocolar(boolean)`, `ProcessoTrfHome.definirVisibilidadeSegredoJustica` (~1774), `ProcessoJudicialService.inverterSigilo` (~1840).

## Caminhos que liberam o polo passivo

Todos manuais ou por ato:

- `ProcessoParteHome.habilitarVisualizacaoSegredoJustica`, com `cadastraVisualizador` marcado ou parte principal.
- `ProcessoParteService.incluirPessoaComoParte`, com `visualizaSigilo = true`.
- `AtoComunicacaoService` (~1333-1346 e ~3514): ao criar expediente, inclui o destinatário e seus advogados, se `nivelAcesso` ≤ limite do parâmetro.
- Tela de visualizadores do processo (`ProcessoJudicialAction`).

## Evidência no banco (2G produção)

Processo 964019: segredo, nível 1. Visibilidade por polo:

| Polo | Partes | Com visibilidade |
|---|---|---|
| A | 2 | 2 (ids 247501 e 247502, os mais antigos) |
| P | 25 | 25 (ids 252281 a 296511, em lotes ao longo do tempo) |
| T | 15 | 2 (as duas coordenações do MP) |

Leitura: o ativo veio da carga. O passivo foi liberado depois, em lotes, por ação de servidor. Os terceiros seguem sem visibilidade. A tabela não tem data nem autor, então a ordem dos ids é inferência. Para achar lote, data e autor, ver `mantis-0179875-visualizadores-em-massa-processo-sigiloso.md`.

Consultas usadas (schemas: `core.tb_processo`, `client.*`, nome em `acl.tb_usuario_login`; `tb_pessoa` não tem nome):

```sql
select ptf.id_processo_trf, ptf.in_segredo_justica, ptf.cd_nivel_acesso, pp.id_processo_parte, pp.in_participacao, pp.in_parte_principal, pp.in_situacao, u.ds_nome,
 (select count(*) from client.tb_proc_visibilida_segredo v where v.id_processo_trf = ptf.id_processo_trf and v.id_pessoa = pp.id_pessoa) as qt_visib
from core.tb_processo pr
join client.tb_processo_trf ptf on ptf.id_processo_trf = pr.id_processo
join client.tb_processo_parte pp on pp.id_processo_trf = ptf.id_processo_trf
join acl.tb_usuario_login u on u.id_usuario = pp.id_pessoa
where pr.nr_processo = '<NPU>'
order by pp.in_participacao, pp.id_processo_parte
```

```sql
select v.id_proc_visibilidade_segredo, v.id_pessoa, u.ds_nome, pp.in_participacao
from client.tb_proc_visibilida_segredo v
join acl.tb_usuario_login u on u.id_usuario = v.id_pessoa
left join client.tb_processo_parte pp on pp.id_processo_trf = v.id_processo_trf and pp.id_pessoa = v.id_pessoa
where v.id_processo_trf = <ID_PROCESSO_TRF>
order by v.id_proc_visibilidade_segredo
```

```sql
select event_object_schema, event_object_table, trigger_name, action_timing, event_manipulation
from information_schema.triggers where event_object_table = 'tb_proc_visibilida_segredo'
```

A terceira consulta retornou zero linhas: não há trigger na tabela.

## Verificado e não verificado

Verificado:
- Não há INSERT em `tb_proc_visibilida_segredo` no Java. Só DELETE (`ProcessoTrfDAO`, `DatabaseCleanerRelacionadas`).
- Não há trigger na tabela (consulta acima, 2G produção).
- A carga não diferencia polo na criação das partes.

Não verificado:
- Qual valor de `distribuir` o 1G envia na remessa. Se for `0`, cai no caminho 6B e nenhum polo recebe visibilidade. No processo analisado o ativo tem visibilidade, o que indica o caminho 6A.
- Procedures de banco (só se checou trigger).
- v222 lida só no trecho de `carregarParteProcessual` e `configurarSigiloProcesso`.
- `IntercomunicacaoRemessaHome` e `AbstractIntercomunicacaoHome` lidos só no uso de `getRemessaInstancia()`.
- A conclusão sobre produção vem de leitura de código somada a um processo. Outros processos não foram amostrados.

## Se a regra for alterada

Trocar `getListaParteAtivo()` por `getListaPartePoloObj(A, P)` em `habilitarVisibilidadePartesPoloAtivoFiscalLei` e em `habilitarVisibilidadeSePartePoloAtivoFiscalLei`. Os dois precisam mudar juntos, senão partes cadastradas depois divergem das da carga. Arquivos `.java` são ISO-8859-1: ver `editar-arquivos-iso8859.md`.
