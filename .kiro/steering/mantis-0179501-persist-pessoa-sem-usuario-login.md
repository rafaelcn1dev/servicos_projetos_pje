---
inclusion: manual
---

# Mantis 0179501 - `removerRegistroIncompleto` impedia persistir Pessoa sem registro em `tb_usuario_login`

## Mantis

**0179501** - https://www.tjpe.jus.br/mantis/view.php?id=179501

---

## Reclamação / Sintoma

Ao persistir uma pessoa (fluxo `PessoaService.persist(Pessoa)`), o cadastro falhava
quando **não existia** um registro correspondente em `acl.tb_usuario_login`. O método
auxiliar `PessoaManager.removerRegistroIncompleto(Pessoa)` — chamado logo no início do
`persist` — acabava impedindo a criação/atualização da pessoa nesse cenário, mesmo não
havendo nenhum login órfão a remover.

Além disso, durante a análise foram identificados dois problemas correlatos no mesmo
método e em seu auxiliar `isExistePessoa`.

---

## Objetivo

Permitir que a pessoa seja criada normalmente quando **não há** login em
`tb_usuario_login`, preservando a regra de negócio original: remover apenas o
`UsuarioLogin` **órfão** (login que existe sem a `Pessoa` correspondente).

---

## O que o método faz

`removerRegistroIncompleto` remove um `UsuarioLogin` "incompleto"/órfão — ou seja, quando
existe o login em `tb_usuario_login`, mas **não** existe a `Pessoa` associada. É chamado
no começo de `PessoaService.persist(...)`, antes de delegar a criação para
`PessoaFisicaService` / `PessoaJuridicaService` ou para `pessoaManager.persistAndFlush`.

---

## Causa Raiz

Numa versão intermediária, o ramo "sem login" (`login == null`) continha `if/else`
vazios e um `throw new PJeBusinessException(...)` **comentado**, mas o método declarava e
podia lançar `PJeBusinessException`. O efeito prático é que o caminho "sem login" não
seguia limpo para o cadastro — a pessoa deixava de ser criada quando não havia login.

Dois problemas adicionais foram encontrados:

1. **Critério divergente entre `obterUsuarioLoginPeloLogin` e `isExistePessoa`.**
   - `obterUsuarioLoginPeloLogin` resolvia o login por **`login` OU `documentoCpfCnpj`**
     (via `ArrayUtil.firstNonNull`), com `InscricaoMFUtil.retiraMascara`.
   - `isExistePessoa` olhava **somente** `pessoa.getLogin()`.

   Consequência: se a `Pessoa` vinha com `login` em branco mas `documentoCpfCnpj`
   preenchido, `obterUsuarioLoginPeloLogin` encontrava o login (passava do `return`), mas
   `isExistePessoa` retornava `false` — e o `UsuarioLogin` legítimo acabava sendo
   removido indevidamente.

2. **`catch (Exception e)` descartando a causa raiz.** A falha técnica de remoção
   (constraint de FK, lock, erro de flush) era convertida numa `PJeBusinessException`
   genérica, sem log nem encadeamento da exceção original, dificultando o diagnóstico em
   produção.

---

## Solução

### 1. `removerRegistroIncompleto` — ramo "sem login" segue o fluxo

Quando não há login, o método apenas **retorna** (sem lançar exceção), deixando o
`persist` prosseguir e criar a pessoa normalmente. A `PJeBusinessException` foi
**mantida apenas** no cenário legítimo: existe um `UsuarioLogin` órfão e a sua remoção
falha.

```java
public void removerRegistroIncompleto(Pessoa pessoa) throws PJeBusinessException {
    UsuarioLogin login = obterUsuarioLoginPeloLogin(pessoa);
    if (login == null) {
        return;
    }
    if (pessoa != null && !isExistePessoa(pessoa)) {
        try {
            usuarioLoginDAO.remove(login);
            usuarioLoginDAO.flush();
        } catch (Exception e) {
            logger.error("Falha ao remover UsuarioLogin orfao [login=#0]: ", login.getLogin(), e);
            throw new PJeBusinessException("Favor verificar o cadastro da pessoa Física ou Jurídica.");
        }
    }
}
```

> Importante: a exceção **não foi removida do método**. Ela deixou de ocorrer no caminho
> "sem login" e permanece no caminho "login órfão + falha na remoção".

### 2. `isExistePessoa` alinhado a `obterUsuarioLoginPeloLogin`

Passou a considerar **`login` OU `documentoCpfCnpj`** (com `retiraMascara`), igual ao
método que resolve o login para remoção — eliminando a remoção indevida de login
legítimo quando a pessoa vinha só com o documento.

