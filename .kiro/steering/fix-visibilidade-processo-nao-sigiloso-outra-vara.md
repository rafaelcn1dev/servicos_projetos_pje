---
inclusion: manual
---
# Fix: Visibilidade de Processo Não Sigiloso entre Varas Diferentes (Mantis M176309)

## Mantis

**M176309**

## Problema

No método `beforeCheckVisibilidadeProcesso` (`ProcessoTrfHome`), usado para validar
o acesso a um processo via link com chave de acesso (`ca`/`SecurityTokenControler`),
um usuário interno (magistrado/servidor) não conseguia visualizar um processo
**não sigiloso** quando o processo pertencia a uma vara/localização diferente da
sua lotação, mesmo não havendo sigilo envolvido.

### Causa Raiz

A condição do `else if` (ramo executado quando o processo **não** é segredo de
justiça) exigia que pelo menos uma das seguintes fosse verdadeira:

```java
// ANTES
} else if(this.fazParteDoProcesso(procTrfAcessado)
        || (Authenticator.isUsuarioExterno() || Boolean.TRUE.equals(permiteAbrirTarefa()))) {
    isPodeVisualizar = recuperarProcessoComVisibilidade(procTrfAcessado);
}
```

- `fazParteDoProcesso(...)` → usuário é parte, advogado, procurador, oficial de
  justiça, etc.
- `Authenticator.isUsuarioExterno()` → sempre `true` para advogado/procurador/etc.
- `permiteAbrirTarefa()` → **exige tarefa jBPM aberta na localização/lotação do
  usuário** (`SituacaoProcessoManager.getByIdTaskInstanceLocalizacoes(...)` filtrando
  por `idsLocalizacoesFilhasAtuaisList`, `idOrgaoJulgadorColegiadoAtual`, etc.)

Para um **usuário interno** que não fizesse parte do processo e não tivesse uma
tarefa aberta na sua vara, a condição inteira era `false`, e `isPodeVisualizar`
permanecia `false` — mesmo o processo não sendo sigiloso, ou seja, sem nenhuma
razão de segurança real para negar a visualização.

## Solução

Adicionar `Authenticator.isUsuarioInterno()` como alternativa na condição,
tornando a checagem sempre verdadeira para qualquer usuário logado
(interno ou externo) quando o processo não é sigiloso:

```java
// DEPOIS
} else if(this.fazParteDoProcesso(procTrfAcessado)
        || Authenticator.isUsuarioExterno()
        || Authenticator.isUsuarioInterno()
        || Boolean.TRUE.equals(permiteAbrirTarefa())) {
    isPodeVisualizar = recuperarProcessoComVisibilidade(procTrfAcessado);
}
```

### Arquivo Alterado

| Arquivo | Método |
|---|---|
| `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfHome.java` | `beforeCheckVisibilidadeProcesso()` |

## Por que a Solução Funciona

### 1. `isUsuarioInterno()` é o complemento lógico de `isUsuarioExterno()`

```java
// PapelService.java
public boolean isUsuarioInterno(Papel papel) {
    return !isUsuarioExterno(papel);
}
```

Isso vale mesmo quando `Authenticator.getPapelAtual()` é `null`:
`isUsuarioExterno(null)` retorna `false`, logo `isUsuarioInterno(null)` retorna
`true`.

**Consequência:** `Authenticator.isUsuarioExterno() || Authenticator.isUsuarioInterno()`
é **sempre verdadeiro** para qualquer usuário autenticado. Na prática, isso
transforma o `else if` inteiro em algo equivalente a:

```java
} else {
    isPodeVisualizar = recuperarProcessoComVisibilidade(procTrfAcessado);
}
```

Ou seja: **para processo não sigiloso, sempre delega a decisão final para
`recuperarProcessoComVisibilidade`**, em vez de bloquear antecipadamente com
base em pertencer ao processo ou ter tarefa aberta na vara.

### 2. `recuperarProcessoComVisibilidade` não filtra por vara quando o processo não é sigiloso

```java
private boolean recuperarProcessoComVisibilidade(ProcessoTrf procTrfAcessado) {
    try {
        ProcessoTrf proc = ProcessoJudicialManager.instance().recuperarProcesso(
                procTrfAcessado.getIdProcessoTrf(),
                (Identity) Component.getInstance("org.jboss.seam.security.identity"),
                Authenticator.getPessoaLogada(), Authenticator.getUsuarioLocalizacaoAtual()
        );
        return (proc != null);
    } catch (PJeBusinessException e) {
        log.error("Erro ao recuperar o processo (beforeCheckVisibilidadeProcesso). " + e.getMessage());
        return false;
    }
}
```

