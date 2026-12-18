---
inclusion: manual
---
# Mantis 0177600 - Desmembramento: "Erro ao desmembrar o processo: null /N/" (rascunho criminal com json_processo_criminal NULL)

## Mantis / SEI

- **Mantis 0177600**
- **SEI**: `00036219-77.2026.8.17.8017`
- **UNJPE - DESMEMBRAMENTO - ERRO AO DESMEMBRAR O PROCESSO: NULL /N/**
- **Processos (id_processo_trf)**: `112970536` / `113000864`
- **NPUs**: `0000126-56.2012.8.17.1400` e `0000006-55.2020.8.17.1360`

---

## Reclamação

Ao tentar **desmembrar** um processo criminal pela tela
`Processo/Fluxo/abaDesmembrar.seam`, o sistema falhava com um erro genérico
"Erro ao desmembrar o processo: null". O desmembramento não era concluído.

- **Login**: 02260909493 (JOBSON MARQUES DE MORAIS)
- **Perfil**: Vara Única da Comarca de Sirinhaém / Direção da Secretaria / Diretor de Secretaria Criminal
- **URL**: `https://desenvolvimento-pje.app.tjpe.jus.br/d01-1g/Processo/Fluxo/abaDesmembrar.seam`
- **Ambiente de origem do log**: desenvolvimento (d01-1g)

---

## Stacktrace (trecho relevante)

```
java.lang.NullPointerException
    at br.com.infox.cliente.home.ProcessoTrfHome.criarProcessoCriminal(ProcessoTrfHome.java:7419)
    at br.com.infox.cliente.home.ProcessoTrfConexaoHome.gravar(ProcessoTrfConexaoHome.java:503)
    ...
```

E, logo em seguida, a mesma falha já embrulhada em `PJeBusinessException`
(outra versão de compilação, linha 7506) com a mensagem de negócio:

```
Erro ao distribuir processo criminal: java.lang.NullPointerException
```

> Observação: a diferença de linha (7419 x 7506) entre os dois blocos do log é
> apenas versão/instância de compilação diferente — a rotina que falha é a mesma
> (`criarProcessoCriminal`).

Erros subsequentes no log (`ConcurrentRequestTimeoutException: Concurrent call to
conversation`, `No active conversation context`, NPE em
`BusinessProcess.hasActiveProcess` no `SeamPhaseListener`) são **ruído secundário**:
consequência de o usuário reenviar/clicar novamente após a falha (conversação Seam
travada/encerrada) e do cleanup de contexto. Não são a causa.

---

## Causa Raiz

### Onde quebra

Arquivos:
- `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfConexaoHome.java` (`gravar`, linha ~503)
- `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfHome.java` (`criarProcessoCriminal`)

O desmembramento (`ProcessoTrfConexaoHome.gravar`) chama
`home.criarProcessoCriminal(processoTrfAntigo, processoTrfNovo)` quando a classe é
criminal. Dentro de `criarProcessoCriminal`, no ramo de desmembramento
(`processoDesmembrado != null`), existe este trecho:

```java
// Se for desmembramento, usar o numero do novo processo
if (processoDesmembrado != null) {
    processoCriminalDTO.setNrProcesso(processoDesmembrado.getProcesso().getNumeroProcesso());
    processoCriminalDTO.setId(null);
    if (!processoCriminalDTO.getProcessoProcedimentoOrigemList().isEmpty()) {   // <-- NPE aqui
        List<ProcessoProcedimentoOrigemDTO> listaProcessoOrigem = processoCriminalDTO.getProcessoProcedimentoOrigemList();
        for (ProcessoProcedimentoOrigemDTO processoProcedimentoOrigemDTO : listaProcessoOrigem) {
            processoProcedimentoOrigemDTO.setId(null);
        }
    }
}
```

A linha `!processoCriminalDTO.getProcessoProcedimentoOrigemList().isEmpty()` chama
`.isEmpty()` sobre uma lista **`null`**, estourando o `NullPointerException`.

### Por que a lista veio nula (causa de dado, não de código)

O `ProcessoCriminalDTO` é obtido de
`processoRascunhoManager.recuperarRascunhoProcessoCriminal(processoTrf)`, que
**desserializa** o JSON gravado na coluna
`client.tb_processo_rascunho.json_processo_criminal`.

Para os processos do chamado, essa coluna estava **NULL** (rascunho criminal
vazio/incompleto). Com o JSON ausente, o DTO reconstruído não traz a lista
`processoProcedimentoOrigemList` populada e ela chega nula em runtime — disparando
o NPE no `.isEmpty()`.

> Detalhe técnico: embora o campo `processoProcedimentoOrigemList` no
> `ProcessoCriminalDTO` seja inicializado com `new ArrayList<>()` na declaração, a
> desserialização (Jackson, com `@JsonIgnoreProperties(ignoreUnknown=true)`)
> sobrescreve o valor default por `null` quando o JSON não contém o campo (ou quando
> o JSON inteiro é nulo). Por isso o inicializador do campo não protege este caso.

### Origem provável do dado nulo

A hipótese levantada e aceita no chamado é de **instabilidade na comunicação do PJe
com o microserviço Criminal (PJe 2.0)** no momento em que o rascunho criminal foi
gravado — resultando em `json_processo_criminal` nulo na
`client.tb_processo_rascunho`. Note que, consultada diretamente, a base do Criminal
retornava os processos **corretamente** (verificado via tela de SANIDADE); o problema
estava apenas no **rascunho local** do PJe 1G.

---

## Diagnóstico / Como Confirmar

### 1. Verificar o rascunho criminal dos processos

```sql
SELECT id_processo_rascunho, id_processo_trf, json_processo_criminal
FROM client.tb_processo_rascunho
WHERE id_processo_trf IN (
    SELECT id_processo FROM core.tb_processo
    WHERE nr_processo IN ('0000126-56.2012.8.17.1400', '0000006-55.2020.8.17.1360')
);
```

- **Sintoma confirmado**: `json_processo_criminal` vem **NULL** (ou sem o campo
  `processoProcedimentoOrigemList`) para os processos que falham no desmembramento.

> Atenção ao JOIN: `tb_processo_rascunho.id_processo_trf` referencia
> `core.tb_processo.id_processo` (mesma PK de `tb_processo_trf`). A subconsulta por
> `nr_processo` resolve o id corretamente.

### 2. Verificar que o processo existe/retorna correto no Criminal (SANIDADE)

Usar a tela de sanidade TJPE (`TJPE/sanidade/painel.seam`, verificação "Existe
Processo na Base Criminal") passando o NPU. Se o Criminal retorna o processo
corretamente, confirma-se que o defeito está no **rascunho local**, não no Criminal.

---

## Solução

### Solução operacional (aplicada em produção)

**Retificar o Local do Fato** dos processos afetados. A retificação do local do fato
regrava o rascunho criminal (`json_processo_criminal`) com os dados corretos,
preenchendo novamente a lista de procedimentos de origem. Após a retificação, os
processos **foram desmembrados com sucesso**.

Passo a passo solicitado ao usuário:
1. Abrir o processo que falha no desmembramento.
2. Retificar o **Local do Fato** (dados criminais), salvando novamente a aba.
3. Repetir o **desmembramento** (`Processo/Fluxo/abaDesmembrar.seam`).

> Reproduzir o mesmo procedimento em **produção** para os processos `112970536` /
> `113000864` e orientar o usuário a desmembrar novamente.

### Melhoria de código (validação na origem + mensagem clara)

Em vez de deixar o `NullPointerException` mudo (ou de espalhar guardas por cada
chamador), a validação foi **centralizada na origem**: no método que recupera o
rascunho criminal, `ProcessoRascunhoManager.recuperarRascunhoProcessoCriminal`.

#### `ProcessoRascunhoManager.recuperarRascunhoProcessoCriminal`

O método passou a declarar `throws PJeBusinessException`. Quando o rascunho existe,
mas o DTO está **vazio** (todos os campos de conteúdo nulos — reflexo de
`json_processo_criminal` nulo/incompleto), lança a `PJeBusinessException`:

```java
public ProcessoCriminalDTO recuperarRascunhoProcessoCriminal(ProcessoTrf processoTrf) throws PJeBusinessException {
    ProcessoRascunho processoRascunho = processoRascunhoDAO.findByProcessoTrf(processoTrf);

    if (processoRascunho == null) {
        return null;
    }

    ProcessoCriminalDTO processoCriminalDTO = processoRascunho.getJsonProcessoCriminal();

    // Rascunho pode existir com json_processo_criminal nulo/vazio por instabilidade
    // na comunicacao com o servico Criminal no momento da gravacao. Nesse caso o
    // desmembramento quebra ao acessar a lista de procedimentos de origem (null).
    if (isRascunhoCriminalVazio(processoCriminalDTO)) {
        throw new PJeBusinessException("Não foi possível recuperar o rascunho do processo criminal, "
            + "atualize o Local do Fato, em Retificação de atuação, possível problema de "
            + "comunicação com o serviço criminal! Caso continue o problema, favor entrar "
            + "em contato com o administrador do sistema");
    }

    return processoCriminalDTO;
}

/**
 * Considera o rascunho criminal "vazio" quando o DTO existe mas nenhum de seus
 * campos de conteudo esta preenchido (todos nulos).
 */
