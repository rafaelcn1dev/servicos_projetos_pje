# Guia de Configuração do Ambiente - PJe

Este documento descreve como preparar o ambiente de desenvolvimento do PJe do zero, incluindo onde colocar cada componente e como configurá-lo.

---

## 1. Estrutura de Diretórios

Crie a seguinte estrutura em `C:\devTJPE\`:

```
C:\devTJPE\
├── pje\                          ← Código-fonte (git clone)
└── servicos\                     ← Todos os serviços ficam aqui
```

---

## 2. Java (JDK 8u232-b09)

Descompacte o JDK na pasta:

```
C:\devTJPE\servicos\java\jdk8u232-b09\
```

Verifique que existe `C:\devTJPE\servicos\java\jdk8u232-b09\bin\java.exe`.

---

## 3. Maven

Descompacte o Maven 3.6.3 na pasta:

```
C:\devTJPE\servicos\maven\apache-maven-3.6.3\
```

Coloque também na pasta `C:\devTJPE\servicos\maven\`:

| Arquivo | Descrição |
|---|---|
| `settings.xml` | Configuração com mirror para Nexus TJPE |
| `settings-security.xml` | Credenciais criptografadas do Nexus |

Crie a pasta para cache local:

```
C:\devTJPE\servicos\maven\repository\
```

---

## 4. JBoss EAP 7.0

Descompacte o JBoss EAP 7.0 na pasta:

```
C:\devTJPE\servicos\jboss-eap-7.0\
```

### 4.1. Pasta `bin\` — Scripts de inicialização

Coloque na pasta `C:\devTJPE\servicos\jboss-eap-7.0\bin\`:

| Arquivo | Função |
|---|---|
| `standalone.bat` | Script de inicialização da instância **1G** (1º Grau) |
| `standalone.conf.bat` | Configuração JVM do 1G (memória, debug porta 8787, JCR) |
| `standalone2.bat` | Script de inicialização da instância **2G** (2º Grau) |
| `standalone2.conf.bat` | Configuração JVM do 2G (memória, debug porta 8888, JCR) |

**Diferenças chave entre os scripts:**

| Aspecto | `standalone.bat` (1G) | `standalone2.bat` (2G) |
|---|---|---|
| Base dir | `standalone\` | `standalone2\` |
| Conf file | `standalone.conf.bat` | `standalone2.conf.bat` |
| Debug port | 8787 | 8888 |
| HTTP port | 8080 (definido no standalone-full.xml) | 8081 (definido no standalone-full.xml) |
| JCR property | `jcr-storage.properties` | `pjebinarios-storage.properties` |

### 4.2. Pasta `standalone\` — Instância 1G (1º Grau)

Crie/verifique a estrutura:

```
C:\devTJPE\servicos\jboss-eap-7.0\standalone\
├── configuration\
│   └── standalone-full.xml     ← Configuração com datasources do 1G
├── deployments\                ← WAR do PJe será colocado aqui
└── log\                        ← Logs gerados automaticamente
```

No `standalone-full.xml` do 1G, configure os datasources apontando para os bancos do **1º Grau**:

```xml
<!-- Datasource principal -->
<xa-datasource-property name="ServerName">${env.PJE_DS_DB_HOST:localhost}</xa-datasource-property>
<xa-datasource-property name="PortNumber">${env.PJE_DS_DB_PORT:5432}</xa-datasource-property>
<xa-datasource-property name="DatabaseName">${env.PJE_DS_DB_NAME:pje}</xa-datasource-property>
<security>
    <user-name>${env.PJE_DS_DB_USER:postgres}</user-name>
    <password>${env.PJE_DS_DB_PASS:postgres}</password>
</security>
```

Os datasources necessários são:

| Pool | JNDI | Banco |
|---|---|---|
| `pje_pool` | `java:/pjeDS` | pje (1G) |
| `pje_log_pool` | `java:/pjeLogDS` | pje-log |
| `pje_bin_pool` | `java:/PJE_DESCANSO_BIN_DS` | pje-bin |
| `pjeQuartzDS` | `java:/pjeQuartzDS` | pje (1G) |
| `pjeQuartzNMDS` | `java:/pjeQuartzNMDS` | pje (1G) |

Todos os datasources devem ter o `new-connection-sql`:
```xml
<new-connection-sql>set search_path=client,core,jt,criminal,public,acl</new-connection-sql>
```

### 4.3. Pasta `standalone2\` — Instância 2G (2º Grau)

Crie/verifique a estrutura:

```
C:\devTJPE\servicos\jboss-eap-7.0\standalone2\
├── configuration\
│   └── standalone-full.xml     ← Configuração com datasources do 2G
├── deployments\                ← WAR do PJe será colocado aqui
└── log\
```

No `standalone-full.xml` do 2G, configure os datasources apontando para os bancos do **2º Grau** (pode ser o mesmo servidor PostgreSQL, mas bancos diferentes ou iguais dependendo do ambiente).

**Importante:** O `standalone-full.xml` do 2G deve ter as portas HTTP e Management diferentes do 1G:

```xml
<!-- Socket binding no standalone-full.xml do 2G -->
<socket-binding name="http" port="${jboss.http.port:8081}"/>
<socket-binding name="management-http" port="${jboss.management.http.port:10090}"/>
```

---

## 5. JCR Storage (Tomcat)

Descompacte o Tomcat 7.0.59 com o JCR Storage Server na pasta:

```
C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59\
```

Crie o arquivo de configuração `C:\devTJPE\servicos\jcr\jcr-storage.properties`:

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

Crie também `C:\devTJPE\servicos\pje-binarios\pjebinarios-storage.properties` (usado pelo 2G):

```properties
jcr.username=admin
jcr.password=admin
jcr.url=http\://localhost\:7080/jcr-storage-server/documents
jcr.hostMaxConn=100
jcr.chunkSize=1048576
```

**Nota:** O Tomcat do JCR deve estar configurado para rodar na porta **7080** (verificar `server.xml` do Tomcat).

---

## 6. Discovery (Eureka)

Descompacte o projeto Discovery na pasta:

```
C:\devTJPE\servicos\discovery\
```

É um projeto Maven com `application.yml` configurado para rodar o Eureka na porta **8761**.

---

## 7. Gateway (Zuul)

Descompacte o projeto Gateway na pasta:

```
C:\devTJPE\servicos\gateway\
```

É um projeto Maven com `application.properties` configurado para rodar o Zuul na porta **8180**, conectando ao Eureka em `http://localhost:8761/eureka`.

