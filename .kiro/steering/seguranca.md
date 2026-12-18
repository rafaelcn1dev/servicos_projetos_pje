---
inclusion: auto
name: pje-seguranca
description: Autenticacao, SSO, certificado, tokens, CORS, vulnerabilidades e criptografia no PJe
---
# Análise de Segurança - PJe (v2.11.1.0)

## Autenticação

### Métodos de Autenticação Suportados

| Método | Classe | Descrição |
|---|---|---|
| **SSO (Keycloak OIDC)** | `SSOFilter` + `Authenticator.authenticateSSO()` | Login via Keycloak com OpenID Connect |
| **CPF/CNPJ + Senha** | `Authenticator.login()` | Login tradicional com hash BCrypt |
| **Certificado Digital (ICP-Brasil)** | `Authenticator.authenticateWithCertificate()` | Assinatura digital com X.509 |
| **Mobile (Token)** | `Authenticator.authenticateMobile()` | Login via token de dispositivo |
| **WebService (Certificado)** | `Authenticator.authenticateWS(CertificadoICP)` | Autenticação para WS via certificado |
| **WebService (Login/Senha)** | `Authenticator.authenticateWS(login, senha, ...)` | Autenticação para WS via credenciais |
| **Bearer Token** | `Authenticator.authenticateSSO(false, ksc, idUL)` | Token JWT do Keycloak para APIs REST |

### Fluxo de Autenticação Principal

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        BROWSER REQUEST                                    │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ [1] SSOFilter (KeycloakOIDCFilter)                                       │
│     ├── SSO habilitado? → Redireciona para Keycloak                     │
│     ├── Cookie SSO presente? → Valida token OIDC                        │
│     ├── Header X-no-sso? → Bypass SSO                                   │
│     └── skipPattern match? → Bypass (loginOld, mobile, intercomunicacao)│
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ [2] Seam Filter (PjeFilter)                                              │
│     └── Gerencia conversação, multipart, etc.                           │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ [3] Authenticator.login()                                                │
│     ├── SSO Context presente? → authenticateSSO()                       │
│     │     ├── Token válido → autenticaManualmenteNoSeamSecurity()       │
│     │     ├── Usuário não existe → Redireciona para cadastro            │
│     │     └── Sincroniza grupos Keycloak → syncUserGroups()             │
│     │                                                                    │
│     ├── Certificado Digital? → authenticateWithCertificate()            │
│     │     ├── Verifica validade (CA, CRL, expiração)                    │
│     │     ├── Verifica assinatura (SHA1withRSA)                         │
│     │     ├── Busca Pessoa por CPF do certificado                       │
│     │     └── Autentica no Seam Security                                │
│     │                                                                    │
│     └── CPF/Senha? → Identity.instance().login()                        │
│           ├── PJeIdentityStore.authenticate(login, password)            │
│           ├── BCrypt.checkpw(password, hash)                            │
│           └── Valida status (ativo, senha expirada, bloqueado)          │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ [4] Post-Authentication (Observer: EVENT_POST_AUTHENTICATE)              │
│     ├── Valida cadastro do usuário                                      │
│     ├── Seleciona localização atual (UsuarioLocalizacao)                │
│     ├── Verifica expiração de certificado                               │
│     ├── Registra log de acesso                                          │
│     ├── Define cookies (StickySession, SSO)                             │
│     └── Inicializa filtros de consulta (por perfil)                     │
└─────────────────────────────────────────────────────────────────────────┘
```

### Hash de Senha

```java
// AbstractUsuarioManager.java
public boolean authenticate(Usuario u, String password) {
    return BCrypt.checkpw(password, u.getSenha());
}

// Geração de hash (no cadastro/troca de senha)
String hash = BCrypt.hashpw(password, BCrypt.gensalt(12));
```

| Aspecto | Detalhe |
|---|---|
| Algoritmo | BCrypt |
| Cost Factor | 12 |
| Validade da senha | 180 dias |
| Bloqueio por falhas | Sim (falhasSucessivas) |
| Status da senha | Enum: ATIVA, EXPIRADA, BLOQUEADA |

---

## Autorização

### Modelo de Autorização

```
┌─────────────────────────────────────────────────────────────────┐
│ UsuarioLogin (CPF/CNPJ)                                          │
│     │                                                            │
│     └── UsuarioLocalizacao (N:M)                                │
│           ├── Papel (MAGISTRADO, SERVIDOR, ADVOGADO, etc.)      │
│           ├── LocalizacaoFisica (Vara, Turma, Secretaria)       │
│           └── LocalizacaoModelo (template de permissões)        │
│                                                                  │
│ Papel                                                            │
│     ├── identificador (unique) → usado em @Restrict             │
│     ├── grupos (ManyToMany) → herança de papéis                 │
│     └── herdeiros (ManyToMany inverso)                          │
└─────────────────────────────────────────────────────────────────┘
```

### Fluxo de Autorização

```
[Requisição] → [Seam Security] → [Identity.hasRole(papel)]
                                        │
                                        ▼
                              [PJeIdentityStore]
                                        │
                    ┌───────────────────┼───────────────────┐
                    │                   │                    │
                    ▼                   ▼                    ▼
            [SSO habilitado?]    [DB Local]           [Keycloak]
            Se sim → Keycloak    Papel do             Roles do
            roles               UsuarioLocalizacao    token OIDC
