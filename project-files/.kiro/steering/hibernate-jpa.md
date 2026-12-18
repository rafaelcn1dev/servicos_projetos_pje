---
inclusion: fileMatch
fileMatchPattern: ['**/entidades/**/*.java', '**/business/dao/**/*.java', '**/persistence.xml', '**/web-orm.xml']
---
# Análise Hibernate/JPA - PJe (v2.11.1.0)

## Configuração do Persistence Context

```xml
<!-- persistence.xml -->
<persistence version="2.0">
  <persistence-unit name="PJEDescansoPersistenceUnit" transaction-type="JTA">
    <provider>org.hibernate.jpa.HibernatePersistenceProvider</provider>
    <shared-cache-mode>ENABLE_SELECTIVE</shared-cache-mode>
    <properties>
      hibernate.default_batch_fetch_size = 32
      hibernate.max_fetch_depth = 2
      hibernate.jdbc.batch_size = 200
      hibernate.jdbc.fetch_size = 32
      hibernate.order_inserts = true
      hibernate.order_updates = true
      hibernate.id.new_generator_mappings = false
      hibernate.cache.use_second_level_cache = false (default, ativável via profile)
      hibernate.cache.use_query_cache = false (default)
    </properties>
  </persistence-unit>
</persistence>
```

**EntityManager:** Gerenciado pelo Seam com escopo de CONVERSAÇÃO e flush-mode MANUAL.

---

## Estratégia de IDs

| Estratégia | Entidades | Detalhes |
|---|---|---|
| **Custom SequencePooledGenerator** | Processo, ProcessoDocumento, ProcessoParte, ProcessoTrf | Sequence PostgreSQL com pool (`allocationSize=-1`) |
| **GenerationType.IDENTITY** | GestaoDiretoriasServidor, entidades menores | Auto-increment do banco |
| **PrimaryKeyJoinColumn** | Pessoa (extends Usuario) | Herança JOINED, compartilha PK |
| **Sem gerador (manual)** | Entidades com PK composta | Atribuição manual |

### Configuração Global

```xml
hibernate.id.new_generator_mappings = false
```

Isso significa que `@GeneratedValue` usa o comportamento legado do Hibernate (não JPA 2.0 spec).

### Generator Customizado

```java
@GenericGenerator(name = "gen_processo", 
    strategy = "br.jus.pje.nucleo.entidades.util.SequencePooledGenerator",
    parameters = {
        @Parameter(name = "sequence", value = "sq_tb_processo"),
        @Parameter(name = "allocationSize", value = "-1")
    })
```

**Risco:** `allocationSize=-1` desabilita o pool de IDs, forçando uma chamada ao banco para cada INSERT.

---

## FetchType Predominante

### Estatísticas Observadas

| FetchType | Uso em @ManyToOne | Uso em @OneToMany | Uso em @ManyToMany |
|---|---|---|---|
| **LAZY** | ~90% | ~98% | 100% |
| **EAGER** | ~10% | ~2% | 0% |

### LAZY (Padrão Correto - Predominante)

```java
// Processo.java
@ManyToOne(fetch = FetchType.LAZY)
@JoinColumn(name = "id_fluxo")
public Fluxo getFluxo() { ... }

// Pessoa.java
@OneToMany(cascade = {PERSIST, MERGE, REFRESH}, fetch = FetchType.LAZY, mappedBy = "pessoa")
public List<ProcessoParte> getProcessoParteList() { ... }
```

### EAGER (Exceções Problemáticas)

```java
// ProcessoParte.java - 3 EAGER em @ManyToOne!
@ManyToOne(fetch = FetchType.EAGER)
@JoinColumn(name = "id_tipo_parte")
public TipoParte getTipoParte() { ... }

@ManyToOne(fetch = FetchType.EAGER)
@JoinColumn(name = "id_pessoa")
public Pessoa getPessoa() { ... }

@ManyToOne(fetch = FetchType.EAGER)
@JoinColumn(name = "id_processo_trf")
public ProcessoTrf getProcessoTrf() { ... }
```

