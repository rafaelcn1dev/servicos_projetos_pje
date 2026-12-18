# Guia de Início Rápido — PJe v2.11.1.0

Documento com tudo que o projeto precisa para iniciar: requisitos de software, diretórios, configurações e ordem de inicialização.

---

## 1. Requisitos de Software

| Componente | Versão | Diretório Local | Observação |
|---|---|---|---|
| **Java (JDK)** | 8u232-b09 | `C:\devTJPE\servicos\java\jdk8u232-b09` | Obrigatório ser JDK 8 (source/target 1.8) |
| **Maven** | 3.6.3 | `C:\devTJPE\servicos\maven\apache-maven-3.6.3` | Wrapper 3.5.4 também disponível em `.mvn/` |
| **JBoss EAP** | 7.0 | `C:\devTJPE\servicos\jboss-eap-7.0` | Em produção usa WildFly 18.0.1.Final (Docker) |
| **PostgreSQL** | 9.4+ | Externo (serviço) | Porta padrão: 5432 |
| **Tomcat (JCR Storage)** | 7.0.59 | `C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59` | Armazenamento de documentos/binários |
| **Eureka (Discovery)** | — | `C:\devTJPE\servicos\discovery` | Service Discovery (porta 8761) |
| **Zuul (Gateway)** | — | `C:\devTJPE\servicos\gateway` | API Gateway (porta 8180) |
| **Git** | Qualquer | — | Para clonar o repositório |
| **RabbitMQ** | (opcional) | Externo (serviço) | Mensageria — não obrigatório em dev |

---

## 2. Requisitos de Hardware (Mínimo)

| Recurso | Mínimo | Recomendado |
|---|---|---|
| RAM | 16 GB | 32 GB |
| CPU | 4 cores | 8 cores |
| Disco | 50 GB livres | SSD 100 GB |

Cada instância JBoss usa 4 GB de heap + 1 GB de metaspace. Com 2 instâncias + IDE + banco + serviços auxiliares, 16 GB é o mínimo absoluto.

---

## 3. Estrutura de Diretórios Completa

```
C:\devTJPE\
??? pje\                              ? Código-fonte (este repositório)
?   ??? pje-comum\                    ? Módulo JAR (entidades, modelo de domínio)
?   ??? pje-web\                      ? Módulo WAR (aplicação web)
?   ??? .config\
?   ?   ??? cacerts                   ? Certificados confiáveis (ICP-Brasil)
?   ?   ??? standalone-full.xml       ? Referência/template de configuração WildFly
?   ??? .m2\settings.xml              ? settings Maven com mirror Nexus CNJ
?   ??? indices\                      ? Índices Hibernate Search (Lucene)
?
??? servicos\                         ? Infraestrutura local
    ??? java\jdk8u232-b09\            ? JDK 8
    ??? maven\
    ?   ??? apache-maven-3.6.3\
    ?   ??? repository\               ? Cache local de artefatos
    ?   ??? settings.xml              ? Config Maven (mirror Nexus TJPE)
    ?   ??? settings-security.xml     ? Credenciais criptografadas
    ??? jboss-eap-7.0\               ? DETALHADO NA SEÇÃO 4
    ??? jcr\
    ?   ??? apache-tomcat-7.0.59\     ? Tomcat com JCR Storage Server
    ?   ??? jcr-storage.properties    ? Config de conexão JCR (1G)
    ??? pje-binarios\
    ?   ??? pjebinarios-storage.properties  ? Config de conexão JCR (2G)
    ??? discovery\                    ? Eureka Discovery Service
    ??? gateway\                      ? Zuul API Gateway
```

---

## 4. JBoss EAP 7.0 — Estrutura Detalhada

### 4.1. Visão Geral dos Arquivos

