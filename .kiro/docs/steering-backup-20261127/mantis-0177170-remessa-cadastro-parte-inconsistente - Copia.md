---
inclusion: manual
---

# Mantis 0177170 - Remessa: identificação de parte com cadastro inconsistente

## Branch

`2.11.1.0_TJPE_v11.1.0.10.210_M177170`

Commit de referência: `10f8132b0b0` —
*"[M177170] - Ajustada a remessa para identificar a parte com cadastro
inconsistente e exibir uma mensagem orientando a correção de CPF/CNPJ
duplicado, documentos principais repetidos ou erro de integridade."*

---

## Contexto

Durante a **remessa de processo** (intercomunicação / instância superior), a
validação prévia detecta inconsistências no cadastro das partes (CPF/CNPJ
duplicado entre partes, mais de um documento principal, etc.). Quando havia
mais de uma parte com problema, a mensagem exibida ao usuário ficava
**repetida e "colada"** — uma frase completa de erro era concatenada para
*cada* parte, resultando num texto longo e confuso no modal "Mensagem".

Além disso, um ponto relacionado no cadastro de pessoa (`PessoaManager`)
lançava um **erro genérico** quando não era possível obter o `UsuarioLogin`
da pessoa ou quando a remoção de um registro de login incompleto falhava,
sem orientar o usuário sobre o que corrigir.

Este Mantis trata **duas melhorias de mensagem/validação**, em dois arquivos:

| Arquivo | Camada | Problema tratado |
|---|---|---|
| `IntercomunicacaoRemessaHome.java` | Home (Seam) | Mensagem duplicada de partes com cadastro inconsistente |
| `PessoaManager.java` | Manager | Erro genérico ao obter login / ao remover registro incompleto |

> **Observação de escopo:** na mesma branch existem alterações de outro Mantis
> (**0176955** — inclusão do cargo atual no sorteio de redistribuição, em
> `ProcessoTrfRedistribuicao.java` e `DistribuicaoService.java`). Essas
> **não** fazem parte do M177170 e não são documentadas aqui.

---

## 1. `IntercomunicacaoRemessaHome.validarDocumentosPartes`

### Problema

O loop final gerava uma mensagem **completa por parte duplicada**:

```java
for (List<ProcessoParte> duplicadas : documentos.values()) if (duplicadas.size() > 1)
    for (ProcessoParte parte : duplicadas)
        erros.append("Não foi possível concluir a remessa devido a inconsistência no cadastro da parte \"")
             .append(parte.getNomeParte())
             .append("\". Favor retificar o processo e tentar remeter novamente.\n");
```

Com duas partes compartilhando o mesmo CPF/CNPJ, o resultado era:

> Não foi possível concluir a remessa devido a inconsistência no cadastro da
> parte "PREFEITO DO MUNICÍPIO DE CALUMBI". Favor retificar o processo e tentar
> remeter novamente. **Não foi possível concluir a remessa devido a
> inconsistência no cadastro da parte "MUNICIPIO DE CALUMBI". Favor retificar o
> processo e tentar remeter novamente.**

### Solução

Consolidar os nomes das partes com problema em **uma única mensagem**,
separando-os por `; `:

```java
StringBuilder partesDuplicadas = new StringBuilder();
for (List<ProcessoParte> duplicadas : documentos.values()) {
    if (duplicadas.size() > 1) {
        for (ProcessoParte parte : duplicadas) {
            if (partesDuplicadas.length() > 0) {
                partesDuplicadas.append("; ");
            }
            partesDuplicadas.append("\"").append(parte.getNomeParte()).append("\"");
        }
    }
}
if (partesDuplicadas.length() > 0) {
    erros.append("Não foi possível concluir a remessa devido a inconsistência no cadastro da(s) parte(s): ")
        .append(partesDuplicadas)
        .append(". Favor retificar o processo e tentar remeter novamente.\n");
}
```

Mensagem resultante (uma só):

> Não foi possível concluir a remessa devido a inconsistência no cadastro da(s)
> parte(s): "PREFEITO DO MUNICÍPIO DE CALUMBI"; "MUNICIPIO DE CALUMBI". Favor
> retificar o processo e tentar remeter novamente.

### Por que separador `; ` e não quebra de linha

