---
inclusion: manual
---
# Mantis 0176936 - Tela "Vincular Varas às Diretorias" (TJPEREPORTS)

## Objetivo

Criar uma tela no PJe para que administradores possam **inserir e excluir vínculos
de Varas (órgãos julgadores) às Diretorias**, mantendo sempre as evidências em log
(banco `pje_jud1g_p_log`). Essas diretorias e varas alimentam os relatórios do
**TJPEREPORTS**.

Antes desta tela, as inclusões/exclusões eram resolvidas manualmente por chamados,
via `INSERT`/`DELETE` diretos na tabela `public.tjpe_tb_grupo_orgao_julgador_orgao_julgador`.

---

## Contexto de Negócio

| Conceito | Tabela | Descrição |
|---|---|---|
| **Diretoria** | `public.tjpe_tb_grupo_orgao_julgador` | Grupo de órgãos julgadores (ex: "Diretoria das Varas Cíveis e das Varas de Execução de Título Extrajudicial da Capital") |
| **Vara** | `client.tb_orgao_julgador` | Órgão julgador |
| **Vínculo** | `public.tjpe_tb_grupo_orgao_julgador_orgao_julgador` | Associação N:N entre Diretoria e Vara |

### Estrutura das tabelas (já existentes no banco)

```
public.tjpe_tb_grupo_orgao_julgador
├── id_grupo_orgao_julgador     (PK)
├── ds_grupo_orgao_julgador     (nome da diretoria)
├── cod_grupo
└── in_diretoria_remota

public.tjpe_tb_grupo_orgao_julgador_orgao_julgador
├── id_grupo_orgao_julgador_orgao_julgador  (PK própria)
├── id_grupo_orgao_julgador                 (FK -> tjpe_tb_grupo_orgao_julgador)
└── id_orgao_julgador                       (FK -> client.tb_orgao_julgador)

client.tb_orgao_julgador
├── id_orgao_julgador     (PK)
└── ds_orgao_julgador     (nome da vara)
```

> **Importante:** as três tabelas **já existem** no banco. Nenhuma migração Flyway
> de CREATE TABLE foi criada — apenas o mapeamento JPA das entidades.

### Consultas de referência do Mantis

```sql
-- Diretorias
select * from public.tjpe_tb_grupo_orgao_julgador;

-- Varas
select * from client.tb_orgao_julgador;

-- Varas associadas a uma diretoria
SELECT g.id_grupo_orgao_julgador, g.id_orgao_julgador, o.ds_orgao_julgador
FROM public.tjpe_tb_grupo_orgao_julgador_orgao_julgador g
JOIN client.tb_orgao_julgador o ON g.id_orgao_julgador = o.id_orgao_julgador
WHERE g.id_grupo_orgao_julgador IN (X) ORDER BY 3;
```

### Exemplos de INSERT/DELETE (o que a tela automatiza)

```sql
-- Inclusão
INSERT INTO public.tjpe_tb_grupo_orgao_julgador_orgao_julgador
    (id_grupo_orgao_julgador, id_orgao_julgador) VALUES (11, 1057);

-- Exclusão
DELETE FROM public.tjpe_tb_grupo_orgao_julgador_orgao_julgador
    WHERE id_grupo_orgao_julgador = 11 AND id_orgao_julgador = 1057;
```

---

## Decisões de Design

| Decisão | Justificativa |
|---|---|
| **Vínculo como entidade própria** (não `@ManyToMany`) | Coleções `@ManyToMany` puras **não geram log** no PJe (os collection listeners do `LogEventListener` são vazios). Modelando como entidade que implementa `IEntidade` com `isLoggable()=true`, cada INSERT/DELETE é auditado automaticamente em `pje_jud1g_p_log`. |
| **Reutilizar `identidade.GrupoOrgaoJulgador`** | A classe da Diretoria já existe em `br.jus.pje.nucleo.entidades.identidade.GrupoOrgaoJulgador` (na branch atualizada). Não foi criada duplicata. |
| **Acesso restrito a admin, lista todas as diretorias** | É o administrador quem gerencia; por isso a tela lista todas as diretorias em vez de filtrar por diretoria do usuário. |
| **Padrão de referência `GestaoDiretoriasServidor`** | A tela e o Home seguem fielmente o padrão testado de `GestaoDiretoriasServidorHome` / `GestaoDiretoriasServidor/listView.xhtml`. |