```
C:\devTJPE\servicos\jboss-eap-7.0\
??? bin\
?   ??? standalone.bat              ? Script de inicialização do 1G
?   ??? standalone.conf.bat         ? Configuração JVM do 1G (memória, debug, JCR)
?   ??? standalone2.bat             ? Script de inicialização do 2G
?   ??? standalone2.conf.bat        ? Configuração JVM do 2G (memória, debug, JCR)
?
??? standalone\                     ? Instância 1G (1º Grau)
?   ??? configuration\
?   ?   ??? standalone.xml          ? Config principal: datasources, subsystems, portas (1G)
?   ?   ??? logging.properties      ? Config de logging
?   ??? deployments\
?   ?   ??? pje.war                 ? WAR do PJe (1G) — deploy aqui
?   ??? log\
?       ??? boot.log
?       ??? server.log
?
??? standalone2\                    ? Instância 2G (2º Grau)
    ??? configuration\
    ?   ??? standalone.xml          ? Config principal: datasources, subsystems, portas (2G)
    ?   ??? logging.properties      ? Config de logging
    ??? deployments\
    ?   ??? pje.war                 ? WAR do PJe (2G) — deploy aqui
    ??? log\
        ??? boot.log
        ??? server.log
```

### 4.2. Scripts `.bat` — Diferenças entre 1G e 2G