**IMPACTO CRÍTICO:** Qualquer query que retorne `ProcessoParte` carrega automaticamente `Pessoa`, `TipoParte` e `ProcessoTrf` — mesmo quando não necessários.

---

## Uso de Cascade

| Cascade | Onde | Exemplo |
|---|---|---|
| `{PERSIST, MERGE, REFRESH}` | Maioria dos @OneToMany | `Processo.processoDocumentoList` |
| `CascadeType.ALL` | Relacionamentos de composição | `ProcessoTrf.processo`, `ProcessoParte.advogadoList` |
| `ALL + orphanRemoval` | Coleções com lifecycle dependente | `ProcessoParte.processoParteAdvogadoList` |
| `@Cascade(REMOVE)` Hibernate | Binários de documentos | `ProcessoDocumento.processoDocumentoBin` |
| **Sem cascade** | Referências lookup | `Processo.fluxo`, `Processo.status` |

### Padrão Observado

- **Nunca** usa `CascadeType.REMOVE` em `@OneToMany` de coleções grandes
- Usa `orphanRemoval=true` apenas em coleções de composição forte
- Mistura anotações JPA (`CascadeType`) com Hibernate (`@Cascade`)

---

## Uso de Criteria API

**NÃO UTILIZA** a Criteria API do JPA (`CriteriaBuilder`/`CriteriaQuery`).

Em vez disso, usa uma **Search API customizada** (`br.jus.pje.search.Search`):

```java
Search search = new Search(ProcessoTrf.class);
search.addCriteria("orgaoJulgador.idOrgaoJulgador", Operator.equals, idOrgao);
search.addOrder("dataAutuacao", Order.DESC);
search.setFirst(0);
search.setMax(20);
List<ProcessoTrf> result = dao.list(search);
```

Essa API gera JPQL dinamicamente via `BaseDAO.createQueryString()`.

---

## Uso de HQL/JPQL

### Padrão Predominante: StringBuilder + JPQL

```java
// Padrão mais comum (275 DAOs)
StringBuilder hql = new StringBuilder();
hql.append("FROM GestaoDiretoriasServidor g ");
hql.append("WHERE g.usuarioLogin.idUsuario = :idUsuario");
Query query = getEntityManager().createQuery(hql.toString());
query.setParameter("idUsuario", idUsuario);
return query.getResultList();
```

### JOIN FETCH (Mitigação de N+1)

```java
// SessaoJulgamentoService - 12 join fetches em uma query!
"select s from Sessao s"
+ " left join fetch s.sessaoPautaProcessoTrfList pauta"
+ " left join fetch pauta.processoTrf processoTrf"
+ " left join fetch processoTrf.processo processo"
+ " left join fetch processoTrf.orgaoJulgador orgaoJulgador"
+ " inner join fetch s.tipoSessao tipoSessao"
+ " left join fetch s.orgaoJulgadorColegiado orgaoJulgadorColegiado"
+ " left join fetch orgaoJulgadorColegiado.localizacao localizacaoColegiado"
+ " left join fetch localizacaoColegiado.endereco enderecoColegiado"
+ " left join fetch enderecoColegiado.cep cepColegiado"
+ " left join fetch cepColegiado.municipio municipioColegiado"
+ " left join fetch municipioColegiado.estado estadoColegiado"
+ " where s.idSessao = :idSessao"
```

### Comentário Revelador no Código

```java
// AssuntoTrfTreeHandler.java
// "usando fetch eager para evitar as consultas N + 1 que ocorriam em todos os tree de assuntos"
// "TODO configurar cache de segundo nível para mitigar o N + 1 ao navegar na árvore"
```

---

## Uso de SQL Nativo

### Quantidade: Significativo (~50+ ocorrências)

### Casos de Uso

| Caso | Exemplo |
|---|---|
| Funções PostgreSQL | `SELECT jt.boletim_gerar_boletim_estatistico(...)` |
| Bulk DELETE/INSERT | `delete from jt.tb_numeracao_documento` |
| Queries complexas | JOINs com subqueries e funções específicas do PG |
| Diagnóstico | `show server_version`, `SELECT current_database()` |
| Prevenção processual | Queries com múltiplos schemas |
| Materialização de views | Refresh de views materializadas |

