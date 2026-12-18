---
inclusion: manual
---
# Fix: Etiquetas (Tag) Filtradas por Visibilidade de Cargo no Painel Interno

## Problema

No painel do usuário interno, as etiquetas (`Tag`) eram listadas filtrando apenas por
`id_localizacao` e `id_orgao_julgador_colegiado`. Usuários com a mesma localização mas
visibilidades de cargo diferentes (ex: dois desembargadores no mesmo colegiado) viam e
podiam interagir com etiquetas uns dos outros.

### Diferença em relação ao fix de `Alerta`

O fix de `Alerta` (`fix-etiquetas-por-cargo.md`) usou `id_usu_local_mgstrado_servidor`
(FK para `tb_usu_local_mgtdo_servdor`) — identificador único da visibilidade do usuário.

Este fix usa `id_org_julg_cargo_visibilidade` (FK para `tb_orgao_julgador_cargo`) —
o cargo de visibilidade do usuário. A granularidade é por cargo, não por instância de
visibilidade individual. A escolha foi intencional: etiquetas de cargo são compartilhadas
por todos que atuam com aquele cargo (ex: titular + substituto do mesmo gabinete veem
as mesmas etiquetas), enquanto etiquetas de `Alerta` são estritamente pessoais.

---

## Solução

Adicionar a coluna `id_org_julg_cargo_visibilidade` na tabela `client.tb_tag` e:

1. Gravar o cargo de visibilidade na criação da etiqueta (via `TagManager.criarTag`)
2. Filtrar a listagem por `= :valor OR IS NULL` (via `TagDAO.montaQueryEtiquetasUsuario`)
3. Incluir o campo no `equals`/`hashCode` da entidade `Tag`

---

## Arquivos Modificados

### 1. Migration SQL

**Arquivo:** `pje-comum/src/main/resources/migrations/2.11.1.0/PJE_2.11.1.0_003__DDL_ADICIONA_COLUNA_ID_ORG_JULG_CARGO_TB_TAG.sql`

```sql
ALTER TABLE client.tb_tag
    ADD COLUMN IF NOT EXISTS id_org_julg_cargo_visibilidade INTEGER;
```

Idempotente via `IF NOT EXISTS`. Coluna nullable para compatibilidade retroativa.

### 2. `Tag.java` (pje-comum)

**Pacote:** `br.jus.pje.nucleo.entidades`

Campo adicionado:

```java
@Column(name = "id_org_julg_cargo_visibilidade")
private Integer idOrgJulgCargoVisibilidade;
// + getter/setter
```

`equals` e `hashCode` atualizados para incluir o novo campo, seguindo o padrão
existente dos demais campos `Integer` da entidade.

### 3. `TagManager.java`

**Pacote:** `br.jus.cnj.pje.nucleo.manager`

Método `criarTag(TagDTO, Integer idOrgaoJulgadorCargoVisibilidade)` resolve
`idLocalizacaoFisica` e `idOrgaoJulgadorColegiado` via `Authenticator` e seta
`idOrgJulgCargoVisibilidade` na tag antes de persistir:

```java
public Tag criarTag(TagDTO tagDTO, Integer idOrgaoJulgadorCargoVisibilidade) {
    Integer idLocalizacaoFisica = Authenticator.getIdLocalizacaoFisicaAtual();
    Integer idOrgaoJulgadorColegiado = Authenticator.getIdOrgaoJulgadorColegiadoAtual();
    // ...
    Tag tag = new Tag(tagDTO.getId(), tagDTO.getNomeTag(), tagDTO.getNomeTagCompleto(),
                      idLocalizacaoFisica, tagDTO.getIdPai(), idOrgaoJulgadorColegiado,
                      visivelPublicamente);
    if (idOrgaoJulgadorCargoVisibilidade != null) {
        tag.setIdOrgJulgCargoVisibilidade(idOrgaoJulgadorCargoVisibilidade);
    }
    tagDAO.persist(tag);
    tagDAO.flush();
    return tag;
}
```

O parâmetro `idOrgaoJulgadorCargoVisibilidade` é fornecido pelo chamador (controller
REST), que o obtém de `Authenticator.getUsuarioSessao().getIdsOrgaoJulgadorCargoVisibilidade().get(0)`.

### 4. `TagDAO.java`

**Pacote:** `br.jus.cnj.pje.business.dao`

No método privado `montaQueryEtiquetasUsuario`, adicionado filtro condicional:

```java
if (idOrgaoJulgadorCargoVisibilidade != null) {
    hql.append(" and (tag.id_org_julg_cargo_visibilidade = :idOrgJulgCargoVisibilidade"
             + " or tag.id_org_julg_cargo_visibilidade is null) ");
}
// ...
if (idOrgaoJulgadorCargoVisibilidade != null) {
    q.setParameter("idOrgJulgCargoVisibilidade", idOrgaoJulgadorCargoVisibilidade);
}
```