---

## Arquivos Criados / Modificados

### Criados

| Arquivo | Papel |
|---|---|
| `pje-comum/src/main/java/br/jus/pje/nucleo/entidades/GrupoOrgaoJulgadorOrgaoJulgador.java` | Entidade de vínculo (auditável) |
| `pje-web/src/main/java/br/jus/cnj/pje/business/dao/GrupoOrgaoJulgadorDAO.java` | DAO |
| `pje-web/src/main/java/br/com/infox/cliente/home/GrupoOrgaoJulgadorHome.java` | Home Seam (controlador da tela) |
| `pje-web/src/main/webapp/GrupoOrgaoJulgador/listView.xhtml` | Tela JSF |
| `pje-web/src/main/webapp/GrupoOrgaoJulgador/listView.page.xml` | Configuração da página (Seam) |

### Modificados

| Arquivo | Mudança |
|---|---|
| `pje-web/src/main/resources/META-INF/menu/mainMenu.component.xml` | +1 linha: entrada de menu `Configuração/Sistema/grupoOrgaoJulgador.menuText` |
| `pje-web/src/main/resources/entity_messages.properties` | + chaves i18n `grupoOrgaoJulgador.*` |

### NÃO alterados (confirmado)

- `pje-web/src/main/resources/META-INF/web-orm.xml` — a entidade de vínculo **não**
  precisa ser registrada aqui (esse arquivo só registra *entity-listeners* JPA;
  entidades comuns são descobertas por auto-scan). Nenhuma migração Flyway foi criada.

---

## Detalhamento dos Componentes

### 1. Entidade de vínculo `GrupoOrgaoJulgadorOrgaoJulgador`

```java
@Entity
@Table(name = "tjpe_tb_grupo_orgao_julgador_orgao_julgador", schema = "public")
public class GrupoOrgaoJulgadorOrgaoJulgador
        implements Serializable, IEntidade<GrupoOrgaoJulgadorOrgaoJulgador, Integer> {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id_grupo_orgao_julgador_orgao_julgador")
    private Integer idGrupoOrgaoJulgadorOrgaoJulgador;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "id_grupo_orgao_julgador")
    private GrupoOrgaoJulgador grupoOrgaoJulgador;   // identidade.GrupoOrgaoJulgador (existente)

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "id_orgao_julgador")
    private OrgaoJulgador orgaoJulgador;

    // IEntidade: getEntityClass(), getEntityIdObject(), isLoggable()=true
}
```

- `isLoggable()=true` -> LogEventListener audita insert/delete automaticamente.
- PK própria `IDENTITY` (a tabela tem coluna PK dedicada, não é chave composta).

### 2. DAO `GrupoOrgaoJulgadorDAO`

`extends BaseDAO<GrupoOrgaoJulgadorOrgaoJulgador>`, `@Name("grupoOrgaoJulgadorDAO")`.

| Método | Função |
|---|---|
| `listarDiretorias()` | Lista todas as diretorias (ordenadas por descrição) |
| `listarVinculosPorDiretoria(idGrupo)` | Varas já associadas à diretoria |
| `listarVarasDisponiveis(idGrupo)` | Órgãos julgadores ativos ainda não vinculados |
| `existeVinculo(idGrupo, idOrgao)` | Evita duplicidade antes de inserir |

### 3. Home `GrupoOrgaoJulgadorHome`

`@Name("grupoOrgaoJulgadorHome")`, `@Scope(ScopeType.CONVERSATION)`.
Segue o padrão de `GestaoDiretoriasServidorHome`:

- DAO injetado via `@In(create = true)`.
- Combos populados por `SelectItem[]` (`getDiretoriasSelectItems()`,
  `getVarasDisponiveisSelectItems()`) — necessário no JSF 1.2.
- Estado: `String idDiretoriaSelecionada`, `String[] varasSelecionadasIds`,
  `GrupoOrgaoJulgadorOrgaoJulgador vinculoParaRemover`.
- Ações: `selecionarDiretoria()`, `salvar()` (insere múltiplas varas),
  `remover()` (exclui vínculo via `setPropertyActionListener`).
- `formatarNomeGrupo()` troca `_` por espaço e coloca em maiúsculas.

### 4. Tela `listView.xhtml`

- Template `tabbedTemplate` com seção `searchGrid`.
- Painéis Bootstrap (`panel panel-default`).
- Combo de diretoria: `h:selectOneMenu` + `f:selectItems` (lista de `SelectItem`).
- Varas disponíveis: `h:selectManyCheckbox` (seleção múltipla) + botão "Inserir Vínculos".
- Varas associadas: `rich:dataTable` + botão "Excluir" (com `f:setPropertyActionListener`).
- Atualização AJAX via `a:outputPanel` + `reRender`.

### 5. `listView.page.xml`

```xml
<page login-required="true">
    <restrict>#{security.checkPage()}</restrict>
    <begin-conversation join="true" flush-mode="manual"/>
</page>
```

### 6. Menu e i18n

- `mainMenu.component.xml`:
  `<value>Configuração/Sistema/grupoOrgaoJulgador.menuText:/GrupoOrgaoJulgador/listView.seam</value>`
- `entity_messages.properties`:
  ```
  grupoOrgaoJulgador.menuText=Vincular Varas às Diretorias
  grupoOrgaoJulgador.titlePage=Vincular Varas às Diretorias
  grupoOrgaoJulgador.diretoria=Diretoria
  grupoOrgaoJulgador.varasDisponiveis=Varas disponíveis
  grupoOrgaoJulgador.varasAssociadas=Varas associadas à diretoria
  ```

---

## Acesso

- **URL:** `http://<host>:8080/pje/GrupoOrgaoJulgador/listView.seam`
- **Menu:** `Configuração > Sistema > Vincular Varas às Diretorias`
- **Perfil:** administrador (via `security.checkPage()`; role da página ligado ao `admin`).

---

## Aprendizados Técnicos (importantes para manutenção)

### Encoding ISO-8859-1

Arquivos `.java`, `.xhtml`, `.xml` e `.properties` do PJe usam **ISO-8859-1**.
As ferramentas de edição de texto padrão (str_replace/fs_write/fs_append) tratam
como UTF-8 e **corrompem todos os acentos do arquivo inteiro** (byte `0xE7`/`0xE3`
viram `EF BF BD`), poluindo o `git diff` com alterações espúrias.

- Editar sempre via **programa Java auxiliar** com `Charset.forName("ISO-8859-1")`,
  compilado com `C:\devTJPE\servicos\java\jdk8u232-b09`.
- Verificar corrupção contando ocorrências de bytes `EF BF BD`.
- Se corromper: `git checkout HEAD -- <arquivo>` e reaplicar apenas a mudança via
  o gerador Java.
- Exceção: `.properties` aceita edição em ASCII puro (com escapes `\uXXXX`), e
  `.md` é UTF-8 normal.

### JSF 1.2 e `f:selectItems`

No JSF 1.2 (Mojarra, usado pelo PJe), `<f:selectItems>` **não** aceita os atributos
`var`/`itemValue`/`itemLabel` (isso é JSF 2.x). Passar entidades cruas gera o erro:

> Uma opção para o componente X não era uma instância de `javax.faces.model.SelectItem`.
> Tipo encontrado: `java.util.ArrayList`.

Solução: montar uma lista/array de `javax.faces.model.SelectItem` no Home e passar
para `<f:selectItems value="#{...}">`.

---

## Build e Deploy

Build completo (online, primeira vez):
```
mvn -s C:\devTJPE\servicos\maven\settings.xml -pl pje-web -am -DskipTests package
```