### Padrão de Uso

```java
// Via EntityUtil (wrapper)
Query q = EntityUtil.createNativeQuery(sql, "tb_nome_tabela");
q.setParameter("param", valor);
q.executeUpdate();

// Direto no EntityManager
Query q = getEntityManager().createNativeQuery(sql.toString());
```

### Riscos

- SQL concatenado sem parametrização em alguns casos (`replaceAll(":id", String.valueOf(id))`)
- Acoplamento com PostgreSQL (funções, schemas, sintaxe específica)
- Bypass do cache de segundo nível

---

## Gerenciamento de Sessão

### Modelo: Seam Managed Persistence Context (SMPC)

```
┌─────────────────────────────────────────────────┐
│ Conversação Seam (pode durar vários requests)    │
│                                                   │
│  EntityManager (CONVERSATION scope)               │
│  ├── Flush Mode: MANUAL                          │
│  ├── Objetos gerenciados acumulam na sessão      │
│  └── Flush explícito: dao.flush()                │
│                                                   │
│  Request 1: busca → objetos ficam managed        │
│  Request 2: edição → objetos dirty               │
│  Request 3: salvar → flush() → SQL               │
└─────────────────────────────────────────────────┘
```

### Implicações

| Aspecto | Comportamento |
|---|---|
| Duração do PC | Toda a conversação (pode ser longa) |
| Flush | MANUAL — só com `flush()` explícito |
| Detach | Não ocorre entre requests (SMPC) |
| LazyInitializationException | Raro (PC aberto durante toda conversação) |
| Memory | Objetos acumulam no PC durante conversação |
| Clear | `genericDAO.clear()` disponível mas pouco usado |

### Configuração

```xml
<!-- components.xml -->
<core:manager default-flush-mode="MANUAL" />
<persistence:managed-persistence-context
    auto-create="true" 
    name="entityManager" 
    persistence-unit-jndi-name="java:/${pjepersistenceunit.name}" />
```

---

## Padrões de Transação

| Padrão | Mecanismo | Quando |
|---|---|---|
| Container-Managed (JTA) | WildFly gerencia | Padrão para toda requisição |
| `@Transactional` (Seam) | Demarcação explícita | REST endpoints, Services, Consumers |
| `UserTransaction` manual | Programático | Casos excepcionais (synchronized) |
| Flush manual | `dao.flush()` / `em.flush()` | Após cada operação de escrita |

### Problema: Flush em Cada Operação

```java
// GenericDAO.java - flush após CADA persist/merge/remove
public <T> T persist(T object) {
    entityManager.persist(object);
    entityManager.flush();  // ← flush imediato!
    return object;
}
```

**Impacto:** Perde o benefício do batch insert/update do Hibernate (`hibernate.jdbc.batch_size=200` configurado mas subutilizado).

---

## Uso de DTO

### Padrão: SELECT new (Constructor Expression)

```java
// Projeção DTO em JPQL
"SELECT new br.jus.pje.nucleo.dto.ConsultaProcessoVO(p.idProcessoTrf, p.numeroProcesso, ...) "
+ "FROM ProcessoTrf p WHERE ..."
```

### DTOs Identificados

| DTO | Uso |
|---|---|
| `ConsultaProcessoVO` | Listagem de processos |
| `AssuntoTrfDTO` | Árvore de assuntos |
| `ClasseJudicialDTO` | Árvore de classes |
| `ProcessoDocumentoVO` | Documentos do processo |
| `LembreteVO` | Lembretes |
| `FiltroDTO` | Filtros dinâmicos |
| `EtiquetaProcesso` | Etiquetas |
| `DocumentoInteiroTeorDTO` | Inteiro teor |
| `DjenDTO` | Diário eletrônico |
| `ComplementoClasseDTO` | Complementos |

### @SqlResultSetMapping (Native → DTO)

