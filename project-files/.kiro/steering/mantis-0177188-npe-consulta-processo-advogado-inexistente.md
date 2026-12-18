---
inclusion: manual
---

# Mantis 0177188 — Erro Inesperado na Consulta de Processos (NPE em advogado inexistente)

## Mantis / Chamado

**0177188** — 113049588 - SUSIS-II - ERRO INESPERADO - CONSULTA DE PROCESSOS

> "Não está sendo possível visualizar o processo `0003622-28.2022.8.17.3410`
> por perfil algum, pois é exibida uma mensagem de erro inesperado."

**Passos para reproduzir:**
1. Acessar o PJe 1G com qualquer usuário interno ou externo.
2. Menu Processo → Pesquisar → Processo.
3. Pesquisar pelo processo `0003622-28.2022.8.17.3410`.
4. Clicar no link do processo.

Resultado: erro inesperado ao renderizar a tela de autos digitais
(`listAutosDigitais.xhtml`). A tela quebra para **qualquer perfil**, porque o
cabeçalho de partes (`headerPartesProcesso.xhtml`) é comum a todos.

---

## Sintoma (log)

```
Error Rendering View[/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.xhtml]:
javax.el.ELException: /WEB-INF/xhtml/templates/headerPartesProcesso.xhtml @48,55
  value="#{nomeRepresentante}":
  /WEB-INF/xhtml/templates/headerPartesProcesso.xhtml @37,93
  value="#{action.getNomeDoPolo(representante)}":
  java.lang.NullPointerException

Caused by: java.lang.NullPointerException
    at br.jus.cnj.pje.nucleo.manager.ProcessoParteManager.processoParteToString(ProcessoParteManager.java:660)
    at br.jus.cnj.pje.nucleo.manager.ProcessoParteManager.getNomeDoPolo(ProcessoParteManager.java:1195)
    at br.jus.cnj.pje.view.ListProcessoCompletoBetaAction.getNomeDoPolo(ListProcessoCompletoBetaAction.java:2324)
```

O NPE ocorre ao renderizar o nome de um **representante** de uma das partes.

---

## Cadeia de chamadas

```
headerPartesProcesso.xhtml @37  →  #{action.getNomeDoPolo(representante)}
  → ListProcessoCompletoBetaAction.getNomeDoPolo (linha 2324)
    → ProcessoParteManager.getNomeDoPolo (linha 1195)
      → ProcessoParteManager.processoParteToString (linha 660)   ← NPE aqui
        → PessoaAdvogadoManager.getPessoaAdvogado(id)  → retorna null
          → null.getTextoFormatadoAdvogado(...)        → NullPointerException
```

O `representante` passado é um `ProcessoParte` (obtido em
`ListProcessoCompletoBetaAction.getPartesRepresentantesAtivos/Passivos/OutrosInteressados`
via `representanteVO.getProcessoParte()`), repassado direto para `getNomeDoPolo`
sem nenhuma proteção contra inconsistências de cadastro.

---

## Causa raiz (confirmada por análise no banco)

Diferente da suspeita inicial (`tipoParte == null`), o `getTipoParte()` **não**
é nulo. A parte/representante **é do tipo advogado**, então o fluxo entra no ramo
`if` de `processoParteToString`:

```java
// ProcessoParteManager.java (linha ~659-666)
public String processoParteToString(ProcessoParte processoParte) {
    if (processoParte.getTipoParte().equals(ParametroUtil.instance().getTipoParteAdvogado())) {
        PessoaAdvogadoManager pam = (PessoaAdvogadoManager) ComponentUtil.getComponent("pessoaAdvogadoManager");
        return pam.getPessoaAdvogado(processoParte.getPessoa().getIdUsuario().intValue())  // ← retorna NULL
                .getTextoFormatadoAdvogado(processoParte.getDativo());                     // ← NPE (linha 660)
    } else {
        return processoParte.toString();
    }
}
```

O `getPessoaAdvogado(int id)` faz um simples `find` e devolve `null` quando não
encontra o registro:

```java
// PessoaAdvogadoManager.java (linha ~110)
public PessoaAdvogado getPessoaAdvogado(int id){
    PessoaAdvogado advogado = (PessoaAdvogado) pessoaAdvogadoDAO.find(id);
    return advogado;   // pode ser null
}
```

Como o retorno é encadeado diretamente com `.getTextoFormatadoAdvogado(...)`,
o `null` estoura o `NullPointerException` na linha 660.

### Diagnóstico no banco

A parte está marcada como advogado (tipo de parte = advogado) e aponta para uma
pessoa cujo `id` de advogado **não existe** em `tb_pessoa_advogado`:

```sql
select * from tb_pessoa_advogado where id = 849200;
-- não retorna nenhuma linha
```

Ou seja: **a pessoa foi cadastrada/vinculada como advogado no processo, mas não
possui o registro de especialização de advogado (`PessoaAdvogado`)**. É uma
inconsistência de cadastro — o usuário figura como advogado sem de fato ser
(sem a linha correspondente em `tb_pessoa_advogado`).

`processoParte.getPessoa().getIdUsuario()` = `849200` → `getPessoaAdvogado(849200)`
→ `find` não encontra → `null` → NPE.

### Por que quebra para todos os perfis

O `headerPartesProcesso.xhtml` é o mesmo cabeçalho de partes usado em ambos os
ramos (`s:hasRole(...)` e `c:otherwise`), e é renderizado independentemente do
perfil. Como o NPE acontece na montagem do nome da parte/representante, a tela
inteira de autos digitais falha para qualquer usuário (interno ou externo) —
batendo com o relato "não é possível visualizar por perfil algum".

