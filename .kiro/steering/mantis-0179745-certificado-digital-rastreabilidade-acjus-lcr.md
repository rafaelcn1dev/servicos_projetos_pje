---
inclusion: manual
---

# Mantis 0179745 - [PJe] Esclarecimentos técnicos relacionados à emissão indevida de Certificados Digitais

## Mantis

**0179745** - [PJe] Esclarecimentos técnicos relacionados à emissão indevida de
Certificados Digitais.

---

## Contexto

Demanda de esclarecimento técnico (não é correção de bug) motivada por investigação
sobre **emissão indevida de certificados digitais**. Foram levantados três
questionamentos sobre o comportamento do PJe quanto a certificação digital ICP-Brasil:

1. **Rastreabilidade do Certificado Digital** — os logs de ações do PJe registram o
   certificado digital específico utilizado em cada transação? Se não, é viável
   correlacionar com outra fonte de dados?
2. **Validação da Cadeia AC-JUS** — o PJe exige que os certificados de magistrados e
   servidores pertençam exclusivamente à cadeia de confiança AC-JUS?
3. **Intervalo de Atualização da LCR** — qual o intervalo configurado para atualização
   da Lista de Certificados Revogados (LCR/CRL)?

Este documento consolida a apuração feita no código (`c:\dev\pje`, PJe 2.11.1.0 —
Java EE / JBoss Seam 2 / Hibernate / PostgreSQL), com arquivos, classes, métodos,
tabelas e colunas para fundamentar o relatório técnico de resposta ao chamado.

---

## Resumo das Respostas

| # | Pergunta | Resposta direta |
|---|---|---|
| 1 | Logs registram o certificado de cada transação? | **Não** na trilha de auditoria (`tb_log`/`tb_log_detalhe`). O certificado é guardado nas **tabelas de domínio** do artefato assinado — correlação viável por elas. |
| 2 | Exige cadeia AC-JUS exclusiva p/ magistrados/servidores? | **Não.** Valida contra o ICP-Brasil inteiro (intermediárias + confiáveis). Sem restrição a AC-JUS, sem checagem por OID/política. |
| 3 | Intervalo de atualização da LCR? | **10 minutos, fixo (hardcoded)** em `CrlCheckControler.INTERVALO_UPDATE`. Não parametrizável, não é job Quartz. O *timeout de download* é parametrizável (`timeoutLCR`). |

---

## 1. Rastreabilidade do Certificado Digital nos Logs

### Conclusão

A trilha de auditoria estruturada do PJe **NÃO registra o certificado X.509 específico**
usado em cada transação. A auditoria genérica grava apenas metadados da operação
(usuário, IP, URL, entidade alterada, tipo de operação, data). O certificado em si (a
cadeia Base64) é persistido nas **tabelas de domínio** do artefato assinado — não como
"log". A correlação "transação ↔ certificado" é **viável**, mas por essas tabelas de
domínio, e não pela trilha de auditoria.

### 1.1 O que a auditoria registra (e o que NÃO registra)

Entidade `EntityLog` → tabela `tb_log`
`pje-comum/src/main/java/br/jus/pje/nucleo/entidades/log/EntityLog.java`

| Coluna | Campo Java | Conteúdo |
|---|---|---|
| `id_usuario` | `idUsuario` | Quem fez a operação |
| `ds_ip` | `ip` | IP de origem |
| `id_pagina` | `urlRequisicao` | URL da requisição |
| `ds_entidade` | `nomeEntidade` | Entidade alterada |
| `ds_id_entidade` | `idEntidade` | ID do registro alterado |
| `tp_operacao` | `tipoOperacao` | INSERT/UPDATE/DELETE (`TipoOperacaoLogEnum`) |
| `dt_log` | `dataLog` | Data/hora |
| `ds_servername` | `serverName` | Nó servidor |

Nenhuma coluna de certificado. O detalhamento campo-a-campo (`EntityLogDetail` →
`tb_log_detalhe`) também não guarda certificado.

### 1.2 Onde o certificado É armazenado (fontes de correlação)

**(a) Por assinatura — melhor fonte** — tabela `tb_proc_doc_bin_pess_assin`
`pje-comum/src/main/java/br/jus/pje/nucleo/entidades/ProcessoDocumentoBinPessoaAssinatura.java`