```java
@SqlResultSetMapping(name = "ResumoIconesMapping", 
    classes = @ConstructorResult(
        targetClass = ResumoIconeParteProcesso.class, 
        columns = {
            @ColumnResult(name = "id_processo_trf", type = Integer.class),
            @ColumnResult(name = "existe_menor", type = Boolean.class),
            @ColumnResult(name = "existe_defensoria", type = Boolean.class),
            ...
        }))
```

---

## Padrões equals/hashCode

### Padrão Predominante: Baseado no ID (Surrogate Key)

```java
// ProcessoTrf.java
@Override
public boolean equals(Object obj) {
    if (this == obj) return true;
    if (obj == null) return false;
    if (!(obj instanceof ProcessoTrf)) return false;
    ProcessoTrf other = (ProcessoTrf) obj;
    if (getIdProcessoTrf() != other.getIdProcessoTrf()) return false;
    return true;
}

@Override
public int hashCode() {
    final int prime = 31;
    int result = 1;
    result = prime * result + getIdProcessoTrf();
    return result;
}
```

### Padrão em GestaoDiretoriasServidor (Integer ID)

```java
@Override
public int hashCode() {
    final int prime = 31;
    int result = 1;
    result = prime * result + ((idGrupoOrgaoJulgadorUsuario == null) ? 0 : idGrupoOrgaoJulgadorUsuario.hashCode());
    return result;
}
```

### Problemas com este Padrão

| Problema | Descrição |
|---|---|
| **ID nulo antes do persist** | Antes de `persist()`, o ID é null/0 → `hashCode()` retorna valor fixo |
| **Quebra em Sets** | Entidade adicionada a um `HashSet` antes do persist, depois o ID muda |
| **Proxy Hibernate** | `getClass() != obj.getClass()` falha com proxies (corrigido com `instanceof`) |
| **Tipo primitivo (int)** | `ProcessoTrf.idProcessoTrf` é `int` (não Integer) → 0 como default |

### Boa Prática Ausente

Nenhuma entidade usa **business key** (chave natural) para equals/hashCode. O ideal seria usar `numeroProcesso` para ProcessoTrf, `cpf` para Pessoa, etc.

---

## Problemas de N+1 Identificados

### 1. ProcessoParte com EAGER (CRÍTICO)

```java
// ProcessoParte.java
@ManyToOne(fetch = FetchType.EAGER) → TipoParte
@ManyToOne(fetch = FetchType.EAGER) → Pessoa  
@ManyToOne(fetch = FetchType.EAGER) → ProcessoTrf
```

**Cenário:** `SELECT p FROM ProcessoTrf p` retorna 20 processos.
Cada ProcessoTrf tem `processoParteList` (LAZY). Ao acessar a lista:
- Para cada ProcessoParte, Hibernate carrega EAGER: Pessoa + TipoParte + ProcessoTrf
- Se 20 processos × 5 partes = 100 queries adicionais para Pessoa

### 2. ProcessoTrf com 20+ Coleções LAZY

```java
// ProcessoTrf.java - coleções que podem causar N+1
private List<ProcessoParte> processoParteList;
private List<ProcessoPericia> processoPericiaList;
private List<ProcessoAssunto> processoAssuntoList;
private List<PrioridadeProcesso> prioridadeProcessoList;
private List<ProcessoPrioridadeProcesso> processoPrioridadeProcessoList;
private List<ComplementoClasseProcessoTrf> complementoClasseProcessoTrfList;
private List<ProcessoLote> processoLoteList;
private List<ProcessoTrfConexao> processoTrfConexaoList;
private List<ProcessoAudiencia> processoAudienciaList;
private Set<ProcessoAlerta> processoAlertaList;
// ... mais 5+
```

**Cenário:** Qualquer iteração sobre uma lista de ProcessoTrf que acesse qualquer coleção sem JOIN FETCH.

### 3. Pessoa com Múltiplas Coleções

```java
// Pessoa.java
private List<PessoaQualificacao> pessoaQualificacaoList;
private List<ProcessoParte> processoParteList;
private List<ProcessoAudienciaPessoa> processoAudienciaPessoaList;
private List<DocumentoPessoa> documentoPessoaList;
private List<MeioContato> meioContatoList;
private List<PessoaNomeAlternativo> pessoaNomeAlternativoList;
private Set<PessoaDocumentoIdentificacao> pessoaDocumentoIdentificacaoList;
```

