---
inclusion: auto
name: pje-stack
description: Versoes de Java, Seam, JSF, Hibernate, WildFly, bibliotecas e profiles Maven do PJe
---
# Stack Tecnológica - PJe (v2.11.1.0)

## Versões Principais

| Tecnologia | Versão | Fonte |
|---|---|---|
| Java | 1.8 (Java 8) | `pom.xml` → maven-compiler-plugin `<source>1.8</source>` |
| Maven | 3.5.4 | `.mvn/wrapper/maven-wrapper.properties` |
| JSF | 1.2 (Mojarra 1.2_15) | `pom.xml` → `jsf-api`; `web.xml` → `mojarra-1.2_15` |
| Facelets | 1.1.15 | `pom.xml` → `jsf-facelets` |
| Hibernate (ORM) | 4.3.11.Final | `pom.xml` → property `org.hibernate.version` |
| JPA Spec | 2.0 | `persistence.xml` → `<persistence version="2.0">` |
| Hibernate Validator | 5.1.3.Final | `pom.xml` → property `org.hibernate.validator.version` |
| Hibernate Search | 4.5.3.Final | `pom.xml` → property `org.hibernate.search.version` |
| PostgreSQL (driver JDBC) | 9.4.1212 | `pom.xml` → flyway plugin dependency |
| Servidor de Aplicação | WildFly 18.0.1.Final | `Dockerfile` → imagem `pje-wildfly:18.0.1.Final` |
| Servlet API | 2.5 | `pom.xml` → `servlet-api`; `web.xml` → `web-app_2.5.xsd` |
| JBoss Seam | 2.2.2.Final | `pom.xml` → property `seam.version` |
| RichFaces | 3.3.4.Final | `pom.xml` → property `richfaces.version` |
| jBPM | 3.2.6.SP1 | `pom.xml` → property `jbpm.version` |
| Apache CXF | 2.7.13 | `pom.xml` → property `org.apache.cxf.version` |
| RESTEasy | 3.5.1.Final | `pom.xml` → `resteasy-jaxrs` |
| Spring Web | 3.0.3.RELEASE | `pom.xml` → property `spring-web.version` |
| Keycloak | 9.0.2 | `pom.xml` → property `keycloak.version` |
| Lucene | 3.5.0 | `pom.xml` → property `lucene.version` |
| Apache POI | 5.2.2 | `pom.xml` → property `poi.version` |
| Apache Tika | 1.28.5 | `pom.xml` → `tika-parsers` |
| Netflix Eureka | 1.9.3 | `pom.xml` → `eureka-client` |
| Quartz | 1.5.2 | `pom.xml` → `quartz:quartz` |
| Atmosphere | 1.0.4 | `pom.xml` → property `atmosphere.version` |
| Flyway | 2.2.1 | `pom.xml` → `flyway-maven-plugin` |
| RabbitMQ Client | 4.4.2 | `pje-web/pom.xml` → `amqp-client` |
| iText | 5.5.13 | `pje-web/pom.xml` → `itextpdf` |

## Frameworks Principais

| Framework | Função |
|---|---|
| JBoss Seam 2 | Framework web principal (conversações, IoC, integração JSF) |
| JSF 1.2 + Facelets | Camada de apresentação |
| RichFaces 3.3 | Componentes UI ricos / Ajax |
| Hibernate 4.3 / JPA 2.0 | Persistência e ORM |
| jBPM 3 | Motor de workflow / BPM |
| Apache CXF | Web Services SOAP |
| RESTEasy | Web Services REST |
| Keycloak | SSO / Autenticação |
| Spring Web | Integração IoC com Seam |
| Netflix Eureka | Service Discovery (microserviços PJe 2.0) |

## Bibliotecas Principais

| Biblioteca | Função |
|---|---|
| Apache POI | Manipulação de documentos Office |
| Apache Tika | Extração de conteúdo/metadados |
| Lucene / Hibernate Search | Busca textual full-text |
| Flyway | Migração de banco de dados |
| Quartz | Agendamento de tarefas |
| Atmosphere | Push/WebSocket (mensagens em tempo real) |
| RabbitMQ | Mensageria assíncrona |
| iText / Flying Saucer | Geração de PDF |
| Jsoup (1.13.1) | Parsing HTML |
| Dozer (5.3.0) | Mapeamento de objetos (DTO) |
| JavaMelody | Monitoramento de performance |
| Javassist (3.22.0-GA) | Instrumentação de bytecode (lazy loading) |
| BouncyCastle / ICP-Brasil | Certificação digital |
| Gson (2.8.2) | Serialização JSON |
| Jackson | Serialização JSON (RESTEasy provider) |
| Commons IO (2.11.0) | Utilitários de I/O |
| Commons FileUpload (1.3) | Upload de arquivos |
| HttpClient (4.5.4) | Cliente HTTP |

## Arquitetura

- **Tipo**: Aplicação Java EE monolítica (WAR)
- **Servidor**: WildFly 18.0.1.Final
- **Banco de Dados**: PostgreSQL (dialeto customizado `PJEPostgreSQLDialect`)
- **Encoding**: ISO-8859-1
- **Módulos Maven**: `pje-comum` (entidades/modelo) + `pje-web` (WAR)
- **Workflow**: jBPM 3 (processos judiciais)
- **Integração PJe 2.0**: Eureka + RabbitMQ + REST APIs
- **Autenticação**: Keycloak (SSO) + Certificado Digital (ICP-Brasil)
- **Cache**: Configurável via profiles (EhCache, Infinispan, JBoss Cache)
- **Busca**: Hibernate Search + Lucene (índices em filesystem)
- **Migrações**: Flyway com prefixo `PJE_` e schemas `public, client, core, jt, criminal, acl`

## Estrutura do Projeto

```
pje/
├── pom.xml                  # Parent POM (dependencyManagement, properties, profiles)
├── Dockerfile               # Deploy em WildFly 18
├── .mvn/wrapper/            # Maven Wrapper 3.5.4
├── .config/
│   ├── cacerts              # Certificados confiáveis
│   └── standalone-full.xml  # Configuração WildFly
├── pje-comum/               # Módulo de entidades e modelo de domínio
│   ├── pom.xml
│   └── src/main/java/br/jus/pje/nucleo/entidades/
└── pje-web/                 # Módulo WAR (webapp)
    ├── pom.xml
    ├── src/main/java/       # DAOs, Homes (Seam), Business, WS
    ├── src/main/resources/META-INF/persistence.xml
    └── src/main/webapp/
        ├── WEB-INF/web.xml
        └── *.xhtml          # Páginas JSF/Facelets
```

## Profiles Maven Relevantes

| Profile | Função |
|---|---|
| `producao` | Desabilita SQL logging, habilita RabbitMQ obrigatório |
| `UseEhCache` | Ativa cache de segundo nível com EhCache |
| `UseCacheInfinispan` | Ativa cache com Infinispan |
| `db-storage-postgres` | Armazenamento de binários em PostgreSQL |
| `TJPE` | Ativa JavaMelody, configura Nexus TJPE |
| `CNJ` | Adiciona conectores DJE e assinador CNJ |
| `nodeusuario` | Node sem Quartz, timeout maior |
| `nodeagendamento` | Node dedicado a jobs Quartz (50 threads) |
