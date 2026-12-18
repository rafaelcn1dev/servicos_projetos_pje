---
inclusion: fileMatch
fileMatchPattern: ['**/*.sql', '**/migrations/**']
---
# Análise da Estrutura do Banco de Dados - PJe (v2.11.1.0)

## Visão Geral

| Aspecto | Detalhe |
|---|---|
| **SGBD** | PostgreSQL (driver 9.4.1212) |
| **Dialeto** | `br.jus.cnj.pje.util.PJEPostgreSQLDialect` (customizado) |
| **Schemas** | `public`, `client`, `core`, `jt`, `criminal`, `acl` |
| **Migrações** | Flyway 2.2.1 (94 versões, de 1.7.0.0 até 2.11.2.1) |
| **Prefixo SQL** | `PJE_` |
| **Encoding** | UTF-8 (migrações) |

---

## Schemas e Responsabilidades

```
PostgreSQL Database
├── public      → Tabelas jBPM (workflow engine)
├── client      → Tabelas de negócio principal (processo, pessoa, documento)
├── core        → Tabelas compartilhadas (processo base, localizacao, evento)
├── jt          → Justiça do Trabalho (sessão, voto, pauta)
├── criminal    → Direito Criminal (ICR, mandado prisão, pena)
└── acl         → Controle de acesso (usuario_login, papel, permissao, log)
```

---

## Tabelas Principais

### Mapa de Entidades Core

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        IDENTIDADE / ACESSO                               │
│                                                                          │
│  acl.tb_usuario_login ──extends──> client.tb_usuario ──extends──>       │
│       │                                                                  │
│       └──> client.tb_pessoa ──extends──> client.tb_pessoa_fisica        │
│                    │                └──> client.tb_pessoa_juridica       │
│                    │                                                     │
│                    ├── tb_pess_doc_identificacao (CPF, RG, etc.)         │
│                    ├── tb_meio_contato (telefone, email)                 │
│                    ├── tb_endereco                                        │
│                    └── tb_pessoa_qualificacao                             │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                        PROCESSO JUDICIAL                                  │
│                                                                          │
│  core.tb_processo ──extends──> client.tb_processo_trf                   │
│       │                              │                                   │
│       │                              ├── tb_processo_parte               │
│       │                              │      ├── tb_proc_parte_advogado   │
│       │                              │      ├── tb_proc_parte_endereco   │
│       │                              │      └── tb_proc_parte_expediente │
│       │                              │                                   │
│       │                              ├── tb_processo_assunto             │
│       │                              ├── tb_processo_audiencia           │
│       │                              ├── tb_processo_trf_conexao         │
│       │                              ├── tb_processo_lote                │
│       │                              └── tb_processo_pericia             │
│       │                                                                  │
│       ├── core.tb_processo_documento                                     │
│       │      ├── tb_processo_documento_bin (binário/conteúdo)            │
│       │      ├── tb_proc_doc_expediente                                  │
│       │      └── tb_documento_validacao_hash                             │
│       │                                                                  │
│       └── core.tb_processo_evento (movimentações)                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                        ESTRUTURA ORGANIZACIONAL                           │
│                                                                          │
│  tb_orgao_julgador ──> tb_orgao_julgador_colegiado                      │
│       │                       │                                          │
│       ├── tb_orgao_julgador_cargo                                        │
│       └── tb_localizacao (estrutura hierárquica)                         │
│              └── tb_usuario_localizacao (vínculo usuário-lotação)         │
│                                                                          │
│  tb_jurisdicao ──> tb_jurisdicao_municipio                               │
│  tb_competencia                                                          │
│  tb_classe_judicial (hierárquica)                                        │
│  tb_assunto_trf (hierárquica)                                            │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                        WORKFLOW (jBPM 3)                                  │
│                                                                          │
│  public.jbpm_processinstance                                             │
│  public.jbpm_taskinstance                                                │
│  public.jbpm_variableinstance                                            │
│  public.jbpm_token                                                       │
│  core.tb_processo_instance (bridge PJe ↔ jBPM)                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Tabelas por Volume Estimado