Os métodos públicos `listarEtiquetasUsuario` e `listarQtdEtiquetasUsuario` possuem
dois overloads cada: sem `idOrgaoJulgadorColegiado` (delega com `null`) e com ele.
Ambos recebem `idOrgaoJulgadorCargoVisibilidade` como último parâmetro.

### 5. `ProcessoTagManager.java`

**Pacote:** `br.jus.cnj.pje.nucleo.manager`

Método `listarEtiquetasUsuario` com dois overloads que propagam
`idOrgaoJulgadorCargoVisibilidade` para o `TagDAO`:

```java
// sem idOrgaoJulgadorColegiado
public PagedQueryResult<Etiqueta> listarEtiquetasUsuario(
        CriterioPesquisa query, Integer idLocalizacao,
        Integer idUsuario, Integer idOrgaoJulgadorCargoVisibilidade)

// com idOrgaoJulgadorColegiado
public PagedQueryResult<Etiqueta> listarEtiquetasUsuario(
        CriterioPesquisa query, Integer idLocalizacao, Integer idUsuario,
        Integer idOrgaoJulgadorColegiado, Integer idOrgaoJulgadorCargoVisibilidade)
```

---

## Decisão Arquitetural: TagDTO sem `idOrgJulgCargoVisibilidade`

O `TagDTO` (DTO de entrada da API REST) **não possui** o campo `idOrgJulgCargoVisibilidade`.
O valor é sempre resolvido no servidor via sessão do usuário autenticado. Isso evita que
o cliente informe uma visibilidade arbitrária, garantindo que a etiqueta seja sempre
associada ao cargo real do usuário logado.

---

## Comportamento por Cenário

| Cenário | `idOrgaoJulgadorCargoVisibilidade` | Resultado na listagem |
|---|---|---|
| Usuário com cargo de visibilidade ativo | Valor inteiro (ex: `42`) | Vê etiquetas do cargo `42` + etiquetas sem cargo (`IS NULL`) |
| Usuário sem cargo de visibilidade (1G, advogado) | `null` | Nenhum filtro de cargo aplicado — vê todas as etiquetas da localização |
| Etiqueta criada antes do fix | `id_org_julg_cargo_visibilidade = NULL` | Visível para todos (filtro `OR IS NULL`) |
| Etiqueta criada após o fix por usuário com cargo | `id_org_julg_cargo_visibilidade = 42` | Visível apenas para usuários com cargo `42` (ou sem cargo) |

---

## Banco de Dados

### Verificar etiquetas sem cargo de visibilidade

```sql
SELECT id, ds_tag, id_localizacao, id_orgao_julgador_colegiado, id_org_julg_cargo_visibilidade
FROM client.tb_tag
WHERE id_org_julg_cargo_visibilidade IS NULL
ORDER BY id;
```

### Associar etiquetas existentes ao cargo correto (se necessário)

```sql
-- Substituir :idOrgJulgCargoVisibilidade e :idLocalizacao pelos valores corretos
UPDATE client.tb_tag
SET id_org_julg_cargo_visibilidade = :idOrgJulgCargoVisibilidade
WHERE id_localizacao = :idLocalizacao
  AND id_org_julg_cargo_visibilidade IS NULL;
```

### Consultar o cargo de visibilidade de um usuário

```sql
SELECT ojc.id_orgao_julgador_cargo, ojc.ds_cargo
FROM client.tb_usu_local_mgtdo_servdor ulms
JOIN core.tb_usuario_localizacao ul
    ON ul.id_usuario_localizacao = ulms.id_usu_local_mgstrado_servidor
JOIN client.tb_orgao_julgador_cargo ojc
    ON ojc.id_orgao_julgador_cargo = ulms.id_orgao_julgador_cargo
WHERE ul.id_usuario = :idUsuario;
```

---

## Origem do Valor `idOrgaoJulgadorCargoVisibilidade`

```
Authenticator.getUsuarioSessao()
    .getIdsOrgaoJulgadorCargoVisibilidade()   → List<Integer>
    .get(0)                                    → Integer (primeiro cargo ativo)
```

Retorna `null` se o usuário não possui cargo de visibilidade (1G, advogado, etc.).

---

## Parâmetro de Ativação/Desativação (Mantis M169713)

A Diretoria Executiva solicitou um parâmetro do sistema para ativar ou desativar a
filtragem de etiquetas por visibilidade de cargo, sem necessidade de deploy.

### Parâmetro do Sistema

| Aspecto | Detalhe |
|---|---|
| **Nome** | `pje:painelInterno:filtrarEtiquetasPorCargo` |
| **Constante Java** | `Parametros.PJE_PAINELINTERNO_FILTRAR_ETIQUETAS_POR_CARGO` |
| **Valor padrão** | `true` com Situação Ativa (filtragem ativada) |
| **Valores possíveis** | Ativo + `true` = filtra por cargo; Ativo + `false` = desativa; Situação Inativa = desativa (independente do valor) |
| **Migration** | `PJE_2.11.1.0_004__DML_PARAMETRO_FILTRAR_ETIQUETAS_POR_CARGO.sql` |

