---
inclusion: manual
---
# Guia do Ambiente Local PJe (consolidado)

Substitui GUIA-INICIO-RAPIDO, GUIA-CONFIGURACAO-AMBIENTE e ambiente-desenvolvimento (originais em `.kiro/docs/steering-backup-20261127/`).

## Software e diretorios (C:\devTJPE)
| Item | Versao | Caminho |
|---|---|---|
| JDK | 8u232-b09 (obrigatorio Java 8) | `servicos\java\jdk8u232-b09` |
| Maven | 3.6.3 (wrapper 3.5.4) | `servicos\maven\apache-maven-3.6.3` (+ `settings.xml`, `settings-security.xml`, `repository\`) |
| JBoss EAP | 7.0 (prod: WildFly 18) | `servicos\jboss-eap-7.0` (instancias `standalone` = 1G, `standalone2` = 2G) |
| JCR (Tomcat) | 7.0.59 | `servicos\jcr\apache-tomcat-7.0.59` |
| Eureka / Zuul | - | `servicos\discovery`, `servicos\gateway` |
| PostgreSQL | 9.4+ | externo, bancos `pje`, `pje-log`, `pje-bin` |
| RabbitMQ | opcional | 5672 |

Hardware minimo: 16 GB RAM (cada JBoss usa 4 GB heap + 1 GB metaspace), 4 cores, 50 GB livres.
Workspace de trabalho: apenas `c:\dev\pje` (ver `escopo-workspace`).

## Portas
| Servico | Porta |
|---|---|
| PostgreSQL | 5432 |
| JCR | 7080 |
| Eureka | 8761 |
| Gateway Zuul | 8180 |
| JBoss 1G HTTP / debug / admin | 8080 / 8787 / 9990 |
| JBoss 2G HTTP / debug / admin | 8081 / 8888 / 10090 |
| Front PJe 2.0 | 4200 |

## Ordem de inicializacao
PostgreSQL -> JCR (`catalina.bat run`) -> Eureka -> Gateway (via `0.1 init.bat` + `mvn exec:java`) -> JBoss 1G (`bin\standalone.bat`) e/ou 2G (`bin\standalone2.bat`).
Verificacao: `http://localhost:7080/jcr-storage-server/documents`, `:8761`, `:8180`, `:8080/pje`, `:8081/pje`.

## Diferencas 1G x 2G
| | 1G | 2G |
|---|---|---|
| base dir | `standalone` | `standalone2` |
| JCR properties | `servicos\jcr\jcr-storage.properties` | `servicos\pje-binarios\pjebinarios-storage.properties` |
| `ENV_PJE2_CLOUD_APP_NAME` | `pje-tjpe-legacy-1g` | `pje-tjpe-legacy-2g` |
| Eureka non-secure port | 8080 | 8081 |
| `-Dpje.producao=false` | sim | nao definido |

JAVA_OPTS comuns: `-server -Xms4G -Xmx4G -XX:MetaspaceSize=1G -XX:MaxMetaspaceSize=1G -Dfile.encoding=UTF-8 -Djava.net.preferIPv4Stack=true -Djboss.bind.address=0.0.0.0 -Dorg.jboss.as.management.blocking.timeout=1200` + base dir, logging e JCR da instancia + `-agentlib:jdwp=transport=dt_socket,address=<8787|8888>,server=y,suspend=n`.
JCR (ambos): `jcr.username=admin`, `jcr.url=http\://localhost\:7080/jcr-storage-server/documents`, `jcr.hostMaxConn=100`, `jcr.chunkSize=1048576` (senha: ver arquivo de properties).

## Variaveis de ambiente do JBoss (dev)
Comuns: `ENV_SSO_AUTHENTICATION_ENABLED=false`, `ENV_SSO_AUTHORIZATION_ENABLED=false`, `ENV_PJE2_CLOUD_REGISTRAR=true`, `ENV_PJE2_CORS_ENABLED=true`, `ENV_PJE2_CLOUD_RABBIT_{HOST,PORT,USERNAME,PASSWORD,VIRTUALHOST}` (localhost/5672/guest/guest//), `..._PUBLISH_MESSAGES=false`, `..._CONNECTION_REQUIRED=true`, `..._JOBS_CONSUMER=false`, `..._JOBS_PUBLISHER=false`, `ENV_PJE_UPDATE_AUTORIDADES_CERTIFICADORAS_ONSTARTUP=false`, `ENV_PJE2_AUDITORIA_TIPO_PERSISTENCIA=DB`, `pje.contexto.aplicacao=pje`.
Por instancia: `ENV_EUREKA_CLIENT_HOSTNAME`, `ENV_EUREKA_CLIENT_NONSECURE_PORT`, `ENV_EUREKA_SERVER_URL=http://<host>:8761/eureka`, `ENV_PJE2_CLIENTE_URL=http://<host>:4200`, `ENV_PJE2_CLOUD_URL_GATEWAY=http://<host>:8180`.

## Banco
Bancos: `pje`, `pje-log`, `pje-bin`. Schemas (criados pelo Flyway): `public` (jBPM), `client`, `core`, `jt`, `criminal`, `acl`.
Datasources: `java:/pjeDS`, `java:/pjeLogDS`, `java:/PJE_DESCANSO_BIN_DS`, `java:/pjeQuartzDS`, `java:/pjeQuartzNMDS`, todos com `set search_path=client,core,jt,criminal,public,acl`.
Variaveis: `PJE_DS_DB_{HOST,PORT,NAME,USER,PASS}` (e `PJE_LOG_DS_*`, `PJE_BIN_DS_*`), defaults localhost/5432/postgres.

## Build e deploy
```
mvn clean install -DskipTests --settings C:\devTJPE\servicos\maven\settings.xml -Dsettings.security=C:\devTJPE\servicos\maven\settings-security.xml
```
Rodar da raiz. Mirror Nexus CNJ exige credenciais (`NEXUS_USERNAME`/`NEXUS_PASSWORD`). Profiles: `TJPE`, `producao`, `UseEhCache`, `nodeusuario`, `nodeagendamento`. Artefato: `pje-web\target\pje\`.
Deploy explodido: copiar `pje-web\target\pje\` para `<instancia>\deployments\pje.war\` e criar `pje.war.dodeploy`. Antes, remover `pje.war.*` antigos.
Encoding do projeto: ISO-8859-1. Certificados ICP-Brasil: `.config\cacerts` (copiar para `jre\lib\security\cacerts` do JDK em dev).

## Troubleshooting
| Problema | Acao |
|---|---|
| JAVA_HOME nao definido | apontar para `jdk8u232-b09` |
| Porta em uso | `netstat -an \| findstr <porta>` |
| Sem deploy | existe `pje.war.dodeploy`? ver `log\server.log` |
| Erro de banco | credenciais no `standalone.xml`, PostgreSQL ativo, bancos criados |
| JCR nao conecta | Tomcat em 7080, URL no properties |
| OutOfMemory | `-Xmx` minimo 4G, metaspace 1G |
| Build falha | `settings.xml`, Nexus, `-U` para forcar atualizacao |
| Acentos quebrados | IDE em ISO-8859-1 |