| Aspecto | `standalone.bat` (1G) | `standalone2.bat` (2G) |
|---|---|---|
| **Caminho** | `C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone.bat` | `C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone2.bat` |
| **Config JVM** | Lê `standalone.conf.bat` | Lê `standalone2.conf.bat` |
| **Base dir** | `standalone\` | `standalone2\` |
| **Porta HTTP** | 8080 | 8081 |
| **Porta Debug** | 8787 | 8888 |
| **Porta Admin** | 9990 | 10090 |
| **JCR property** | `jcr-storage.properties` | `pjebinarios-storage.properties` |

### 4.3. Arquivo `standalone.xml` — Onde Fica e o que Configura

Existem **3 cópias** relevantes no projeto:

| Localização | Função |
|---|---|
| `C:\devTJPE\pje\.config\standalone-full.xml` | **Template/referência** no repositório Git |
| `C:\devTJPE\servicos\jboss-eap-7.0\standalone\configuration\standalone.xml` | **Ativo no 1G** — usado pelo JBoss ao iniciar |
| `C:\devTJPE\servicos\jboss-eap-7.0\standalone2\configuration\standalone.xml` | **Ativo no 2G** — usado pelo JBoss ao iniciar |

**O que ele configura:**
- Datasources (conexões com PostgreSQL)
- Subsystems (JSF, EJB, JPA, Messaging, Undertow, Security, etc.)
- Portas HTTP/HTTPS/Management (socket-bindings)
- Drivers JDBC
- Security Realms
- Logging

### 4.4. Diferenças no `standalone.xml` entre 1G e 2G

O arquivo é basicamente o mesmo, exceto as **portas HTTP e Management**:

**1G** (`standalone\configuration\standalone.xml`):
```xml
<socket-binding name="http" port="${jboss.http.port:8080}"/>
<socket-binding name="management-http" port="${jboss.management.http.port:9990}"/>
```

**2G** (`standalone2\configuration\standalone.xml`):
```xml
<socket-binding name="http" port="${jboss.http.port:8081}"/>
<socket-binding name="management-http" port="${jboss.management.http.port:10090}"/>
```

### 4.5. Configuração JVM Completa (JAVA_OPTS)

#### 1G — definida em `standalone.conf.bat` ou via variável de ambiente:

```
-server
-Xms4G -Xmx4G
-XX:MetaspaceSize=1G -XX:MaxMetaspaceSize=1G
-Djava.net.preferIPv4Stack=true
-Dfile.encoding=UTF-8
-Djboss.modules.system.pkgs=org.jboss.byteman
-Djboss.server.base.dir=C:\devTJPE\servicos\jboss-eap-7.0\standalone
-Djboss.home.dir=C:\devTJPE\servicos\jboss-eap-7.0
-Djboss.bind.address=0.0.0.0
-Djboss.bind.address.management=0.0.0.0
-Dorg.jboss.as.management.blocking.timeout=1200
-Dorg.jboss.resolver.warning=true
-Dorg.jboss.logmanager.nocolor=true
-Dlogging.configuration=file:C:\devTJPE\servicos\jboss-eap-7.0\standalone\configuration\logging.properties
-Dorg.jboss.boot.log.file=C:\devTJPE\servicos\jboss-eap-7.0\standalone\log\boot.log
-Dpje.producao=false
-Dbr.jus.cnj.pje.jcr-storage.configuration=C:\devTJPE\servicos\jcr\jcr-storage.properties
-agentlib:jdwp=transport=dt_socket,address=8787,server=y,suspend=n
```

#### 2G — definida em `standalone2.conf.bat` ou via variável de ambiente:

```
-server
-Xms4G -Xmx4G
-XX:MetaspaceSize=1G -XX:MaxMetaspaceSize=1G
-Djava.net.preferIPv4Stack=true
-Dfile.encoding=UTF-8
-Djboss.modules.system.pkgs=org.jboss.byteman
-Djboss.server.base.dir=C:\devTJPE\servicos\jboss-eap-7.0\standalone2
-Djboss.home.dir=C:\devTJPE\servicos\jboss-eap-7.0
-Djboss.bind.address=0.0.0.0
-Djboss.bind.address.management=0.0.0.0
-Dorg.jboss.as.management.blocking.timeout=1200
-Dorg.jboss.resolver.warning=true
-Dorg.jboss.logmanager.nocolor=true
-Dlogging.configuration=file:C:\devTJPE\servicos\jboss-eap-7.0\standalone2\configuration\logging.properties
-Dorg.jboss.boot.log.file=C:\devTJPE\servicos\jboss-eap-7.0\standalone2\log\boot.log
-Dbr.jus.cnj.pje.jcr-storage.configuration=C:\devTJPE\servicos\pje-binarios\pjebinarios-storage.properties
-agentlib:jdwp=transport=dt_socket,address=8888,server=y,suspend=n
```

**Diferenças chave entre 1G e 2G nos JAVA_OPTS:**

| Propriedade | 1G | 2G |
|---|---|---|
| `jboss.server.base.dir` | `...\standalone` | `...\standalone2` |
| `logging.configuration` | `...\standalone\configuration\logging.properties` | `...\standalone2\configuration\logging.properties` |
| `org.jboss.boot.log.file` | `...\standalone\log\boot.log` | `...\standalone2\log\boot.log` |
| `jcr-storage.configuration` | `...\jcr\jcr-storage.properties` | `...\pje-binarios\pjebinarios-storage.properties` |
| Debug port | 8787 | 8888 |
| `pje.producao` | `false` (1G tem) | Não definida (2G não tem) |

---

## 5. Variáveis de Ambiente do JBoss (por instância)

### 5.1. Variáveis comuns (ambas instâncias)

| Variável | Valor |
|---|---|
| `ENV_SSO_AUTHENTICATION_ENABLED` | `false` |
| `ENV_SSO_AUTHORIZATION_ENABLED` | `false` |
| `ENV_PJE2_CLOUD_REGISTRAR` | `true` |
| `ENV_PJE2_CLOUD_RABBIT_HOST` | `localhost` |
| `ENV_PJE2_CLOUD_RABBIT_PORT` | `5672` |
| `ENV_PJE2_CLOUD_RABBIT_USERNAME` | `guest` |
| `ENV_PJE2_CLOUD_RABBIT_PASSWORD` | `guest` |
| `ENV_PJE2_CLOUD_RABBIT_VIRTUALHOST` | `/` |
| `ENV_PJE2_CLOUD_RABBIT_PUBLISH_MESSAGES` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_CONNECTION_REQUIRED` | `true` |
| `ENV_PJE2_CLOUD_RABBIT_JOBS_CONSUMER` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_JOBS_PUBLISHER` | `false` |
| `ENV_PJE2_CLOUD_REGISTRA_COM_IP` | `true` |
| `ENV_PJE2_CORS_ENABLED` | `true` |
| `ENV_PJE_UPDATE_AUTORIDADES_CERTIFICADORAS_ONSTARTUP` | `false` |
| `pje.contexto.aplicacao` | `pje` |

### 5.2. Variáveis específicas 1G

| Variável | Valor |
|---|---|
| `ENV_PJE2_CLOUD_APP_NAME` | `pje-tjpe-legacy-1g` |
| `ENV_EUREKA_CLIENT_HOSTNAME` | `tjpe295846.tjpe.gov.br` |
| `ENV_EUREKA_CLIENT_NONSECURE_PORT` | `8080` |
| `ENV_EUREKA_CLIENT_NONSECURE_PORT_ENABLED` | `true` |
| `ENV_EUREKA_CLIENT_SECURE_PORT` | `8443` |
| `ENV_EUREKA_CLIENT_SECURE_PORT_ENABLED` | `false` |
| `ENV_EUREKA_SERVER_URL` | `http://tjpe295846.tjpe.gov.br:8761/eureka` |
| `ENV_PJE2_CLIENTE_URL` | `http://tjpe295846.tjpe.gov.br:4200` |
| `ENV_PJE2_CLOUD_URL_GATEWAY` | `http://tjpe295846.tjpe.gov.br:8180` |
| `ENV_PJE2_AUDITORIA_TIPO_PERSISTENCIA` | `DB` |
| `ENV_PJE2_CLOUD_RABBIT_EXCHANGENAME` | `pje.legacy` |
| `ENV_PJE2_CLOUD_RABBIT_QUEUENAME` | `pje.exchange` |
| `ENV_PJE2_CLOUD_RABBIT_AUTORIDADES_CERTIFICADORAS_CONSUMER` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_JOB_DJE_ENABLED` | `false` |
| `ENV_SSO_AUTHSERVER_URL` | `https://sso.stg.cloud.pje.jus.br/auth` |
| `ENV_SSO_CLIENT_ID` | `pje-tjpe-1g` |
| `ENV_SSO_REALM` | `pje` |
| `ENV_SSO_SSL_REQUIRED` | `ALL` |
| `ENV_SSO_URL` | `https://sso.stg.cloud.pje.jus.br` |
| `ENV_URL_API_ASSINADOR` | `https://teste-pje-assinador.app.tjpe.jus.br/assinador-a1/api/v1/assinar/` |