```

### Papéis Principais

| Identificador | Descrição |
|---|---|
| `MAGISTRADO` | Juiz/Desembargador |
| `SERVIDOR` | Servidor do tribunal |
| `ADVOGADO` | Advogado |
| `PROCURADOR` | Procurador |
| `ASSISTENTE_ADVOGADO` | Assistente de advogado |
| `ASSISTENTE_PROCURADORIA` | Assistente de procuradoria |
| `PERITO` | Perito judicial |
| `OFICIAL_JUSTICA` | Oficial de justiça |
| `CONCILIADOR` | Conciliador |
| `ADMINISTRADOR` | Administrador do sistema |

### Mecanismos de Controle de Acesso

| Mecanismo | Onde | Exemplo |
|---|---|---|
| `@Restrict` (Seam) | Páginas .page.xml | `@Restrict("#{identity.loggedIn}")` |
| `s:hasRole()` | XHTML (rendered) | `rendered="#{s:hasRole('MAGISTRADO')}"` |
| Hibernate Filters | Queries ProcessoTrf | Row-level security (segredo de justiça) |
| `Authenticator.possuiAcessoRecurso()` | Programático | Verifica papel por nome |
| `ControleFiltros` | Filtros de consulta | Limita dados visíveis por perfil |
| `SecurityTokenControler` | URLs de acesso | Token criptografado + session ID |

### Segurança Row-Level (Processos)

```java
// ProcessoTrf.java - 10 filtros de segurança
@Filter(name = FILTER_ADVOGADO, condition = CONDITION_ADVOGADO)
@Filter(name = FILTER_PROCURADOR, condition = CONDITION_PROCURADOR)
@Filter(name = FILTER_SEGREDO_JUSTICA, condition = CONDITION_SEGREDO_JUSTICA)
// ... mais 7 filtros
```

Cada perfil de usuário ativa filtros diferentes que limitam quais processos são visíveis nas queries.

---

## Integração SSO (Keycloak)

### Configuração

```xml
<!-- pom.xml properties -->
<sso.authentication.enabled>false</sso.authentication.enabled>
<sso.authorization.enabled>false</sso.authorization.enabled>
<sso.url>http://localhost:8280</sso.url>
<sso.authserver.url>http://localhost:8280/auth</sso.authserver.url>
<sso.client.id>pje</sso.client.id>
<sso.client.secret>secret</sso.client.secret>
<sso.realm>pje</sso.realm>
<sso.ssl.required>none</sso.ssl.required>
```

### Fluxo SSO

```
Browser → SSOFilter → Keycloak (OIDC) → Callback → Authenticator.authenticateSSO()
    │                                                       │
    │                                                       ├── Sincroniza grupos
    │                                                       ├── Cria cookie SSO
    │                                                       └── Redireciona para página inicial
    │
    └── Cookie SSO presente em requests subsequentes → Validação automática
```

### Sincronização de Roles

```java
// Authenticator.java
keycloakServiceClient.syncUserGroups(Identity.instance(), username);
```

Roles do Keycloak são sincronizadas com os Papéis locais do PJe.

---

## Certificado Digital (ICP-Brasil)

### Fluxo de Autenticação por Certificado

```
[PJe Office / Signer] → Assina texto aleatório com chave privada
         │
         ▼
[Authenticator] → Recebe assinatura + certChain (Base64)
         │
         ├── VerificaCertificado.verificaValidadeCertificado()
         │     ├── Verifica cadeia de CAs (ICP-Brasil)
         │     ├── Verifica data de validade
         │     └── Verifica CRL (revogação)
         │
         ├── Signer.verify(publicKey, SHA1withRSA, texto, assinatura)
         │
         ├── Extrai CPF do certificado (inscricaoMF)
         │
         └── Busca Pessoa por CPF → Autentica no Seam