Uma linha por assinatura, com a cadeia específica do assinante:

| Coluna | Campo | Observação |
|---|---|---|
| `ds_cert_chain` | `certChain` | Cadeia X.509 Base64 do assinante (`@Lob`, `nullable=false`) |
| `ds_assinatura` | `assinatura` | Assinatura digital |
| `dt_assinatura` | `dataAssinatura` | Momento da assinatura |
| `ds_algoritmo_digest` | `algoritmoDigest` | Algoritmo (default `"MD5"`) |
| `ds_assinatura_cms` | `assinaturaCMS` | Se é CMS |
| `id_pessoa` / `id_processo_documento_bin` | FKs | Assinante e documento |

```java
@Column(name = "ds_cert_chain", nullable = false)
public String getCertChain() { return certChain; }
```

**(b) Por binário de documento** — `ProcessoDocumentoBin`, coluna `ds_cert_chain`
(`tb_processo_documento_bin`): cadeia da assinatura principal do binário.

**(c) Por usuário (login com certificado)** — tabela `acl.tb_usuario_login`, coluna
`ds_cert_chain_usuario`
`pje-comum/src/main/java/br/jus/pje/nucleo/entidades/identidade/UsuarioLogin.java`

```java
@Lob
@Basic(fetch=FetchType.LAZY)
@Type(type = "org.hibernate.type.TextType")
@Column(name = "ds_cert_chain_usuario")
public String getCertChain(){ return certChain; }
```

Também exposta em `PessoaFisicaEspecializada`
(`@Column(table = "tb_usuario_login", name = "ds_cert_chain_usuario")`).

Gravação: `pje-web/src/main/java/br/com/infox/ibpm/home/Authenticator.java`. Quando o
certificado apresentado difere do gravado, dispara `Eventos.EVENTO_USUARIO_DADOS_LOGIN`,
tratado pelo observer:

```java
@Observer(Eventos.EVENTO_USUARIO_DADOS_LOGIN)
@Transactional
public void salvarDadosUsuario(Integer idPessoa, String certChain) {
    Pessoa pessoa = PessoaManager.instance().findById(idPessoa);
    pessoa.setCertChain(certChain);
    getPessoaService().persist(pessoa);
    EntityUtil.getEntityManager().flush();
}
```

> **Importante:** essa coluna guarda apenas o **último** certificado usado no login —
> é **sobrescrita** a cada troca, **não historiada**. Não serve para reconstruir o
> histórico de certificados de um usuário.

### 1.3 Log textual à parte — só certificados inválidos

`pje-web/src/main/java/br/com/infox/core/certificado/CertificadoLog.java` grava em
arquivo físico `WEB-INF/log/certificado.log` (`FILE_NAME = "certificado.log"`).
Acionado por `Authenticator.executeLogCertificadoInvalido()`:

```java
public void executeLogCertificadoInvalido(){
    String msg = "Login utilizado: " + login + " / " + certChainStringLog;
    log.warn(msg);
    CertificadoLog.executeLog(msg);
}
```

Registra apenas **falhas** de certificado no login — não é trilha de transações
bem-sucedidas.

### 1.4 Resposta de negócio (Aspecto 1)

Os logs de ações **não** registram o certificado específico de cada transação. Para
correlacionar "transação ↔ certificado" deve-se cruzar a trilha `tb_log` (quem/quando/
qual entidade) com as tabelas de domínio que armazenam a cadeia, priorizando:

1. `client.tb_proc_doc_bin_pess_assin.ds_cert_chain` (por assinatura — fonte mais rica);
2. `tb_processo_documento_bin.ds_cert_chain` (por documento);
3. `acl.tb_usuario_login.ds_cert_chain_usuario` (último certificado de login do usuário,
   sobrescrito a cada troca).

---

## 2. Validação da Cadeia AC-JUS

### Conclusão