### 5.3. Variáveis específicas 2G

| Variável | Valor |
|---|---|
| `ENV_PJE2_CLOUD_APP_NAME` | `pje-tjpe-legacy-2g` |
| `ENV_EUREKA_CLIENT_HOSTNAME` | `tjpe295846.tjpe.gov.br` |
| `ENV_EUREKA_CLIENT_NONSECURE_PORT` | `8081` |
| `ENV_EUREKA_CLIENT_NONSECURE_PORT_ENABLED` | `true` |
| `ENV_EUREKA_CLIENT_SECURE_PORT` | `8443` |
| `ENV_EUREKA_CLIENT_SECURE_PORT_ENABLED` | `false` |
| `ENV_EUREKA_SERVER_URL` | `http://tjpe295846.tjpe.gov.br:8761/eureka` |
| `ENV_PJE2_CLIENTE_URL` | `http://tjpe295846.tjpe.gov.br:4200` |
| `ENV_PJE2_CLOUD_URL_GATEWAY` | `http://295846.tjpe.gov.br:8180` |
| `ENV_SSO_SSL_REQUIRED` | `false` |

---

## 6. Banco de Dados (PostgreSQL)

### 6.1. Bancos a criar

```sql
CREATE DATABASE pje;
CREATE DATABASE "pje-log";
CREATE DATABASE "pje-bin";
```

### 6.2. Schemas (criados automaticamente pelo Flyway no primeiro deploy)

