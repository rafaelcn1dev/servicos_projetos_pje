---
inclusion: auto
name: pje-maven-modulos
description: Estrutura Maven pje-comum e pje-web, pacotes e dependencias
---
# Estrutura Maven - PJe (v2.11.1.0)

## Visão Geral

O PJe é um projeto Maven multi-módulo com estrutura simples de 2 módulos + parent POM.
Não utiliza EAR — o artefato final é um **WAR** deployado diretamente no WildFly.

```
pje (parent POM - pom)
├── pje-comum (JAR - biblioteca compartilhada)
└── pje-web (WAR - aplicação web)
```

## Árvore de Módulos

```
br.jus.cnj.pje:pje (parent)
│   packaging: pom
│   versão: ${revision} = 2.11.1.0
│
├── br.jus.cnj.pje:pje-comum
│   packaging: jar
│   parent: pje
│   dependências externas: pje-commons, Hibernate, Lucene, Jsoup, HttpClient
│
└── br.jus.cnj.pje:pje-web
    packaging: war
    parent: pje
    dependências internas: pje-comum
    dependências externas: Seam, JSF, RichFaces, jBPM, CXF, RESTEasy, Keycloak, etc.
```

## Dependências entre Módulos

```
pje-web ──depends──> pje-comum
pje-comum ──depends──> pje-commons (lib externa CNJ, v1.2.0)
```

- `pje-web` depende de `pje-comum` (compile scope)
- `pje-comum` depende de `pje-commons` (lib externa do CNJ)
- Não há dependência circular

## Responsabilidade de Cada Módulo

### pje (Parent POM)

| Aspecto | Detalhe |
|---|---|
| **Tipo** | POM agregador |
| **Responsabilidade** | Centralizar versões, properties, dependencyManagement, profiles, plugins |
| **Artefato** | Nenhum (apenas coordena build) |
| **Profiles** | producao, UseEhCache, UseCacheInfinispan, db-storage-postgres, TJPE, CNJ, TJRJ, nodeusuario, nodeagendamento, nodeintegracao |

### pje-comum (JAR)

| Aspecto | Detalhe |
|---|---|
| **Tipo** | Biblioteca compartilhada (JAR) |
| **Responsabilidade** | Modelo de domínio, entidades JPA, DTOs, enums, utilitários, migrações SQL |
| **Artefato** | `pje-comum-2.11.1.0.jar` |
| **Camada** | Persistência / Modelo |

**Pacotes principais:**

| Pacote | Conteúdo |
|---|---|
| `br.jus.pje.nucleo.entidades` | ~300+ entidades JPA (Processo, Pessoa, Documento, etc.) |
| `br.jus.pje.nucleo.entidades.log` | Entidades de auditoria |
| `br.jus.pje.nucleo.entidades.editor` | Entidades do editor de documentos |
| `br.jus.pje.nucleo.entidades.previdenciario` | Entidades previdenciárias |
| `br.jus.pje.nucleo.dto` | Data Transfer Objects |
| `br.jus.pje.nucleo.enums` | Enumerações do domínio |
| `br.jus.pje.nucleo.beans` | Beans auxiliares |
| `br.jus.pje.nucleo.util` | Utilitários |
| `br.jus.pje.nucleo.search` | Configurações Hibernate Search |
| `br.jus.pje.nucleo.anotacoes` | Anotações customizadas |
| `br.jus.pje.jt` | Entidades da Justiça do Trabalho |
| `br.jus.pje.je` | Entidades da Justiça Estadual |
| `br.jus.pje.mni` | Modelo Nacional de Interoperabilidade |
| `br.jus.pje.api` | Filtros de API |
| `br.jus.pje.servicos` | Interfaces de serviços |
| `br.jus.pje.ws` | Interfaces de web services |
| `br.jus.tjpe.pje` | Customizações TJPE |
| `resources/migrations/` | 94 diretórios de migrações Flyway (v1.7.0.0 até v2.11.2.1) |

### pje-web (WAR)

| Aspecto | Detalhe |
|---|---|
| **Tipo** | Aplicação Web (WAR) |
| **Responsabilidade** | UI, lógica de negócio, DAOs, BPM, integrações, web services, REST APIs |
| **Artefato** | `pje.war` |
| **Camada** | Apresentação + Negócio + Integração (monolito) |

**Pacotes principais:**

