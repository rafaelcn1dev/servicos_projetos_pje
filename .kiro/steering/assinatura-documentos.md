---
inclusion: auto
name: pje-assinatura-documentos
description: Tabelas de assinatura digital, inconsistencias e queries de correcao na remessa MNI
---
# Assinatura de Documentos - PJe (v2.11.1.0)

## Visão Geral

O PJe armazena dados de assinatura digital em **duas tabelas** com propósitos complementares. A assinatura é feita via certificado digital ICP-Brasil (PJe Office ou Signer) e os dados são persistidos tanto no binário do documento quanto em uma tabela de histórico de assinaturas.

---

## Tabelas Envolvidas

### 1. `core.tb_processo_documento_bin` — Binário + Última Assinatura

Armazena o conteúdo binário do documento e os dados da **última assinatura** (assinatura consolidada/principal).

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_processo_documento_bin` | BIGINT (PK) | Identificador do binário |
| `ob_processo_documento` | BYTEA/LOB | Conteúdo binário do documento |
| `ds_extensao` | VARCHAR | Tipo MIME (application/pdf, etc.) |
| `nm_arquivo` | VARCHAR | Nome original do arquivo |
| `nr_tamanho` | INTEGER | Tamanho em bytes |
| `ds_md5_documento` | VARCHAR | Hash MD5 do conteúdo |
| `ds_signature` | TEXT | Assinatura digital (Base64) da última assinatura |
| `ds_cert_chain` | TEXT | Cadeia de certificado do último assinante |
| `id_usuario` | INTEGER (FK) | Usuário que fez upload/criou o binário |
| `id_usuario_ultimo_assinar` | INTEGER (FK) | Quem assinou por último |
| `ds_nome_usuario_ultimo_assinar` | VARCHAR | Nome do último assinante |
| `dt_primeira_assinatura` | TIMESTAMP | Data/hora da primeira assinatura |
| `dt_inclusao` | TIMESTAMP | Data/hora de criação do registro |
| `in_valido` | BOOLEAN | Se o documento é válido |
| `in_binario` | BOOLEAN | Se tem binário armazenado |
| `nr_documento_storage` | VARCHAR | Referência no JCR/storage externo |

### 2. `tb_proc_doc_bin_pess_assin` — Histórico de TODAS as Assinaturas

Armazena **cada assinatura individual** (co-assinaturas, assinaturas em sequência, múltiplos assinantes).

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_processo_doc_bin_pessoa` | BIGINT (PK) | Identificador do registro de assinatura |
| `id_processo_documento_bin` | BIGINT (FK) | Referência ao binário assinado |
| `id_pessoa` | INTEGER (FK) | Pessoa que assinou (FK → tb_pessoa) |
| `ds_assinatura` | TEXT | Assinatura digital (Base64) |
| `ds_cert_chain` | TEXT | Cadeia de certificado X.509 (Base64) |
| `dt_assinatura` | TIMESTAMP | Data/hora da assinatura |
| `ds_nome_pessoa` | VARCHAR | Nome do assinante (denormalizado) |
| `ds_algoritmo_digest` | VARCHAR | Algoritmo usado (MD5, SHA-256, etc.) |
| `ds_assinatura_cms` | VARCHAR | "true" se assinatura CMS embutida, "false" se destacada |

---

## Relacionamento entre as Tabelas

```
core.tb_processo_documento (1)
    └── id_processo_documento_bin (FK) ──→ core.tb_processo_documento_bin (1)
                                                └── id_processo_documento_bin ←── tb_proc_doc_bin_pess_assin (N)
```

- Um documento (`tb_processo_documento`) aponta para um binário (`tb_processo_documento_bin`)
- Um binário pode ter **N assinaturas** em `tb_proc_doc_bin_pess_assin`
- O binário também guarda a **última assinatura** diretamente (campos `ds_signature`, `ds_cert_chain`)

---

## Fluxo de Assinatura

### Assinatura via PJe Office (Destacada)