| Schema | Função |
|---|---|
| `public` | Tabelas jBPM (workflow) |
| `client` | Tabelas de negócio (processo, pessoa, documento) |
| `core` | Tabelas compartilhadas (processo base, localização) |
| `jt` | Justiça do Trabalho (sessão, voto, pauta) |
| `criminal` | Direito Criminal |
| `acl` | Controle de acesso (usuário, papel, log) |

### 6.3. Datasources configurados no `standalone.xml`

| Pool | JNDI | Banco | Tipo |
|---|---|---|---|
| `pje_pool` | `java:/pjeDS` | pje | XA |
| `pje_log_pool` | `java:/pjeLogDS` | pje-log | XA |
| `pje_bin_pool` | `java:/PJE_DESCANSO_BIN_DS` | pje-bin | XA |
| `pjeQuartzDS` | `java:/pjeQuartzDS` | pje | XA |
| `pjeQuartzNMDS` | `java:/pjeQuartzNMDS` | pje | Non-XA |

Todos usam `new-connection-sql`:
```sql
set search_path = client, core, jt, criminal, public, acl;
```

### 6.4. Variáveis de ambiente dos datasources (com valores padrão)

| Variável | Padrão |
|---|---|
| `PJE_DS_DB_HOST` | localhost |
| `PJE_DS_DB_PORT` | 5432 |
| `PJE_DS_DB_NAME` | pje |
| `PJE_DS_DB_USER` | postgres |
| `PJE_DS_DB_PASS` | postgres |
| `PJE_LOG_DS_DB_HOST` | localhost |
| `PJE_LOG_DS_DB_PORT` | 5432 |
| `PJE_LOG_DS_DB_NAME` | pje-log |
| `PJE_LOG_DS_DB_USER` | postgres |
| `PJE_LOG_DS_DB_PASS` | postgres |
| `PJE_BIN_DS_DB_HOST` | localhost |
| `PJE_BIN_DS_DB_PORT` | 5432 |
| `PJE_BIN_DS_DB_NAME` | pje-bin |
| `PJE_BIN_DS_DB_USER` | postgres |
| `PJE_BIN_DS_DB_PASS` | postgres |

---

## 7. Configuração Maven

### Mirror Nexus CNJ (obrigatório)

```xml
<mirrors>
  <mirror>
    <id>nexus</id>
    <name>nexus.cnj.jus.br</name>
    <url>https://nexus.cnj.jus.br/repository/maven-public</url>
    <mirrorOf>external:*</mirrorOf>
  </mirror>
</mirrors>
```

Requer variáveis de ambiente `NEXUS_USERNAME` e `NEXUS_PASSWORD` (ou `settings-security.xml`).

---

## 8. Variáveis de Ambiente Base

Setar antes de qualquer operação:

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
set JRE_HOME=%JAVA_HOME%\jre
set JBOSS_HOME=C:\devTJPE\servicos\jboss-eap-7.0
set CATALINA_HOME=C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59
set MVN_HOME=C:\devTJPE\servicos\maven\apache-maven-3.6.3
set PATH=%JAVA_HOME%\bin;%MVN_HOME%\bin;%PATH%
```

---

## 9. Build do Projeto

```bat
cd C:\devTJPE\pje
mvn clean install -DskipTests ^
    --settings C:\devTJPE\servicos\maven\settings.xml ^
    -Dsettings.security=C:\devTJPE\servicos\maven\settings-security.xml