### Como Funciona

O método `getIdOrgaoJulgadorCargoVisibilidade()` no `PainelUsuarioInternoRestController`
consulta o parâmetro via `ParametroUtil.isFiltrarEtiquetasPorCargoAtivo()`:

- Se `true` (Situação Ativa E valor `true`): retorna o cargo de visibilidade do
  usuário — a filtragem ocorre normalmente na listagem e na criação de etiquetas.
- Se `false` (valor `false`, ou parâmetro com Situação Inativa, ou inexistente):
  retorna `null` — desativa a filtragem tanto na listagem
  (`montaQueryEtiquetasUsuario` não adiciona cláusula de cargo) quanto na criação
  (`criarTag` não grava o cargo na etiqueta).

```java
// PainelUsuarioInternoRestController.java
private Integer getIdOrgaoJulgadorCargoVisibilidade() {
    if (ParametroUtil.instance().isPrimeiroGrau()) {
        return null;
    }
    if (!ParametroUtil.isFiltrarEtiquetasPorCargoAtivo()) {
        return null;
    }
    InformacaoUsuarioSessao usuario = getUsuarioSesssao();
    if (usuario == null) {
        return null;
    }
    List<Integer> ids = usuario.getIdsOrgaoJulgadorCargoVisibilidade();
    if (ids == null || ids.isEmpty()) {
        return null;
    }
    return ids.get(0);
}
```

```java
// ParametroUtil.java
public static boolean isFiltrarEtiquetasPorCargoAtivo() {
    return getParametroBoolean(Parametros.PJE_PAINELINTERNO_FILTRAR_ETIQUETAS_POR_CARGO, false);
}
```

> **Importante sobre a Situação do parâmetro:** o `getParametro` do PJe só retorna
> parâmetros com Situação **Ativa** (`... where nomeVariavel = :nome and ativo = true`).
> Se o parâmetro estiver com Situação **Inativa**, o `getParametro` retorna `null` e o
> `getParametroBoolean(..., false)` devolve `false` — ou seja, a filtragem **não é
> aplicada**. A melhoria só funciona com o parâmetro **Ativo E valor `true`**.

### Onde Alterar

Acessar: `http://localhost:8080/pje/Parametro/listView.seam`

Buscar por: `pje:painelInterno:filtrarEtiquetasPorCargo`

Alterar o valor para `false` para desativar a filtragem.

### Comportamento com Parâmetro Desativado

| Cenário | Parâmetro `true` | Parâmetro `false` |
|---|---|---|
| Listagem de etiquetas (2G) | Filtradas por cargo de visibilidade | Todas da localização/colegiado (sem filtro de cargo) |
| Criação de etiqueta (2G) | Grava `id_org_julg_cargo_visibilidade` | Não grava (NULL) |
| Listagem/criação (1G) | Sem filtro de cargo (sempre) | Sem filtro de cargo (sempre) |
| Etiquetas existentes com cargo | Visíveis apenas para o cargo | Visíveis para todos da localização |

### Arquivos Modificados (M169713)

| Arquivo | Mudança |
|---|---|
| `Parametros.java` | Constante `PJE_PAINELINTERNO_FILTRAR_ETIQUETAS_POR_CARGO` |
| `ParametroUtil.java` | Método `isFiltrarEtiquetasPorCargoAtivo()` |
| `PainelUsuarioInternoRestController.java` | Verificação do parâmetro em `getIdOrgaoJulgadorCargoVisibilidade()` |
| Migration `PJE_2.11.1.0_004` | INSERT do parâmetro no banco com valor `true` |

---

## Observações

- A coluna `id_org_julg_cargo_visibilidade` é **nullable** — compatibilidade retroativa
  com etiquetas existentes e com usuários sem cargo de visibilidade.
- O filtro usa `= :valor OR IS NULL`, garantindo que etiquetas antigas (sem cargo)
  continuem visíveis para todos.
- Etiquetas criadas por usuários sem cargo (`null`) ficam visíveis para todos os usuários
  da mesma localização/colegiado — comportamento idêntico ao anterior ao fix.
- Quando o parâmetro é alterado de `true` para `false`, etiquetas que já foram criadas
  com `id_org_julg_cargo_visibilidade` preenchido passam a ser visíveis para todos da
  localização (o filtro SQL simplesmente não é aplicado). Não é necessário limpar a
  coluna no banco.
- Quando o parâmetro é alterado de `false` para `true`, etiquetas criadas durante o
  período desativado (com coluna NULL) ficam visíveis para todos os cargos (filtro
  `OR IS NULL`). Para restringi-las, usar o UPDATE manual documentado acima.