### 4. Árvores Hierárquicas

```java
// AssuntoTrf, ClasseJudicial, TipoPessoa - estruturas em árvore
// Sem @BatchSize, cada nível da árvore gera N queries
// Mitigado com JOIN FETCH nas TreeHandler queries
```

### Mitigações Existentes

| Mitigação | Onde | Eficácia |
|---|---|---|
| `hibernate.default_batch_fetch_size=32` | Global | Parcial (reduz N+1 para N/32+1) |
| `JOIN FETCH` em queries | DAOs específicos | Boa (quando usado) |
| `@Cacheable` | Pessoa, ProcessoParte | Boa (se cache ativo) |
| DTO Projections | Listagens | Excelente (evita entidades) |

---

## Entidades Problemáticas

### 1. ProcessoTrf (~4000 linhas)

| Problema | Detalhe |
|---|---|
| God Entity | 50+ campos, 20+ coleções, 100+ métodos |
| @Filter complexos | 10 filtros SQL para segurança row-level |
| Lógica de negócio | Métodos como `getListaParteAtivo()` com loops |
| FieldHandled | Bytecode enhancement para lazy @OneToOne |
| Herança implícita | Não extends Processo, mas compartilha PK |

### 2. ProcessoParte

| Problema | Detalhe |
|---|---|
| 3 EAGER @ManyToOne | Pessoa, TipoParte, ProcessoTrf |
| Cache inconsistente | `@Cacheable` + `@Cache(region=...)` |
| Circular reference | ProcessoParte → ProcessoTrf → processoParteList |

### 3. Pessoa (extends Usuario)

| Problema | Detalhe |
|---|---|
| Herança JOINED | JOIN em toda query que envolve Pessoa |
| 7 coleções LAZY | Qualquer acesso pode disparar N+1 |
| @Cacheable | Cache pode ficar stale com muitas atualizações |
| @IndexedEntity | Hibernate Search indexa, impacta writes |

### 4. ProcessoDocumento

| Problema | Detalhe |
|---|---|
| Herança JOINED | `InheritanceType.JOINED` |
| FieldHandled | Bytecode enhancement |
| @Lob | Campo binário (pode ser grande) |
| Muitos relacionamentos | processo, processoTrf, documentoPrincipal, vinculados |

---

## Relacionamentos Perigosos

### 1. Referência Circular ProcessoTrf ↔ ProcessoParte

```
ProcessoTrf.processoParteList (LAZY) → ProcessoParte
ProcessoParte.processoTrf (EAGER!) → ProcessoTrf
```

**Risco:** Serialização infinita, problemas com JSON, memory leaks em cache.

### 2. Processo ↔ ProcessoTrf (Shared PK)

```
ProcessoTrf.processo (CascadeType.ALL) → Processo
Processo ← ProcessoTrf (via PK compartilhada)
```

**Risco:** Cascade ALL pode propagar operações inesperadas.

### 3. Pessoa ↔ ProcessoParte (Bidirecional EAGER)

```
Pessoa.processoParteList (LAZY) → ProcessoParte
ProcessoParte.pessoa (EAGER) → Pessoa
```

**Risco:** Carregar uma Pessoa com muitos processos pode explodir em memória se processoParteList for acessado.

### 4. ProcessoDocumento → Processo + ProcessoTrf (Dual Reference)

```java
@ManyToOne(fetch = FetchType.LAZY)
@JoinColumn(name = "id_processo")
public Processo getProcesso() { ... }

@ManyToOne(fetch = FetchType.LAZY)
@JoinColumn(name = "id_processo", insertable = false, updatable = false)
public ProcessoTrf getProcessoTrf() { ... }
```

**Risco:** Mesma coluna FK mapeada duas vezes para entidades diferentes.

---

## Boas Práticas Encontradas

