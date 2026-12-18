---
inclusion: manual
---
# Mantis 0181146 - "Mostrar inativos" não exibe partes inativas na Retificação de Autuação

## Resumo

- Mantis: **181146** (PJe Interno, UNJPE, solicitante SUSIS-I), criado em 30/11/2026, SCRIPT/FLYWAY: NÃO.
- Relato: depois de inativar uma parte, marcar "Mostrar inativos" na aba Partes da Retificação de Autuação não
  exibe as partes inativas.
- Exemplo do chamado: `0180716-77.2026.8.17.2001` (homologação h06 1G, `id_processo_trf` 8059524, 7ª Vara
  Criminal da Capital, OJ 911). O processo não existe em produção, T1 nem T2.
- Status: **não reproduz** na branch de produção `2.11.1.0_TJPE_v11.1.0.178.19387`. Teste feito na h06 com
  sucesso (as partes inativas aparecem ao marcar o checkbox). Nenhuma alteração de código.

## Nota do Mantis sobre o 0177743

A nota de brcosta citava conflito com o commit `b69dd622` (M0177743, ícone de réu preso). Desconsiderada:

- O 0177743 foi fechado sem implementação.
- O commit não está na 178. Ele só existe em `origin/2.11.1.0_TJPE_v11.1.0.140.18656` (origem `020a2a8e`, branch
  `..._M177743_REU_ICONE`).
- Para referência: esse commit colocava um `a:poll` (1 s, `enabled="true"` fixo) por parte em
  `headerPartesProcesso.xhtml`. Esse header entra na Retificação via `templateAbasRetificacao.xhtml`, e a fila
  global (`ajaxQueue.xhtml`: `size=2`, `sizeExceededBehavior="dropNew"`) descartaria o clique do checkbox. Vale
  lembrar disso se o código do 0177743 voltar a ser mergeado.

## Fluxo do checkbox (branch 178)

| Passo | Onde |
|---|---|
| Checkbox só aparece se o polo tem parte com `in_situacao <> 'A'` | `ProcessoParteHome.possuiParteInativaPolo*()` -> `ProcessoParteDAO.possuiParteInativa` |
| Clique grava o flag via `a:support` (`ajaxSingle`) e re-renderiza `divPartes` | `updateRetificacaoAutuacao.xhtml` |
| Grid recria o tree handler a cada leitura | `ProcessoParteHome.getSearchTree2GridPolo*List()` |
| Flag falso aplica `inSituacao = 'A'`; verdadeiro remove o filtro | `AbstractProcessoParteTreeHandler.getQueryRoots/getQueryCountRoots` |
| Parte inativa recebe CSS `.inativo` (tachado, vermelho), sem ocultar | `processoParteSearchTree.xhtml`, `theme.css` |

Observação: a query de raízes exclui partes que aparecem como `parteRepresentante` em
`tb_proc_parte_represntante`. No processo do chamado as inativas não têm vínculo, então isso não interfere.

## Verificações feitas

- Na 178 não há `a:poll`/`a:push` na tela, no template de abas nem nos headers incluídos.
- O `a:form` do checkbox não fica aninhado em outro form.
- Sem `@Filter`/`@Where` sobre `in_situacao` em `ProcessoParte`.
- Nenhum commit recente alterou o fluxo (M172165 e o commit unificado dos Novos Autos não tocam no filtro).
- Dados na h06, polo passivo: 1 parte ativa (indiciado) e 3 inativas (acusado, investigado, denunciado), todas
  inativadas pelo relator em 27/11/2026. O SQL equivalente à query da árvore retorna 1 parte com o flag
  desmarcado e 4 com o flag marcado.

## Como testar

- Usuário: o relator do Mantis (jonamtj) com perfil admin na localização TJPE, ou servidor DirSecCrim/ServRevAut
  da 7ª Vara Criminal da Capital (papéis com acesso a `/updateRetificacaoAutuacao/abaPartes`, id 5143).
- Retificação de Autuação > aba Partes > polo passivo > marcar "Mostrar inativos".
- Esperado: 4 partes, com as inativas tachadas em vermelho.