| Tabela | Schema | Volume Estimado | Criticidade |
|---|---|---|---|
| `tb_processo_documento` | core | Milhões | 🔴 Crítica |
| `tb_processo_documento_bin` | core | Milhões (LOB) | 🔴 Crítica |
| `tb_processo_evento` | core | Milhões | 🔴 Crítica |
| `tb_processo_trf` | client | Centenas de milhares | 🔴 Crítica |
| `tb_processo_parte` | client | Milhões | 🔴 Crítica |
| `tb_proc_parte_expediente` | client | Milhões | 🟡 Alta |
| `tb_log` / `tb_log_detalhe` | acl | Dezenas de milhões | 🟡 Alta |
| `tb_log_acesso_autos` | acl | Milhões | 🟡 Alta |
| `tb_pessoa` | client | Centenas de milhares | 🟡 Alta |
| `tb_pess_doc_identificacao` | client | Milhões | 🟡 Alta |
| `jbpm_variableinstance` | public | Milhões | 🟡 Alta |
| `jbpm_taskinstance` | public | Milhões | 🟡 Alta |
| `tb_processo_expediente` | client | Centenas de milhares | 🟢 Média |
| `tb_usuario_localizacao` | client | Milhares | 🟢 Média |

---

## Herança de Tabelas (JOINED Inheritance)

```sql
-- Cadeia de herança de Pessoa (4 tabelas em JOIN)
acl.tb_usuario_login (PK: id_usuario)
    └── client.tb_usuario (PK: id_usuario, FK → tb_usuario_login)
        └── client.tb_pessoa (PK: id_pessoa, FK → tb_usuario)
            ├── client.tb_pessoa_fisica (PK: id_pessoa_fisica, FK → tb_pessoa)
            └── client.tb_pessoa_juridica (PK: id_pessoa_juridica, FK → tb_pessoa)

-- Cadeia de herança de Processo (2 tabelas em JOIN)
core.tb_processo (PK: id_processo)
    └── client.tb_processo_trf (PK: id_processo_trf = id_processo)
```

**Impacto:** Toda query que envolve `Pessoa` faz JOIN de 3-4 tabelas. Toda query de `ProcessoTrf` faz JOIN com `tb_processo`.

---

## Sequences

| Sequence | Tabela | Schema |
|---|---|---|
| `sq_tb_processo` | tb_processo | core |
| `sq_tb_processo_documento` | tb_processo_documento | core |
| `sq_tb_processo_parte` | tb_processo_parte | client |
| `sq_tb_usuario_login` | tb_usuario_login | acl |
| `sq_tb_log` | tb_log | acl |
| `sq_tb_log_detalhe` | tb_log_detalhe | acl |
| `sq_tb_log_acesso_autos` | tb_log_acesso_autos | acl |
| `sq_tb_log_download_documentos` | tb_log_download_documentos | acl |
| `sq_tb_etnia_quilombola` | tb_etnia_quilombola | client |

**Padrão:** `sq_tb_<nome_tabela>` com `allocationSize=-1` (sem pool, 1 roundtrip por INSERT).

---

## Soft Delete

### Padrão 1: Flag `in_ativo` (Boolean)

```java
// ProcessoDocumento, Alerta, ClasseJudicial, Evento, Fluxo, etc.
@Column(name = "in_ativo")
private Boolean ativo = Boolean.TRUE;
```

**Usado em:** 50+ entidades

### Padrão 2: Data de Exclusão + Motivo

```java
// ProcessoDocumento
@Column(name = "dt_exclusao")
private Date dataExclusao;

@Column(name = "ds_motivo_exclusao")
private String motivoExclusao;

@ManyToOne
@JoinColumn(name = "id_usuario_exclusao")
private Usuario usuarioExclusao;
```

### Padrão 3: Enum de Situação

```java
// ProcessoParte
@Column(name = "in_situacao")
@Enumerated(EnumType.STRING)
private ProcessoParteSituacaoEnum inSituacao; // A=Ativo, B=Baixado, S=Suspenso, I=Inativo

@Column(name = "in_ativo")
private Boolean isAtivo = Boolean.TRUE;
```

### Padrão 4: Status do Processo

```java
// ProcessoTrf
@Column(name = "cd_processo_status")
@Enumerated(EnumType.STRING)
private ProcessoStatusEnum processoStatus;
```

---

## Auditoria

### Tabelas de Log

| Tabela | Conteúdo | Persistence Unit |
|---|---|---|
| `tb_log` | Log genérico de alterações em entidades | PJEDescansoLogPersistenceUnit |
| `tb_log_detalhe` | Detalhe campo-a-campo (antes/depois) | PJEDescansoLogPersistenceUnit |
| `tb_log_acesso_autos` | Quem acessou qual processo | PJEDescansoLogPersistenceUnit |
| `tb_log_download_documentos` | Downloads de documentos | PJEDescansoLogPersistenceUnit |
| `tb_log_acesso` | Log de login/acesso geral | Schema acl |

