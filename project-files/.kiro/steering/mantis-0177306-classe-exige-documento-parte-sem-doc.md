---
inclusion: manual
---
# Mantis 0177306 - Classe "Exige documento de identificacao" permitindo parte sem documento (via alcunha)

## Mantis

**0177306** - Classe processual cod. 69 (Alimentos - Lei Especial No 5.478/68) permitindo
cadastrar parte sem documento.

---

## Reclamacao

Um usuario relatou que, ao cadastrar um processo com classe judicial **69** (que tem a
flag **"Exigir documento de identificacao"** marcada na configuracao da classe), o PJe
permite incluir um reu (polo passivo) **sem nenhum documento**: no modal "Associar parte
ao processo", ao marcar **"Nao possui este documento"**, responder **"Nao"** em "Possui
outro documento que o identifique?" e preencher apenas o campo **"Informe o nome ou
alcunha"**, o botao **"Vincular parte ao processo"** funciona normalmente.

A duvida do chamado: **isso e um bug ou e a regra de negocio?**

---

## Conclusao (resposta ao chamado)

**Nao e bug de codigo.** A flag "Exigir documento de identificacao" da classe **esta
sendo aplicada** normalmente. O que faz o checkbox "Nao possui este documento" aparecer
mesmo com a flag ligada e o **perfil do usuario**: usuarios **administradores** (ou com o
papel `pje:papel:cadastraParteSemDocumento`) tem um **bypass intencional** da exigencia
de documento.

Ou seja, o comportamento observado e **regra de negocio** - permitir que servidor/juiz
cadastre reu nao individualizado (por alcunha) quando nao ha como obter o documento
(reu ignorado/incerto - cenario comum em acao de alimentos). Se o usuario do teste era
administrador, o comportamento e exatamente o esperado pelo codigo.

**Como diferenciar bug de regra neste caso:** repetir o teste com um usuario **comum**
(sem perfil de administrador e sem o papel `cadastraParteSemDocumento`), na classe 69.
Se para esse usuario o checkbox "Nao possui este documento" **NAO** aparecer no polo
ativo/passivo, o sistema esta correto. Se aparecer mesmo assim, ai sim ha divergencia a
investigar.

---

## Onde a flag e configurada

### Entidade / coluna

| Aspecto | Detalhe |
|---|---|
| Entidade | `ClasseJudicial` (`br.jus.pje.nucleo.entidades.ClasseJudicial`) |
| Campo Java | `exigeDocumentoIdentificacao` (Boolean, default `FALSE`) |
| Coluna | `in_exige_doc_identificacao` (NOT NULL) na `tb_classe_judicial` |
| Tela de config | `Classe judicial` -> aba `FORMULARIO` -> checkbox "Exigir documento de identificacao" |

```java
// ClasseJudicial.java
@Column(name = "in_exige_doc_identificacao", nullable = false)
public Boolean getExigeDocumentoIdentificacao() {
    return exigeDocumentoIdentificacao;
}
```

---

## Onde a flag e aplicada (fluxo completo)

### Camada de tela: `preCadastroPessoa.xhtml`

Arquivo: `pje-web/src/main/webapp/WEB-INF/xhtml/components/preCadastroPessoa.xhtml`

O modal "Associar parte ao processo" e este componente. O checkbox **"Nao possui este
documento"** (`isPessoaNaoIndividualizada`) tem sua exibicao controlada por dois ramos,
selecionados pela variavel `isOutraParte`:

| Polo | `<s:div>` | `rendered` do checkbox chama |
|---|---|---|
| **Polo Ativo e Polo Passivo (REU)** | `divIsPessoaNaoIndividualizadaParte` (`rendered="#{!isOutraParte}"`) | `bean.mostrarComponentePessoaNaoIndividualizada(...)` |
| **Outros Participantes** | `divIsPessoaNaoIndividualizadaOutraParte` (`rendered="#{isOutraParte}"`) | `bean.mostrarComponentePessoaNaoIndividualizadaOutraParte(...)` |

Se o `rendered` retornar `false`, o checkbox "Nao possui este documento" **nao aparece**,
e o usuario e obrigado a informar o documento (CPF/CNPJ).

### Camada de logica: `PreCadastroPessoaBean`

Arquivo: `pje-web/src/main/java/br/com/infox/cliente/bean/PreCadastroPessoaBean.java`