O texto de `erros` é lançado como `throw new Exception(erros.toString())` em
`validarProcessoRemessa()`, propagado via
`FacesUtil.adicionarMensagemInfo(true, e)` e exibido pelo componente
`wi:messages` (`WEB-INF/xhtml/tags/form/messages.xhtml`), que renderiza o texto
num modal através de `<rich:messages>`.

O `<rich:messages>` renderiza com **escape de HTML ligado**. Consequências:

- `\n` **colapsa em espaço** no HTML → a lista sairia numa linha corrida feia.
- `<br/>` seria **escapado** e apareceria literalmente como texto.
- Quebrar linha de verdade exigiria `escape="false"` no `<rich:messages>`, que
  é um **componente compartilhado por todo o sistema** (risco global + XSS).

Por isso optou-se por melhorar o **texto plano**: nomes entre aspas separados
por `; `, mantendo a mensagem legível mesmo numa única linha, sem alterar
componente compartilhado.

### Regra de detecção (inalterada)

A lógica de agrupamento continua a mesma: as partes (ativas + passivas) são
agrupadas por documento (CPF/CNPJ) normalizado (`replaceAll("\\D", "")`) num
`LinkedHashMap`; grupos com mais de uma parte são considerados inconsistentes.
A validação de "mais de um documento principal" (`principais > 1`) **não foi
alterada** e continua gerando mensagem própria (contato com ADM do sistema).

---

## 2. `PessoaManager.removerRegistroIncompleto`

### Problema

O método removia o `UsuarioLogin` órfão (existe `UsuarioLogin` mas não existe
`Pessoa`). Quando a condição do `if` não era satisfeita (ex.: `login == null`),
ou quando a remoção falhava, o sistema exibia um **erro genérico**, sem indicar
qual pessoa/documento estava com problema.

Versão original:

```java
public void removerRegistroIncompleto(Pessoa pessoa) {
    UsuarioLogin login = obterUsuarioLoginPeloLogin(pessoa);
    if (pessoa != null && login != null && !isExistePessoa(pessoa)) {
        usuarioLoginDAO.remove(login);
        usuarioLoginDAO.flush();
    }
}
```

### Solução

```java
public void removerRegistroIncompleto(Pessoa pessoa) throws PJeBusinessException {
    if (pessoa == null) {
        return;
    }

    UsuarioLogin login = obterUsuarioLoginPeloLogin(pessoa);
    if (login == null) {
        throw new PJeBusinessException("Não foi possível obter o usuário login do documento: " + obterDocumento(pessoa));
    }

    if (!isExistePessoa(pessoa)) {
        try {
            usuarioLoginDAO.remove(login);
            usuarioLoginDAO.flush();
        } catch (Exception e) {
            throw new PJeBusinessException("Favor verificar o cadastro da pessoa Física ou Jurídica.", e);
        }
    }
}

/**
 * Retorna o documento identificador da pessoa (CPF para pessoa física, CNPJ para
 * pessoa jurídica ou o documento genérico para os demais tipos).
 */
private String obterDocumento(Pessoa pessoa) {
    if (pessoa instanceof PessoaFisica) {
        return ((PessoaFisica) pessoa).getNumeroCPF();
    }
    if (pessoa instanceof PessoaJuridica) {
        return ((PessoaJuridica) pessoa).getNumeroCNPJ();
    }
    return pessoa.getDocumentoCpfCnpj();
}
```

### Decisões de implementação

| Decisão | Justificativa |
|---|---|
| Guard `pessoa == null` no topo | Chamada com pessoa nula não deve quebrar o fluxo; retorna cedo. |
| Tratar `login == null` como erro de negócio | É o cenário que gerava o erro genérico. Mensagem informa o **documento** (CPF/CNPJ) para o usuário identificar o cadastro. |
| Método auxiliar `obterDocumento(Pessoa)` | Extrai o `if/else` de tipo para fora da lógica principal — CPF (`PessoaFisica`), CNPJ (`PessoaJuridica`) ou fallback `getDocumentoCpfCnpj()` (evita `ClassCastException` para `PessoaAutoridade` e demais). |
| `try/catch` na remoção + `flush()` | O erro de integridade estoura normalmente no `flush()` (sincronização com o banco). A exceção é reempacotada como `PJeBusinessException("Favor verificar o cadastro da pessoa Física ou Jurídica.", e)`, **encadeando a causa original** (`Throwable`) para preservar o stacktrace no log. |
| Remoção do redundante `pessoa != null && login != null` no último `if` | Nesse ponto ambos já são garantidamente não-nulos (guard + exceção anterior). |