```java
public Boolean isExistePessoa(Pessoa pessoa) {
    Boolean resultado = Boolean.FALSE;
    if (pessoa != null && (
            StringUtils.isNotBlank(pessoa.getLogin()) ||
            StringUtils.isNotBlank(pessoa.getDocumentoCpfCnpj()))) {
        List<String> logins = new ArrayList<String>();
        logins.add(pessoa.getLogin());
        logins.add(pessoa.getDocumentoCpfCnpj());
        String login = (String) ArrayUtil.firstNonNull(logins.toArray());
        resultado = (pessoaDAO.findByLogin(InscricaoMFUtil.retiraMascara(login)) != null);
    }
    return resultado;
}
```

### 3. Log da causa raiz no `catch`

Antes de lançar a `PJeBusinessException` genérica, a exceção técnica original passa a ser
registrada (`logger.error(...)` com o `Throwable`), para diagnóstico. A mensagem de
negócio exibida ao usuário permanece a mesma.

---

## Fluxo Resultante (`PessoaService.persist`)

```
persist(pessoa)
   └── removerRegistroIncompleto(pessoa)
          ├── login == null            -> return (segue o fluxo, cria a pessoa)
          ├── login != null && pessoa existe (por login OU documento) -> nada a remover
          └── login != null && pessoa NAO existe (orfao)
                   ├── remove + flush OK            -> segue
                   └── remove/flush falha           -> log + PJeBusinessException
   └── PessoaFisica  -> pessoaFisicaService.persist(...)
       PessoaJuridica -> pessoaJuridicaService.persist(...)
       outro          -> pessoaManager.persistAndFlush(...)
   └── se idPessoa == null -> idPessoa = idUsuario (heranca JOINED)
```

> Observação: `PessoaService.persist` **propaga** a `PJeBusinessException` (não há mais
> try/catch engolindo a chamada). Portanto, no cenário de login órfão com falha de
> remoção, o cadastro é abortado — comportamento intencional, pois indica inconsistência
> real no `tb_usuario_login`.

---

## Arquivos Alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/.../nucleo/manager/PessoaManager.java` | `removerRegistroIncompleto`: ramo "sem login" apenas `return`; `catch` passou a logar a causa antes do `throw`. `isExistePessoa`: alinhado para considerar login **ou** `documentoCpfCnpj` (com `retiraMascara`). |
| `pje-web/.../nucleo/service/PessoaService.java` | `persist`: chamada a `removerRegistroIncompleto` sem try/catch que engolia a exceção (propaga `PJeBusinessException`). |

### Arquivos de referência (não alterados)

| Arquivo | Papel |
|---|---|
| `pje-web/.../nucleo/manager/PessoaManager.java` → `obterUsuarioLoginPeloLogin` | Resolve o login por `login`/`documentoCpfCnpj` (critério usado como base para alinhar `isExistePessoa`) |
| `acl.tb_usuario_login` / `client.tb_pessoa` | Tabelas envolvidas (login órfão = registro em `tb_usuario_login` sem `tb_pessoa`) |

---

## Como Diagnosticar / Confirmar

### Verificar se há `UsuarioLogin` órfão (login sem Pessoa)

```sql
-- Substituir :login pelo CPF/CNPJ sem máscara
SELECT ul.id_usuario, ul.ds_login
FROM acl.tb_usuario_login ul
LEFT JOIN client.tb_pessoa p ON p.id_pessoa = ul.id_usuario
WHERE ul.ds_login = :login
  AND p.id_pessoa IS NULL;
```

- Resultado com linha → há login órfão (candidato à remoção pelo método).
- Sem linha e sem login → cenário "sem login": a pessoa deve ser criada normalmente.

---

## Teste

1. **Pessoa sem login em `tb_usuario_login`:** persistir → deve criar normalmente, sem
   erro.
2. **Login órfão (login sem Pessoa):** persistir → o `UsuarioLogin` órfão é removido e o
   cadastro prossegue.
3. **Pessoa já existente (por login OU por documento):** persistir → nada é removido
   (valida o alinhamento do `isExistePessoa`).
4. **Login órfão + falha na remoção** (ex.: FK): persistir → `PJeBusinessException`
   ("Favor verificar o cadastro da pessoa Física ou Jurídica.") e a causa técnica
   registrada no log.

---

## Observações de Processo

- Encoding dos `.java` é **ISO-8859-1** (CRLF). As edições com acento (`Física`,
  `Jurídica`) foram feitas via programa Java auxiliar com `Charset.forName("ISO-8859-1")`,
  verificando ausência de corrupção (bytes `EF BF BD`), conforme `editar-arquivos-iso8859`
  e `git-regras`.
- Nenhum commit/push foi realizado — alterações no working tree para revisão e commit
  manual pelo desenvolvedor.
- Build Maven não validado neste ambiente; recomenda-se compilar o `pje-web` antes do
  deploy.