```java
// REGRA PARA PARTE (polo ativo / polo passivo - REU)
public boolean mostrarComponentePessoaNaoIndividualizada(boolean showPessoaSuja, boolean showTipoPessoa) {
    return (!ProcessoTrfHome.instance().getInstance().getClasseJudicial().getExigeDocumentoIdentificacao()
                || Authenticator.instance().isPermiteCadastrarParteSemDocumento())
           && ( ... condicoes de tipo de pessoa / litisconsorte ... );
}

// REGRA PARA OUTROS PARTICIPANTES
public boolean mostrarComponentePessoaNaoIndividualizadaOutraParte(boolean showPessoaSuja, boolean showTipoPessoa) {
    return (!(ProcessoTrfHome.instance().getInstance().getClasseJudicial().getExigeDocumentoIdentificacao()
                && !ParametroUtil.instance().getMudancaRegraClasseJudicialAtributoExigeDocumentoIdentificacao())
             || Authenticator.instance().isPermiteCadastrarParteSemDocumento())
           && ( ... condicoes de tipo de pessoa / litisconsorte ... );
}
```

**Traducao da regra do polo ativo/passivo** - o checkbox aparece quando:
- a classe **NAO** exige documento (`!getExigeDocumentoIdentificacao()`), **OU**
- o usuario tem permissao de cadastrar parte sem documento
  (`isPermiteCadastrarParteSemDocumento()`).

**Traducao da regra de outros participantes** - alem dos dois casos acima, tambem quando
o parametro de mudanca de regra estiver ativo (ver abaixo).

### O bypass por perfil: `isPermiteCadastrarParteSemDocumento()`

Arquivo: `pje-web/src/main/java/br/com/infox/ibpm/home/Authenticator.java`

```java
public boolean isPermiteCadastrarParteSemDocumento() {
    return isPapelAdministrador() || Identity.instance().hasRole(Papeis.CADASTRA_PARTE_SEM_DOCUMENTO);
}
```

- `isPapelAdministrador()` -> delega para `PapelService.instance().isAdministrador()`
- `Papeis.CADASTRA_PARTE_SEM_DOCUMENTO` = `"pje:papel:cadastraParteSemDocumento"`
  (`br.jus.cnj.pje.nucleo.Papeis`)

**Este e o motivo central do chamado:** administrador (ou quem tem o papel
`cadastraParteSemDocumento`) SEMPRE pode cadastrar parte sem documento, **independente**
da flag da classe.

### O bypass por parametro (afeta SOMENTE "Outros Participantes")

Arquivo: `pje-web/src/main/java/br/com/infox/cliente/util/ParametroUtil.java`

| Aspecto | Detalhe |
|---|---|
| Metodo | `getMudancaRegraClasseJudicialAtributoExigeDocumentoIdentificacao()` |
| Constante | `Parametros.PJE_MUDANCA_REGRA_CLASSE_JUDICIAL_EXIGE_DOCUMENTO_IDENTIFICACAO` |
| Nome do parametro | `regraAtributoExigeDocumentoIdentificacaoClasseExcetoOutrosParticipantes` |
| Efeito | Quando `true`, a exigencia de documento da classe **deixa de valer para outros participantes** (nao afeta polo ativo/passivo) |

```java
public boolean getMudancaRegraClasseJudicialAtributoExigeDocumentoIdentificacao() {
    String valor = ParametroUtil.getParametro(Parametros.PJE_MUDANCA_REGRA_CLASSE_JUDICIAL_EXIGE_DOCUMENTO_IDENTIFICACAO);
    return valor != null && valor.equalsIgnoreCase("true");
}
```

---

## Tabela-resumo: quando o checkbox "Nao possui este documento" aparece

| Polo | Classe exige doc? | Usuario admin / papel `cadastraParteSemDocumento`? | Parametro `regraAtributo...ExcetoOutrosParticipantes` | Checkbox aparece? |
|---|---|---|---|---|
| Ativo/Passivo | Nao | qualquer | qualquer | **Sim** |
| Ativo/Passivo | Sim | Sim | qualquer | **Sim** (bypass por perfil) |
| Ativo/Passivo | Sim | Nao | qualquer | **Nao** (obriga documento) |
| Outros Participantes | Sim | Nao | `false` | **Nao** |
| Outros Participantes | Sim | Nao | `true` | **Sim** (bypass por parametro) |
| Outros Participantes | Sim | Sim | qualquer | **Sim** (bypass por perfil) |

> Alem dessas condicoes, o bloco so aparece para tipo de pessoa Fisica/Juridica (nao
> Ente/autoridade `inTipoPessoa == 'A'`) ou quando a parte e litisconsorte
> (`idTipoParte == parametroUtil.idTipoParteLitisconsorte`). Ver `divIsPessoaNaoIndividualizada`
> no XHTML.

---

## Fluxo da tela (o print do chamado)

