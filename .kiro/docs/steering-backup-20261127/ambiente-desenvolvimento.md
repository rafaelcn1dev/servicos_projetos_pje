# Preparação do Ambiente de Desenvolvimento - PJe (v2.11.1.0)

## Estrutura de Diretórios

```
C:\devTJPE\
├── pje\                              ← Código-fonte do projeto (Git)
│   ├── pje-comum\                    ← Módulo JAR (entidades, modelo)
│   ├── pje-web\                      ← Módulo WAR (aplicação web)
│   ├── .vscode\                      ← Configurações IDE (Kiro/VS Code)
│   └── .amazonq\rules\               ← Documentação arquitetural
│
└── servicos\                         ← Infraestrutura local
    ├── java\
    │   └── jdk8u232-b09\             ← JDK obrigatório (Java 8)
    ├── jboss-eap-7.0\               ← Servidor de aplicação
    │   ├── bin\
    │   │   ├── standalone.bat        ← Script de inicialização 1G
    │   │   └── standalone2.bat       ← Script de inicialização 2G
    │   ├── standalone\               ← Instância 1G (1º grau)
    │   │   ├── configuration\
    │   │   │   └── standalone-full.xml
    │   │   ├── deployments\          ← Deploy do pje.war (1G)
    │   │   └── log\
    │   └── standalone2\              ← Instância 2G (2º grau)
    │       ├── configuration\
    │       │   └── standalone-full.xml
    │       ├── deployments\          ← Deploy do pje.war (2G)
    │       └── log\
    ├── jcr\                          ← JCR Storage (binários/documentos)
    │   ├── apache-tomcat-7.0.59\     ← Tomcat para JCR Server
    │   ├── jcr-storage.properties    ← Config JCR (1G)
    │   └── repository\               ← Repositório de arquivos
    ├── pje-binarios\
    │   └── pjebinarios-storage.properties  ← Config JCR (2G)
    ├── maven\
    │   ├── apache-maven-3.6.3\       ← Maven
    │   ├── repository\               ← Repositório local Maven
    │   ├── settings.xml              ← Configuração Maven (Nexus TJPE)
    │   └── settings-security.xml     ← Credenciais criptografadas
    ├── discovery\                    ← Eureka Discovery Service
    └── gateway\                      ← Zuul Gateway Service
```

---

## Pré-requisitos

| Componente | Versão | Caminho |
|---|---|---|
| **JDK** | 8u232-b09 | `C:\devTJPE\servicos\java\jdk8u232-b09` |
| **Maven** | 3.6.3 | `C:\devTJPE\servicos\maven\apache-maven-3.6.3` |
| **JBoss EAP** | 7.0 | `C:\devTJPE\servicos\jboss-eap-7.0` |
| **Tomcat (JCR)** | 7.0.59 | `C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59` |
| **PostgreSQL** | 9.4+ | Externo (banco de dados) |
| **Git** | Qualquer | Para clonar o repositório |

---

## Portas Utilizadas

| Serviço | Porta | Descrição |
|---|---|---|
| **JBoss 1G (HTTP)** | 8080 | Aplicação PJe 1º grau |
| **JBoss 1G (Debug)** | 8787 | Remote JVM Debug 1G |
| **JBoss 1G (Management)** | 9990 | Console admin WildFly 1G |
| **JBoss 2G (HTTP)** | 8081 | Aplicação PJe 2º grau |
| **JBoss 2G (Debug)** | 8888 | Remote JVM Debug 2G |
| **JBoss 2G (Management)** | 10090 | Console admin WildFly 2G |
| **JCR Storage (Tomcat)** | 7080 | Servidor de binários/documentos |
| **Eureka Discovery** | 8761 | Service Discovery |
| **Zuul Gateway** | 8180 | API Gateway |
| **PostgreSQL** | 5432 | Banco de dados |
| **RabbitMQ** | 5672 | Mensageria (opcional em dev) |