Rebuild rápido (offline, após build online prévio):
```
mvn install -o -q -DskipTests -pl pje-comum
mvn package -o -q -DskipTests -pl pje-web
```

Depois, sincronizar `pje-web/target/pje/` com o diretório de deployment do JBoss
(`standalone/deployments/pje.war/`).

> Observação: builds observados levaram 3-10 min; provável impacto de antivírus
> escaneando os `.class`. Excluir `target/` e `.m2` do antivírus acelera bastante.

---

## Status

- Código implementado e **compilando com BUILD SUCCESS** (pje-comum + pje-web).
- Encoding ISO-8859-1 verificado (0 corrupção).
- **Pendente:** rebuild + redeploy no ambiente e teste funcional
  (abrir a tela, selecionar diretoria, incluir/excluir vara, conferir registro
  em `pje_jud1g_p_log`).

> Nenhum commit/push foi realizado — as mudanças estão no working tree para
> revisão e commit manual pelo desenvolvedor.

---

# Sessão de Correções Pós-Implementação (resumo técnico estruturado)

Esta seção documenta a rodada de correções feita **depois** da implementação
inicial descrita acima, durante os testes funcionais da tela.

## 1. OBJETIVO

Colocar em funcionamento a tela "Vincular Varas às Diretorias" (Mantis 0176936),
corrigindo os erros encontrados nos testes locais e melhorando a usabilidade:
- Erro de mapeamento JPA da entidade de vínculo.
- Bug de exibição: vara recém-incluída aparecia sem o nome.
- Layout muito longo (uma única coluna gigante de checkboxes).
- Corrupção de encoding no `mainMenu.component.xml`.
- Dúvida sobre necessidade de permissão para acessar a URL.

## 2. ESTADO ATUAL (o que foi alterado nesta sessão)

| Arquivo | Alteração |
|---|---|
| `pje-web/src/main/resources/META-INF/web-orm.xml` | **Adicionada** linha `<entity class="br.jus.pje.nucleo.entidades.GrupoOrgaoJulgadorOrgaoJulgador" />` antes de `</entity-mappings>` (logo após `GestaoDiretoriasServidor`). |
| `pje-web/src/main/java/br/jus/cnj/pje/business/dao/GrupoOrgaoJulgadorDAO.java` | **Novo método** `recuperarOrgaoJulgador(Integer id)` → `getEntityManager().find(OrgaoJulgador.class, id)`. |
| `pje-web/src/main/java/br/com/infox/cliente/home/GrupoOrgaoJulgadorHome.java` | No `salvar()`, trocado `new OrgaoJulgador(idVara)` por `grupoOrgaoJulgadorDAO.recuperarOrgaoJulgador(idVara)` (com guarda `if (orgaoJulgador == null) continue;`). |
| `pje-web/src/main/webapp/GrupoOrgaoJulgador/listView.xhtml` | (a) `rich:dataTable` de Varas Associadas: `rows` de 20→10 + `rich:datascroller` no `f:facet name="footer"` (`renderIfSinglePage="false"`, `maxPages="10"`). (b) `selectManyCheckbox` de Varas Disponíveis envolvido em `<div style="max-height:360px; overflow-y:auto; ...">` (scroll interno). |
| `pje-web/src/main/resources/META-INF/menu/mainMenu.component.xml` | Restaurado do HEAD (estava corrompido) e reinserida a entrada de menu em ISO-8859-1 (linha 148): `<value>Configuração/grupoOrgaoJulgador.menuText:/GrupoOrgaoJulgador/listView.seam</value>` logo após `gestaoDiretoriasServidor`. |

**Nenhum commit foi feito** — todas as mudanças estão no working tree para revisão/commit manual do desenvolvedor (regra `git-regras`).

## 3. DECISÕES TÉCNICAS TOMADAS

