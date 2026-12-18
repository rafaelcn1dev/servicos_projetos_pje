---
inclusion: manual
---
# Mantis 0180340 - Erro nas abas Local do Fato / Procedimento de Origem impede desmembramento

## Resumo

- Mantis: **180340** (chamados 113181817 / 113174879), criado em 13/11/2026, status TO-DO, sem responsável.
- Processos: `0001585-10.2016.8.17.1350` (id_processo_trf 5413145) e `0000153-87.2015.8.17.1350`.
- Relato: usuário não consegue desmembrar; as abas Local do Fato e Procedimento de Origem estão vazias e, ao
  preencher/salvar, aparece erro.
- Status da análise: **causa raiz NÃO confirmada**. Nenhuma correção implementada (decisão do desenvolvedor).
  Aguarda retorno do usuário (ver "Próximo passo").

## Erros relatados (prints do mantis)

| Tela | Mensagem |
|---|---|
| Salvar Local do Fato (`processoLocalFatoAction.salvar`) | `PJeException: Erro ao realizar operação: For input string: "null"` (Status 400) |
| Desmembrar (`abaDesmembrar.seam`) | `Erro ao distribuir processo criminal: java.lang.NullPointerException` |

Perfil do usuário no print do erro: Administrador SETIC, 1G (nó `1g-isolado`), 13/11/2026 12:51:08.

## O que foi verificado

- Código: `ProcessoLocalFatoAction`, `ProcessoCriminalRestClient`, `BaseRestClient`, `ProcessoCriminalDTO`,
  `ProcessoRascunhoManager`, `ProcessoProcedimentoOrigemAction`, `ProcessoTrfHome.criarProcessoCriminal`.
- Banco produção 1G (somente SELECT): processo em status `D` (retificação); existe 1 linha em
  `tb_processo_rascunho` com `json_processo_criminal` **todo nulo** (`municipio`, `processoProcedimentoOrigemList`,
  `classeJudicial.codClasseJudicial` nulos).
- Sanidade (produção): o processo **existe na base Criminal** (id 3064100) com Local do Fato preenchido (data,
  CEP, logradouro, bairro, município, complemento). Nulos: `nmNumero`, `dsLatitude`, `dsLongitude`, `pjeOrigem`.
- Teste do desenvolvedor em produção (nó isolado, 03/12/2026 ~14:30): a aba Local do Fato **carregou preenchida e
  salvou sem erro** (log mostra os envios `[RABBIT]` do PATCH das partes e nenhum erro). O erro do chamado
  **não foi reproduzido**.
- No mesmo teste, ao abrir **Procedimento de Origem** (14:30:39) houve erro pontual:
  `ProcessoProcedimentoOrigemAction.newInstance -> carregaProcessoCriminalDTO ->
  ProcessoCriminalRestClient.getResourceByProcesso (linha 75)` com `Code: null / Message: null`.

## Hipóteses (nenhuma confirmada)

1. **Estado do processo no Criminal no dia 13/11**: hoje o processo existe no Criminal; o erro pode ter ocorrido
   quando estava ausente/inconsistente. Fluxo no `salvar()` em retificação: `existeNuvem=true` -> `updateResource`
   (PUT) -> grava rascunho -> `criarInformacaoCriminalNuvem`; `existeNuvem=false` -> `createResource`.
2. **`For input string: "null"`** tem o formato de `PjeErrorDetail.toString()` (usado em `createResource`,
   `getResourceByProcesso` e `inserirInformacoesCriminaisAoProcessoCriminal`; o `updateResource` usa só
   `getMessage()`). Candidato: `inserirInformacoesCriminaisAoProcessoCriminal` monta a URL
   `/criminal/processos/{id}/informacoes-criminais` com `processoCriminalDTO.getId()`; se o retorno do PUT vier sem
   `id`, a URL vira `.../null/...` e o Criminal tenta converter `"null"` para número. Só roda se o Criminal não tem
   informações criminais do processo e há partes no polo passivo. Não foi visto o código do serviço Criminal.
3. **Erro com mensagem nula em `getResourceByProcesso`**: o `catch (Exception e)` reembrulha com
   `new PJeException(e.getMessage())`; mensagem nula sugere NPE, por exemplo `erro.toString()` com resposta não-200
   cujo corpo não vira `PjeErrorDetail`. A tela mostra só "null" porque `getCode()` é nulo. Pode ser falha pontual
   do Criminal.