```
[1] Usuário clica "Assinar" no documento
    │
    ▼
[2] PJe Office recebe o hash do documento (MD5 ou SHA-256)
    │
    ▼
[3] PJe Office assina o hash com a chave privada do certificado ICP-Brasil
    │
    ▼
[4] PJe Office retorna: assinatura (Base64) + cadeia de certificado (Base64)
    │
    ▼
[5] Sistema grava em tb_processo_documento_bin:
    │   - ds_signature = assinatura
    │   - ds_cert_chain = cadeia
    │   - id_usuario_ultimo_assinar = id do assinante
    │   - dt_primeira_assinatura = agora (se primeira vez)
    │
    ▼
[6] Sistema grava em tb_proc_doc_bin_pess_assin:
    │   - id_processo_documento_bin = FK do binário
    │   - id_pessoa = id do assinante
    │   - ds_assinatura = assinatura
    │   - ds_cert_chain = cadeia
    │   - dt_assinatura = agora
    │   - ds_algoritmo_digest = "MD5" ou "SHA-256"
    │   - ds_assinatura_cms = "false" (destacada)
    │
    ▼
[7] Documento marcado como assinado (juntada pode ocorrer)
```

### Upload de Documento Já Assinado (CMS Embutida)

```
[1] Usuário faz upload de PDF já assinado externamente
    │
    ▼
[2] Sistema detecta assinatura CMS embutida no PDF
    │
    ▼
[3] Sistema grava em tb_processo_documento_bin:
    │   - ob_processo_documento = conteúdo do PDF
    │   - ds_signature = pode ser preenchido ou não
    │   - dt_primeira_assinatura = data extraída do PDF
    │
    ▼
[4] Sistema grava em tb_proc_doc_bin_pess_assin:
        - ds_assinatura = vazio (assinatura está dentro do PDF)
        - ds_assinatura_cms = "true"
        - dt_assinatura = data extraída
```

### Co-Assinatura (Múltiplos Assinantes)

```
[1] Primeiro assinante assina → registro 1 em tb_proc_doc_bin_pess_assin
[2] Segundo assinante assina → registro 2 em tb_proc_doc_bin_pess_assin
[3] tb_processo_documento_bin.ds_signature = assinatura do ÚLTIMO assinante
[4] tb_processo_documento_bin.id_usuario_ultimo_assinar = ÚLTIMO assinante
```

---

## Cenários de Inconsistência

### Cenário 1: Dados em `tb_processo_documento_bin` mas NÃO em `tb_proc_doc_bin_pess_assin`

**Causa:** Documentos antigos ou migrados de versões anteriores do PJe onde a tabela `tb_proc_doc_bin_pess_assin` ainda não existia ou não era populada.

**Sintoma:** Erro na remessa MNI: "Não foi possível recuperar a assinatura do documento"

**Identificação:**
```sql
SELECT 
    pd.id_processo_documento,
    pd.ds_processo_documento,
    pb.id_processo_documento_bin,
    pb.id_usuario,
    pb.ds_signature,
    pb.ds_cert_chain,
    pb.dt_primeira_assinatura
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND pb.ds_signature IS NOT NULL
AND pb.ds_signature != ''
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
);
```

**Correção:**
```sql
INSERT INTO tb_proc_doc_bin_pess_assin (
    id_processo_documento_bin,
    id_pessoa,
    ds_assinatura,
    ds_cert_chain,
    dt_assinatura,
    ds_nome_pessoa,
    ds_algoritmo_digest,
    ds_assinatura_cms
)
SELECT 
    pb.id_processo_documento_bin,
    pb.id_usuario,
    pb.ds_signature,
    pb.ds_cert_chain,
    COALESCE(pb.dt_primeira_assinatura, pd.dt_inclusao),
    ul.ds_nome,
    'MD5',
    'false'
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
JOIN acl.tb_usuario_login ul 
    ON ul.id_usuario = pb.id_usuario
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND pb.ds_signature IS NOT NULL
AND pb.ds_signature != ''
AND pb.id_usuario IS NOT NULL
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
);
```

### Cenário 2: Binário corrompido ou inacessível no storage

**Sintoma:** "Falha na leitura do documento PDF. Erro: null"

**Identificação:**
```sql
-- Verifica se o binário existe e tem tamanho válido
SELECT 
    pb.id_processo_documento_bin, 
    pb.nr_tamanho, 
    pb.ds_extensao, 
    pb.nr_documento_storage,
    pb.in_binario
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND (pb.nr_tamanho IS NULL OR pb.nr_tamanho = 0 OR pb.nr_documento_storage IS NULL);
```