O PJe **NÃO exige** que magistrados e servidores usem exclusivamente certificados da
cadeia AC-JUS. A validação é feita contra o conjunto **ICP-Brasil** inteiro (ACs
intermediárias + confiáveis). A busca textual por `AC-JUS|ACJUS|AC_JUS` em todo o
workspace **não encontrou nenhuma referência em código Java** (a única ocorrência está
dentro de um source map minificado do PDF.js — irrelevante). Não há validação por tipo
de certificado, OID ou política de certificado que restrinja à AC-JUS.

### 2.1 Cadeia de validação

`pje-web/src/main/java/br/com/infox/core/certificado/VerificaCertificado.java` — ponto
de entrada:
- `verificaValidadeCertificado(...)` → delega a `CertificadosCaCheckManager`;
- `verificaRevogacaoCertificado(...)` → delega ao CRL (ver seção 3);
- `verificaDataValidade(...)` → checa expiração.

`pje-web/src/main/java/br/com/infox/core/certificado/CertificadosCaCheckManager.java`:

```java
public void verificaCertificado(X509Certificate[] certChain) throws CertificateException {
    CertificadoDigitalService certificadoDigitalService = ComponentUtil.getComponent(CertificadoDigitalService.class);
    ProcessoDocumentoBinManager processoDocumentoBinManager = ComponentUtil.getComponent(ProcessoDocumentoBinManager.class);
    CertificadoICP certificadoICP = processoDocumentoBinManager.obterCertificadoICP(certChain);
    certificadoDigitalService.validate(certificadoICP.getX509Certificate(), certChain,
                                       processoDocumentoBinManager.recuperarTimeout());
}
```

`pje-web/src/main/java/br/jus/cnj/pje/nucleo/service/CertificadoDigitalService.java` — a
validação final é genérica ICP-Brasil:

```java
boolean valid = CertificadoICPBrUtil.validate(cert, certChain, timeout, mapaCRLs, false);
```

### 2.2 Trust store das ACs (ICP-Brasil, sem segmentação AC-JUS)

As ACs confiáveis são carregadas de arquivos no classpath, em
`pje-web/src/main/resources/META-INF/autoridadesCertificadoras`:

- `intermediarias.zip` (+ `.hash`, `.hash.codec`, `.hash.signed`, `.hash.signed.algorithm`)
- `confiaveis.zip` (+ os mesmos auxiliares)

Carregamento das intermediárias em `CertificadoDigitalService.init()`:

```java
InputStream is = ...getResourceAsStream("META-INF/intermediarias.zip");
// ...generateCertificates(derIS)... -> adicionadas a `intermediarias`
```

Gestão/atualização em `br.com.infox.ibpm.util.GerenciadorAutoridadesCertificadoras`
(`@Startup`, APPLICATION), que trata apenas "intermediárias" e "confiáveis" do
ICP-Brasil — sem distinção de uma cadeia AC-JUS específica.

### 2.3 Resposta de negócio (Aspecto 2)

O PJe aceita qualquer certificado **ICP-Brasil** válido (cadeia confiável + não expirado
+ não revogado). **Não há restrição de cadeia AC-JUS exclusiva** para magistrados/
servidores, nem verificação por OID/política de certificado no código deste repositório.

> Ressalva: a validação de baixo nível (`CertificadoICPBrUtil.validate`, `Signer`) está
> em dependência externa (`br.jus.cnj.certificado`), fora deste workspace. Dentro de
> `c:\dev\pje` não há nenhuma invocação que passe critério de política/OID AC-JUS.

---

## 3. Intervalo de Atualização da LCR/CRL

### Conclusão

Existem **dois** mecanismos de verificação de revogação com temporizações distintas. O
**intervalo de atualização da CRL é fixo e hardcoded em 10 minutos** (não parametrizável,
não é job Quartz). O *timeout de download* da LCR, por outro lado, é configurável via
parâmetro de sistema.

### 3.1 Intervalo de atualização — 10 min, hardcoded (fluxo de login)

`pje-web/src/main/java/br/com/infox/core/certificado/crl/CrlCheckControler.java`

```java
private static final int INTERVALO_UPDATE = 10 * 60 * 1000;   // 10 minutos
```

Atualização em **Thread Java pura** (não Quartz), iniciada no `postInitialization` do
Seam:

```java
@Observer({ "org.jboss.seam.postInitialization", "org.jboss.seam.postReInitialization" })
public void removeInvalidos() {
    Runnable runnable = new Runnable() {
        public void run() {
            while (true) {
                Thread.sleep(INTERVALO_UPDATE);   // a cada 10 min
                executaVerificacao();              // atualiza CRLs expiradas
            }
        }
        // executaVerificacao(): varre mapCrlCertObj; se crlCertObj.isExpirado()
        // dispara CrlCertUpdatetJob (Thread por CRL) -> crlCertObj.atualizarX509crl()
    };
    new Thread(runnable, "CrlCheckControler.removeInvalidos").start();
}
```

A cada ciclo de 10 min, varre o cache `mapCrlCertObj` e só re-baixa as CRLs cujo
`isExpirado()` seja verdadeiro. A expiração real baseia-se em `x509crl.getNextUpdate()`
(`CrlCertObj.getDataExpiracao()`). CRLs ainda válidas apenas logam a data de expiração.

Há também **timeout de verificação no login hardcoded em 10 s**, no mesmo arquivo:

```java
public boolean isCertificadoRevogado(...) {
    int timeout = 10 * 1000;   // 10 segundos
    ...
}
```

### 3.2 Timeout de download da LCR — parametrizável (fluxo de assinatura)

Parâmetro de sistema `timeoutLCR` (tabela `tb_parametro`):
`pje-web/src/main/java/br/jus/cnj/pje/nucleo/Parametros.java`

```java
public static final String LCR_TIMEOUT = "timeoutLCR";
```

Lido em `ProcessoDocumentoBinManager.recuperarTimeout()` e também em
`AssinaturaDigitalService` (~linha 167), repassado a
`CertificadoDigitalService.validate(cert, certChain, timeout)`:

```java
public int recuperarTimeout() {
    int timeout = 0;
    String timeoutParameter = parametroService.valueOf(Parametros.LCR_TIMEOUT);
    if (StringUtils.isNotBlank(timeoutParameter)) {
        timeout = Integer.parseInt(timeoutParameter.trim());
    }
    return timeout;
}
```

No `CertificadoDigitalService.validate`, as CRLs baixadas vão para o cache estático
`mapaCRLs`, e um `crlDP` já baixado **não** é re-baixado nesse mapa
(`if(!mapaCRLs.containsKey(crlDP))`). O refresh periódico fica a cargo do
`CrlCheckControler` (os 10 min).

### 3.3 Resposta de negócio (Aspecto 3)

| Métrica | Valor | Onde | Configurável? |
|---|---|---|---|
| Intervalo de atualização da CRL | **10 minutos** | `CrlCheckControler.INTERVALO_UPDATE` | Não (hardcoded) |
| Timeout de verificação no login | 10 segundos | `CrlCheckControler.isCertificadoRevogado` | Não (hardcoded) |
| Timeout de download de LCR (assinatura) | parâmetro `timeoutLCR` | `tb_parametro` → `recuperarTimeout()` | Sim |
| Mecanismo de atualização | Thread Java em `postInitialization` | `CrlCheckControler.removeInvalidos` | Não é Quartz |

> Observação: a "atualização efetiva" só ocorre quando a CRL em cache está expirada
> segundo seu próprio `nextUpdate`; o intervalo de 10 min é apenas a **frequência de
> verificação**.

---

## Como Verificar/Diagnosticar no Banco

### Correlacionar transação (assinatura) ao certificado utilizado

```sql
-- Certificado(s) usado(s) nas assinaturas dos documentos de um processo
SELECT pd.id_processo_documento,
       pd.ds_processo_documento,
       a.id_processo_doc_bin_pessoa,
       a.id_pessoa,
       a.ds_nome_pessoa,
       a.dt_assinatura,
       a.ds_algoritmo_digest,
       a.ds_assinatura_cms,
       a.ds_cert_chain            -- cadeia X.509 Base64 do assinante
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb
    ON pb.id_processo_documento_bin = pd.id_processo_documento_bin
JOIN client.tb_proc_doc_bin_pess_assin a
    ON a.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
ORDER BY a.dt_assinatura;
```

### Último certificado de login de um usuário (sobrescrito a cada troca)

