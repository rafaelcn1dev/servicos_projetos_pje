---
inclusion: manual
---
# Fix: Etiquetas (Alertas) Vinculadas à Visibilidade do Usuário no 2G

## Problema

No painel do 2º grau, as etiquetas (entidade `Alerta`) estavam vinculadas apenas à
`Localizacao`. Como um mesmo órgão julgador pode ter múltiplos usuários com a mesma
localização e papel, servidores de gabinetes diferentes conseguiam ver e excluir
etiquetas uns dos outros.

### Exemplo

```
OrgaoJulgador: "Primeira Câmara Cível"
Localizacao: "Secretaria da 1ª Câmara Cível"
├── UsuarioLocalizacaoMagistradoServidor: Des. Marcos (Titular)
└── UsuarioLocalizacaoMagistradoServidor: Des. Carlos Gil (Processos Vinculados)
```

Antes do fix, Des. Marcos via e podia excluir etiquetas criadas por Des. Carlos Gil,
pois ambos compartilham a mesma `Localizacao`.

---

## Por que `UsuarioLocalizacaoMagistradoServidor` e não `OrgaoJulgadorCargo`?

`OrgaoJulgadorCargo` representa o **cargo** (ex: "Gabinete Des. Marcos"), que é
compartilhado por todos que atuam naquele gabinete. Dois usuários podem ter o mesmo
cargo mas **visibilidades diferentes** — por exemplo, um titular e um substituto no
mesmo gabinete.

`UsuarioLocalizacaoMagistradoServidor` (tabela `tb_usu_local_mgtdo_servdor`) é o
registro que representa a **visibilidade específica de um usuário**: combina
`UsuarioLocalizacao` + `OrgaoJulgadorCargo` + flags de titular/substituto. É o
identificador único de "quem está atuando com qual visibilidade", que é exatamente
o critério correto para isolar etiquetas.

---

## Solução

Adicionar o campo `id_usu_local_mgstrado_servidor` (FK) na tabela `tb_alerta` e
filtrar a listagem de etiquetas pela visibilidade do usuário logado, além de gravar
essa visibilidade na criação.

---

## Arquivos Modificados

### 1. Migration SQL

**Arquivo:** `pje-comum/src/main/resources/migrations/2.11.2.1/PJE_2.11.2.1_006__DDL_ADICIONA_COLUNA_ID_USU_LOCAL_MGSTRADO_SERVIDOR_TB_ALERTA.sql`

Adiciona coluna `id_usu_local_mgstrado_servidor INTEGER` (nullable) com FK para
`client.tb_usu_local_mgtdo_servdor` na tabela `client.tb_alerta`. Idempotente via
`IF NOT EXISTS`.

### 2. `Alerta.java` (pje-comum)

**Pacote:** `br.jus.pje.nucleo.entidades`

Adicionado campo:

```java
@ManyToOne(fetch = FetchType.LAZY)
@JoinColumn(name = "id_usu_local_mgstrado_servidor")
private UsuarioLocalizacaoMagistradoServidor usuarioLocalizacaoMagistradoServidor;
// + getter/setter
```

### 3. `AlertaHome.java`

**Pacote:** `br.com.infox.cliente.home`

No método `beforePersistOrUpdate`, adicionada linha que grava a visibilidade do usuário logado:

```java
getInstance().setUsuarioLocalizacaoMagistradoServidor(Authenticator.getUsuarioLocalizacaoMagistradoServidorAtual());
```

### 4. `AlertaManager.java`

**Pacote:** `br.jus.cnj.pje.nucleo.manager`

No método `create(texto, criticidade, processo)`, adicionada linha:

```java
ret.setUsuarioLocalizacaoMagistradoServidor(Authenticator.getUsuarioLocalizacaoMagistradoServidorAtual());
```

### 5. `alertaGrid.component.xml`

**Caminho:** `pje-web/src/main/resources/META-INF/gridQuery/alertaGrid.component.xml`

Adicionada restriction na listagem do grid:

```xml
<value>usuarioLocalizacaoMagistradoServidor = #{authenticator.getUsuarioLocalizacaoMagistradoServidorAtual()}</value>
```

---

## Comportamento por Cenário

| Cenário | `getUsuarioLocalizacaoMagistradoServidorAtual()` | Resultado |
|---|---|---|
| Usuário com visibilidade ativa (magistrado/servidor 2G) | Retorna `UsuarioLocalizacaoMagistradoServidor` | Vê apenas etiquetas da sua visibilidade |
| Usuário sem visibilidade (1G, advogado) | Retorna `null` | Restriction `= null` filtra por `IS NULL` |
| Etiqueta criada antes do fix | `id_usu_local_mgstrado_servidor = NULL` | Não aparece para nenhuma visibilidade específica |

> **Atenção:** Etiquetas antigas (sem visibilidade gravada) ficam com
> `id_usu_local_mgstrado_servidor = NULL` e não serão exibidas para usuários com
> visibilidade ativa. Se necessário, executar UPDATE manual para associá-las.

---

## Banco de Dados

### Verificar etiquetas sem visibilidade associada

```sql
SELECT id_alerta, ds_alerta, id_orgao_julgador, id_usu_local_mgstrado_servidor
FROM client.tb_alerta
WHERE in_ativo = true
  AND id_usu_local_mgstrado_servidor IS NULL
ORDER BY id_alerta;
```

### Associar etiquetas existentes à visibilidade correta (se necessário)

```sql
-- Substituir :idUsuLocalMgstradoServidor pelo valor correto
UPDATE client.tb_alerta
SET id_usu_local_mgstrado_servidor = :idUsuLocalMgstradoServidor
WHERE id_orgao_julgador = :idOrgaoJulgador
  AND id_usu_local_mgstrado_servidor IS NULL
  AND in_ativo = true;
```

### Consultar visibilidades de um usuário

```sql
SELECT ulms.id_usu_local_mgstrado_servidor,
       ul.id_usuario,
       ojc.ds_cargo,
       ulms.in_magistrado_titular
FROM client.tb_usu_local_mgtdo_servdor ulms
JOIN core.tb_usuario_localizacao ul ON ul.id_usuario_localizacao = ulms.id_usu_local_mgstrado_servidor
JOIN client.tb_orgao_julgador_cargo ojc ON ojc.id_orgao_julgador_cargo = ulms.id_orgao_julgador_cargo
WHERE ul.id_usuario = :idUsuario
  AND ul.id_localizacao_fisica = :idLocalizacao;
```

---

## Hierarquia Relevante

```
OrgaoJulgadorColegiado (ex: "Primeira Câmara Cível")
    └── OrgaoJulgador (ex: "1ª Câmara Cível")
            └── OrgaoJulgadorCargo (ex: "Gabinete Des. Marcos")
                    ├── UsuarioLocalizacaoMagistradoServidor (Des. Marcos - Titular)
                    └── UsuarioLocalizacaoMagistradoServidor (Des. Carlos Gil - Vinculado)
```

---

## Método Utilizado do Authenticator

| Método | Retorno | Descrição |
|---|---|---|
| `Authenticator.getUsuarioLocalizacaoMagistradoServidorAtual()` | `UsuarioLocalizacaoMagistradoServidor` | Visibilidade ativa do usuário logado (da sessão) |
| `Authenticator.getIdUsuarioLocalizacaoMagistradoServidorAtual()` | `Integer` | ID da visibilidade (não utilizado neste fix) |

---

## Observações

- A coluna `id_usu_local_mgstrado_servidor` é **nullable** — compatibilidade retroativa
  com etiquetas existentes e com usuários sem visibilidade (1G).
- O fix afeta apenas a **listagem** e a **criação** de etiquetas. A exclusão já era
  restrita por localização; com o novo filtro, o usuário só verá (e portanto só poderá
  excluir) etiquetas da sua própria visibilidade.
- Arquivos Java editados com encoding **ISO-8859-1** via programa Java auxiliar.