```

### Validações

| Validação | Classe | Descrição |
|---|---|---|
| Cadeia de CAs | `CertificadosCaCheckManager` | Verifica se CA é confiável (ICP-Brasil) |
| CRL (Revogação) | `CrlCheckControler` | Verifica se certificado foi revogado |
| Validade | `VerificaCertificado.verificaDataValidade()` | Verifica expiração |
| Assinatura | `Signer.verify()` | Verifica integridade da assinatura |
| Modo Teste | `VerificaCertificado.isModoTesteCertificado()` | Bypass em não-produção |

---

## Sessão e Tokens

### Gerenciamento de Sessão

| Aspecto | Configuração |
|---|---|
| Timeout | `${pje.session.timeout}` = 5 minutos (default) |
| Conversação | 10 minutos (conversation-timeout) |
| Cookie SSO | `PJE_SSO_TOKEN` com token OIDC |
| Cookie Sticky | `PJE-LEGACY-StickySessionRule` para afinidade |
| Remember-me | **Desabilitado** |

### SecurityTokenControler (Tokens de Acesso)

```java
// Token de acesso a processo (vinculado à sessão)
public String gerarChaveAcessoProcesso(Object id, HttpSession session) {
    Crypto c = new Crypto(getChaveCriptografica());
    return c.encodeDES(id.toString() + ":" + session.getId());
}

// Validação (verifica session ID)
public String verificaChaveAcesso(String ca) {
    String chaveDecodificada = crypto.decodeDES(chave);
    String[] valores = chaveDecodificada.split(":");
    if (valores[1].contains(sessionId)) {
        return valores[0]; // ID do processo
    }
    return null;
}
```

| Aspecto | Detalhe |
|---|---|
| Algoritmo | DES (⚠️ fraco) |
| Vinculação | Session ID |
| Expiração | 15 minutos (tokens de API) |
| Chave | Configurável via parâmetro (`CHAVE_VOLATIL_CRIPTOGRAFIA`) |

### Token de API (Mobile/WS)

```java
// Criação de token IP-bound
public String createToken(String ip) {
    String tokenId = RandomStringUtils.randomAlphabetic(30);
    Token token = new Token(tokenId, ip);
    entityManager.persist(token);
    return tokenId;
}