---

## 8. Clonar o Código-Fonte

```bat
cd C:\devTJPE
git clone <url-do-repositorio-pje> pje
```

---

## 9. Build do Projeto

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
set PATH=%JAVA_HOME%\bin;%PATH%

cd C:\devTJPE\pje
C:\devTJPE\servicos\maven\apache-maven-3.6.3\bin\mvn clean install -DskipTests ^
    --settings C:\devTJPE\servicos\maven\settings.xml ^
    -Dsettings.security=C:\devTJPE\servicos\maven\settings-security.xml
```

Artefato gerado: `C:\devTJPE\pje\pje-web\target\pje\` (WAR explodido)

---

## 10. Deploy

### 1G:

```bat
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone\deployments\pje.war.dodeploy"
```

### 2G:

```bat
xcopy /E /Y "C:\devTJPE\pje\pje-web\target\pje" "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war\"
echo. > "C:\devTJPE\servicos\jboss-eap-7.0\standalone2\deployments\pje.war.dodeploy"
```

---

## 11. Inicializar os Serviços

### Ordem obrigatória:

```
1. PostgreSQL
2. JCR (Tomcat)
3. Eureka (Discovery)
4. Zuul (Gateway)
5. JBoss 1G e/ou 2G
```

### Opção A: Tudo de uma vez (Windows Terminal)

Execute o script:
```bat
C:\devTJPE\servicos\Inicializar serviços Discovery, Gateway e JCR.bat
```

Ele abre abas no Windows Terminal para JCR, Discovery, Gateway e Front-end.

### Opção B: Manualmente, um por um

**JCR:**
```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
cd C:\devTJPE\servicos\jcr\apache-tomcat-7.0.59\bin
catalina.bat run
```

**Discovery:**
```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd discovery
%MVN_CMD% exec:java
```

**Gateway:**
```bat
cd C:\devTJPE\servicos
call "0.1 init.bat"
cd gateway
%MVN_CMD% exec:java
```

**JBoss 1G:**
```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone.bat --debug 8787
```

**JBoss 2G:**
```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
C:\devTJPE\servicos\jboss-eap-7.0\bin\standalone2.bat --debug 8888
```

---

## 12. Verificar se Tudo Está Funcionando

| Serviço | URL | Esperado |
|---|---|---|
| JCR | http://localhost:7080/jcr-storage-server/documents | Resposta HTTP 200 |
| Eureka | http://localhost:8761 | Dashboard do Eureka |
| Gateway | http://localhost:8180 | Resposta do Zuul |
| PJe 1G | http://localhost:8080/pje | Tela de login |
| PJe 2G | http://localhost:8081/pje | Tela de login |

---

## 13. Resumo dos Portas

| Serviço | Porta |
|---|---|
| PostgreSQL | 5432 |
| JCR (Tomcat) | 7080 |
| Eureka Discovery | 8761 |
| Zuul Gateway | 8180 |
| JBoss 1G (HTTP) | 8080 |
| JBoss 1G (Debug) | 8787 |
| JBoss 1G (Admin) | 9990 |
| JBoss 2G (HTTP) | 8081 |
| JBoss 2G (Debug) | 8888 |
| JBoss 2G (Admin) | 10090 |
| RabbitMQ (opcional) | 5672 / 15672 |

---

## 14. Banco de Dados (PostgreSQL)

Crie 3 bancos:

```sql
CREATE DATABASE pje;
CREATE DATABASE "pje-log";
CREATE DATABASE "pje-bin";
```

Os schemas (`client`, `core`, `jt`, `criminal`, `public`, `acl`) são criados automaticamente pelo Flyway no primeiro deploy do JBoss.

---

## 15. Troubleshooting

| Problema | Solução |
|---|---|
| `JAVA_HOME is not set` | Setar `JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09` antes de executar |
| Porta em uso | `netstat -an \| findstr <porta>` para identificar o processo |
| JBoss não faz deploy | Verificar se existe `pje.war.dodeploy` na pasta deployments |
| Erro de conexão com banco | Verificar credenciais no `standalone-full.xml` e se PostgreSQL está rodando |
| JCR não conecta | Verificar se Tomcat está na porta 7080 e se `jcr-storage.properties` está correto |
| Discovery/Gateway não inicia | Executar `"0.1 init.bat"` antes (seta JAVA_HOME e MVN_CMD) |
| Build falha | Verificar `settings.xml`, conectividade com Nexus TJPE |
| OutOfMemoryError | Verificar `-Xmx` no `standalone.conf.bat` (mínimo 2G, recomendado 4G) |