| Pacote | Camada | Conteúdo |
|---|---|---|
| `br.com.infox.ibpm` | BPM/Workflow | Actions, Homes (Seam), jBPM integration, queries |
| `br.com.infox.core` | Infraestrutura | Classes base, DAOs genéricos |
| `br.com.infox.action` | Apresentação | Actions JSF |
| `br.com.infox.bpm` | Workflow | Motor BPM customizado |
| `br.com.infox.editor` | Negócio | Editor de documentos jurídicos |
| `br.com.infox.security` | Segurança | Autenticação, autorização |
| `br.com.infox.listener` | Infraestrutura | Hibernate event listeners |
| `br.com.infox.seam` | Infraestrutura | Extensões do Seam |
| `br.com.infox.jsf` | Apresentação | Componentes JSF customizados |
| `br.com.infox.filter` | Infraestrutura | Servlet filters |
| `br.com.infox.timer` | Batch/Jobs | Agendamentos Quartz |
| `br.com.infox.pje` | Negócio | Lógica PJe específica |
| `br.jus.cnj.pje.business` | Negócio | DAOs, DTOs, Services |
| `br.jus.cnj.pje.webservice` | Integração | REST/SOAP APIs, Eureka |
| `br.jus.cnj.pje.intercomunicacao` | Integração | MNI (v2.2.2 e v2.2.3) |
| `br.jus.cnj.pje.integracao.pje2` | Integração | Filtros PJe 2.0 (CORS, REST, SOAP) |
| `br.jus.cnj.pje.amqp` | Mensageria | RabbitMQ consumers/publishers |
| `br.jus.cnj.pje.criminal` | Negócio | Módulo criminal |
| `br.jus.cnj.pje.distribuicao` | Negócio | Distribuição de processos |
| `br.jus.cnj.pje.indexer` | Infraestrutura | Indexação full-text |
| `br.jus.cnj.pje.security` | Segurança | SSO/Keycloak |
| `br.jus.cnj.pje.auditoria` | Negócio | Auditoria |
| `br.jus.cnj.pje.remessa` | Negócio | Remessa de processos |
| `br.jus.cnj.mandadoprisao` | Negócio | BNMP (mandados de prisão) |
| `br.jus.cnj.intercomunicacao` | Integração | Intercomunicação CNJ |
| `br.jus.tjpe` | Customização | Código específico TJPE |
| `br.jus.csjt` | Customização | Código específico CSJT |
| `br.org.oab` | Integração | Integração OAB |
| `br.gov.cjf` | Integração | Integração CJF |

**Frontend (webapp):**

| Diretório | Conteúdo |
|---|---|
| `webapp/*.xhtml` | ~180+ módulos de tela (cada pasta = um CRUD/funcionalidade) |
| `webapp/Processo/` | Telas de processo judicial |
| `webapp/Pessoa*/` | Cadastro de pessoas (advogado, servidor, magistrado, etc.) |
| `webapp/SessaoJulgamento/` | Sessões de julgamento |
| `webapp/Fluxo/` | Gerenciamento de fluxos BPM |
| `webapp/Editor/` | Editor de documentos |
| `webapp/ng/` | Componentes Angular (legado) |
| `webapp/ng2/` | Componentes Angular 2+ |
| `webapp/js/` | JavaScript puro |
| `webapp/stylesheet/` | CSS |
| `webapp/img/` | Imagens |
| `webapp/WEB-INF/` | Configurações (web.xml, faces-config, taglibs) |

## Classificação dos Módulos

### Backend (Servidor)

| Módulo | Subcamada |
|---|---|
| `pje-comum` | Modelo/Persistência |
| `pje-web` (pacotes `business`, `core`, `ibpm`) | Lógica de Negócio |
| `pje-web` (pacotes `timer`, `bpm`) | Batch/Jobs |

### Frontend (UI)

| Módulo | Tecnologia |
|---|---|
| `pje-web/webapp/*.xhtml` | JSF 1.2 + Facelets + RichFaces 3.3 |
| `pje-web/webapp/ng/` | AngularJS (legado) |
| `pje-web/webapp/ng2/` | Angular 2+ (parcial) |

### Integrações