// Validação
public boolean isTokenValido(String tokenId, String ip) {
    Token token = getToken(tokenId, ip);
    return token != null; // + verificação de expiração (15 min)
}
```

---

## Filtros de Segurança (Cadeia)

### Ordem de Execução (web.xml)

```
[1] JavaMelody Filter        → Monitoramento
[2] Profiler Filter           → Performance (TJPE)
[3] Seam Filter (PjeFilter)   → Conversação, multipart
[4] CORS Filter               → Headers CORS para REST
[5] Log Filter                → Logging de requisições
[6] Keycloak Filter (SSO)     → Autenticação OIDC
[7] REST Filter               → Contexto para REST
[8] SOAP Filter               → Contexto para SOAP
```

### CORS Filter

```java
// CorsFilter.java - Whitelist de origens
String whitelist = pje2UrlCliente + " " + ssoAuthServerUrl + " " + pjeDocsUrl;
if (whitelist.contains(origin)) {
    response.setHeader("Access-Control-Allow-Origin", origin);
}
response.setHeader("Access-Control-Allow-Credentials", "true");
```

| Header | Valor |
|---|---|
| Allow-Origin | Whitelist (PJe2 client, SSO, PjeDocs) |
| Allow-Credentials | true |
| Allow-Methods | GET, POST, PUT, DELETE, OPTIONS, HEAD |
| Allow-Headers | origin, content-type, authorization, x-pje-*, X-no-sso |

---

## Criptografia

| Uso | Algoritmo | Classe | Risco |
|---|---|---|---|
| Hash de senha | BCrypt (cost 12) | `AbstractUsuarioManager` | ✅ Seguro |
| Token de acesso | DES | `SecurityTokenControler` | ⚠️ Fraco (56-bit) |
| Assinatura digital | SHA1withRSA | `Signer` | ⚠️ SHA1 depreciado |
| Texto aleatório | SecureRandom (32 chars) | `Authenticator.getTextoAssinatura()` | ✅ Seguro |
| Token de API | RandomStringUtils (30 chars) | `SecurityTokenControler` | ✅ Adequado |

---

## Vulnerabilidades e Riscos

### Críticos

| # | Vulnerabilidade | Local | Impacto |
|---|---|---|---|
| 1 | **DES para tokens de acesso** | `SecurityTokenControler` | DES é quebrável em minutos; tokens podem ser forjados |
| 2 | **SHA1withRSA para assinaturas** | `Signer.verify()` | SHA1 tem colisões conhecidas desde 2017 |
| 3 | **RichFaces 3.3 CVEs** | Frontend | Vulnerabilidades de deserialização conhecidas (CVE-2018-14667) |
| 4 | **`sso.ssl.required=none`** | Configuração default | Comunicação com Keycloak sem TLS em dev |
| 5 | **Modo teste de certificado** | `VerificaCertificado.isModoTesteCertificado()` | Se ativado em produção, bypass total de certificado |

### Altos

| # | Vulnerabilidade | Local | Impacto |
|---|---|---|---|
| 6 | **Header X-no-sso bypass** | `SSOFilter` | Qualquer request com este header bypassa SSO |
| 7 | **CORS com credentials** | `CorsFilter` | Se whitelist for comprometida, CSRF possível |
| 8 | **Session fixation potencial** | `SecurityTokenControler` | Token vinculado a session ID, mas sem rotação |
| 9 | **Keycloak 9.0.2 desatualizado** | Dependência | Versões antigas têm CVEs conhecidos |
| 10 | **Senha em properties** | `pom.xml` | `sso.client.secret=secret`, `bnmp.api.credencials.password=dmf123` |

### Médios

| # | Vulnerabilidade | Local | Impacto |
|---|---|---|---|
| 11 | **Sem rate limiting** | Login endpoint | Brute force possível (mitigado por bloqueio de falhas) |
| 12 | **ReCaptcha opcional** | `Authenticator.camposLoginValidos()` | Configurável, pode estar desabilitado |
| 13 | **Encoding ISO-8859-1 em CORS** | `CorsFilter` | `request.setCharacterEncoding("ISO-8859-1")` |
| 14 | **trustAllCerts em integrações** | `ImportacaoManager` | Desabilita validação de certificado para chamadas externas |
| 15 | **Log de certChain** | `Authenticator` | Certificado pode ser logado em texto |

---

## Endpoints e Exposição

### Endpoints Públicos (sem autenticação)

| Endpoint | Tipo | Proteção |
|---|---|---|
| `/login.seam` | JSF | Público (tela de login) |
| `/loginOld.seam` | JSF | Público (login legado) |
| `/ConsultaPublica/*` | JSF | Público |
| `/intercomunicacao` | SOAP | Certificado digital (MNI) |
| `/health.json` | REST | Público (health check) |

### Endpoints Protegidos

| Endpoint | Tipo | Proteção |
|---|---|---|
| `/seam/resource/rest/pje-legacy/*` | REST | Keycloak + CORS + RestFilter |
| `/*.seam` (demais) | JSF | Seam Security (`identity.loggedIn`) |
| `/intercomunicacao/v222` | SOAP | Certificado digital |
| `/intercomunicacao/v223` | SOAP | Certificado digital |

### Proteções em web.xml

```xml
<!-- Bloqueia acesso direto a .xhtml e .xml -->
<security-constraint>
    <web-resource-collection>
        <url-pattern>*.xhtml</url-pattern>
    </web-resource-collection>
    <auth-constraint/>  <!-- Ninguém acessa diretamente -->
</security-constraint>
```

---

## Boas Práticas Encontradas

| Prática | Onde |
|---|---|
| ✅ BCrypt com cost 12 para senhas | `AbstractUsuarioManager` |
| ✅ Expiração de senha (180 dias) | `gerarDataValidadeSenha()` |
| ✅ Bloqueio por falhas de login | `falhasSucessivas` |
| ✅ Validação de CRL (revogação) | `CrlCheckControler` |
| ✅ Row-level security | Hibernate Filters em ProcessoTrf |
| ✅ CORS com whitelist | `CorsFilter` |
| ✅ Token vinculado a IP | `SecurityTokenControler.createToken(ip)` |
| ✅ Remember-me desabilitado | `components.xml` |
| ✅ Bloqueio de .xhtml direto | `web.xml` security-constraint |
| ✅ SecureRandom para texto de assinatura | `Authenticator.getTextoAssinatura()` |
| ✅ Validação de CPF/CNPJ no login | `camposLoginValidos()` |
| ✅ Persistence Unit separada para logs | Não interfere na transação |
| ✅ Auditoria de acesso a processos | `LogAcessoAutos` |

---

## Recomendações

### Imediatas

1. **Substituir DES por AES-256** no `SecurityTokenControler`
2. **Migrar SHA1withRSA para SHA256withRSA** na verificação de assinaturas
3. **Remover credenciais do pom.xml** (usar variáveis de ambiente ou vault)
4. **Atualizar Keycloak** de 9.0.2 para versão atual (25.x)
5. **Remover header X-no-sso** ou restringir a IPs internos

### Médio Prazo

6. **Atualizar RichFaces** ou migrar para JSF 2.3+ (CVE-2018-14667)
7. **Implementar rate limiting** no endpoint de login
8. **Forçar SSL** na comunicação com Keycloak (`sso.ssl.required=external`)
9. **Rotação de session ID** após autenticação bem-sucedida
10. **Remover trustAllCerts** das integrações externas

### Longo Prazo

11. **Migrar para JWT stateless** para APIs REST (eliminar sessão server-side)
12. **Implementar MFA** (segundo fator além de certificado/senha)
13. **Adotar Content Security Policy** (CSP headers)
14. **Implementar HSTS** (HTTP Strict Transport Security)
15. **Audit trail imutável** (blockchain ou append-only log)