---

## Variáveis de Ambiente Base

Executar antes de qualquer operação (ou configurar no sistema):

```bat
set PJE_HOME=C:\devTJPE\pje
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
set JRE_HOME=%JAVA_HOME%\jre
set JBOSS_HOME=C:\devTJPE\servicos\jboss-eap-7.0
set CATALINA_HOME=C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59
set MVN_HOME=C:\devTJPE\servicos\maven
set PATH=%JAVA_HOME%\bin;%MVN_HOME%\apache-maven-3.6.3\bin;%PATH%
```

---

## Build do Projeto

### Comando Maven

```bat
cd C:\devTJPE\pje
mvn clean install -DskipTests ^
    --settings C:\devTJPE\servicos\maven\settings.xml ^
    -Dsettings.security=C:\devTJPE\servicos\maven\settings-security.xml
```

### Profiles disponíveis para build

| Profile | Uso |
|---|---|
| `-P TJPE` | Ativa JavaMelody, Nexus TJPE |
| `-P producao` | Desabilita SQL logging |
| `-P UseEhCache` | Ativa cache EhCache |
| `-P nodeusuario` | Node sem Quartz |
| `-P nodeagendamento` | Node com Quartz (50 threads) |

### Artefato gerado

```
C:\devTJPE\pje\pje-web\target\pje\    ← WAR explodido (deploy no JBoss)
```

---

## Deploy no JBoss

### 1G (standalone)

Copiar ou criar link simbólico do WAR explodido:

```bat
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war.dodeploy"
```

### 2G (standalone2)

```bat
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war.dodeploy"
```

---

## Inicialização dos Serviços

### Ordem de inicialização

```
1. PostgreSQL (banco de dados)
2. JCR Storage (Tomcat - binários)
3. Eureka Discovery
4. Zuul Gateway
5. JBoss EAP 1G e/ou 2G
```

### 1. JCR Storage (Tomcat)

```bat
cd C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59\bin
catalina run
```

Acesso: `http://localhost:7080/jcr-storage-server/documents`

### 2. Eureka Discovery

```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd discovery
%MVN_CMD% exec:java
```

Acesso: `http://localhost:8761`

### 3. Zuul Gateway

```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd gateway
%MVN_CMD% exec:java
```

Acesso: `http://localhost:8180`

### 4. JBoss EAP 1G

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone.bat --debug 8787
```

Acesso: `http://localhost:8080/pje`

### 5. JBoss EAP 2G

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone2.bat --debug 8888
```

Acesso: `http://localhost:8081/pje`

---

## JVM Arguments

### 1G (standalone)

```
-server
-Xms4G
-Xmx4G
-XX:MetaspaceSize=1G
-XX:MaxMetaspaceSize=1G
-Djava.net.preferIPv4Stack=true
-Dfile.encoding=UTF-8
-Djboss.modules.system.pkgs=org.jboss.byteman
-Djboss.server.base.dir=C:\devTJPE\servicos\jboss-eap-7.0\standalone
-Djboss.home.dir=C:\devTJPE\servicos\jboss-eap-7.0
-Djboss.bind.address=0.0.0.0
-Djboss.bind.address.management=0.0.0.0
-Dorg.jboss.as.management.blocking.timeout=1200
-Dpje.producao=false
-Dbr.jus.cnj.pje.jcr-storage.configuration=C:\devTJPE\servicos\jcr\jcr-storage.properties
```

### 2G (standalone2)

```
-server
-Xms4G
-Xmx4G
-XX:MetaspaceSize=1G
-XX:MaxMetaspaceSize=1G
-Djava.net.preferIPv4Stack=true
-Dfile.encoding=UTF-8
-Djboss.modules.system.pkgs=org.jboss.byteman
-Djboss.server.base.dir=C:\devTJPE\servicos\jboss-eap-7.0\standalone2
-Djboss.home.dir=C:\devTJPE\servicos\jboss-eap-7.0
-Djboss.bind.address=0.0.0.0
-Djboss.bind.address.management=0.0.0.0
-Dorg.jboss.as.management.blocking.timeout=1200
-Dbr.jus.cnj.pje.jcr-storage.configuration=C:\devTJPE\servicos\pje-binarios\pjebinarios-storage.properties
```