| Módulo/Pacote | Sistema Externo |
|---|---|
| `intercomunicacao` | MNI - Modelo Nacional de Interoperabilidade (SOAP) |
| `webservice` | APIs REST/SOAP expostas |
| `amqp` | RabbitMQ (mensageria com PJe 2.0) |
| `integracao.pje2` | PJe 2.0 (microserviços) |
| `PjeEurekaRegister` | Netflix Eureka (service discovery) |
| `br.org.oab` | OAB (consulta advogados) |
| `br.gov.cjf` | CJF (Justiça Federal) |
| `br.jus.cnj.mandadoprisao` | BNMP (mandados de prisão) |
| `conector-ect` | Correios (ECT) |
| `SSOFilter/Keycloak` | SSO via Keycloak |

### Bibliotecas Compartilhadas

| Artefato | Origem | Função |
|---|---|---|
| `pje-commons` (1.2.0) | CNJ | Utilitários compartilhados entre projetos PJe |
| `pje-interfaces` (3.0.1_TJPE.4) | CNJ/TJPE | Interfaces de serviço |
| `cnj-interop` (2.2.2.1 / 2.2.3) | CNJ | Intercomunicação processual |
| `consulta-pje` (1.9) | CNJ | Consulta processual |
| `icpbr-util` (1.1.0) | CNJ | Certificação digital ICP-Brasil |
| `pje-db-storage` (1.2.3) | CNJ | Armazenamento de binários em DB |
| `pje-jcr-storage` (1.3.2) | CNJ | Armazenamento JCR |
| `replicacaonacional` (1.0.1) | CNJ | Replicação nacional de dados |
| `jbpmgraph` (1.0.0) | Infox | Visualização de grafos jBPM |

## Dependências Críticas

### Dependências que Impactam Todo o Sistema

| Dependência | Versão | Impacto | Risco |
|---|---|---|---|
| **JBoss Seam** | 2.2.2.Final | Framework base de toda a aplicação | EOL, sem atualizações |
| **Hibernate** | 4.3.11.Final | Toda persistência | Versão antiga, sem suporte |
| **JSF 1.2** | 1.2 | Toda UI server-side | Spec obsoleta |
| **RichFaces** | 3.3.4.Final | Componentes Ajax | Projeto descontinuado |
| **jBPM 3** | 3.2.6.SP1 | Todo workflow processual | Versão muito antiga |
| **WildFly** | 18.0.1.Final | Runtime da aplicação | Sem suporte LTS |
| **Java** | 1.8 | Compilação e runtime | Suporte estendido até 2030 |

### Dependências de Integração Críticas

| Dependência | Versão | Integra com |
|---|---|---|
| `cnj-interop` | 2.2.2.1 / 2.2.3 | Outros tribunais (MNI) |
| `eureka-client` | 1.9.3 | PJe 2.0 (microserviços) |
| `amqp-client` | 4.4.2 | RabbitMQ (PJe 2.0) |
| `keycloak-*` | 9.0.2 | SSO centralizado |
| `conector-ect` | 1.0.3 | Correios |

### Dependências de Segurança

| Dependência | Versão | Função |
|---|---|---|
| `keycloak-core` | 9.0.2 | Autenticação SSO |
| `keycloak-servlet-filter-adapter` | 9.0.2 | Filtro de autenticação |
| `icpbr-util` | 1.1.0 | Validação de certificados digitais |
| `jbcrypt` | 0.3m | Hash de senhas |

## Fluxo de Build

```
mvn clean install
    │
    ├── [1] pje-comum
    │       compile → antrun (bytecode instrumentation) → test → package (JAR)
    │
    └── [2] pje-web
            compile → antrun (bytecode instrumentation) → test → package (WAR)
                                                                    │
                                                                    └── inclui pje-comum.jar no WEB-INF/lib
```

## Observações Importantes

1. **Não é EAR**: Apesar de ser Java EE, o deploy é um WAR simples no WildFly
2. **Monolito com camadas misturadas**: `pje-web` concentra apresentação, negócio e integração no mesmo módulo
3. **Bytecode instrumentation**: Ambos os módulos usam Javassist para lazy loading de entidades
4. **Migrações no módulo comum**: As 94 versões de migração SQL ficam em `pje-comum/src/main/resources/migrations/`
5. **Multi-tribunal**: O código suporta TJPE, TJRJ, CNJ, CSJT, CJF via profiles e pacotes específicos
6. **Transição para PJe 2.0**: Há integração com microserviços (Eureka + RabbitMQ) indicando migração gradual
7. **Frontend híbrido**: JSF/RichFaces (legado) + Angular (parcial, em `ng/` e `ng2/`)
8. **Encoding misto**: Parent POM usa ISO-8859-1, pje-comum usa UTF-8