**Causa possível:**
- Arquivo perdido no JCR Storage
- Migração incompleta do filesystem para DB storage
- Falha de gravação original

**Correção:** Recuperar binário de backup ou inativar o documento se irrecuperável.

### Cenário 3: Documento sem assinatura (ds_signature NULL) mas com registro em tb_proc_doc_bin_pess_assin com ds_assinatura_cms = "true"

**Causa:** Documento com assinatura CMS embutida no próprio PDF. A assinatura não está separada — está dentro do binário.

**Identificação:**
```sql
SELECT 
    pd.id_processo_documento,
    pd.ds_processo_documento,
    a.ds_assinatura_cms,
    a.ds_assinatura,
    a.dt_assinatura
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
JOIN tb_proc_doc_bin_pess_assin a 
    ON a.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND a.ds_assinatura_cms = 'true'
AND (a.ds_assinatura IS NULL OR a.ds_assinatura = '');
```

**Nota:** Isso é comportamento **normal** — a assinatura está dentro do PDF, não destacada.

---

## Erro na Remessa MNI: "Não foi possível recuperar a assinatura do documento"

### Mensagem Completa Típica

```
Não foi possível recuperar a assinatura do documento '<nome_documento>'. 
Falha na leitura do documento PDF. Erro: null
```

### Causas Possíveis (em ordem de probabilidade)

| # | Causa | Verificação | Solução |
|---|---|---|---|
| 1 | **Sem registro em `tb_proc_doc_bin_pess_assin`** | Query do Cenário 1 | INSERT com dados do bin |
| 2 | **Binário corrompido/inacessível** | Query do Cenário 2 | Recuperar de backup ou inativar |
| 3 | **`nr_documento_storage` inválido** | Verificar se JCR retorna o arquivo | Corrigir referência ou recuperar |
| 4 | **Documento com extensão não-PDF** | Verificar `ds_extensao` | Pode ser .doc/.odt que não tem assinatura extraível |
| 5 | **`id_usuario` NULL no bin** | `SELECT * FROM tb_processo_documento_bin WHERE id_usuario IS NULL` | Identificar assinante por outros meios |

### Fluxo de Diagnóstico

```
[1] Identificar o documento pelo nome na mensagem de erro
    │
    ▼
[2] Buscar id_processo_documento e id_processo_documento_bin
    │   SELECT id_processo_documento, id_processo_documento_bin
    │   FROM core.tb_processo_documento
    │   WHERE ds_processo_documento LIKE '%nome_do_documento%'
    │   AND id_processo = :idProcesso AND in_ativo = true;
    │
    ▼
[3] Verificar se tem assinatura no bin
    │   SELECT ds_signature, ds_cert_chain, id_usuario, 
    │          dt_primeira_assinatura, nr_tamanho, nr_documento_storage
    │   FROM core.tb_processo_documento_bin
    │   WHERE id_processo_documento_bin = :id;
    │
    ▼
[4] Verificar se tem registro na tabela de assinaturas
    │   SELECT * FROM tb_proc_doc_bin_pess_assin
    │   WHERE id_processo_documento_bin = :id;
    │
    ▼
[5] Aplicar correção conforme cenário identificado
```

---

## Correção em Massa (Múltiplos Processos)

### Identificar volume do problema

```sql
-- Conta documentos assinados sem registro na tabela de assinaturas (sistema inteiro)
SELECT COUNT(*)
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.in_ativo = true
AND pb.ds_signature IS NOT NULL
AND pb.ds_signature != ''
AND pb.id_usuario IS NOT NULL
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
);
```

### Correção em lotes (segura para produção)