### Impacto na assinatura (checked exception)

`PJeBusinessException extends PJeException extends Exception` → é **checked**.
Por isso o método passou a declarar `throws PJeBusinessException`. O único
chamador é `PessoaService.persist(Pessoa)`, que **já declara**
`throws PJeBusinessException` — portanto **não há quebra de compilação** nem
necessidade de alterar o service.

```java
// PessoaService.java
public Pessoa persist(Pessoa pessoa) throws PJeBusinessException {
    pessoaManager.removerRegistroIncompleto(pessoa);
    // ...
}
```

### Comportamento de transação

`PJeBusinessException` **não força rollback** por si (documentado na própria
classe). Como o método é chamado no início de `persist`, antes das gravações:

- `login == null`: interrompe o persist antes de qualquer escrita.
- Falha no `flush()` da remoção: a transação JTA pode já estar marcada para
  rollback pelo próprio erro de persistência (comportamento normal do
  container, não alterado por este ajuste).

---

## Mensagens exibidas ao usuário

| Situação | Mensagem |
|---|---|
| Partes com CPF/CNPJ duplicado na remessa | `Não foi possível concluir a remessa devido a inconsistência no cadastro da(s) parte(s): "<NOME 1>"; "<NOME 2>". Favor retificar o processo e tentar remeter novamente.` |
| Não foi possível obter o `UsuarioLogin` da pessoa | `Não foi possível obter o usuário login do documento: <CPF/CNPJ>` |
| Falha ao remover o `UsuarioLogin` órfão | `Favor verificar o cadastro da pessoa Física ou Jurídica.` |

---

## Arquivos Alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/src/main/java/br/com/infox/cliente/home/IntercomunicacaoRemessaHome.java` | `validarDocumentosPartes`: consolida nomes das partes duplicadas numa única mensagem (separador `; `). |
| `pje-web/src/main/java/br/jus/cnj/pje/nucleo/manager/PessoaManager.java` | `removerRegistroIncompleto`: guard de nulo, erro de negócio informando o documento quando `login == null`, `try/catch` na remoção com mensagem orientando correção de cadastro; novo método auxiliar `obterDocumento(Pessoa)`. Assinatura passou a `throws PJeBusinessException`. |

---

## Métodos/Entidades de Referência

| Elemento | Local |
|---|---|
| `PessoaFisica.getNumeroCPF()` | `pje-comum/.../entidades/PessoaFisica.java` |
| `PessoaJuridica.getNumeroCNPJ()` | `pje-comum/.../entidades/PessoaJuridica.java` |
| `Pessoa.getDocumentoCpfCnpj()` | `pje-comum/.../entidades/Pessoa.java` |
| `PessoaService.persist(Pessoa)` | `pje-web/.../nucleo/service/PessoaService.java` (chamador de `removerRegistroIncompleto`) |
| `PJeBusinessException(String code)` / `(String, Throwable)` | `pje-web/.../nucleo/PJeBusinessException.java` |
| `wi:messages` (modal de mensagem) | `pje-web/.../WEB-INF/xhtml/tags/form/messages.xhtml` |

---

## Observações de Encoding

- `IntercomunicacaoRemessaHome.java` e `PessoaManager.java` são **ISO-8859-1**
  com quebras de linha **CRLF**. As edições foram feitas via programa Java
  auxiliar (`Charset.forName("ISO-8859-1")`), com verificação de corrupção
  (contagem de bytes `EF BF BD` antes/depois) para preservar os acentos.
- O `git diff` de cada arquivo ficou isolado às linhas realmente alteradas,
  sem ruído de encoding.

---

## Status

- Alterações aplicadas no working tree da branch
  `2.11.1.0_TJPE_v11.1.0.10.210_M177170`.
- Verificação de compilação feita por inspeção (tipos, métodos, imports e
  cadeia de `throws` conferidos). Build Maven completo **não** executado nesta
  análise.
- Commit/push de responsabilidade do desenvolvedor (nenhum commit automático
  foi feito).