Esse método delega para `ProcessoJudicialManager.recuperarProcesso(...)`, que
monta uma `Search` sobre `ProcessoParte`/`ProcessoTrf` e só aplica o filtro de
sigilo (`limitarSigilosos`) quando o processo está **Distribuído**
(`ProcessoStatusEnum.D`) ou quando um número de processo foi informado:

```java
// ProcessoJudicialManager.java
if(proc != null && ProcessoStatusEnum.D.equals(proc.getProcessoStatus()) || !StringUtil.isEmpty(numeroProcesso)) {
    limitarSigilosos(search, identity, localizacaoAtual);
}
```

E dentro de `limitarSigilosos`, a condição de "não sigiloso" (`naoSigiloso`)
sempre entra no `OR` final da query — ou seja, processos não sigilosos **nunca
são bloqueados por essa checagem**, independentemente da vara/localização do
usuário:

```java
Criteria naoSigiloso = Criteria.equals("processoTrf.segredoJustica", false);
// ...
addCriteria(search, Criteria.or(naoSigiloso, criteriaAndLocalizacao, visibilidadeAtribuida));
```

Não há, portanto, nenhum filtro por vara/lotação (`idsLocalizacoesFilhasAtuaisList`,
`orgaoJulgador`, etc.) aplicado a processos não sigilosos nesse caminho. O
resultado é que, para um processo não sigiloso, qualquer usuário logado passa a
visualizá-lo mesmo sendo de vara diferente da que tramita o processo.

## Comportamento por Cenário

| Cenário | Antes do fix | Depois do fix |
|---|---|---|
| Processo sigiloso | Sem alteração (ramo `if` próprio, não afetado) | Sem alteração |
| Processo não sigiloso, usuário é parte/advogado/procurador (`fazParteDoProcesso`) | Visualiza | Visualiza |
| Processo não sigiloso, usuário externo (`isUsuarioExterno`) | Visualiza | Visualiza |
| Processo não sigiloso, usuário interno **com** tarefa aberta na sua vara (`permiteAbrirTarefa`) | Visualiza | Visualiza |
| Processo não sigiloso, usuário interno **sem** tarefa aberta e de vara diferente | **Não visualiza** | **Visualiza** (via `recuperarProcessoComVisibilidade`) |

## Escopo da Mudança

- Afeta **apenas** o fluxo de acesso via chave de acesso (`ca`) tratado em
  `beforeCheckVisibilidadeProcesso` — usado, por exemplo, em links diretos para
  abrir um processo (ex: a partir de notificações, e-mails, ou telas que geram
  `SecurityTokenControler.gerarChaveAcessoProcesso`).
- **Não altera** o comportamento para processos sigilosos (ramo `if` separado,
  que já usa `permiteAbrirTarefa()` ou `recuperarProcessoComVisibilidade`, sem
  mudanças).
- **Não altera** os Hibernate Filters de segurança row-level
  (`FILTER_ADVOGADO`, `FILTER_SEGREDO_JUSTICA`, `FILTER_LOCALIZACAO_SERVIDOR`,
  etc.) nem a lógica de `limitarSigilosos` em si — apenas remove um bloqueio
  antecipado, no nível do `Home`, que impedia até de consultar o banco.

## Observações

- A condição resultante (`isUsuarioExterno() || isUsuarioInterno()`) é
  redundante em termos lógicos (sempre `true`), mas foi mantida assim
  propositalmente para deixar explícito, na leitura do código, que a intenção é
  cobrir **qualquer usuário autenticado** — interno ou externo — e não depender
  de papel ser `null`/indefinido.
- Se no futuro for necessário restringir esse comportamento (ex: permitir
  apenas para determinados papéis), o ponto de entrada é este mesmo `else if`
  em `beforeCheckVisibilidadeProcesso`.

## Referências

| Arquivo | Papel na análise |
|---|---|
| `ProcessoTrfHome.java` | Método alterado (`beforeCheckVisibilidadeProcesso`, `recuperarProcessoComVisibilidade`, `fazParteDoProcesso`, `permiteAbrirTarefa`) |
| `Authenticator.java` | `isUsuarioExterno()`, `isUsuarioInterno()` (delegam para `PapelService`) |
| `PapelService.java` | Implementação de `isUsuarioExterno(Papel)` / `isUsuarioInterno(Papel)` como complementos lógicos |
| `ProcessoJudicialManager.java` | `recuperarProcesso(...)`, `limitarSigilosos(...)`, `limitarDistribuidos(...)` |