### Mecanismo de Auditoria

```xml
<!-- persistence.xml - Event Listeners -->
<property name="hibernate.ejb.event.post-insert" value="br.com.infox.listener.LogEventListener"/>
<property name="hibernate.ejb.event.post-update" value="br.com.infox.listener.LogEventListener"/>
<property name="hibernate.ejb.event.post-delete" value="br.com.infox.listener.LogEventListener"/>
```

**Funcionamento:**
1. Hibernate dispara evento post-insert/update/delete
2. `LogEventListener` captura a entidade alterada
3. Grava em `tb_log` (quem, quando, o quê)
4. Grava em `tb_log_detalhe` (cada campo alterado, valor anterior e atual)
5. Usa **Persistence Unit separada** (`PJEDescansoLogPersistenceUnit`) para não interferir na transação principal

### Persistence Unit de Log (Separada)

```xml
<persistence-unit name="${pjepersistenceunitlog.name}" transaction-type="JTA">
    <jta-data-source>java:/${pjedatasourcelog.name}</jta-data-source>
    <class>br.jus.pje.nucleo.entidades.log.EntityLog</class>
    <class>br.jus.pje.nucleo.entidades.log.EntityLogDetail</class>
    <class>br.jus.pje.nucleo.entidades.log.LogAcessoAutos</class>
    <class>br.jus.pje.nucleo.entidades.log.LogDownloadDocumentos</class>
    <exclude-unlisted-classes>true</exclude-unlisted-classes>
</persistence-unit>
```

---

## Índices

### Estratégia de Indexação

| Tipo | Padrão | Exemplo |
|---|---|---|
| **PK** | Automático | `tb_processo_trf_pkey` |
| **FK** | Criados via migração | `idx_tb_processo_parte_id_processo_trf` |
| **Compostos** | Para queries frequentes | `(id_processo_trf, cd_processo_status)` |
| **Compostos + OJ** | Para filtros de órgão | `(id_processo_trf, cd_processo_status, id_orgao_julgador)` |
| **Texto (trigram)** | Para busca parcial | GIN em `ds_nome`, `nr_oab` |
| **Parciais** | Para subconjuntos | `WHERE in_ativo = true` |

### Índices Identificados nas Migrações

```sql
-- Processo TRF (tabela mais consultada)
CREATE INDEX idx_tb_processo_trf31 ON client.tb_processo_trf (id_processo_trf, cd_processo_status);
CREATE INDEX idx_tb_processo_trf32 ON client.tb_processo_trf (id_processo_trf, cd_processo_status, id_orgao_julgador);

-- Documento de Identificação (busca por CPF/CNPJ)
CREATE INDEX idx_tb_pessoa_doc_identificacao4 ON client.tb_pess_doc_identificacao 
    (cd_tp_documento_identificacao, nr_documento_identificacao, id_pessoa);

-- Expediente (consulta de prazos)
CREATE INDEX idx_tb_processo_parte_expediente5 ON client.tb_proc_parte_expediente 
    (qt_prazo_legal_parte, ds_pendencia, dt_prazo_legal_parte, id_pessoa_parte, id_processo_parte_expediente);
CREATE INDEX idx_tb_processo_parte_expediente6 ON client.tb_proc_parte_expediente 
    (id_resposta, dt_ciencia_parte, in_fechado, id_pessoa_parte, id_processo_trf);

-- Processo Instance (workflow)
CREATE INDEX tb_processo_instance_in_ativo_idx ON core.tb_processo_instance (in_ativo);

-- jBPM (workflow engine)
CREATE INDEX jbpm_variableinstance_longvalue_idx2 ON public.jbpm_variableinstance (longvalue_, name_, class_);
CREATE INDEX idx_taskinst_procinst_tsk_idx ON public.jbpm_taskinstance (procinst_, task_, id_);
```

### Padrão de Criação (Idempotente)

```sql
CREATE OR REPLACE FUNCTION create_index_if_not_exists(s_name text, t_name text, i_name text, index_sql text)
RETURNS void AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                   WHERE c.relname = i_name AND n.nspname = s_name) THEN
        execute 'CREATE INDEX ' || i_name || ' ON ' || s_name || '.' || t_name || ' USING btree ' || index_sql;
    END IF;
END $$ LANGUAGE plpgsql;
```