```sql
SELECT ul.id_usuario, ul.ds_login, ul.ds_nome, ul.ds_cert_chain_usuario
FROM acl.tb_usuario_login ul
WHERE ul.ds_login = :cpfCnpj;
```

### Trilha de auditoria (NÃO contém o certificado)

```sql
SELECT id_log, id_usuario, ds_ip, id_pagina, ds_entidade, ds_id_entidade,
       tp_operacao, dt_log, ds_servername
FROM tb_log
WHERE ds_entidade = :entidade AND ds_id_entidade = :id
ORDER BY dt_log;
```

### Parâmetro de timeout de LCR

```sql
SELECT ds_parametro, ds_valor
FROM client.tb_parametro
WHERE ds_parametro = 'timeoutLCR';
```

---

## Índice de Evidências (arquivos/tabelas)

| Aspecto | Arquivo | Tabela/coluna ou constante |
|---|---|---|
| 1 | `pje-comum/.../entidades/log/EntityLog.java` | `tb_log` (sem coluna de certificado) |
| 1 | `pje-comum/.../entidades/ProcessoDocumentoBinPessoaAssinatura.java` | `client.tb_proc_doc_bin_pess_assin.ds_cert_chain` |
| 1 | `pje-comum/.../entidades/ProcessoDocumentoBin.java` | `tb_processo_documento_bin.ds_cert_chain` |
| 1 | `pje-comum/.../entidades/identidade/UsuarioLogin.java` | `acl.tb_usuario_login.ds_cert_chain_usuario` |
| 1 | `pje-comum/.../entidades/PessoaFisicaEspecializada.java` | `ds_cert_chain_usuario` (table=tb_usuario_login) |
| 1 | `pje-web/.../ibpm/home/Authenticator.java` | `salvarDadosUsuario()` / `executeLogCertificadoInvalido()` |
| 1 | `pje-web/.../core/certificado/CertificadoLog.java` | arquivo `WEB-INF/log/certificado.log` (só inválidos) |
| 2 | `pje-web/.../core/certificado/VerificaCertificado.java` | `verificaValidadeCertificado` / `verificaRevogacaoCertificado` |
| 2 | `pje-web/.../core/certificado/CertificadosCaCheckManager.java` | `verificaCertificado(...)` |
| 2 | `pje-web/.../nucleo/service/CertificadoDigitalService.java` | `validate()` → `CertificadoICPBrUtil.validate(...)` |
| 2 | `pje-web/.../ibpm/util/GerenciadorAutoridadesCertificadoras.java` | gestão das ACs ICP-Brasil |
| 2 | `pje-web/src/main/resources/META-INF/autoridadesCertificadoras/` | `intermediarias.zip`, `confiaveis.zip` |
| 3 | `pje-web/.../core/certificado/crl/CrlCheckControler.java` | `INTERVALO_UPDATE = 10*60*1000`; `removeInvalidos()`; timeout 10s |
| 3 | `pje-web/.../core/certificado/crl/CrlCertObj.java` | `getDataExpiracao()` (`x509crl.getNextUpdate()`) |
| 3 | `pje-web/.../nucleo/Parametros.java` | `LCR_TIMEOUT = "timeoutLCR"` |
| 3 | `pje-web/.../nucleo/manager/ProcessoDocumentoBinManager.java` | `recuperarTimeout()` |
| 3 | `pje-web/.../nucleo/service/AssinaturaDigitalService.java` | leitura de `LCR_TIMEOUT` (~linha 167) |

---

## Observações de Processo

- Documento de **esclarecimento técnico** — não houve alteração de código neste chamado
  (apenas apuração/análise do comportamento existente).
- Ressalva de escopo: a validação de baixo nível da cadeia ICP-Brasil
  (`CertificadoICPBrUtil`, `Signer`) reside em dependência externa
  (`br.jus.cnj.certificado`), fora de `c:\dev\pje`. As conclusões sobre ausência de
  restrição AC-JUS/OID referem-se ao que é invocado neste repositório.
- Limitações a destacar no relatório ao solicitante: (a) o certificado de login fica
  apenas no último estado (`ds_cert_chain_usuario` é sobrescrito); (b) o intervalo de
  atualização da LCR (10 min) não é configurável sem alteração de código.