```

**Artefato gerado:** `C:\devTJPE\pje\pje-web\target\pje\` (WAR explodido) ou `pje.war`

### Profiles Maven úteis

| Profile | Uso |
|---|---|
| `-P TJPE` | Ativa JavaMelody + Nexus TJPE |
| `-P producao` | Desabilita SQL logging, RabbitMQ obrigatório |
| `-P UseEhCache` | Cache de segundo nível com EhCache |
| `-P nodeusuario` | Instância sem Quartz (timeout maior) |
| `-P nodeagendamento` | Instância dedicada a jobs Quartz (50 threads) |

---

## 10. Deploy no JBoss

### 1G (1º Grau)

```bat
del /Q "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war.*" 2>nul
copy /Y "C:\devTJPE\pje\pje-web\target\pje.war" "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war"
```

Ou para deploy explodido:
```bat
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war.dodeploy"
```

### 2G (2º Grau)

```bat
del /Q "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war*" 2>nul
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war.dodeploy"
```

---

## 11. Ordem de Inicialização dos Serviços

**Sequência obrigatória:**

```
1. PostgreSQL        ? Banco de dados
2. JCR (Tomcat)      ? Armazenamento de documentos
3. Eureka Discovery  ? Registro de serviços
4. Zuul Gateway      ? Roteamento
5. JBoss 1G e/ou 2G  ? Aplicação PJe
```

### Iniciar JCR Storage

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
cd C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59\bin
catalina.bat run
```

### Iniciar Discovery (Eureka)

```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd discovery
%MVN_CMD% exec:java
```

### Iniciar Gateway (Zuul)

```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd gateway
%MVN_CMD% exec:java
```

### Iniciar JBoss 1G

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone.bat
```

Com debug:
```bat
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone.bat --debug 8787
```

### Iniciar JBoss 2G

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone2.bat
```

Com debug:
```bat
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone2.bat --debug 8888
```

---

## 12. Portas Utilizadas

| Serviço | Porta | Protocolo |
|---|---|---|
| PostgreSQL | 5432 | TCP |
| JCR Storage (Tomcat) | 7080 | HTTP |
| Eureka Discovery | 8761 | HTTP |
| Zuul Gateway | 8180 | HTTP |
| JBoss 1G (HTTP) | 8080 | HTTP |
| JBoss 1G (Debug) | 8787 | JDWP |
| JBoss 1G (Admin) | 9990 | HTTP |
| JBoss 2G (HTTP) | 8081 | HTTP |
| JBoss 2G (Debug) | 8888 | JDWP |
| JBoss 2G (Admin) | 10090 | HTTP |
| RabbitMQ (opcional) | 5672 / 15672 | AMQP / HTTP |
| Front-end PJe 2.0 | 4200 | HTTP |

---

## 13. URLs de Verificação

| Serviço | URL | Esperado |
|---|---|---|
| JCR Storage | http://localhost:7080/jcr-storage-server/documents | HTTP 200 |
| Eureka | http://localhost:8761 | Dashboard Eureka |
| Gateway | http://localhost:8180 | Resposta Zuul |
| PJe 1G | http://localhost:8080/pje | Tela de login |
| PJe 2G | http://localhost:8081/pje | Tela de login |
| JavaMelody 1G | http://localhost:8080/pje/monitoring | Painel de monitoramento |
| JBoss Admin 1G | http://localhost:9990 | Console WildFly |

---

## 14. Configuração JCR Storage

### 1G — `C:\devTJPE\servicos\jcr\jcr-storage.properties`

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

### 2G — `C:\devTJPE\servicos\pje-binarios\pjebinarios-storage.properties`

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

---

## 15. Debug pela IDE (VS Code / Kiro)

A IDE já está configurada com launch configs para attach remoto:

| Configuração | Porta | Descrição |
|---|---|---|
| `JBoss EAP 7.0 1G` | 8787 | Inicia JBoss 1G e conecta debugger |
| `JBoss EAP 7.0 2G` | 8888 | Inicia JBoss 2G e conecta debugger |
| `Producao AWS 1g` | 8787 | Attach em pod de produção (via port-forward) |
| `Producao AWS 2g` | 8888 | Attach em pod de produção (via port-forward) |

Para usar: `Ctrl+Shift+D` ? Selecionar configuração ? `F5`

As tasks do VS Code fazem o deploy automático antes de iniciar o JBoss.

---

## 16. Stack Tecnológica (resumo)