---

## Procedures / Functions / Triggers

### Triggers de Denormalização

| Trigger | Tabela | Função |
|---|---|---|
| `fn_ins_proc_trf_cabec_proc` | tb_processo_trf | Insere em tb_cabecalho_processo |
| `fn_alt_proc_trf_cabec_proc` | tb_processo_trf | Atualiza tb_cabecalho_processo |
| `fn_ins_localizacao` | tb_localizacao | Sincroniza hierarquia |
| `fn_alt_localizacao` | tb_localizacao | Sincroniza hierarquia |
| `fn_del_localizacao` | tb_localizacao | Sincroniza hierarquia |

### Functions de Negócio

| Function | Schema | Função |
|---|---|---|
| `boletim_gerar_boletim_estatistico` | jt | Gera boletim estatístico mensal |
| `boletim_calcular_boletim_estatistico` | jt | Calcula estatísticas |
| `fn_calcula_faixa_classe` | client | Calcula faixa hierárquica de classe |
| `fn_calcula_faixa_assunto` | client | Calcula faixa hierárquica de assunto |

### Tabela Denormalizada (Trigger-maintained)

```
tb_cabecalho_processo
├── Mantida por triggers em tb_processo_trf
├── Contém dados pré-calculados para exibição rápida
└── Evita JOINs pesados na listagem de processos
```

---

## Migrações (Flyway)

### Configuração

```xml
<sqlMigrationPrefix>PJE_</sqlMigrationPrefix>
<sqlMigrationSuffix>.sql</sqlMigrationSuffix>
<outOfOrder>true</outOfOrder>
<initOnMigrate>true</initOnMigrate>
```

### Histórico de Versões

| Faixa | Quantidade | Período Estimado |
|---|---|---|
| 1.7.x | 11 versões | 2014-2015 |
| 2.0.x - 2.1.x | 40+ versões | 2015-2017 |
| 2.2.x - 2.9.x | 30+ versões | 2017-2022 |
| 2.10.x - 2.11.x | 5 versões | 2022-2024 |

### Padrão de Migração (Idempotente)

```sql
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'client' AND table_name = 'tb_etnia_quilombola'
    ) THEN
        CREATE TABLE client.tb_etnia_quilombola (...);
    END IF;
END $$;
```

---

## Segurança Row-Level (Hibernate Filters)

### Filtros em ProcessoTrf

| Filtro | Condição | Propósito |
|---|---|---|
| `FILTER_ADVOGADO` | Subquery em tb_processo_parte_advogado | Advogado vê só seus processos |
| `FILTER_PROCURADOR` | Subquery em tb_procuradoria | Procurador vê processos da procuradoria |
| `FILTER_PERITO` | Subquery em tb_processo_pericia | Perito vê só processos designados |
| `FILTER_LOCALIZACAO_SERVIDOR` | Subquery em tb_localizacao | Servidor vê processos da lotação |
| `FILTER_SEGREDO_JUSTICA` | Subquery complexa com nível de sigilo | Controle de acesso a processos sigilosos |
| `FILTER_ORGAO_JULGADOR_CARGO` | Subquery em tb_orgao_julgador_cargo | Magistrado vê processos do cargo |

**Impacto:** Cada query em ProcessoTrf pode ter até 10 subqueries adicionais no WHERE para controle de acesso.

---

## Riscos e Gargalos Identificados

### Críticos

| # | Risco | Tabela | Impacto |
|---|---|---|---|
| 1 | **JOINED inheritance em Pessoa (4 JOINs)** | tb_usuario_login → tb_usuario → tb_pessoa → tb_pessoa_fisica | Toda query de pessoa faz 4 JOINs |
| 2 | **tb_processo_documento_bin com LOB** | tb_processo_documento_bin | Tabela enorme com binários |
| 3 | **Filtros de segurança como subqueries** | tb_processo_trf | 10 subqueries potenciais por consulta |
| 4 | **Sequences sem pool (allocationSize=-1)** | Todas | 1 roundtrip ao banco por INSERT |
| 5 | **tb_log cresce indefinidamente** | tb_log + tb_log_detalhe | Sem política de retenção visível |

### Altos