---

## Variáveis de Ambiente do JBoss (por instância)

### Comuns (1G e 2G)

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
| `ENV_PJE2_CLOUD_RABBIT_EXCHANGENAME` | `pje.legacy` |
| `ENV_PJE2_CLOUD_RABBIT_QUEUENAME` | `pje.exchange` |
| `ENV_PJE2_CLOUD_RABBIT_CONNECTION_REQUIRED` | `true` |
| `ENV_PJE2_CLOUD_RABBIT_JOBS_CONSUMER` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_JOBS_PUBLISHER` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_JOB_DJE_ENABLED` | `false` |
| `ENV_PJE2_CLOUD_RABBIT_AUTORIDADES_CERTIFICADORAS_CONSUMER` | `false` |
| `ENV_PJE2_CORS_ENABLED` | `true` |
| `ENV_PJE_UPDATE_AUTORIDADES_CERTIFICADORAS_ONSTARTUP` | `false` |
| `ENV_PJE2_AUDITORIA_TIPO_PERSISTENCIA` | `DB` |
| `ENV_PJE2_CLOUD_REGISTRA_COM_IP` | `true` |
| `pje.contexto.aplicacao` | `pje` |

### Específicas 1G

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

### Específicas 2G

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

---

## Configuração JCR Storage

### 1G (`C:\devTJPE\servicos\jcr\jcr-storage.properties`)

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

### 2G (`C:\devTJPE\servicos\pje-binarios\pjebinarios-storage.properties`)

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

---

## Configuração Maven

### settings.xml

Localização: `C:\devTJPE\servicos\maven\settings.xml`

Deve conter:
- Mirror para Nexus TJPE (repositório de artefatos)
- Profile ativo com repositórios do CNJ/TJPE
- Credenciais para deploy (se necessário)

### Comando Maven com settings customizado

```bat
mvn clean install -DskipTests ^
    --settings C:\devTJPE\servicos\maven\settings.xml ^
    -Dsettings.security=C:\devTJPE\servicos\maven\settings-security.xml
```

---

## Banco de Dados

### Datasources necessários

| Datasource | JNDI | Banco | Função |
|---|---|---|---|
| `pjeDS` | `java:/pjeDS` | `pje` | Principal (processos, pessoas) |
| `pjeLogDS` | `java:/pjeLogDS` | `pje-log` | Auditoria |
| `PJE_DESCANSO_BIN_DS` | `java:/PJE_DESCANSO_BIN_DS` | `pje-bin` | Binários |
| `pjeQuartzDS` | `java:/pjeQuartzDS` | `pje` | Quartz (JTA) |
| `pjeQuartzNMDS` | `java:/pjeQuartzNMDS` | `pje` | Quartz (Non-Managed) |

### Schemas do banco `pje`

```
public   → Tabelas jBPM (workflow)
client   → Tabelas de negócio (processo, pessoa, documento)
core     → Tabelas compartilhadas (processo base, localização)
jt       → Justiça do Trabalho (sessão, voto, pauta)
criminal → Direito Criminal
acl      → Controle de acesso (usuário, papel, log)
```

### Configuração no standalone-full.xml

Os datasources são configurados em `standalone\configuration\standalone-full.xml` com variáveis de ambiente:

```xml
<!-- Exemplo de datasource -->
<xa-datasource jndi-name="java:/pjeDS" pool-name="pje_pool">
    <xa-datasource-property name="ServerName">${env.PJE_DS_DB_HOST:localhost}</xa-datasource-property>
    <xa-datasource-property name="PortNumber">${env.PJE_DS_DB_PORT:5432}</xa-datasource-property>
    <xa-datasource-property name="DatabaseName">${env.PJE_DS_DB_NAME:pje}</xa-datasource-property>
    <security>
        <user-name>${env.PJE_DS_DB_USER:postgres}</user-name>
        <password>${env.PJE_DS_DB_PASS:postgres}</password>
    </security>
</xa-datasource>
```

### Search path (obrigatório)

```sql
set search_path = client, core, jt, criminal, public, acl;
```

---

## Debug Remoto (Produção AWS)

Para debugar em produção, é necessário ter port-forward ativo via kubectl/oc:

### Producao AWS 1G

```bat
kubectl port-forward <pod-1g> 8787:8787
```

Depois conectar o debugger na porta `localhost:8787`.

### Producao AWS 2G

```bat
kubectl port-forward <pod-2g> 8888:8888
```

Depois conectar o debugger na porta `localhost:8888`.

---

## Configuração IDE (Kiro / VS Code)

Os arquivos de configuração estão em `C:\devTJPE\pje\.vscode\`:

- `launch.json` — Configurações de debug (attach remoto)
- `tasks.json` — Tasks para iniciar JBoss 1G e 2G

Para usar: `Ctrl+Shift+D` → Selecionar configuração → F5

---

## Requisitos de Hardware (Mínimo)

| Recurso | Mínimo | Recomendado |
|---|---|---|
| **RAM** | 16 GB | 32 GB |
| **CPU** | 4 cores | 8 cores |
| **Disco** | 50 GB livres | SSD 100 GB |

Justificativa: Cada instância JBoss usa 4G de heap + metaspace. Com 2 instâncias + IDE + banco + serviços auxiliares, 16GB é o mínimo absoluto.

---

## Troubleshooting

### JBoss não inicia

1. Verificar se `JAVA_HOME` aponta para `jdk8u232-b09`
2. Verificar se a porta não está em uso (`netstat -an | findstr 8080`)
3. Verificar logs em `standalone\log\server.log`
4. Verificar se o `standalone-full.xml` tem os datasources configurados

### Erro de conexão com banco

1. Verificar se PostgreSQL está rodando na porta 5432
2. Verificar credenciais no `standalone-full.xml`
3. Verificar se os bancos `pje`, `pje-log`, `pje-bin` existem
4. Verificar se os schemas foram criados (Flyway cria automaticamente)

### OutOfMemoryError

1. Aumentar `-Xmx` (mínimo 4G por instância)
2. Verificar `-XX:MaxMetaspaceSize` (mínimo 1G)
3. Monitorar via JavaMelody: `http://localhost:8080/pje/monitoring`

### Build falha no Maven

1. Verificar se `settings.xml` aponta para Nexus correto
2. Verificar conectividade com repositório de artefatos
3. Limpar repositório local: `rmdir /s /q C:\devTJPE\servicos\maven\repository\br\jus\cnj`
4. Executar com `-U` para forçar atualização de snapshots

### JCR Storage não conecta

1. Verificar se Tomcat está rodando na porta 7080
2. Verificar `jcr-storage.properties` (URL correta)
3. Acessar `http://localhost:7080/jcr-storage-server/documents` no browser

---

## Resumo de URLs de Acesso

| Serviço | URL |
|---|---|
| PJe 1G | `http://localhost:8080/pje` |
| PJe 2G | `http://localhost:8081/pje` |
| JBoss Admin 1G | `http://localhost:9990` |
| Eureka Dashboard | `http://localhost:8761` |
| Gateway | `http://localhost:8180` |
| JCR Storage | `http://localhost:7080/jcr-storage-server/documents` |
| JavaMelody 1G | `http://localhost:8080/pje/monitoring` |
| JavaMelody 2G | `http://localhost:8081/pje/monitoring` |