- **Registro da entidade via `web-orm.xml` (NÃO auto-scan).** A premissa da doc
  original (de que a entidade seria descoberta por auto-scan e o `web-orm.xml`
  não precisaria mudar) estava **ERRADA**. A persistence-unit principal
  (`${pjepersistenceunit.name}`) no `persistence.xml` **não** tem
  `<exclude-unlisted-classes>false</exclude-unlisted-classes>` nem lista classes;
  ela carrega entidades **exclusivamente** pelo `<mapping-file>META-INF/web-orm.xml</mapping-file>`.
  Toda entidade nova PRECISA ser adicionada lá.

- **Bug do nome vazio: usar instância gerenciada, não `new OrgaoJulgador(id)`.**
  Alternativa descartada: fazer `JOIN FETCH` na query de listagem — não resolveria,
  porque o problema é objeto stale no cache de 1º nível (EntityManager de
  conversação), não fetch lazy. Alternativa descartada: `em.clear()`/`refresh` —
  mais invasivo e com efeitos colaterais (detach de outros objetos em uso).
  Escolha: associar ao vínculo o `OrgaoJulgador` **gerenciado** (`find`), que já
  vem com o nome carregado.

- **Paginação: só na view, sem tocar Home/DAO.** Para "Varas Associadas" usei
  `rich:datascroller` (paginação real do RichFaces 3.3). Para "Vincular Varas",
  **descartei** trocar `selectManyCheckbox` por `dataTable` com
  `selectBooleanCheckbox` por linha — daria paginação real mas exigiria reescrever
  a captura de seleção no Home (RichFaces 3.3 não mantém seleção entre páginas;
  precisaria de um `Set`/`Map` de IDs marcados). Escolha de menor risco: `div` com
  `overflow-y:auto` (scroll interno de 360px). **Se o usuário pedir paginação real
  nesse lado, é a alternativa acima — não rediscutir do zero.**

- **Menu em `Configuração/` (raiz), não `Configuração/Sistema/`.** Mantido onde o
  desenvolvedor havia colocado, logo após `gestaoDiretoriasServidor` (mesma
  categoria lógica de diretorias). Nota: a doc original menciona
  `Configuração/Sistema/` — a implementação real ficou em `Configuração/` raiz.

## 4. PROBLEMAS RESOLVIDOS (com causa raiz)

1. **`QuerySyntaxException: GrupoOrgaoJulgadorOrgaoJulgador is not mapped`**
   Causa raiz: entidade não listada no `web-orm.xml` (persistence-unit principal
   não usa auto-scan). Corrigido adicionando a tag `<entity>`.

2. **Vara recém-incluída aparece sem nome em "Varas Associadas"**
   Causa raiz: `salvar()` criava `new OrgaoJulgador(idVara)` (só ID, nome nulo).
   Essa instância "pobre" fica no cache de 1º nível do EntityManager de
   conversação; ao recarregar a lista, o Hibernate reusa a instância stale (nome
   nulo). Corrigido buscando o `OrgaoJulgador` gerenciado via `find`.

3. **Menu com acentos corrompidos (`Audiï¿½ncias`, `Configuraï¿½ï¿½o`)**
   Causa raiz: a entrada de menu foi adicionada tratando o `mainMenu.component.xml`
   (ISO-8859-1) como UTF-8, corrompendo **o arquivo inteiro** (636 sequências
   `EF BF BD`). Corrigido com `git checkout HEAD --` + reinserção via programa Java
   em `Charset.forName("ISO-8859-1")`.

## 5. PENDENTE (na ordem planejada)

1. **Build**: resolver o erro de build offline. `mvn package -o -q -DskipTests -pl pje-web`
   falhou com `br.jus.cnj.pje:pje:pom:${revision} ... in offline mode`. Solução
   recomendada: buildar da RAIZ com `-am` (`mvn install -o -q -DskipTests -pl pje-comum -am`
   e depois `mvn package -o -q -DskipTests -pl pje-web -am`). Se `${revision}`
   ainda não resolver, fazer UMA build online para popular o `.m2`:
   `mvn -s C:\devTJPE\servicos\maven\settings.xml -DskipTests package`.