```
Modal "Associar parte ao processo"
  1 Passo -> Tipo de Vinculacao: Tipo da Parte = REU  (polo passivo -> ramo !isOutraParte)
  1 Passo -> Pre-cadastro:
     Tipo de pessoa = Fisica
     [checkbox] "Nao possui este documento"   <- so renderiza se mostrarComponentePessoaNaoIndividualizada() == true
        |
        +-- marcado -> some o campo CPF, aparece:
             "Possui outro documento que o identifique?" = Nao
             "Informe o nome ou alcunha" = <texto livre>
             CONFIRMAR
        |
        +-- prossegue para endereco, parte sigilosa, etc.
        +-- "VINCULAR PARTE AO PROCESSO"
```

---

## Como diagnosticar / confirmar

### 1. Confirmar a flag da classe 69 no banco

```sql
SELECT cd_classe_judicial, ds_classe_judicial, in_exige_doc_identificacao
FROM client.tb_classe_judicial
WHERE cd_classe_judicial = '69';
-- Esperado: in_exige_doc_identificacao = true
```

### 2. Confirmar o parametro (afeta outros participantes)

Acessar `Parametro/listView.seam` e buscar por
`regraAtributoExigeDocumentoIdentificacaoClasseExcetoOutrosParticipantes`.

```sql
SELECT ds_parametro, ds_valor
FROM client.tb_parametro
WHERE ds_parametro = 'regraAtributoExigeDocumentoIdentificacaoClasseExcetoOutrosParticipantes';
```

### 3. Verificar o perfil do usuario do teste (chave do chamado)

Confirmar se o usuario logou como **administrador** ou possui o papel
`pje:papel:cadastraParteSemDocumento`. Em `Configuracao > Controle de acesso > Papeis`
(`/useradmin/papelListView.seam`), ou via consulta a estrutura de papeis do usuario.

### 4. Repetir o teste com usuario comum

Logar com um usuario **sem** perfil de administrador e **sem** o papel
`cadastraParteSemDocumento`, na classe 69, e tentar cadastrar o reu. O checkbox "Nao
possui este documento" **nao deve** aparecer no polo passivo. Se nao aparecer, o sistema
esta correto (regra de negocio); se aparecer, e divergencia a investigar.

---

## Se o cliente quiser mudar o comportamento

O chamado pode ter dois desfechos, dependendo da regra de negocio desejada pelo tribunal:

1. **Manter como esta (regra atual):** admin e papel `cadastraParteSemDocumento` podem
   cadastrar sem documento em qualquer classe. Resposta ao chamado: nao e bug, e o
   comportamento esperado; verificar o perfil do usuario do teste.

2. **Bloquear ate para admin nesta classe:** exigiria alterar a regra em
   `PreCadastroPessoaBean.mostrarComponentePessoaNaoIndividualizada(...)` para nao
   considerar `isPermiteCadastrarParteSemDocumento()` quando a classe exige documento
   (ou condicionar isso a um novo parametro). **Atencao:** essa mudanca afeta TODAS as
   classes que exigem documento, nao apenas a 69 - avaliar impacto com o negocio antes.

> Nenhuma alteracao de codigo foi feita neste chamado - apenas analise. Confirmar a
> regra de negocio desejada com o solicitante antes de qualquer mudanca.

---

## Arquivos de Referencia

| Arquivo | Papel na analise |
|---|---|
| `pje-comum/.../entidades/ClasseJudicial.java` | Campo `exigeDocumentoIdentificacao` / coluna `in_exige_doc_identificacao` |
| `pje-web/.../webapp/WEB-INF/xhtml/components/preCadastroPessoa.xhtml` | Modal "Associar parte", renderizacao do checkbox "Nao possui este documento" (ramos parte vs outra parte) |
| `pje-web/.../cliente/bean/PreCadastroPessoaBean.java` | `mostrarComponentePessoaNaoIndividualizada` e `mostrarComponentePessoaNaoIndividualizadaOutraParte` |
| `pje-web/.../ibpm/home/Authenticator.java` | `isPermiteCadastrarParteSemDocumento()`, `isPapelAdministrador()` |
| `pje-web/.../nucleo/Papeis.java` | Constante `CADASTRA_PARTE_SEM_DOCUMENTO = "pje:papel:cadastraParteSemDocumento"` |
| `pje-web/.../cliente/util/ParametroUtil.java` | `getMudancaRegraClasseJudicialAtributoExigeDocumentoIdentificacao()` |
| `pje-web/.../nucleo/Parametros.java` | Constante `PJE_MUDANCA_REGRA_CLASSE_JUDICIAL_EXIGE_DOCUMENTO_IDENTIFICACAO` = `regraAtributoExigeDocumentoIdentificacaoClasseExcetoOutrosParticipantes` |