private boolean isRascunhoCriminalVazio(ProcessoCriminalDTO dto) {
    if (dto == null) {
        return false;
    }
    return dto.getId() == null
        && dto.getNrProcesso() == null
        && dto.getDtLocalFato() == null
        && dto.getDsLocalFato() == null
        && dto.getDsLongitude() == null
        && dto.getDsLatitude() == null
        && dto.getCep() == null
        && dto.getMunicipio() == null
        && dto.getNmBairro() == null
        && dto.getNmLogradouro() == null
        && dto.getNmNumero() == null
        && dto.getComplemento() == null
        && dto.getPjeOrigem() == null
        && dto.getTipoProcesso() == null
        && dto.getProcessoProcedimentoOrigemList() == null;
}
```

> O gatilho central é `getProcessoProcedimentoOrigemList() == null` (o que estourava o
> NPE no `.isEmpty()` do desmembramento). A exigência de **todos** os campos nulos
> evita falso positivo em rascunho parcialmente preenchido.

#### Efeito no desmembramento

`ProcessoTrfHome.criarProcessoCriminal` já declara `throws PJeBusinessException` e é
chamado dentro do `try/catch` de `ProcessoTrfConexaoHome.gravar` (que exibe "Erro ao
desmembrar o processo: ..."). Como a chamada a `recuperarRascunhoProcessoCriminal`
acontece logo no início de `criarProcessoCriminal`, a exceção é propagada e a mensagem
chega ao usuário. **`ProcessoTrfHome.java` não precisou ser alterado.**

#### Ajuste obrigatório nos demais chamadores (para não travar a retificação)

`recuperarRascunhoProcessoCriminal` tem **3 chamadores**. Além do desmembramento, as
telas de **retificação do Local do Fato** (`ProcessoLocalFatoAction`) e de
**retificação do Procedimento de Origem** (`ProcessoProcedimentoOrigemAction`) também
o invocam — e nelas o rascunho vazio é um **estado legítimo** (aba ainda não
preenchida; elas criam `new ProcessoCriminalDTO()` quando o retorno é nulo).

Para que a validação na origem **não impeça o usuário de corrigir** (justamente a
solução operacional do chamado), cada chamada nessas duas Actions foi envolvida em
`try/catch` que, ao capturar a exceção, segue com `new ProcessoCriminalDTO()`:

```java
try {
    processoCriminalDTO = processoRascunhoManager.recuperarRascunhoProcessoCriminal(getProcessoTrf());
} catch (PJeBusinessException e) {   // em ProcessoProcedimentoOrigemAction captura-se PJeException (superclasse)
    // Rascunho criminal vazio/incompleto: permite ao usuario preencher a aba.
    processoCriminalDTO = null;
}
if (processoCriminalDTO == null) {
    processoCriminalDTO = new ProcessoCriminalDTO();
}
```

Pontos ajustados:
- `ProcessoLocalFatoAction.create` — 2 chamadas (uma no ramo de retificação, dentro do
  try existente; outra no ramo `else`, que não tinha try/catch).
- `ProcessoProcedimentoOrigemAction.create` e
  `ProcessoProcedimentoOrigemAction.recuperarDadosRascunhoProcessoCriminal` — 2 chamadas.

> Decisão de design: **falhar cedo com mensagem de negócio** no fluxo de
> desmembramento (onde o rascunho vazio quebra), mas **preservar a retificação** (onde
> o rascunho vazio é normal). Nenhuma guarda foi adicionada para "seguir adiante" com
> dado incompleto no desmembramento — isso geraria um processo criminal inconsistente.

> Alternativas descartadas: (A) validar dentro de `criarProcessoCriminal` apenas —
> cobriria só o desmembramento, mas foi preferida a centralização na origem; (C)
> fazer o método retornar `null` quando vazio — não exibiria a mensagem específica de
> comunicação com o Criminal no desmembramento (cairia em `verificaAbasObrigatorias`).

---

## Arquivos de Referência

| Arquivo | Papel na análise / alteração |
|---|---|
| `pje-web/.../manager/ProcessoRascunhoManager.java` | **Alterado**: `recuperarRascunhoProcessoCriminal` passa a validar o rascunho vazio e lançar `PJeBusinessException`; novo auxiliar `isRascunhoCriminalVazio` |
| `pje-web/.../home/ProcessoLocalFatoAction.java` | **Alterado**: 2 chamadas envoltas em try/catch (cria DTO novo ao pegar a exceção) para preservar a retificação do Local do Fato |
| `pje-web/.../home/ProcessoProcedimentoOrigemAction.java` | **Alterado**: 2 chamadas envoltas em try/catch (cria DTO novo ao pegar a exceção) para preservar a retificação do Procedimento de Origem |
| `pje-web/.../home/ProcessoTrfConexaoHome.java` | `gravar()` — fluxo de desmembramento; chama `criarProcessoCriminal` (linha ~503); catch exibe a mensagem ao usuário |
| `pje-web/.../home/ProcessoTrfHome.java` | `criarProcessoCriminal()` — ponto original do NPE; chama `recuperarRascunhoProcessoCriminal` no início. **Não alterado** (a validação migrou para a origem) |
| `pje-comum/.../dto/ProcessoCriminalDTO.java` | DTO desserializado do rascunho; campo `processoProcedimentoOrigemList` (inicializado como `ArrayList`, mas sobrescrito por `null` na desserialização quando o JSON não traz o campo). **Não alterado** |
| `client.tb_processo_rascunho` (coluna `json_processo_criminal`) | Fonte do dado nulo/incompleto |
| `TJPE/sanidade/painel.seam` | Diagnóstico "Existe Processo na Base Criminal" (confirma que o Criminal responde correto) |

---

## Observações de Processo

- **Arquivos alterados (3)**: `ProcessoRascunhoManager.java`,
  `ProcessoLocalFatoAction.java`, `ProcessoProcedimentoOrigemAction.java`.
  `ProcessoTrfHome.java` e `ProcessoCriminalDTO.java` **não** foram alterados.
- Encoding dos `.java` do PJe é **ISO-8859-1** com quebras **CRLF**. A edição foi
  feita via programa Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando
  **0** sequências de corrupção (`EF BF BD`) e acentos íntegros — conforme
  `editar-arquivos-iso8859.md` e `git-regras.md`. Chaves `{}` balanceadas nos 3
  arquivos.
- Nenhum commit/push foi realizado — as alterações ficaram no working tree para
  revisão e commit manual pelo desenvolvedor.
- Build não executado neste ambiente; recomenda-se
  `mvn -o -q -DskipTests compile -pl pje-web -am` (com o settings do ambiente) antes
  do deploy. Atenção especial: confirmar que os `catch (PJeException)` externos
  pré-existentes nas duas Actions não ficaram "unreachable" (seguem válidos porque
  `getResourceByProcesso` ainda lança `PJeException`).

---

## Relação com Outros Mantis

- `mantis-0178476-desmembramento-id-criminal-null.md`: cenário correlato em que o
  **retorno do microserviço Criminal** vinha com `id` nulo (defeito do lado do
  Criminal). Aqui o defeito é diferente: o **rascunho local** do PJe 1G
  (`json_processo_criminal`) estava nulo. Em ambos, o sintoma na tela é um erro
  genérico de NPE no fluxo criminal, mas a origem e a correção são distintas.