| Tecnologia | Versão |
|---|---|
| Java | 1.8 (JDK 8u232) |
| Maven | 3.6.3 |
| JBoss EAP / WildFly | 7.0 / 18.0.1.Final |
| JBoss Seam | 2.2.2.Final |
| JSF (Mojarra) | 1.2_15 |
| RichFaces | 3.3.4.Final |
| Hibernate ORM | 4.3.11.Final |
| JPA | 2.0 |
| jBPM | 3.2.6.SP1 |
| PostgreSQL (driver) | 9.4.1212 |
| Keycloak | 9.0.2 |
| Apache CXF | 2.7.13 |
| RESTEasy | 3.5.1.Final |
| Flyway | 2.2.1 |
| Quartz | 1.5.2 |
| RabbitMQ Client | 4.4.2 |
| Encoding do projeto | ISO-8859-1 |

---

## 17. Encoding do Projeto

**IMPORTANTE:** O projeto inteiro usa encoding **ISO-8859-1** (Latin-1), não UTF-8.

Configure sua IDE:
- VS Code / Kiro: `"files.encoding": "iso88591"` (já configurado em `.vscode/settings.json`)
- IntelliJ: File ? Settings ? File Encodings ? Project Encoding: ISO-8859-1

---

## 18. Certificados Digitais

O arquivo `.config/cacerts` contém os certificados das Autoridades Certificadoras ICP-Brasil.

Em desenvolvimento local, copie para o JDK:
```bat
copy "C:\devTJPE\pje\.config\cacerts" "C:\devTJPE\servicos\java\jdk8u232-b09\jre\lib\security\cacerts"
```

---

## 19. Troubleshooting

| Problema | Solução |
|---|---|
| `JAVA_HOME is not set` | Setar `JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09` |
| Porta em uso | `netstat -an \| findstr <porta>` para identificar processo |
| JBoss não faz deploy | Verificar se existe `pje.war.dodeploy` em deployments |
| Erro de conexão com banco | Verificar credenciais no `standalone.xml` e se PostgreSQL roda |
| JCR não conecta | Verificar Tomcat na porta 7080 e `jcr-storage.properties` |
| Discovery/Gateway não inicia | Executar `"0.1 init.bat"` antes (configura JAVA_HOME e MVN_CMD) |
| Build falha no Maven | Verificar `settings.xml`, conectividade com Nexus CNJ/TJPE |
| OutOfMemoryError | Verificar `-Xmx` (mínimo 4G por instância) |
| Encoding quebrado | Garantir que IDE está usando ISO-8859-1 |
| JBoss inicia mas PJe não carrega | Verificar logs em `standalone\log\server.log` |

---

## 20. Resumo Passo a Passo

1. Instalar JDK 8u232 em `C:\devTJPE\servicos\java\jdk8u232-b09`
2. Instalar Maven 3.6.3 em `C:\devTJPE\servicos\maven\apache-maven-3.6.3`
3. Instalar JBoss EAP 7.0 em `C:\devTJPE\servicos\jboss-eap-7.0`
4. Criar pastas `standalone\` e `standalone2\` com seus `configuration\standalone.xml`
5. Copiar `standalone.bat` / `standalone2.bat` e seus `.conf.bat` para `bin\`
6. Instalar PostgreSQL e criar bancos `pje`, `pje-log`, `pje-bin`
7. Configurar `settings.xml` do Maven com credenciais do Nexus
8. Configurar JCR Storage (Tomcat na porta 7080 + properties)
9. Setar variáveis de ambiente (`JAVA_HOME`, `PATH`)
10. Clonar o repositório em `C:\devTJPE\pje`
11. Executar build: `mvn clean install -DskipTests`
12. Deploy: copiar WAR para `standalone\deployments\`
13. Iniciar serviços na ordem correta (PostgreSQL ? JCR ? Eureka ? Gateway ? JBoss)
14. Acessar `http://localhost:8080/pje`