| # | Risco | Tabela | Impacto |
|---|---|---|---|
| 6 | **Triggers de denormalização** | tb_cabecalho_processo | Overhead em cada INSERT/UPDATE de processo |
| 7 | **Soft delete sem índice parcial** | Múltiplas tabelas | Queries filtram `in_ativo=true` sem índice |
| 8 | **jBPM tables sem manutenção** | jbpm_variableinstance | Crescimento ilimitado de variáveis de workflow |
| 9 | **Falta de particionamento** | tb_processo_documento, tb_log | Tabelas com milhões de registros sem partição |
| 10 | **Dual FK mapping** | tb_processo_documento | Mesma coluna mapeada para Processo e ProcessoTrf |

### Médios

| # | Risco | Tabela | Impacto |
|---|---|---|---|
| 11 | **Índices compostos podem estar desatualizados** | Várias | Criados em 2014, queries podem ter mudado |
| 12 | **Schemas múltiplos** | Todos | Cross-schema queries podem ser lentas |
| 13 | **Flyway outOfOrder=true** | Migrações | Pode causar conflitos em ambientes paralelos |
| 14 | **Sem VACUUM automático configurado** | Todas | Bloat em tabelas com muito UPDATE |
| 15 | **Encoding misto** | Aplicação ISO-8859-1, banco UTF-8 | Conversão de charset em cada query |

---

## Queries Potencialmente Pesadas

### 1. Listagem de Processos (Painel do Usuário)

```sql
-- Envolve: tb_processo_trf + tb_processo + filtros de segurança + partes + classe + órgão
SELECT pt.* FROM client.tb_processo_trf pt
JOIN core.tb_processo p ON pt.id_processo_trf = p.id_processo
-- + 10 subqueries de filtro de segurança
-- + JOIN com tb_processo_parte para nome das partes
-- + JOIN com tb_classe_judicial
-- + JOIN com tb_orgao_julgador
WHERE pt.cd_processo_status = 'EM_ANDAMENTO'
AND pt.id_orgao_julgador = ?
```

### 2. Busca de Pessoa por CPF

```sql
-- Envolve: 4 JOINs de herança + documentos
SELECT p.* FROM client.tb_pessoa p
JOIN client.tb_usuario u ON p.id_pessoa = u.id_usuario
JOIN acl.tb_usuario_login ul ON u.id_usuario = ul.id_usuario
JOIN client.tb_pess_doc_identificacao doc ON doc.id_pessoa = p.id_pessoa
WHERE doc.nr_documento_identificacao = ?
```

### 3. Autos Digitais (Documentos do Processo)

```sql
-- Envolve: tb_processo_documento + bin + tipo + assinaturas
SELECT pd.* FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pdb ON pd.id_processo_documento_bin = pdb.id_processo_documento_bin
WHERE pd.id_processo = ?
AND pd.in_ativo = true
ORDER BY pd.dt_juntada, pd.id_processo_documento
```

### 4. Prevenção Processual

```sql
-- Native SQL com múltiplos schemas e subqueries
-- Busca processos conexos por partes, assuntos e classes
```

---

## Relacionamentos Críticos

```
tb_processo_trf (1) ←──── (N) tb_processo_parte
       │                           │
       │                           └──── (1) tb_pessoa
       │                                      │
       │                                      └──── (N) tb_pess_doc_identificacao
       │
       ├──── (N) tb_processo_documento
       │              │
       │              └──── (1) tb_processo_documento_bin [LOB]
       │
       ├──── (N) tb_processo_evento
       │
       ├──── (1) tb_classe_judicial
       ├──── (1) tb_orgao_julgador
       ├──── (1) tb_orgao_julgador_colegiado
       ├──── (1) tb_competencia
       └──── (1) tb_jurisdicao
```

---

## Boas Práticas Encontradas

| Prática | Onde |
|---|---|
| ✅ Migrações idempotentes (IF NOT EXISTS) | Todas as migrações recentes |
| ✅ Persistence Unit separada para logs | persistence.xml |
| ✅ Índices compostos para queries frequentes | Migrações de índices |
| ✅ Tabela denormalizada para listagem | tb_cabecalho_processo |
| ✅ Soft delete (preserva histórico) | 50+ entidades |
| ✅ Auditoria campo-a-campo | tb_log + tb_log_detalhe |
| ✅ Controle de acesso row-level | Hibernate Filters |
| ✅ Schemas separados por domínio | 6 schemas |
| ✅ Sequences para IDs (não auto-increment) | Todas as tabelas |
| ✅ Constraints de FK | Migrações com FOREIGN KEY |