```sql
-- Executar em lotes de 1000 para não sobrecarregar o banco
INSERT INTO tb_proc_doc_bin_pess_assin (
    id_processo_documento_bin,
    id_pessoa,
    ds_assinatura,
    ds_cert_chain,
    dt_assinatura,
    ds_nome_pessoa,
    ds_algoritmo_digest,
    ds_assinatura_cms
)
SELECT 
    pb.id_processo_documento_bin,
    pb.id_usuario,
    pb.ds_signature,
    pb.ds_cert_chain,
    COALESCE(pb.dt_primeira_assinatura, pd.dt_inclusao),
    ul.ds_nome,
    'MD5',
    'false'
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
JOIN acl.tb_usuario_login ul 
    ON ul.id_usuario = pb.id_usuario
WHERE pd.in_ativo = true
AND pb.ds_signature IS NOT NULL
AND pb.ds_signature != ''
AND pb.id_usuario IS NOT NULL
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
)
LIMIT 1000;
-- Repetir até afetar 0 registros
```

### Correção para um processo específico (por NPU)

```sql
-- Substituir :npu pelo número do processo (ex: '0000123-45.2017.8.17.0001')
INSERT INTO tb_proc_doc_bin_pess_assin (
    id_processo_documento_bin,
    id_pessoa,
    ds_assinatura,
    ds_cert_chain,
    dt_assinatura,
    ds_nome_pessoa,
    ds_algoritmo_digest,
    ds_assinatura_cms
)
SELECT 
    pb.id_processo_documento_bin,
    pb.id_usuario,
    pb.ds_signature,
    pb.ds_cert_chain,
    COALESCE(pb.dt_primeira_assinatura, pd.dt_inclusao),
    ul.ds_nome,
    'MD5',
    'false'
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
JOIN acl.tb_usuario_login ul 
    ON ul.id_usuario = pb.id_usuario
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND pb.ds_signature IS NOT NULL
AND pb.ds_signature != ''
AND pb.id_usuario IS NOT NULL
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
);
```

---

## Entidades Java Relacionadas

### ProcessoDocumentoBin (pje-comum)

```java
// br.jus.pje.nucleo.entidades.ProcessoDocumentoBin
@Entity
@Table(name = "tb_processo_documento_bin", schema = "core")
public class ProcessoDocumentoBin {
    private Long idProcessoDocumentoBin;
    private byte[] processoDocumento;       // ob_processo_documento (LOB)
    private String extensao;                // ds_extensao
    private String nomeArquivo;             // nm_arquivo
    private Integer tamanho;                // nr_tamanho
    private String md5Documento;            // ds_md5_documento
    private String signature;               // ds_signature
    private String certChain;               // ds_cert_chain
    private Usuario usuario;                // id_usuario
    private Usuario usuarioUltimoAssinar;   // id_usuario_ultimo_assinar
    private Date dataPrimeiraAssinatura;    // dt_primeira_assinatura
    private String documentoStorage;        // nr_documento_storage
    private Boolean valido;                 // in_valido
    private Boolean binario;                // in_binario
}
```

### ProcessoDocumentoBinPessoaAssinatura (pje-comum)

```java
// br.jus.pje.nucleo.entidades.ProcessoDocumentoBinPessoaAssinatura
@Entity
@Table(name = "tb_proc_doc_bin_pess_assin")
public class ProcessoDocumentoBinPessoaAssinatura {
    private Long idProcessoDocBinPessoa;    // id_processo_doc_bin_pessoa (PK)
    private ProcessoDocumentoBin processoDocumentoBin; // id_processo_documento_bin (FK)
    private Pessoa pessoa;                  // id_pessoa (FK)
    private String assinatura;              // ds_assinatura
    private String certChain;               // ds_cert_chain
    private Date dataAssinatura;            // dt_assinatura
    private String nomePessoa;              // ds_nome_pessoa
    private String algoritmoDigest;         // ds_algoritmo_digest
    private String assinaturaCms;           // ds_assinatura_cms ("true"/"false")
}
```

### ProcessoDocumento (pje-comum)

```java
// br.jus.pje.nucleo.entidades.ProcessoDocumento
@Entity
@Table(name = "tb_processo_documento", schema = "core")
public class ProcessoDocumento {
    private Long idProcessoDocumento;
    private String descricao;               // ds_processo_documento
    private Processo processo;              // id_processo (FK)
    private ProcessoDocumentoBin processoDocumentoBin; // id_processo_documento_bin (FK)
    private Boolean ativo;                  // in_ativo
    private Date dataInclusao;              // dt_inclusao
    private Date dataJuntada;               // dt_juntada
    // ... outros campos
}
```