| Prática | Onde | Avaliação |
|---|---|---|
| LAZY como padrão | Maioria das entidades | ✅ Correto |
| Cascade sem REMOVE em coleções grandes | Processo, Pessoa | ✅ Seguro |
| JOIN FETCH para árvores | TreeHandlers | ✅ Evita N+1 |
| DTO Projections | Listagens | ✅ Performance |
| Batch fetch size global | persistence.xml (32) | ✅ Mitigação N+1 |
| Order inserts/updates | persistence.xml | ✅ Batch optimization |
| @SqlResultSetMapping | ProcessoTrf | ✅ Native → DTO tipado |
| FieldHandled para lazy @OneToOne | ProcessoDocumento | ✅ Solução correta |
| @Filter para segurança | ProcessoTrf | ✅ Row-level security |
| ENABLE_SELECTIVE cache | persistence.xml | ✅ Opt-in controlado |

---

## Riscos Encontrados

### Críticos (Impacto em Performance)

| # | Risco | Entidade | Impacto |
|---|---|---|---|
| 1 | **EAGER em ProcessoParte** | ProcessoParte | N+1 em toda listagem de partes |
| 2 | **ProcessoTrf God Entity** | ProcessoTrf | 20+ coleções, qualquer acesso pode disparar queries |
| 3 | **Flush após cada operação** | GenericDAO | Anula batch insert (batch_size=200 inútil) |
| 4 | **allocationSize=-1 no generator** | Processo, ProcessoDocumento | 1 SELECT nextval por INSERT |
| 5 | **EntityManager em conversação longa** | Global | Memory leak, objetos stale |

### Altos (Impacto em Manutenibilidade)

| # | Risco | Local | Impacto |
|---|---|---|---|
| 6 | **SQL concatenado sem parametrização** | Alguns DAOs nativos | SQL Injection potencial |
| 7 | **equals/hashCode baseado em ID** | Todas entidades | Quebra em Sets antes do persist |
| 8 | **Herança JOINED em entidades core** | Processo, ProcessoDocumento, Pessoa | JOIN extra em toda query |
| 9 | **Sem @BatchSize nas coleções** | Todas entidades | Depende apenas do global (32) |
| 10 | **Referência circular com EAGER** | ProcessoParte ↔ ProcessoTrf | Serialização, cache, memory |

### Médios (Impacto em Escalabilidade)

| # | Risco | Local | Impacto |
|---|---|---|---|
| 11 | **Cache desabilitado por padrão** | persistence.xml | Sem 2nd level cache em dev |
| 12 | **Hibernate Search em filesystem** | persistence.xml | Não escalável em cluster |
| 13 | **Dual FK mapping** | ProcessoDocumento | Confusão, bugs potenciais |
| 14 | **Lógica de negócio em entidades** | ProcessoTrf (4000 linhas) | Viola SRP, dificulta testes |
| 15 | **Mistura JPA + Hibernate annotations** | Cascade, Fetch | Portabilidade zero |

---

## Recomendações

### Imediatas (Quick Wins)

1. **Remover EAGER de ProcessoParte** → trocar para LAZY + JOIN FETCH onde necessário
2. **Adicionar `@BatchSize(size=10)`** nas coleções mais acessadas de ProcessoTrf
3. **Remover flush() do GenericDAO.persist/merge** → deixar o container gerenciar
4. **Configurar allocationSize=50** nos generators para reduzir roundtrips

### Médio Prazo

5. **Ativar cache de segundo nível** para entidades lookup (TipoParte, ClasseJudicial, Evento)
6. **Migrar equals/hashCode** para business key (numeroProcesso, cpf)
7. **Extrair lógica de ProcessoTrf** para Services (reduzir de 4000 para ~500 linhas)
8. **Parametrizar todas as native queries** (eliminar concatenação de SQL)

### Longo Prazo

9. **Substituir herança JOINED** por composição (ProcessoTrf não precisa herdar Processo)
10. **Implementar CQRS** para listagens (queries de leitura separadas das de escrita)
11. **Migrar Hibernate Search** para Elasticsearch (já parcialmente feito via `pesquisaService`)
12. **Introduzir Spring Data JPA** ou QueryDSL para substituir BaseDAO + Search API