2. **Deploy + restart do JBoss**: obrigatório porque houve mudança em `web-orm.xml`
   (lido só no boot da persistence-unit), adição de método novo em `.java` (não
   hot-swappável) e mudança em `mainMenu.component.xml` (lido no boot do Seam).
   Sincronizar `pje-web/target/pje/` com `standalone/deployments/pje.war/`.
3. **Teste funcional**: reabrir a tela, selecionar diretoria, incluir vara e
   confirmar que o nome aparece imediatamente; testar paginação (datascroller) e
   scroll da lista de disponíveis; conferir log em `pje_jud1g_p_log`.
4. **(Opcional)** Permissão para outros perfis além de admin — ver seção 6.
5. **(Opcional, se solicitado)** Paginação real no lado "Vincular Varas" (ver
   alternativa descartada na seção 3).

## 6. CONTEXTO QUE NÃO DEVE SE PERDER

- **Permissão de acesso à URL**: a página usa `<restrict>#{security.checkPage()}</restrict>`.
  `SecurityUtil.checkPage()` exige o role `/pages/GrupoOrgaoJulgador/listView.seam`.
  O `Menu.java` **auto-registra** esse role no primeiro carregamento do menu e o
  vincula ao grupo `admin` automaticamente (por isso o Administrador SETIC já
  acessa sem cadastro manual). Para **outros perfis**, é preciso conceder o role
  manualmente em `Configuração > Controle de acesso > Papéis`
  (`/useradmin/papelListView.seam`), adicionando a funcionalidade
  `/pages/GrupoOrgaoJulgador/listView.seam` ao papel. **Não precisa alterar código.**

- **Encoding ISO-8859-1**: `.java`, `.xhtml`, `.xml`, `.properties` do PJe são
  ISO-8859-1. Editar via programa Java auxiliar com `Charset.forName("ISO-8859-1")`,
  compilado com JDK em `C:\devTJPE\servicos\java\jdk8u232-b09`. Após editar,
  verificar corrupção contando bytes `EF BF BD` (deve ser 0) e conferir que
  `highBytes` só aumentou pela quantidade de acentos novos. `.md` é UTF-8 normal.
  ATENÇÃO: a ferramenta de leitura de arquivos exibe ISO-8859-1 como se fosse UTF-8
  (mostra `Configuraï¿½ï¿½o` na tela), então NÃO confiar na exibição — confiar na
  contagem de bytes do programa Java.

- **Shell do ambiente**: apesar de o sistema ser Windows, o terminal executa
  **bash (MINGW64/Git Bash)**, não cmd nem PowerShell (PowerShell trava por
  execution policy). Usar sintaxe bash: `export JAVA_HOME="C:/devTJPE/servicos/java/jdk8u232-b09"`,
  `"$JAVA_HOME/bin/javac"`, `rm -f`, `git checkout HEAD -- <arquivo>`.

- **Paths relevantes**:
  - Entidade: `pje-comum/src/main/java/br/jus/pje/nucleo/entidades/GrupoOrgaoJulgadorOrgaoJulgador.java`
  - DAO: `pje-web/src/main/java/br/jus/cnj/pje/business/dao/GrupoOrgaoJulgadorDAO.java`
  - Home: `pje-web/src/main/java/br/com/infox/cliente/home/GrupoOrgaoJulgadorHome.java`
  - View: `pje-web/src/main/webapp/GrupoOrgaoJulgador/listView.xhtml`
  - page.xml: `pje-web/src/main/webapp/GrupoOrgaoJulgador/listView.page.xml`
  - Menu: `pje-web/src/main/resources/META-INF/menu/mainMenu.component.xml`
  - Registro JPA: `pje-web/src/main/resources/META-INF/web-orm.xml`
  - i18n: `pje-web/src/main/resources/entity_messages.properties`

- **Branch atual**: `2.11.1.0_TJPE_v11.1.0.10.199`.

- **Regra de commit**: NUNCA fazer commit/push automático. Deixar tudo staged/no
  working tree para o desenvolvedor.