---

## Código da Remessa que Valida Assinatura

O `IntercomunicacaoService` (v222/v223) ao montar o XML de remessa:

1. Carrega `ProcessoDocumento` do processo
2. Para cada documento, busca `ProcessoDocumentoBinPessoaAssinatura`
3. Se não encontra assinatura → tenta ler do binário PDF (CMS embutida)
4. Se falha na leitura do PDF → erro "Falha na leitura do documento PDF. Erro: null"
5. Se não consegue recuperar assinatura de nenhuma forma → erro "Não foi possível recuperar a assinatura"

---

## Queries Úteis para Suporte

### Listar todos os documentos de um processo com status de assinatura

```sql
SELECT 
    pd.id_processo_documento,
    pd.ds_processo_documento,
    pd.in_ativo,
    pb.id_processo_documento_bin,
    pb.nr_tamanho,
    pb.ds_extensao,
    CASE WHEN pb.ds_signature IS NOT NULL AND pb.ds_signature != '' THEN 'SIM' ELSE 'NÃO' END AS assinatura_no_bin,
    (SELECT COUNT(*) FROM tb_proc_doc_bin_pess_assin a 
     WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin) AS qtd_assinaturas_tabela,
    pb.nr_documento_storage
FROM core.tb_processo_documento pd
LEFT JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
ORDER BY pd.id_processo_documento;
```

### Verificar documentos que podem causar erro na remessa

```sql
-- Documentos ativos sem assinatura em nenhuma das duas tabelas
SELECT 
    pd.id_processo_documento,
    pd.ds_processo_documento,
    pb.id_processo_documento_bin,
    pb.nr_tamanho,
    pb.ds_extensao
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND (pb.ds_signature IS NULL OR pb.ds_signature = '')
AND NOT EXISTS (
    SELECT 1 FROM tb_proc_doc_bin_pess_assin a 
    WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin
)
AND pd.dt_juntada IS NOT NULL;
```

### Verificar integridade do storage (documentos sem binário acessível)

```sql
SELECT 
    pd.id_processo_documento,
    pd.ds_processo_documento,
    pb.id_processo_documento_bin,
    pb.nr_tamanho,
    pb.nr_documento_storage,
    pb.in_binario
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb 
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND (pb.nr_tamanho IS NULL OR pb.nr_tamanho = 0 
     OR (pb.in_binario = true AND pb.nr_documento_storage IS NULL));
```

---

## Resumo para Suporte

| Problema | Causa Mais Comum | Solução Rápida |
|---|---|---|
| "Não foi possível recuperar a assinatura" | Sem registro em `tb_proc_doc_bin_pess_assin` | INSERT com dados do `tb_processo_documento_bin` |
| "Falha na leitura do documento PDF. Erro: null" | Binário corrompido ou inacessível no JCR | Verificar `nr_documento_storage` e JCR; recuperar de backup |
| Remessa falha em documento específico | Documento antigo/migrado sem assinatura na tabela nova | Corrigir com INSERT ou inativar documento se irrecuperável |
| Problema em massa (vários processos) | Migração incompleta de versão anterior | Executar INSERT em lotes para todos os documentos afetados |

---

## Observações Importantes

1. **A tabela `tb_proc_doc_bin_pess_assin` foi adicionada em versão posterior** — documentos assinados antes dessa versão só têm dados em `tb_processo_documento_bin`.

2. **Documentos com `ds_assinatura_cms = 'true'` e `ds_assinatura` vazio são normais** — a assinatura está embutida no PDF (formato CMS/PKCS#7).

3. **O campo `ds_algoritmo_digest`** geralmente é "MD5" em documentos antigos e "SHA-256" em documentos mais recentes.

4. **Ao fazer INSERT manual**, usar `'false'` para `ds_assinatura_cms` quando a assinatura está destacada (campo `ds_signature` preenchido no bin).

5. **Sempre verificar se `id_usuario` não é NULL** antes de fazer o INSERT — se for NULL, não é possível determinar quem assinou e será necessário investigar por outros meios (logs, histórico).

6. **Em ambiente de produção**, executar correções em horário de baixo uso e em lotes pequenos para não impactar performance.