---

## Como confirmar via debug (breakpoint)

Ambiente 1G com debug na porta 8787 (`standalone.bat --debug 8787`, config
"JBoss EAP 7.0 1G").

Breakpoint recomendado: **`ProcessoParteManager.java`, linha 659** (o `if` do
`processoParteToString`). Usar breakpoint **condicional** para parar só no
registro problemático:

```
pam.getPessoaAdvogado(processoParte.getPessoa().getIdUsuario().intValue()) == null
```

(ou, mais simples, parar em todas as partes tipo advogado e inspecionar o retorno).

Inspecionar ao parar:
- `processoParte.getPessoa().getIdUsuario()` → deve ser `849200`
- `processoParte.getTipoParte()` → tipo advogado (NÃO é nulo)
- `pam.getPessoaAdvogado(849200)` → `null` (confirma a causa)
- `processoParte.getIdProcessoParte()` → id do registro em `tb_processo_parte`

---

## Consultas de apoio

```sql
-- Partes do processo, destacando quem aponta para advogado inexistente
SELECT pp.id_processo_parte,
       pp.id_pessoa,
       pp.id_tipo_parte,
       pp.in_participacao,
       pp.in_situacao,
       pp.id_representado
FROM   client.tb_processo_parte pp
JOIN   core.tb_processo p ON p.id_processo = pp.id_processo_trf
WHERE  p.nr_processo = '00036222820228173410'
ORDER BY pp.id_processo_parte;

-- Confirmar ausência do registro de advogado
select * from tb_pessoa_advogado where id = 849200;   -- vazio

-- Verificar a pessoa/usuário 849200
select * from tb_pessoa where id_pessoa = 849200;
select * from tb_pessoa_fisica where id_pessoa_fisica = 849200;
```

---

## Caminhos de correção

Idealmente as duas frentes:

### 1. Correção de dado (destrava o processo agora)
Corrigir a inconsistência de cadastro do usuário `849200`:
- **Opção A:** se a pessoa realmente é advogado, criar/regularizar o registro em
  `tb_pessoa_advogado` (especialização), para que `getPessoaAdvogado` passe a
  encontrá-lo.
- **Opção B:** se a pessoa NÃO é advogado (vínculo indevido como o relato
  sugere), corrigir o vínculo da parte no processo — ajustar o `id_tipo_parte`
  da parte para o tipo correto (não-advogado), ou remover/refazer o vínculo
  inconsistente.

A escolha depende de qual é a intenção real do cadastro; não é um UPDATE cego.

### 2. Correção de código (blinda contra futuros casos)
Tornar `processoParteToString` resiliente quando o `PessoaAdvogado` não existir,
evitando derrubar a tela inteira por causa de um único registro inconsistente:

```java
public String processoParteToString(ProcessoParte processoParte) {
    if (processoParte.getTipoParte() != null
            && processoParte.getTipoParte().equals(ParametroUtil.instance().getTipoParteAdvogado())) {
        PessoaAdvogadoManager pam = (PessoaAdvogadoManager) ComponentUtil.getComponent("pessoaAdvogadoManager");
        PessoaAdvogado advogado = pam.getPessoaAdvogado(processoParte.getPessoa().getIdUsuario().intValue());
        if (advogado != null) {
            return advogado.getTextoFormatadoAdvogado(processoParte.getDativo());
        }
        // fallback: pessoa marcada como advogado mas sem registro de PessoaAdvogado
        return processoParte.toString();
    }
    return processoParte.toString();
}
```

Recomenda-se fazer as duas: a de código para não voltar a acontecer em outros
processos com o mesmo tipo de inconsistência, e a de dado para regularizar o
`0003622-28.2022.8.17.3410`.

---

## Arquivos envolvidos

| Arquivo | Papel |
|---|---|
| `pje-web/.../nucleo/manager/ProcessoParteManager.java` | `processoParteToString` (linha 660, ponto do NPE), `getNomeDoPolo` (linha 1195) |
| `pje-web/.../nucleo/manager/PessoaAdvogadoManager.java` | `getPessoaAdvogado(int id)` — retorna `null` quando o advogado não existe (linha ~110) |
| `pje-web/.../view/ListProcessoCompletoBetaAction.java` | `getNomeDoPolo` (linha 2324) e `getPartesRepresentantes*` que montam a lista de representantes |
| `pje-web/webapp/WEB-INF/xhtml/templates/headerPartesProcesso.xhtml` | Cabeçalho de partes; chama `getNomeDoPolo(representante)` (linhas 37 e 48) |
| `pje-comum/.../entidades/PessoaAdvogado.java` | Entidade de especialização de advogado (`tb_pessoa_advogado`) |

---

## Observações

- O `id` usado em `getPessoaAdvogado` é `processoParte.getPessoa().getIdUsuario()`,
  que compartilha o PK da hierarquia de herança (Pessoa/PessoaFisica/PessoaAdvogado).
  Por isso o "id" `849200` é o mesmo da pessoa e o esperado seria existir a linha
  correspondente em `tb_pessoa_advogado`.
- Nenhum commit deve ser feito automaticamente (ver `git-regras`). Se aplicar a
  correção de código, editar `.java` respeitando o encoding ISO-8859-1 via
  programa Java auxiliar (ver `editar-arquivos-iso8859`).