4. **NPE do desmembramento**: `ProcessoTrfHome.criarProcessoCriminal` chama
   `getProcessoProcedimentoOrigemList().isEmpty()`; com o rascunho vazio (lista `null`) estoura NPE. É coerente com
   o rascunho nulo do banco, mas o ponto exato não foi confirmado por stack trace.

## Achado paralelo: NPE em `processarEstadoMunicipio` (reproduzido localmente)

- Ao escolher o CEP na aba Local do Fato com o rascunho vazio, `atualizarDadosEndereco()` chama
  `processarEstadoMunicipio()` (linha 432) e estoura NPE: o `ProcessoCriminalDTO` inicializa
  `municipio = new MunicipioDTO()`, mas o JSON do rascunho com `"municipio": null` sobrescreve o valor na
  desserialização.
- Correção mínima testada localmente (3 linhas, **não está em produção nem foi mantida**):

```java
public void processarEstadoMunicipio() {
    if (processoCriminalDTO.getMunicipio() == null) {
        processoCriminalDTO.setMunicipio(new MunicipioDTO());
    }
    ...
```

- Alternativa mais enxuta (`new MunicipioDTO(null, nome, ibge, uf)`) descarta o `id` do município vindo do
  Criminal; não aplicar sem confirmar que o Criminal não usa esse `id`.
- Em produção esse NPE não explica o chamado: o processo existe no Criminal e o DTO vem de lá com município.

## Próximo passo (aguardando o usuário)

Texto enviado ao usuário/Mantis: refazer o desmembramento dos dois processos e, se falhar, **anotar o horário
exato (hh:mm:ss)**, repetir no **nó isolado (1g-isolado)** e informar no chamado.

Quando o usuário retornar:

1. **Funcionou**: documentar como não reproduzido/dependente do estado do Criminal; fechar. Considerar apenas o
   endurecimento opcional abaixo.
2. **Falhou**: buscar no log do pod `pje-1g-isolado` o horário informado e identificar qual chamada devolveu o 400
   (`updateResource`, `createResource` ou `inserirInformacoesCriminaisAoProcessoCriminal`) e o stack do NPE do
   desmembramento. Conferir também:
   - Criminal: `/criminal/eventosCriminais/processos/{nr}` (informações criminais existem?).
   - `tb_processo_rascunho` do processo (ainda nulo?) e `tb_informacao_criminal_rascunho`.

## Melhorias possíveis (NÃO implementadas)

| Ponto | Ideia |
|---|---|
| `ProcessoLocalFatoAction.processarEstadoMunicipio` | criar `MunicipioDTO` se nulo (acima) |
| `ProcessoLocalFatoAction.salvar` | guardar o `id` do DTO antes do PUT e restaurá-lo se o retorno vier sem `id` (hipótese 2) |
| `ProcessoTrfHome.criarProcessoCriminal` | tratar `getProcessoProcedimentoOrigemList()` nulo; preencher `classeJudicial` |
| `ProcessoCriminalRestClient.getResourceByProcesso` | preservar o status HTTP quando o corpo não vira `PjeErrorDetail` (evita mensagem nula) |

## Relação com outros mantis

- `mantis-0178814-local-fato-procedimento-origem-salvando-null` e `mantis-0177600-desmembramento-rascunho-criminal-null`
  (backups em `.kiro/docs/steering-backup-20261127/`): descrevem bloqueio de salvamento quando o Criminal falha
  (`falhaComunicacaoCriminal`) e validação do rascunho vazio no `ProcessoRascunhoManager`. **No working tree
  analisado, `ProcessoLocalFatoAction` não contém `falhaComunicacaoCriminal` e
  `recuperarRascunhoProcessoCriminal` não lança exceção para rascunho vazio**, ou seja, essas correções não
  estavam presentes nessa base. Conferir em qual branch/versão estão antes de propor algo novo.
- `mantis-0178476-desmembramento-id-criminal-null`: retorno do Criminal com `id` nulo (relacionado à hipótese 2).
- `mantis-0177742-erro-menus-procedimento-origem-criminal`: mesma área (abas do Criminal).
