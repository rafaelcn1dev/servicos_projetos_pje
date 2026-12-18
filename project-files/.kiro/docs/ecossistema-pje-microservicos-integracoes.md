# Ecossistema do PJe: Legado, Discovery, Gateway, Microserviços e Integrações

Documento de consulta e treinamento para novos desenvolvedores do PJe (TJPE).

Origem das informações: leitura do código do repositório `c:\dev\pje` (módulos `pje-comum` e `pje-web`) em uma sessão de análise. Os microserviços citados têm repositórios próprios, que não foram lidos. O que se afirma sobre o lado do serviço é dedução a partir do cliente no legado. A seção 25 lista o que não foi verificado.

---

## Índice

1. Visão geral e vocabulário
2. O que é o pje-legacy
3. Discovery (Eureka)
4. Gateway (gateway-service)
5. Como Discovery e Gateway trabalham juntos
6. Padrão de cliente REST no legado
7. Mapa do ecossistema
8. Serviço Criminal
9. PSE: Plataforma Socioeducativa (sedu-api)
10. BNMP
11. Domicílio Eletrônico e Comunicação Processual
12. Previdenciário e PrevJud (INSS)
13. PJeDocs
14. Autoridades Certificadoras
15. Sinapses
16. Corporativo, Redis e Repositório
17. Microserviço de Sessão de Julgamento
18. RabbitMQ (mensageria e jobs distribuídos)
19. SSO (Keycloak) e segurança das rotas REST
20. Storage de documentos (JCR e alternativas)
21. API REST exposta pelo legado
22. Health checks
23. Referência de configuração
24. Pontos de atenção e riscos
25. O que não foi verificado
26. Glossário
27. Fluxos para diagramar (resumo)

---

## 1. Visão geral e vocabulário

O PJe do TJPE é um sistema monolítico (Java 8, JBoss Seam 2.2.2, JSF 1.2 + RichFaces 3.3, Hibernate 4.3, PostgreSQL, WildFly 18, jBPM 3.2.6). Ao redor dele existe uma arquitetura nova, a do PJe 2.0 / PDPJ, feita de microserviços, frontend Angular e infraestrutura de nuvem (Eureka, gateway, RabbitMQ, Keycloak, Redis).

O monolítico recebeu o nome de `pje-legacy` dentro dessa arquitetura. Ele continua sendo o centro: guarda o processo judicial, os fluxos (jBPM), a distribuição e o banco principal. Os microserviços resolvem partes específicas (criminal, socioeducativo, domicílio eletrônico, previdenciário etc.).

Módulos Maven do repositório:

| Módulo | Conteúdo |
|---|---|
| `pje-comum` | Entidades JPA, DTOs compartilhados, migrations SQL |
| `pje-web` | WAR `pje`: telas JSF, Homes, Managers, Services, DAOs, clientes REST, controllers REST, jobs |

Camadas do legado, em resumo: XHTML/JSF, depois Home (conversação) ou Action (evento), depois Service/Manager, depois DAO, depois EntityManager. O flush é manual.

| Termo | Significado curto |
|---|---|
| Legado / pje-legacy | O PJe monolítico deste repositório |
| pje2-web | Frontend Angular novo, que consome a API REST do legado |
| Discovery / Eureka | Catálogo de serviços (quem está no ar e onde) |
| Gateway | Porta de entrada única para os microserviços |
| Microserviço | Aplicação separada, com banco e repositório próprios |
| PDPJ | Plataforma Digital do Poder Judiciário (CNJ) |
| MNI | Modelo Nacional de Interoperabilidade (SOAP e REST de intercomunicação) |
| CloudEvent | Envelope JSON das mensagens publicadas no RabbitMQ |
| SSO | Login único (Keycloak) |
| JCR | Java Content Repository, onde ficam os arquivos dos documentos |

---

## 2. O que é o pje-legacy

`pje-legacy` é o nome do PJe monolítico deste repositório quando visto como um serviço da arquitetura nova. O sufixo "legacy" separa o sistema JSF/Seam dos microserviços e do frontend Angular.

Onde o nome aparece no código:

| Local | Uso |
|---|---|
| `eureka-client.properties` | `eureka.name=pje-legacy` e `eureka.vipAddress=pje-legacy` (nome com que o legado se registra no Eureka) |
| `pom.xml` raiz | propriedade `pje2.cloud.appName=pje-legacy` |
| `README.md` | imagem Docker `pje2/pje-legacy`; usuário e senha do RabbitMQ `pje-legacy` |
| Controllers REST | prefixo `/pje-legacy/api/v1/...` (URL real: `/seam/resource/rest/pje-legacy/api/v1/...`) |
| `web.xml` | filtros CORS, Keycloak e RestFilter em `/seam/resource/rest/pje-legacy/*` |
| Routing keys do RabbitMQ | formato `<órgão>.<grau>.pje-legacy.<Entidade>.<Verbo>`, por exemplo `403.2.pje-legacy.ProcessoParte.POST` |
| Health check | `/pje/seam/resource/rest/pje-legacy/status/health` |
| Headers e cookies | `X-pje-legacy-app`, `X-pje-legacy-context-path`, cookie `<APPNAME>-StickySessionRule` |
| Intercomunicação (MNI) | `/pje-legacy/api/v1/servico-intercomunicacao-2.2.2` e `...-2.2.3` |

Os outros serviços e o frontend chamam o legado por esse nome.

---

## 3. Discovery (Eureka)

### 3.1 Para que serve

É um catálogo de serviços sempre atualizado. Cada aplicação do ecossistema, ao subir, avisa o catálogo com nome e endereço. Quando precisa de outra aplicação, ela pergunta ao catálogo onde ela está. Se uma aplicação sai do ar, ela é retirada da lista.

Analogia para iniciantes: é a lista de moradores de um prédio comercial. As empresas mudam de sala, novas chegam, outras saem. A lista é atualizada por elas mesmas.

### 3.2 Como o legado participa

Classe central: `br.jus.cnj.pje.webservice.PjeEurekaRegister` (componente Seam `pjeEurekaRegister`, escopo APPLICATION, `@Startup`).

Ao subir (`@Create init()`):

1. Verifica `ConfiguracaoIntegracaoCloud.isRegistrarServiceDiscovery()` (variável `ENV_PJE2_CLOUD_REGISTRAR` ou propriedade `pje2.cloud.registrar`). Se for falso, não registra.
2. Gera um `instanceId` com `CloudEventUtil.generateInstanceId()`.
3. Cria o `DiscoveryClient` (Netflix Eureka client 1.9.3) apontando para o servidor Eureka (`eureka.serviceUrl.default`, padrão `http://localhost:8761/eureka/`).
4. Marca a instância como `STARTING` e depois `UP`.

Ao encerrar (`@Destroy`), chama `shutdown()` do cliente e a instância sai do catálogo.

### 3.3 Registro do legado no catálogo

O legado também é descoberto pelos outros. Dados registrados em `eureka-client.properties`:

| Propriedade | Valor |
|---|---|
| `eureka.name` e `eureka.vipAddress` | `pje-legacy` |
| `eureka.port` | `${eureka.port}` (padrão 8080) |
| `eureka.healthCheckUrlPath` | `/pje/seam/resource/rest/pje-legacy/status/health` |
| `eureka.statusPageUrlPath` | mesmo caminho |
| `eureka.registration.enabled` | `true` |
| `eureka.shouldUseDns` | `${eureka.shouldUseDns}` (padrão false) |
| Timeouts de conexão e leitura | 360 segundos |

Os arquivos `integracao.properties` e `eureka-client.properties` são carregados por `PropertiesUtil` (`br.jus.pje.nucleo.util`), junto com `documentoUrl.properties`.

### 3.4 Sticky session

O cookie `<APPNAME>-StickySessionRule` leva o `instanceId` do Eureka. O balanceador usa esse valor para manter o usuário na mesma instância do legado. O `SanidadeHome` monta esse cookie na tela de sanidade, e o `BaseRestClient` o envia nas chamadas REST.

---

## 4. Gateway (gateway-service)

### 4.1 Para que serve

É a porta de entrada para os microserviços. O legado não conhece o endereço de cada serviço, só o do gateway. O gateway olha o início do caminho (`/criminal`, `/sedu-api`, `/previdenciario-api` etc.) e encaminha para o serviço certo.

Analogia: é a recepção do prédio. O visitante diz com quem quer falar, e a recepção encaminha.

### 4.2 Como o legado obtém a URL do gateway

Método: `PjeEurekaRegister.getUrlGatewayService(Boolean secure)`.

1. Se `ConfiguracaoIntegracaoCloud.getUrlPje2Gateway()` estiver preenchida (variável `ENV_PJE2_CLOUD_URL_GATEWAY` ou propriedade `pje2.cloud.urlGateway`), usa essa URL fixa. É o caso do ambiente local do README (`http://localhost:8180`).
2. Se estiver vazia, pergunta ao Eureka pela próxima instância do serviço `gateway-service` (`getNextServerFromEureka`) e usa o `homePageUrl`. Isso dá descoberta automática e balanceamento entre instâncias do gateway.
3. Se o Eureka não encontrar instância, registra o erro "Nenhuma instancia encontrada para: gateway-service" e retorna `null`.

### 4.3 Quem usa o gateway no legado

| Classe | Uso |
|---|---|
| `BaseRestClient` | base dos clientes de criminal, autoridades certificadoras e outros |
| `GenericRestClient` | base genérica; `getGatewayPath()` |
| `PjeApiClient` | cliente REST genérico das APIs do PJe; devolve `PjeResponse<T>` |
| `CriminalRestClient` | gateway + `/criminal/` (cliente antigo) |
| `SocioeducativoBaseRestClient` | base dos clientes do PSE |
| `PjeEurekaRegister.getURLDomicilioEletronico` e `getURLComunicacaoProcessual` | gateway + nome do serviço + recurso |
| `GatewayHealthIndicator`, `CriminalHealthIndicator` | health checks |
| `PjeUtil.getPjeUrlGatewayService()` | exposição para telas |

---

## 5. Como Discovery e Gateway trabalham juntos

Exemplo: o servidor abre a tela de dossiê previdenciário de um processo.

1. O legado precisa do serviço previdenciário.
2. Pergunta ao Eureka: "onde está o `gateway-service`?". Resposta, por exemplo, `http://10.1.2.3:8180`.
3. Envia o pedido ao gateway: `.../previdenciario-api/api/v1/dossiePrevidenciario/...`.
4. O gateway olha o prefixo `previdenciario-api` e encaminha ao serviço certo.
5. A resposta volta pelo mesmo caminho.

Vantagens:

- O legado conhece um endereço só.
- Se existirem várias cópias do gateway, o Eureka distribui os pedidos.
- Se um serviço muda de máquina, ninguém precisa reconfigurar o legado.

```mermaid
flowchart LR
    L[PJe legado - pje-legacy] -- registra-se --> E[Eureka :8761]
    L -- "onde esta o gateway-service?" --> E
    E -- endereco do gateway --> L
    L -- "/criminal, /sedu-api, /previdenciario-api..." --> G[gateway-service]
    G --> C[criminal]
    G --> P[sedu-api / PSE]
    G --> V[previdenciario-api]
    G --> D[Dominio Eletronico e Comunicacao Processual]
    G --> A[autoridades-certificadoras]
```

O que o gateway faz por dentro (rotas, filtros, discovery dos serviços) não está neste repositório. O que se sabe vem do lado do cliente.

---

## 6. Padrão de cliente REST no legado

### 6.1 BaseRestClient (`br.jus.cnj.pje.webservice.client`)

Componente Seam de escopo EVENT, genérico no tipo da entidade (`BaseRestClient<E>`). Usado por criminal, autoridades certificadoras, PJeDocs e vários cadastros.

- `getGatewayPath()` devolve a URL do gateway (via `PjeEurekaRegister`).
- Cada subclasse declara `getServicePath()`, `getSearchPath()`, `isBasicAuth()`, `getServiceUsername()` e `getServicePassword()`.
- O `Client` JAX-RS (RESTEasy) é criado em `@Create` e fechado em `@Destroy`. O método `ensureClient()` recria o client se estiver fechado (evita "RESTEASY004510: Client is closed" quando o componente é reutilizado em outra requisição).
- Registra `AuthenticationRestFilter`, que acrescenta o header `X-pje-pre-auth-token` (gerado por `SecurityTokenControler.gerarChaveAcessoGenerica(idUsuarioLocalizacaoAtual)`), só se houver sessão e localização atual.

CRUD genérico herdado:

| Método | Chamada |
|---|---|
| `getResources()` | `GET servicePath` |
| `getResourceById(id)` | `GET servicePath/{id}` |
| `createResource(dto)` | `POST servicePath` |
| `updateResource(dto)` | `PUT servicePath` |
| `deleteResource(id)` e `inactivateResource(id)` | `DELETE servicePath/{id}` |
| `searchResources(page, size, exemplo)` | `POST servicePath/pesquisar?page&size`, com o DTO de exemplo no corpo |
| `countResources()` | `GET servicePath/count` (ou `POST` com exemplo) |

### 6.2 Autenticação padrão (`getInvocationDefaults`)

- Se existir `KeycloakSecurityContext` na sessão (chave `Constantes.SSO_CONTEXT_NAME`), envia `Authorization: Bearer <token do usuário>`.
- Senão, envia `Authorization: Basic base64(login do usuário logado : getServicePassword())`. O usuário do Basic é o login do usuário logado. Só a senha vem da configuração do serviço.
- Sempre envia `X-pje-legacy-app`, `X-pje-legacy-context-path`, o cookie `JSESSIONID` e o cookie `<APP>-StickySessionRule`.

### 6.3 Tratamento de erro

Quando o status não é 200, o cliente lê `PjeErrorDetail` e lança `PJeRestException`, `PJeException` ou `PJeRuntimeException`, conforme o método. Alguns métodos que usam `invocationBuilder.get(GenericType)` deixam a `WebApplicationException` subir sem tratamento.

### 6.4 Outras bases de cliente

| Base | Onde | Diferença |
|---|---|---|
| `SocioeducativoBaseRestClient` | PSE | monta `gateway + servicePath + path`; Bearer com token Keycloak de serviço (`client_credentials`) |
| `InssRestClient` (estende `GenericRestClient`) | Previdenciário | gera token SSO a cada chamada; header `X-PDPJ-CPF-USUARIO-OPERADOR` |
| `BnmpRestClient` | BNMP | token estático do BNMP |
| `PjeApiClient` | geral | consulta APIs do PJe pelo gateway e devolve `PjeResponse<T>` |
| `RestUtil` (`br.jus.cnj.pje.webservice.util`) | Domicílio | chamadas HTTP com RestAssured e log de falhas em `tb_integracao_log` |

---

## 7. Mapa do ecossistema

### 7.1 Aplicações

| Aplicação | Função |
|---|---|
| PJe legado (`pje-legacy`) | Sistema principal: processo, telas JSF, fluxos, MNI, banco principal |
| pje2-web | Frontend Angular novo; consome `/pje-legacy/api/v1` |
| PJe Office / assinador | Assina documentos digitalmente no computador do usuário (dependência `pje2-cnj-conector-assinador`) |

### 7.2 Infraestrutura

| Componente | Função |
|---|---|
| Eureka | Catálogo de serviços (porta padrão 8761) |
| `gateway-service` | Porta de entrada e roteamento |
| Keycloak | SSO e tokens |
| RabbitMQ | Mensageria entre legado e serviços; jobs distribuídos |
| Redis | Cache e contadores (`PjeRedisClient`) |
| JCR / Storage | Armazenamento dos arquivos dos documentos |
| Repositório (`repositorio.url`) | Serviço que entrega arquivos por redirecionamento |

### 7.3 Serviços chamados pelo legado

| Serviço | Caminho | Passa pelo gateway? |
|---|---|---|
| Criminal | `/criminal/...` | Sim |
| PSE | `/sedu-api/...` | Sim |
| Previdenciário | `/previdenciario-api/...` | Sim |
| Intimação INSS (PrevJud) | `/prevjud-intimacao-judicial/...` | Sim |
| Autoridades certificadoras | `/autoridades-certificadoras/api/v1` | Sim |
| Domicílio Eletrônico | nome vindo do parâmetro `pdpj:integracao:DomicilioEletronico:serviceName` | Sim |
| Comunicação Processual | nome vindo do parâmetro `...:ComunicacaoProcessual:serviceName` | Sim |
| Sessão de julgamento | RabbitMQ + REST do legado | Mensageria |
| PJeDocs | `/pjedocs-api/` | Não (URL `ENV_PJE_DOCS_URL`) |
| BNMP | URL `ENV_BNMP_API_URL` | Não |
| Sinapses | URL `ENV_SINAPSES_URL` | Não |
| Repositório | URL `repositorio.url` | Não |
| Corporativo (CNJ) | cliente `CorporativoClient` (serviceId `corporativo-proxy`) | Não confirmado |

### 7.4 Serviços externos

BNMP, Sinapses, Receita Federal e CJF (consulta de CPF e CNPJ), OAB (consulta de advogados), Correios (CEP), LibreOffice Online via WOPI (edição de documentos no navegador) e conversor de PDF (`ENV_URL_CONVERSOR_PDF`).

### 7.5 Visão geral em diagrama

```mermaid
flowchart TB
    subgraph Cliente
      W[pje2-web Angular]
      O[PJe Office assinador]
    end
    subgraph Nucleo
      L[PJe legado pje-legacy]
      DB[(PostgreSQL)]
      ST[JCR / Storage]
    end
    subgraph Infra
      E[Eureka]
      G[gateway-service]
      K[Keycloak]
      R[RabbitMQ]
      RD[Redis]
    end
    subgraph Microservicos
      CR[criminal]
      PS[sedu-api PSE]
      PV[previdenciario-api]
      PI[prevjud-intimacao]
      DE[Domicilio / Comunicacao Processual]
      AC[autoridades-certificadoras]
      MS[Sessao de julgamento]
    end
    subgraph Externos
      BN[BNMP]
      SI[Sinapses]
      PD[PJeDocs]
    end
    W --> L
    O --> L
    L --> DB
    L --> ST
    L --> E
    L --> G
    G --> CR & PS & PV & PI & DE & AC
    L <--> R
    R <--> MS
    L --> K
    L --> RD
    L --> BN & SI & PD
```

---

## 8. Serviço Criminal

### 8.1 O que é

Guarda os dados criminais do processo em uma base própria. O legado envia e consulta. Cobre o processo criminal, as informações criminais por parte, os procedimentos de origem (inquérito, delegacia) e cadastros de apoio.

### 8.2 Cliente principal: `ProcessoCriminalRestClient`

Seam name `processoCriminalRestClient`, DTO `ProcessoCriminalDTO`, `servicePath` `/criminal/api/v2/processos`.

| Método | Rota |
|---|---|
| `createResource` e `save` | `POST /criminal/api/v2/processos` |
| `updateResource` | `PUT /criminal/api/v2/processos` |
| `getResourceByProcesso(npu)` | `GET /criminal/api/v2/processos/numero/{npu}` |
| `inserirInformacoesCriminaisAoProcessoCriminal` | `POST /criminal/processos/{id}/informacoes-criminais` (rota v1; retorna lista de ids) |
| `recuperarInformacaoCriminal(npu)` | `GET /criminal/eventosCriminais/processos/{npu}` (404 vira lista vazia) |
| `consultaNumeroProcessoProcedimentoOrigem` | `POST /criminal/api/v2/processos/pesquisar/procedimentoOrigem/` |

DTOs (em `pje-comum/.../br/jus/pje/nucleo/dto`):

- `ProcessoCriminalDTO`: id, nrProcesso, dtLocalFato, dsLocalFato, dsLongitude, dsLatitude, cep, município, bairro, logradouro, número, complemento, pjeOrigem, classeJudicial (`ClasseJudicialCriminalDTO`), tipoProcesso (`CRI` ou `INF`) e lista de `ProcessoProcedimentoOrigemDTO`.
- `InformacaoCriminalDTO`: id, conteúdo (`ConteudoInformacaoCriminalBean`) e parte (`ParteDTO`).
- `ProcessoProcedimentoOrigemDTO`: id, processo, órgão de procedimento originário, tipo de procedimento, tipo de origem, data de instauração, número, ano, data de lavratura, ativo, retombamento/redistribuição, processo retombado, nrProtocoloPolicia e uf.

### 8.3 Demais clientes (cadastros)

| Cliente | Rota base | Uso |
|---|---|---|
| `TipoEventoCriminalRestClient` | `/criminal/api/v2/tipos-eventos-criminais` | tipos de evento criminal (id, codTipoIc, descrição, ativo, exigeTipificacaoDelito, codigoTribunal, tipoProcesso) |
| `TipoEventoCriminalRestClientV1` | `/criminal/tiposEventoCriminal` | rota legada |
| `TipoEventoCriminalMovimentoRestClient` | `/criminal/tiposEventoCriminalMovimento` | vínculo entre movimento do PJe e tipo de evento criminal (`GET .../evento/{codMovimento}`) |
| `UnidadePrisionalRestClient` | `/criminal/unidadesPrisionais` | unidades prisionais |
| `TipoOrigemRestClient` | `/criminal/tiposOrigem` (e `/count`) | tipos de origem do procedimento |
| `TipoProcedimentoOrigemRestClient` | `/criminal/tiposProcedimentoOrigem` | tipos de procedimento |
| `OrgaoProcedimentoOriginarioRestClient` | `/criminal/orgaosProcedimentoOriginario` | delegacias e órgãos |
| `ProcessoProcedimentoOrigemRestClient` | `/criminal/processosProcedimentosOrigem` | procedimentos de origem do processo |
| `NormaRestClient` e `TipoNormaRestClient` | `/criminal/normas`, `/criminal/tiposNorma` | normas |
| `DispositivoRestClient` e `TipoDispositivoRestClient` | `/criminal/dispositivos`, `/criminal/tiposDispositivos` | dispositivos legais |
| `MedidaSocioeducativaRestClient` | `/criminal/api/v2/medidas-socioeducativas` | medidas |
| `MotivoRetornoEvasaoRestClient` | `/criminal/api/v2/motivos-retorno-evasao` | motivos de retorno de evasão |
| `MotivoExtincaoMedidaSocioeducativaRestClient` | `/criminal/api/v2/motivos-extincao-medida-socioeducativa` | motivos de extinção |
| `TipoRecursoRestClient` | `/criminal/tiposRecurso` | tipos de recurso |
| `UsuarioAutenticadoRestClient` | `/criminal/api/v2/usuario-autenticado/` | teste de autenticação |
| `CriminalRestClient` | `/criminal/...` | cliente antigo, sem autenticação nem headers; não achei uso fora do pacote |

### 8.4 Autenticação

Herda do `BaseRestClient`: Bearer SSO do usuário ou Basic com o login do usuário e a senha de `ConfiguracaoIntegracaoCloud.PJE2_CRIMINAL_PASSWORD` (parâmetro `pje2.criminal.password`, variável `ENV_PJE2_CRIMINAL_PASSWORD`).

### 8.5 Quem chama e quando

| Chamador | Quando |
|---|---|
| `ProcessoTrfHome.criarProcessoCriminal` | na distribuição de processo de classe criminal ou infracional |
| `ProcessoLocalFatoAction` | retificação e aba "Local do fato" |
| `ProcessoProcedimentoOrigemAction` | aba "Procedimento de origem" (CRUD) |
| `ProcessoCriminalAction` | tela criminal |
| `ConsultaProcessualAction` | pesquisa por procedimento de origem (órgão, protocolo de polícia) |
| `IntercomunicacaoService` (v223) `consultarDadosCriminal` | consulta MNI: injeta dados criminais no retorno, no campo `any` |
| `CriminalMigrador` | migração de dados |
| `SanidadeHome` | testes de conectividade com e sem autenticação |
| `DadosCriminaisClasseJudicialAction` | busca tipos de evento por tipo de processo; define o evento criminal inicial da classe |

### 8.6 Fluxo de distribuição de processo criminal

1. O usuário preenche as abas (Local do fato, Procedimento de origem, Informações criminais). Os dados ficam em rascunho local: `ProcessoRascunho` (JSON do `ProcessoCriminalDTO`) e `InformacaoCriminalRascunho`.
2. Ao distribuir, `criarProcessoCriminal` lê o rascunho. Se o rascunho não existir, `verificaAbasObrigatorias` falha com a mensagem de quais abas preencher.
3. Define o tipo (`CRI` ou `INF`), o número do processo e `pjeOrigem=appName`, e monta `ClasseJudicialCriminalDTO` com os flags `exigeDadosFato` e `exigeDadosProcedimentoOrigem`.
4. Valida (`verificarProcessoCriminalDTO`): local do fato e procedimento de origem são obrigatórios; a data do fato não pode ser futura.
5. `POST` do processo (`createResource`).
6. Monta as `InformacaoCriminalDTO` dos rascunhos. Se a classe exige evento criminal inicial e nenhum foi preenchido, falha.
7. `POST` das informações criminais.
8. Em desmembramento, o novo processo recebe `id=null`, o novo número e um novo rascunho.
9. Na remessa para outro grau (`protocolarProcessoDuranteARemessa`), o método retorna sem fazer nada.
10. `PjeRestClientException` vira `PJeRuntimeException` com a mensagem detalhada. Outras exceções viram `PJeBusinessException` com o prefixo "Erro ao distribuir processo criminal".

### 8.7 Fluxo de retificação ("Local do fato")

- Se o processo ainda não existe na nuvem criminal (falha anterior no protocolo), cria, grava cópia no rascunho e cria as informações criminais iniciais por parte.
- Se já existe, faz `PUT`, atualiza o rascunho e garante as informações criminais.
- As partes do polo passivo são atualizadas por RabbitMQ (`ProcessoParteCloudEvent` com verbo `PATCH`).

```mermaid
sequenceDiagram
    participant U as Usuario
    participant L as PJe legado
    participant DB as Rascunho local
    participant C as Servico criminal
    U->>L: preenche abas (local do fato, procedimento, informacoes)
    L->>DB: grava ProcessoRascunho e InformacaoCriminalRascunho
    U->>L: distribui o processo
    L->>DB: le rascunho
    L->>L: valida abas e data do fato
    L->>C: POST /criminal/api/v2/processos
    L->>C: POST /criminal/processos/{id}/informacoes-criminais
    C-->>L: ids criados
```

### 8.8 Telas administrativas

`TipoEventoCriminalAction`, `NormaAction`, `DispositivoAction`, `UnidadePrisionalAction` e semelhantes usam `EntityRestDataModel` para paginar a listagem pelo serviço. O vínculo entre movimento e evento criminal é cadastrado em `Evento/listView.xhtml`.

### 8.9 Direção inversa

`InformacaoCriminalRestController` (`@Path("pje-legacy/informacoes-criminais")`) serve os rascunhos de informação criminal e as incidências penais para o serviço criminal.

### 8.10 Health

`CriminalHealthIndicator`: `GET {gateway}/criminal/actuator/health`, sem autenticação. HTTP 200 vira UP.

---

## 9. PSE: Plataforma Socioeducativa (`sedu-api`)

### 9.1 O que é

Sistema do processo socioeducativo (Justiça da Infância e Juventude): apura ato infracional de adolescente e executa a medida socioeducativa. Tem um serviço (`sedu-api`) e um front web (PSE) embutido por iframe nas telas do PJe.

O legado só usa o PSE se `ENV_PSE_ENABLED` (ou `pse.enabled`) for verdadeiro e o health do serviço estiver UP.

### 9.2 Fases do processo

| Fase | Agrupamento | Classe |
|---|---|---|
| Conhecimento / apuração | `PS1` | `1464` |
| Execução | `PS2` | `1465` |

O processo de execução aponta para o de apuração (processo de referência). Se não existir, o PJe orienta: "Outras Ações >> Retificar >> aba Dados Iniciais". Os agrupamentos são tratados por `SocioeducativoAgrupamentoClasseJudicialManager`, e o enum `TipoProcessoEnum` distingue o tipo.

### 9.3 Infraestrutura PSE (`br.jus.cnj.pse.core`)

- `SocioeducativoBaseRestClient`: escopo EVENT; `getGatewayPath()` via Eureka; `getInvocationBuilder(path, query)`; se `isAuthenticated()`, envia `Bearer` com `SocioeducativoKeycloak.getInstance().getAccessToken()`.
- `SocioeducativoKeycloak`: singleton com `client_credentials`, usando `ENV_PSE_SSO_AUTHSERVER_URL`, `ENV_PSE_SSO_REALM`, `ENV_PSE_SSO_CLIENT_ID` e `ENV_PSE_SSO_CLIENT_SECRET`. É autenticação de serviço, não do usuário.
- `ConfiguracaoPSE`: cada propriedade tem duas fontes (parâmetro `ENV_PSE_*` e propriedade `pse.*`). Inclui `ENV_PSE_ENABLED`, `ENV_PSE_WEB_CLIENT_URL` (URL do front nos iframes), `ENV_PSE_CLOUD_RABBIT_GUIAS_CONSUMER`, `ENV_PSE_CLOUD_RABBIT_EXCHANGENAME`, `ENV_PSE_CLOUD_RABBIT_ROUTINGKEY_ATUALIZAR_ADOLESCENTE_PRODUCER` e as filas `pse.anexarGuias` e `pse.termoChaveAcesso`.
- Exceções: `PseException`, `PseRestException`, `PseRestNotFoundException`.
- Envelope de resposta: `SeduApiRespostaDTO<T>` com `mensagemUsuario`, `mensagemDesenvolvedor`, `categoria`, `dataHora`, `erros` e `dados`. Variantes: String, Boolean, Void e `PageDTO`. Se `categoria` for `ERRO`, os managers lançam `PseRestException`.

### 9.4 Health

`SocioeducativoActuatorRestClient`: `GET /sedu-api/actuator/health/custom`, sem autenticação. UP só se HTTP 200 e JSON `status` igual a "up" (sem diferenciar maiúsculas). Exposto por `SocioeducativoManager.isStatusSocioeducativoApiUp()`, usado como guarda em `ProcessoTrfHome`, `ProtocolarDocumentoBean`, `RecuperarAcoesMenuPorIdProcessoService` e em todas as Actions de guia (que mostram a mensagem de plataforma fora do ar).

### 9.5 Clientes REST e rotas (relativas ao gateway)

| Cliente | Base | Rotas |
|---|---|---|
| `SocioeducativoAdolescenteRestClient` | `/sedu-api/api/v1/adolescentes` | `POST /` cadastrar; `PUT /` editar; `GET /cpf/{cpf}`; `GET /rg?numeroRg&uf`; `GET /verificar-similaridade?primeiroNome&sobrenome&sexoBiologico&dataNascimento&nomeMae&nomePai&cpf&rg&ufRg` |
| `SocioeducativoTribunalUsuarioRestClient` | `/sedu-api/api/v1/tribunais/usuarios` | `POST /verificar-ou-cadastrar` |
| `SocioeducativoTribunalJurisdicaoRestClient` | `/sedu-api/api/v1/tribunais` | `GET /tr/{tr}`; `GET /{sigla}/sistemas/{appName}`; `GET /{idTribunal}/jurisdicoes`; `POST /{idTribunal}/jurisdicoes`; `GET /{idTribunal}/orgaos`; `POST /{idTribunal}/jurisdicoes/{idJurisdicao}/orgaos`. Único com `isAuthenticated()` confirmado como `true` (o do processo também retorna `true`) |
| `SocioeducativoProcessoRestClient` | `/sedu-api/api/v1/processos` | `POST /` salvar; `PUT /` atualizar; `GET /numero-processo/{n}`; `GET /fase-conhecimento/numero-processo/{n}`; `POST /fase-conhecimento/adolescentes` (adicionar adolescente); `DELETE` na mesma rota (remover); `GET /valida-inconsistencia/numero-processo/{n}/classe-judicial/{cod}`; `PATCH /{numeroProcesso}` (situação); `PUT /adolescentes`; `GET /{n}/adolescentes/{idPessoa}`. `isAuthenticated()` retorna `true` |
| `SocioeducativoGuiaRestClient` | `/sedu-api/api/v1/guias` | `GET /?identificadorAdolescente&tipoGuia=DEFINITIVA,PROVISORIA,UNIFICADORA&situacaoGuia=ATIVO&situacaoProcesso=ATIVO` (guias unificáveis); `GET /?identificadorAdolescente&numeroProcessoApuracao&sort=id,desc&size=1` (última guia); `GET /provisoria-definitiva/processos/apuracao/{n}/existe-adolescente-sem-guia` |
| `SocioeducativoGuiaRascunhoRestClient` | `/sedu-api/api/v1/guias/rascunhos` | `POST /` (retorna String usada como parâmetro do iframe) |
| `SocioeducativoInternacaoProvisoriaRestClient` | `/sedu-api/api/v1/internacao-provisoria` | `GET /{numeroProcesso}/existe-guia` |
| `SocioeducativoCumprimentoMedidaRestClient` | `/sedu-api/api/v1/cumprimentos-medida` | `GET /processo-execucao/{n}` |
| `SocioeducativoReavaliacaoMedidaRascunhoRestClient` | `/sedu-api/api/v1/cumprimentos-medida/reavaliacao-medida/rascunhos` | `POST /` |
| `SocioeducativoNotificacaoRestClient` | `/sedu-api/api/v1/notificacoes` | `POST /pia/adolescente-sem-pia`; `POST /pia/pendente-de-analise`; `POST /pia/relatorio/pendente-de-analise` |

Detalhe: o nome Seam do cliente de notificação é `socioeducativoNotificaoRestClient` (sem o "c"). Quem injeta por nome precisa usar essa grafia.

DTOs importantes: `CadastrarAdolescenteDTO`, `EditarAdolescenteDTO`, `CadastrarProcessoDTO` (numeroProcesso, idOrgao, appNameSistemaTribunal, idProcessoSistemaExterno, tipoProcesso, numeroProcessoReferencia, dados de magistrado e serventuário, identificadores dos adolescentes, isProtocolar), `AtualizarProcessoDTO`, `AtualizarSituacaoProcessoDTO`, `ProcessoAdolescenteDTO`, `CadastrarGuiaRascunhoDTO` (números de apuração e execução, magistrados, tipoGuia, data do trânsito em julgado, documentos para instruir a guia, atos infracionais, guias a unificar, adolescentes, tipo de processo e do processo de referência), `CadastrarReavaliacaoMedidaRascunhoDTO`, `CadastrarNotificacaoPiaDTO`, `DadosCadastrarCumprimentoMedidaDTO`.

### 9.6 Managers, Actions e telas

Managers (`@Scope(EVENT)`, nomes `socioeducativoXxxManager`): `SocioeducativoManager` (fachada: health, `isPSEEnabled`, magistrados, processo de referência), `SocioeducativoProcessoManager`, `SocioeducativoAdolescenteManager`, `SocioeducativoTribunalUsuarioManager`, `SocioeducativoTribunalJurisdicaoManager`, `SocioeducativoGuiaDefinitivaManager`, `...GuiaProvisoriaManager`, `...GuiaInternacaoProvisoriaManager`, `...GuiaUnificadoraManager`, `...AtoInfracionalManager`, `...DocumentoInstruirGuiaManager`, `SocioeducativoCumprimentoMedidaManager`, `SocioeducativoNotificacaoManager`.

Actions: `SocioeducativoGerarAnexarGuiaDefinitivaAction`, as versões provisória e de internação provisória, `SocioeducativoGuiaUnificadoraAction`, `SocioeducativoCumprimentoMedidaAction`, `SocioeducativoAtualizaCumprimentoMedidaAction`, `SocioeducativoReavaliacaoMedidaAction`, `SocioeducativoHistoricoSuspensaoProcessoAction`, `SocioeducativoUnificarAdolescentesComSimilaridadeAction`, `SocioeducativoPesquisarAdolescenteJovemAction`, `SocioeducativoEstabelecimentoAction`, `SocioeducativoRelatorioOcupacaoAdolescenteAction`.

Telas (todas embutem o front PSE por `<iframe src="#{pseWebClientUrl}/integration/...">`):

- `WEB-INF/xhtml/include/cumprimentoMedida.xhtml` (`/integration/cumprimento-medida`)
- `Processo/Fluxo/prepararGuiaDefinitiva.xhtml`, `prepararGuiaProvisoria.xhtml`, `prepararGuiaInternacaoProvisoria.xhtml`
- `Processo/ConsultaProcesso/Detalhe/listAutosDigitais.xhtml` (abas de guia provisória, definitiva, unificadora, internação provisória, histórico, reavaliação, visualizar cumprimento, histórico de suspensão e unificar adolescentes)
- `PSE/pesquisarAdolescenteJovem.xhtml`, `PSE/estabelecimentoSocioeducativo.xhtml`, `PSE/relatorioOcupacaoAdolescentes.xhtml`

Ganchos fora do pacote PSE:

- `ProcessoTrfHome`: cadastro do processo de referência e validação de mudança de classe.
- `ProcessoParteHome`: filtra adolescentes ativos.
- `PessoaFisicaHome`: publica atualização do adolescente.
- `TramitacaoProcessualImpl`.
- `ProtocolarDocumentoBean.socioeducativoEmitirNotificacaoPIAPorTipoDocumento`: envia notificação de PIA quando o PSE está ativo, a API está UP e o processo está em execução.
- `RecuperarAcoesMenuPorIdProcessoService`: decide quais ações PSE aparecem no menu dos autos.

### 9.7 Fluxo: criar guia definitiva

1. A tela `prepararGuiaDefinitiva.xhtml` chama `prepararDadosDaGeracaoGuiaDefinitiva()`.
2. A Action verifica se o PSE está no ar. Se não, mostra a mensagem.
3. Se for fase de execução: exige processo de referência, cadastra ou atualiza o processo de referência (apuração), busca o processo e cadastra ou atualiza o de execução, e atualiza a situação.
4. Se for fase de conhecimento: cadastra o processo de apuração e atualiza a situação.
5. `SocioeducativoGuiaDefinitivaManager.carregarDadosCadastrarGuiaDefinitiva` monta o `CadastrarGuiaRascunhoDTO` (atos infracionais, magistrados do órgão julgador, `TipoGuiaEnum.DEFINITIVA`, documentos juntados, data de trânsito em julgado, dados dos adolescentes e tipos de processo).
6. Envia `POST /sedu-api/api/v1/guias/rascunhos`. Se `categoria == ERRO`, lança `PseRestException`. Senão devolve `dados` (String).
7. Esse valor vira parâmetro do iframe `.../integration/guias/guia-definitiva<json>`. O usuário finaliza a guia no front PSE.
8. O PSE gera o PDF e publica mensagem no RabbitMQ (routing `pse.anexarGuias`).
9. `AnexarGuiasConsumer` (`@Startup`, ativo só se `isRabbitGuiasConsumer`) recebe, chama `AnexarGuiaManager.anexarGuiaNosAutosDoProcessoViaAmqp`, localiza o processo (apuração e/ou execução) e junta a guia assinada nos autos (tipo de documento por `TipoDocumentoGuiaEnum`).
10. O termo de chave de acesso segue o mesmo padrão em `AnexarTermoChaveAcessoConsumer`.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant L as PJe legado
    participant S as sedu-api (PSE)
    participant F as Front PSE (iframe)
    participant R as RabbitMQ
    U->>L: abre tarefa "preparar guia definitiva"
    L->>S: health custom (via gateway)
    L->>S: cadastra/atualiza processos (apuracao e execucao)
    L->>S: POST /guias/rascunhos
    S-->>L: identificador do rascunho
    L->>F: iframe com identificador
    U->>F: finaliza a guia
    S->>R: publica mensagem (pse.anexarGuias)
    R->>L: AnexarGuiasConsumer
    L->>L: junta a guia assinada aos autos
```

### 9.8 Fluxo: cumprimento de medida

1. `cumprimentoMedida.xhtml` lê `getJsonDadosCumprimentoMedida()`.
2. A Action confirma que o PSE está no ar, que há ao menos um assunto (a medida socioeducativa) e que há adolescente ativo no polo passivo.
3. Monta `DadosCadastrarCumprimentoMedidaDTO` (codigoUf, appName, idProcesso, número do processo de referência, códigos das medidas e identificador do adolescente) e serializa com Jackson.
4. O JSON vai ao iframe `.../integration/cumprimento-medida<json>`.
5. A consulta de cumprimento existente é `GET /cumprimentos-medida/processo-execucao/{n}`.
6. A reavaliação (`SocioeducativoReavaliacaoMedidaAction`) salva rascunho em `POST .../reavaliacao-medida/rascunhos` e abre `.../integration/cumprimento-medida/reavaliacao-medida`.

### 9.9 Fluxo: edição de adolescente (assíncrono)

`EditarAdolescenteProducer.atualizarAdolescenteViaAmqp(PessoaFisica)` publica `EditarAdolescenteCloudEvent` no exchange `ENV_PSE_CLOUD_RABBIT_EXCHANGENAME`, com a routing key configurada.

### 9.10 Autenticação do front PSE

O front PSE recebe os dados por JSON na URL do iframe. Como o usuário final se autentica no front não aparece nesses arquivos e não foi verificado.

---

## 10. BNMP (Banco Nacional de Medidas Penais)

Sistema do CNJ com mandados de prisão e de internação, alvarás de soltura, guias de recolhimento e internação etc. É externo e não usa o gateway.

### 10.1 Configuração

Variáveis `ENV_BNMP_*` (cada uma com fallback em propriedade `bnmp.*`): `ENV_BNMP_API_URL`, `ENV_BNMP_WEB_URL`, `ENV_BNMP_API_CREDENTIALS_TOKEN`, `ENV_BNMP_API_CREDENTIALS_USERNAME`, `..._PASSWORD`, `..._CLIENT_ID` e `..._CODIGO_ORGAO`.

Parâmetros de de-para: `pdpj:integracao:bnmp:dePara:tipoDocumento` (peças), `pdpj:integracao:bnmp:dePara:tipoDocumento:evento` (eventos) e `pdpj:integracao:bnmp:tiposDeDocumentosSigilosos`.

### 10.2 Uso 1: peças pendentes de assinatura

- Cliente: `PecaMinBnmpRestClient` (`pecaMinBnmpRestClient`, estende `BnmpRestClient`). Constantes `EM_ELABORACAO = 1` e `AGUARDANDO_ASSINATURA = 4`.
- `obterPecasPorOrgaoEStatus(codigoOj, status)`: `POST` paginado (size 50) em `pecas/light-filter`, com um `PecaMinDTO` de filtro (status e `orgaoExpeditor.id` igual ao código corporativo do órgão julgador).
- `obterPecasPendentesDeAssinatura(processo)`: resolve o código corporativo (pela localização, colegiado atual ou órgão atual) e filtra as peças cujo `numeroPeca` começa com o número do processo sem máscara.
- `downloadPeca(url)`: `POST` com Bearer e User-Agent `PJe-TJPE`. O firewall do BNMP bloqueia com 403 o User-Agent padrão do Apache HttpClient. Devolve arquivo temporário.
- Se faltar token ou URL, lança `PJeException` citando o parâmetro.
- API v1 versus v2: se a URL termina em `/v2/api` (PDPJ), o `servicePath` é vazio. Senão é `bnmpservice/api`.
- Chamador: `ProcessoJudicialService.criarFluxoAssinaturaPecaBNMP`, que lista as peças pendentes e abre um fluxo jBPM por peça, se ainda não existir fluxo com a variável `ID_PECA_BNMP-<id>`. Grava `pje:fluxo:url:bnmp:peca:idPeca` e `...:rji`.

### 10.3 Uso 2: webhook de peça expedida

`WebhookBnmpService` (`br.jus.pdpj.notificacao.service`), `POST /bnmp/documento`, recebido da PDPJ (`WebhookWrapperMessage`).

1. Valida a requisição e marca `PJEHolder.setWebhookAction(true)`.
2. Monta o `DocumentoBNMPMinDTO`. Se o modelo de evento for `EventoCriado`, usa `EventoDTO`; senão usa `PecaDTO`.
3. Se a peça está pendente de assinatura (status 4), recusa com "Peça pendente de assinatura!".
4. Localiza o processo por NPU (deve haver exatamente um).
5. Recusa se o processo bloqueia petição ou está em outra instância.
6. Mapeia o tipo pelo parâmetro de de-para. Se não estiver mapeado, erro.
7. Gera a minuta, baixa o PDF com `downloadPeca`, preenche número e sigilo (sigiloso se o sigilo da peça for maior que 1 ou se o tipo estiver na lista de sigilosos por padrão), grava o binário, junta aos autos e lança o movimento de juntada.
8. Se o tipo de documento tem fluxo, dispara o fluxo com as variáveis `pje:fluxo:bnmp:*` (idProcessoDocumento, idTipoProcessoDocumento, idPeca, tipoPeca, numeroPeca, modeloEvento, magistrado).
9. Registra sucesso ou falha da notificação. Erro de negócio responde 400; outros erros, 500.

### 10.4 Uso 3: cadastro de pessoas e peças (BNMP2)

`ManipulaPecaService` (`br.jus.cnj.pje.webservice`) trabalha com DTOs `bnmp2.*` (mandado de prisão, mandado de internação, alvará de soltura, guia de recolhimento, guia de internação, guia unificada, certidão de cumprimento, contramandado, ordem de desinternação). Autentica com usuário e senha (`getBnmpUserName`, `getBnmpPassword`).

`URLIntegracaoUtil` monta as URLs: `/api/public/authenticate`, `/bnmpservice/api/pessoas/filter`, `/pessoas/rji/{rji}`, `/status-pessoas`, `/tipo-documentos`, `/mandado-prisaos/assinar-magistrado/{peca}` e `/pessoas`.

A tela `ProcessoIntegracaoBNMPAction` integra as partes do processo ao BNMP II: incluir e remover partes, pesquisar pessoas no BNMP, abrir a peça no front BNMP.

### 10.5 Relação com o PSE

Não encontrei chamada do código PSE para o BNMP nem o contrário. As duas integrações usam fluxos jBPM e o conceito de guia de internação, mas são independentes.

---

## 11. Domicílio Eletrônico e Comunicação Processual (PDPJ)

### 11.1 O que são

- Domicílio Eletrônico: cadastro nacional de quem está habilitado a receber comunicações. Responde se uma pessoa (CPF/CNPJ) está habilitada e se é pessoa jurídica de direito público.
- Comunicação Processual: recebe os expedientes (intimações e citações) e guarda ciência, prazos e cancelamentos.

A integração só atua se o parâmetro `pdpj:integracao:DomicilioEletronico` estiver verdadeiro (`ParametroUtil.isDomicilioEletronicoHabilitado()`).

### 11.2 URLs

`PjeEurekaRegister.getURLDomicilioEletronico(resource)` e `getURLComunicacaoProcessual(resource)` montam `gateway + "/" + serviceName + resource`. Os `serviceName` vêm dos parâmetros `pdpj:integracao:DomicilioEletronico:serviceName` e `pdpj:integracao:DomicilioEletronico:ComunicacaoProcessual:serviceName`.

### 11.3 Operações (`DomicilioEletronicoRestClient`)

| Método | Serviço | HTTP e rota | Observação |
|---|---|---|---|
| `eu()` | Domicílio | `GET /api/v1/eu` | teste de conectividade e token |
| `getPessoa(cpfCnpj)` | Domicílio | `GET /api/v1/pessoas?documento=...` | retorna `PessoaDomicilioEletronicoDTO` (documento, tipo, habilitado, pessoaJuridicaDireitoPublico); se nulo, `PjeDomicilioPessoaNaoEncontradaException` |
| `enviarExpediente` | Comunicação | `POST /api/v1/comunicacoes` | monta `ComunicacaoProcessualDTO`; `RestUtil.postAsync` |
| `alterarDataFinalCiencia` | Comunicação | `PATCH /api/v1/comunicacoes/{idPPE}/processo/{npu}` | ignora 400 (comunicação não está em curso) |
| `registraCiencia` | Comunicação | `PUT /api/v1/tribunais/{jtr}/processos/{npu}/comunicacoes/{idPPE}` | envia usuário, nome e data; ignora 422 (ciência já aceita) |
| `cancelarExpediente` | Comunicação | `DELETE` na mesma rota | ignora 422 (já cancelado) |
| `alterarRepresentantes` | Comunicação | `PATCH /api/v1/processos/{npu}` | envia `RepresentantesDTO` |
| `consultarNomesLotesPessoas` | Domicílio | `GET /api/v1/objetos/` | lotes para o cache |
| `obterLinkDownloadLotePessoas(chave)` | Domicílio | `GET /api/v1/objetos/{chave}` | link do lote |
| `downloadArquivo` | URL do link | `GET` | baixa o lote |
| `isOnline()` | ambos | `GET` nas URLs de `serviceOnlineCheck` | usa `UrlUtil.isHttpOK` |

`{jtr}` é o número do órgão de justiça (`ParametroUtil.recuperarNumeroOrgaoJustica()`). `idPPE` é o `idProcessoParteExpediente`.

### 11.4 Autenticação

- Quase todas as operações usam `TribunalService.instance().login()`: `client_credentials` do próprio tribunal (`getSSOClientId`, `getSSOClientSecret`), com o token guardado na sessão (`TRIBUNAL_TOKEN`).
- `login()` e `eu()` usam `clientId` e `secret` do Domicílio (`pdpj:integracao:DomicilioEletronico:clientId` e `:secret`), com token na sessão sob `KEYCLOAK_DOMICILIO_ELETRONICO_TOKEN`.
- `RestUtil.request` envia o token como Bearer.
- Para registrar ciência sem usuário logado (job), `getUsuario()` chama `Authenticator.authenticateUsuarioDomicilio()`.

### 11.5 Parâmetros `pdpj:integracao:DomicilioEletronico:*`

| Grupo | Parâmetros |
|---|---|
| Habilitação | `pdpj:integracao:DomicilioEletronico`, `:clientId`, `:secret`, `:serviceName`, `:ComunicacaoProcessual:serviceName` |
| Online check | `:serviceOnlineCheck`, `:ComunicacaoProcessual:serviceOnlineCheck` (com valor padrão se vazio) |
| Cache local | `:cacheLocal:consultaOnline:habilitado`, `:cacheLocal:habilitado`, `:cacheLocal:tempoExpiracao` (padrão 1 hora), `:cacheLocal:expirarExistentes` |
| Ciência | `:registraCienciaLinkInteiroTeor` |
| Prazos | `:tipoPrazo`, `:qtdPrazoIntimacao` (padrão 10), `:qtdPrazoCitacaoPjDireitoPublico` (padrão 10), `:qtdPrazoCitacaoPfPjDireitoPrivado` (padrão 3) |
| Fluxo | `pje:DomicilioEletronico:fluxo:citacaoExpirada` |
| Jobs | `pje:jobs:suspensos` |

### 11.6 Cache local de pessoas

`DomicilioEletronicoService.getPessoa(cnpjCpf)`:

1. Busca no cache (`CacheLocalDomicilioService.buscarNoCache`). Se achar, devolve.
2. Se der `PessoaNaoEncontradaCacheException`, e se a integração estiver habilitada e a consulta online do cache ligada:
   - Serviço online: chama a API, salva no cache e devolve. Se o Domicílio disser que a pessoa não existe, grava "inexistente" no cache e relança a exceção.
   - Serviço offline: lança `PjeDomicilioOfflineException`.
3. Caso contrário, lança `PjeDomicilioBuscaApiDesativadaException`.

A busca no cache vem antes da checagem de habilitação de propósito. Assim expedientes já enviados continuam consultáveis depois de desligar a integração.

O cache de segundo nível é uma tabela, alimentada pelo job `CacheLocalDomicilioProcessor` todo dia às 4h30 (cron `0 30 4 * * ?`). O job baixa lotes (controle em `LotePessoasDomicilioEletronico`, estados I, F, E) e grava em blocos de 1000 por transação. Guarda também a flag `pessoaJuridicaDireitoPublico`.

### 11.7 Exceções

Todas estendem `PjeRestClientException`: `PjeDomicilioOfflineException`, `PjeDomicilioBuscaApiDesativadaException`, `PjeDomicilioPessoaNaoEncontradaException` e a variante duplicada `PjeDomicilioPessoaNaoEncontrada`.

`isPessoaHabilitada(String)` captura `PjeRestClientException` e `PessoaInvalidaException` e retorna `false`. Offline ou sem cache significa "não habilitada", e o expediente segue pelo meio tradicional.

### 11.8 Prazos

`obterPrazoCiencia(ppe)`:

- Citação: usa a quantidade de dias de PJ de direito público (categoria C) ou de PF/PJ privada (categoria U).
- Intimação: usa `qtdPrazoIntimacao`, categoria C.
- O cálculo parte de `getDataDisponibilizacao()` e usa o calendário do órgão julgador (`PrazosProcessuaisService.calculaPrazoProcessual`).
- No envio, só a citação tem `dtPrazoLegal` sobrescrito por esse cálculo.

`calcularInicioPrazoDomicilio` acrescenta 5 dias úteis (`DIAS_ACRESCIMO_CITACAO_DOMICILIO`) ao início do prazo processual quando a citação foi enviada ao Domicílio e a ciência não foi pelo sistema (`cienciaSistema == false`). Usado em `ProcessoParteExpedienteManager.registraCienciaSemTransitar` e em `AtualizarPrazosExpedientesAbertos.obterDataPrazoLegalProcessual`.

### 11.9 Campo `in_enviado_domicilio`

`tb_proc_parte_expediente.in_enviado_domicilio` é `bool NOT NULL DEFAULT FALSE` (migration `2.5.0.0_007`). Na entidade `ProcessoParteExpediente`, é `Boolean enviadoDomicilio`.

- `enviarExpediente` marca `TRUE` logo depois da chamada ao client.
- `atualizaFlagEnviadoDomicilio` volta para `FALSE` quando o reenvio descobre que a pessoa não está habilitada ou que o erro foi negocial.
- É pré-condição para `registraCiencia`, `alterarDataFinalCiencia`, `cancelarExpediente`, `isCitacaoEnviadaDomicilioEletronico` e `criarFluxoCitacaoExpiradaAsync`.
- `ProcessoParteExpedienteDAO` inclui o campo na consulta nativa do painel.

### 11.10 Quem chama

| Chamador | Ação |
|---|---|
| `AtoComunicacaoService` | `enviarExpedientesAsync` após gerar expedientes; fecha citação vencida sem ciência e cria fluxo de citação expirada |
| `ProcessoParteExpedienteManager.registraCienciaSemTransitar` | chama `registraCiencia` (exceto quando a ação vem do próprio Domicílio, `PJEHolder.isWebhookAction()`) |
| `VisualizarExpedienteSemLoginAction` | ao abrir o link de inteiro teor, registra ciência e junta a certidão (modelo `ParametroUtil.getModeloDocumentoCertidaoCienciaDomicilio`, movimento 60) se `registraCienciaLinkInteiroTeor` estiver ligado |
| `EncerrarExpedienteManualAction` | `cancelarExpediente` (só se enviado, sem ciência e integração ativa) |
| `ProcessoParteRepresentanteListener` | `alterarRepresentantesAsync` em postInsert, postUpdate e postRemove |
| `UnificadorAtoComunicacaoService.validarDomicilioJudicialEletronico` | decide se a parte vai pelo Domicílio: `isPessoaHabilitada(pessoa) && !pessoal` |
| `CitacaoAutomaticaService` | considera a parte citada se o meio é `E`, a parte pode ser intimada eletronicamente e (`!cienciaSistema` ou PJ de direito público) |
| `AtualizarPrazosExpedientesAbertos` | recalcula prazos e altera data final de ciência |
| `DomicilioEletronicoProcessor` e `LogIntegracaoManager` | reenvio de requisições com falha |

Os observers em `DomicilioEletronicoService` respondem aos eventos `pje:evento:domicilioEletronico:enviarExpediente(s)`, `:citacaoExpirada` e `:alterarRepresentante`. Eles usam `raiseTransactionSuccessEvent`, ou seja, só disparam depois do commit.

### 11.11 Quando o serviço está offline ou falha

1. Consulta de pessoa: cache primeiro. Se não achar e `isOnline()` for falso, lança `PjeDomicilioOfflineException`. Em `isPessoaHabilitada` isso vira `false`. Em `isPessoaJuridicaDeDireitoPublico` a exceção sobe, e `CitacaoAutomaticaService` a trata como `false`, com log de erro.
2. `isOnline()` testa `UrlUtil.isHttpOK` nas duas URLs de online-check. Qualquer exceção resulta em `false`.
3. Escritas (envio, prazo, ciência, cancelamento, representantes): `RestUtil.requestAsync`, `postAsync` e `patchAsync`. Se a resposta não for 2xx, um callback grava um `LogIntegracao` (`tb_integracao_log`: url, método, payload, classe do payload, token e status). Alguns códigos são ignorados: 400 em `alterarDataFinalCiencia`, 422 em `registraCiencia` e `cancelarExpediente`.
4. Se a chamada HTTP falhar antes de haver resposta, `request` lança `PJeRuntimeException` ("Nao foi possivel chamar o servico..."), e a requisição não vira log nem é reenviada por esse mecanismo.
5. Job de reenvio `DomicilioEletronicoProcessor.execute` (agendado a cada 10 minutos, `0 0/10 * * * ?`): só roda se `isOnline()` for verdadeiro e o job não estiver suspenso nem em execução. Lê os logs (`consultarLogDomicilioEletronico()`), processa cada um em transação própria, com rollback em erro. A estratégia depende da classe do payload:
   - `ComunicacaoProcessualDTO` (`ComunicacaoProcessualDTOLogIntegracaoRequestStrategy`): se a pessoa não estiver mais habilitada, `enviadoDomicilio = false` e remove o log; se o status gravado não for erro de sistema (400 ou 420, negocial), também `enviadoDomicilio = false`.
   - `AtualizacaoDataCienciaDTO`, `RegistroCienciaDTO`, `RepresentantesDTO` (`StringLogIntegracaoRequestStrategy`): refaz a requisição.
   - Respostas listadas em `HttpResponseInaptosJobDomEletronicoProcessorEnum` removem o log; outras falhas atualizam o log.
6. `isStatusErroNegocial`: 400 e 420. `isStatusErroSistema`: qualquer coisa não 2xx que não seja negocial.

### 11.12 Fluxo ponta a ponta: intimar uma parte

1. O servidor ou um fluxo jBPM cria o ato de comunicação. `AtoComunicacaoService` gera o `ProcessoExpediente` e os `ProcessoParteExpediente`. O meio é `E` (sistema) se a parte estiver habilitada e a intimação não for pessoal. Essa habilitação vem de `isPessoaHabilitada`: cache local, depois API (`GET /api/v1/pessoas?documento=...`) se estiver online, salvando no cache.
2. Ao final da geração, `enviarExpedientesAsync(expedientes)` dispara o evento `pje:evento:domicilioEletronico:enviarExpedientes` com os ids, depois do commit.
3. O observer `enviarExpedientesEvento` recarrega os expedientes e chama `enviarExpediente(ppe, usuario)` para cada um. Se a integração estiver ativa, o meio for sistema e a parte estiver habilitada: se for citação, `dtPrazoLegal = obterPrazoCiencia(ppe)`; envia `POST {gateway}/{serviceName ComunicacaoProcessual}/api/v1/comunicacoes` com `ComunicacaoProcessualDTO` e o token do tribunal.
4. O PPE fica com `enviadoDomicilio = true` e é salvo com `mergeAndFlush`. Se a resposta não for 2xx, grava um `LogIntegracao` (a marcação ocorre logo após a chamada, que não lança exceção em erro HTTP). O job de 10 minutos tenta de novo ou devolve a flag para `false`.
5. A parte acessa o Domicílio. Quando a ciência é registrada lá, o Domicílio chama o PJe por webhook (`PJEHolder.isWebhookAction()`). A ciência é gravada localmente sem devolver a chamada.
6. Se a ciência for feita no PJe (link de inteiro teor ou painel): `registraCienciaSemTransitar` define `dtCienciaParte`, calcula `dtPrazoLegal` (com início ajustado em 5 dias úteis para citação enviada ao Domicílio sem ciência pelo sistema), fecha o expediente se o prazo já passou e chama `registraCiencia` (`PUT`).
7. Se o calendário mudar (feriado ou suspensão) e houver evento sem recálculo, o job de prazos recalcula os PPEs enviados ao Domicílio e chama `alterarDataFinalCiencia` (`PATCH`) quando o prazo aumentar.
8. Se o prazo de ciência vencer sem ciência: em citação de PF ou PJ privada, o expediente fecha e abre o fluxo `pje:DomicilioEletronico:fluxo:citacaoExpirada` (evento `citacaoExpirada`). Em intimação ou PJ de direito público, a ciência é registrada por decurso (`registraCiencia`).
9. Se o servidor encerrar o expediente manualmente antes da ciência, `cancelarExpediente` faz `DELETE`.

```mermaid
sequenceDiagram
    participant S as Servidor / Fluxo
    participant L as PJe legado
    participant C as Cache local
    participant D as Dominio Eletronico
    participant CP as Comunicacao Processual
    S->>L: gera expediente
    L->>C: pessoa habilitada?
    C-->>L: sim (ou consulta D se online)
    L->>CP: POST /api/v1/comunicacoes (apos commit)
    CP-->>L: 2xx (ou erro vira log)
    CP-->>L: webhook de ciencia
    L->>L: registra ciencia localmente
    L->>CP: PUT ciencia (se feita no PJe)
```

### 11.13 Job `AtualizarPrazosExpedientesAbertosDomicilioEletronico`

- Estende `AtualizarPrazosExpedientesAbertos` (cron `59 59 23 31 12 ? 2099`, na prática só roda sob demanda na tela de jobs).
- Só processa se `calendarioEventoService.isRecalcularPrazos()` for verdadeiro (há evento de calendário lançado sem recálculo).
- Consulta `getAtosComunicacaoPendentesDomicilioEletronico()`: `ppe.fechado = false`, prazo diferente de `S` (sem prazo), `dtPrazoLegal` ou prazo legal preenchido e `enviadoDomicilio = true`.
- Com ciência, recalcula o prazo processual. Sem ciência e meio `E`, recalcula o prazo de ciência e, se o novo for posterior, chama `alterarDataFinalCiencia`.
- Ao final, se não houve erro, chama `calendarioEventoService.prazosRecalculados()`.
- Histórico: Mantis 0176646 corrigiu a subclasse (não agendada, catch com `%d` recebendo objeto, `LazyInitializationException` após commit periódico, exceção de Domicílio offline abortando o lote).

---

## 12. Previdenciário e PrevJud (INSS)

### 12.1 Base comum: `InssRestClient`

Classe abstrata (`GenericRestClient`), escopo EVENT, com três subclasses. Todas chamam gateway + `servicePath` + rota.

- `init()`: cria o `Client` JAX-RS com connect e read timeout do parâmetro `PREVJUD_TIMEOUT`. Se o parâmetro não existir, o timeout fica 0, ou seja, sem limite.
- `getInvocation()`: gera um token SSO a cada chamada (`ssoTokenRestClient.gerarTokenSso()`) e envia `Authorization: Bearer <token>` e `X-PDPJ-CPF-USUARIO-OPERADOR: <login do usuário logado>`.
- `processResponse()`: registra o tempo da chamada, faz o parse do corpo como JSON (se vier array, usa o primeiro elemento), aceita 200 e 201 e, nos demais status, monta a mensagem com `code` e `messages` do JSON (ou só o status) e lança `PjeRestClientException`.
- Os métodos públicos capturam qualquer `Exception` e relançam como `PjeRestClientException`. Em `listarServicosAtivos()` a variável `mensagem` nunca recebe valor, então um status diferente de 200 sai com mensagem nula.
- O nome do cliente do dossiê vem do parâmetro `nomeCliente`.

### 12.2 Dossiê previdenciário

`DossiePrevidenciarioRestClient`, base `/previdenciario-api/api/v1/dossiePrevidenciario/1.0.0`.

| Operação | Rota |
|---|---|
| Solicitar | `POST /solicitarDossie/cpf` (corpo: lista com um `SolicitacaoDossieDTO(cpf, nomeCliente, numeroProcesso)`; resposta com protocolo e data) |
| Obter | `GET /obterDossie/{protocolo}` |
| Status | `GET /statusDossie/{protocolo}` |
| Documentos | `GET /{documento}/{protocolo}` (retorna `pdfBase64`); documentos: `beneficios`, `carta-concessao`, `extrato-cnis`, `historico-credito`, `dados-cadastrais-cnis`, `quadro-dossie-previdenciario` |
| Cancelar | `POST /cancelarPedidoDossie/{protocolo}` |

### 12.3 Dossiê médico

`DossieMedicoRestClient`, base `/previdenciario-api/api/v1/dossiemedico/2.0.0`.

| Operação | Rota |
|---|---|
| Solicitar | `POST /solicitarDossie/cpf` (corpo: um único `SolicitacaoDossieDTO`, não lista) |
| Obter | `GET /obterDossie/{protocolo}/true` |
| Status | `GET /statusDossie/{protocolo}` |
| Cancelar | `GET /cancelarPedidoDossie/{protocolo}` (aqui o cancelamento é `GET`; no previdenciário é `POST`) |

### 12.4 Intimação judicial ao INSS

`IntimacaoInssRestClient`, base `/prevjud-intimacao-judicial/api/v2/intimacao-judicial`.

| Operação | Rota |
|---|---|
| Enviar | `POST /intimacao` (`EnvioIntimacaoJudicialDTO`; retorna numeroProtocoloRecebimento e status) |
| Status | `GET /obter-intimacao-numero-protocolo/{p}` |
| PDF de conclusão | `GET /obter-pdf-conclusao-intimacao-judicial/{p}` (`pdfBase64`) |
| Intimação enviada | `GET /obter-intimacao-enviada/{p}` (`pdfBase64`) |
| Serviços ativos | `POST /servico-ativo?limit=20&offset=0` (lista sigla e nome) |

### 12.5 Quem usa

- `DossieManager` (`br.jus.cnj.pje.previdenciario.manager`): injeta os dois clientes de dossiê e persiste `DossieMedico` e `DossiePrevidenciario`.
  - `solicitarDossieMedico(cpf, processo, ignoraCache)`: se existe dossiê válido recente para o CPF e `ignoraCache` é falso, reaproveita o protocolo. Senão solicita e persiste (se o protocolo já existe no banco, reaproveita o registro). Registra o resultado em `LogSolicitacaoDossieINSSUtil` e retorna `null` em erro.
  - `juntarDossieMedico(protocolo)`: chamado pelo fluxo jBPM. Consulta o status e só obtém o JSON se estiver `FINALIZADO` ou `PROCESSADO_ENTREGUE`. Extrai o PDF (campo `dossieMedicoPDF`) e junta ao processo; o sigilo vem do parâmetro `sigilosoDossieMedico`.
  - `solicitarDossieMedicoListaCpf()`: abre um fluxo por CPF válido (parâmetro `NOME_FLUXO_DOSSIE_MEDICO`).
  - `getErroMedico()`: devolve "0", "1" ou "2" para o fluxo decidir o desvio.
- `DossieAction` (`previdenciario/view`): tela do processo. O botão do dossiê médico só aparece se o processo tem assunto do grupo `GRUPO_ASSUNTO_DOSSIE_MEDICO`. `incluirRotinaDossieMedico()` inclui o fluxo no processo.
- `IntimacaoInssManager`:
  - `processarEnvio(idIntimacao)` é `@Observer` do evento `EVENTO_ENVIAR_INTIMACAO_INSS`: monta e envia o `EnvioIntimacaoJudicialDTO`, grava protocolo, status e data final do prazo, obtém o PDF "Notificação de Envio" e junta ao processo.
  - `processarJuntada(idIntimacao)` é `@Observer` do evento `EVENTO_JUNTAR_INTIMACAO_INSS`: consulta o status; se virou `ORDEM_CUMPRIDA` ou `RESPONDIDA_COM_JUSTIFICATIVA`, baixa o PDF de conclusão e junta ao processo. Pode disparar o fluxo `nomeFluxoNotificacaoIntimacao`.
  - `listarServicosAtivos()`.
- Jobs `JobPrevjudEnvioIntimacao` e `JobPrevjudJuntadaIntimacao` (`previdenciario/servicos`, `@Asynchronous`): o primeiro lista intimações em processamento e dispara o evento de envio; o segundo lista as recebidas e dispara o evento de juntada. A frequência de execução não foi verificada.
- `IntimacaoInssAction`: lista as intimações do processo na tela.

### 12.6 Fluxo: dossiê médico

1. O usuário abre o processo e clica no botão do dossiê médico. `DossieAction` chama `dossieManager.solicitarDossieMedico(cpf, processo, false)`.
2. `DossieMedicoRestClient` obtém um token SSO e faz `POST /solicitarDossie/cpf`, com o operador no header. Recebe o protocolo.
3. O `DossieManager` persiste o `DossieMedico` e registra o log.
4. O fluxo jBPM chama `juntarDossieMedico(protocolo)`. Consulta `/statusDossie` e, se finalizado, chama `/obterDossie` e salva o JSON.
5. O PDF base64 do campo `dossieMedicoPDF` é juntado ao processo como documento.

---

## 13. PJeDocs (`pjedocs-api`)

### 13.1 O que é

Gerador de PDF unificado dos autos e área de download. Não passa pelo gateway: usa a URL `ENV_PJE_DOCS_URL` (propriedade `pjedocs.url`).

### 13.2 Classes (`br.jus.cnj.pje.pjedocs`)

`PjeDocsRestClient` (estende `BaseRestClient`, escopo EVENT), `PjeDocsService`, `PjeDocsTokenBuilder`, `PJeDocsAreaDownloadAction`, `PjeDocsRestController`, `GeradorPdfDAO`, exceção `PjeDocsException`. O segredo fica em `br.com.infox.ibpm.util.PjeDocsSecretManager`.

### 13.3 Rotas

| Operação | Rota (sobre a URL do PJeDocs) |
|---|---|
| Gerar PDF | `POST v2/geradorPdf/gerar` (corpo `ParametrosRelatorioProcessoTrfDTO` em JSON via Gson) |
| Downloads disponíveis | `GET v1/downloadService/recuperarDownloadsDisponiveis?idUsuario&sistemaOrigem` |
| URL de download | `GET v2/repositorio/gerar-url-download?hashDownload` |

### 13.4 Configuração e autenticação

- `ENV_PJE_DOCS_URL`: se não estiver configurado, o log do `ParametroUtil` avisa. Há fallback em `pjedocs.url`.
- `ENV_PJE_DOCS_AUTH_SECRET`: sem fallback em propriedade; `getPjeDocsAuthSecret()` retorna `null` se vazio.
- `PjeDocsSecretManager` (`@Startup`, APPLICATION) cria uma `SecretKeySpec` HMAC-SHA512 a partir dos bytes UTF-8 do segredo. Se o segredo for vazio, a chave fica nula e só há log de erro.
- Cada chamada leva um JWT HS512 (header `Constantes.AUTHORIZATION_TOKEN`) montado por `PjeDocsTokenBuilder`: claims `idUsuario`, `sistemaOrigem`, `processo` (opcional) e `payloadHash` (SHA-256 do corpo, quando há). Issuer é o `appName`, subject é o login e a validade é de 10 minutos. `sistemaOrigem` vem de `ParametroUtil.getInstancia()`, que deve ser "1" ou "2"; qualquer outro valor lança `UnsupportedOperationException`. Se a chave for nula, lança `PjeDocsTokenException`.
- Envia também `X-pje-legacy-app` e `X-pje-legacy-context-path`.

### 13.5 Erros

`solicitacaoRestPost` captura qualquer exceção, registra no log e lança `PJeException("Falha na comunicação com o serviço gerador de documento unificado.")`. Os outros dois métodos relançam `PJeException(e.getMessage())`. `PjeDocsException` (`RuntimeException`) sinaliza falha de conversão das colunas das queries do `GeradorPdfDAO`.

### 13.6 Quem usa

- `ListProcessoCompletoBetaAction` (view): download dos autos.
- `ProcessoAudienciaHome`: baixa autos de processos em lote a partir de audiências.
- `DownloadAutosDigitaisService` (`nucleo/manager/autosdigitais`): atende o download via API de autos digitais.
- `PJeDocsAreaDownloadAction`, `PjeDocsRestController` e o modal `modalAreaDownload.xhtml`: área de download (`#{pjeUtil.urlPjeDocs}`).
- `PjeDocsService`: `pesquisaServicoPjeDocs`, `isGeraNoPjeDocs`, `isPdfMuitoGrandeParaProcessar`, `criarPjeDocsParametros`.

### 13.7 Fluxo: baixar autos completos

1. `ListProcessoCompletoBetaAction` verifica o tamanho com `isPdfMuitoGrandeParaProcessar`.
2. Se `isGeraNoPjeDocs()` for verdadeiro, monta `PjeDocsParametros` e chama `pesquisaServicoPjeDocs`.
3. `PjeDocsRestClient` faz `POST v2/geradorPdf/gerar` com o JWT.
4. A resposta `GeracaoArquivoDTO` diz se a geração é assíncrona. Nesse caso o modal da área de download consulta `recuperarDownloadsDisponiveis` e, ao final, `gerarUrlDownload(hash)` para baixar.

---

## 14. Autoridades Certificadoras (`/autoridades-certificadoras/api/v1`)

### 14.1 Para que serve

Mantém a lista de autoridades certificadoras da ICP-Brasil, usada para validar certificados e assinaturas. O legado guarda dois arquivos (`intermediarias.zip` e `confiaveis.zip`) e compara o checksum com o que o serviço publica.

### 14.2 Cliente

`AutoridadesCertificadorasRestClient` (`BaseRestClient`, `isBasicAuth()` falso, usa o `AuthenticationRestFilter`):

| Operação | Rota |
|---|---|
| Forçar sincronização com a ICP-Brasil | `POST /acs-icpbr:atualizar` |
| Metadados da atualização do dia | `GET /meta-dados/atualizacao/{yyyy-MM-dd}` (`MetaDadosConjuntoACs` com checksums) |
| Binário de intermediárias | `GET /binarios/intermediarias/{hash}` |
| Binário de confiáveis | `GET /binarios/confiaveis/{hash}` |
| Binário compactado | `GET /binarios/accompactado/{hash}` |

As respostas vêm envelopadas em `PjeResponse<T>`. O cliente só devolve o resultado se `code` for "200 OK"; senão devolve `null`, sem exceção.

### 14.3 Gerenciador

`GerenciadorAutoridadesCertificadoras` (`br.com.infox.ibpm.util`, `@Startup`, APPLICATION) mantém dois `BinarioACs` estáticos.

- `init()`: se `isUpdateAutoridadesCertificadorasOnStartup()` for verdadeiro (`ENV_PJE_UPDATE_AUTORIDADES_CERTIFICADORAS_ONSTARTUP` ou `pje2.autoridadesCertificadoras.update.onstartup.enabled`), busca os metadados do dia e valida. Qualquer exceção nesse trecho é engolida por um `catch` vazio.
- `validarAtualizacaoAutoridadesCertificadoras(metaDados)`: compara o checksum de cada zip com o local. Se difere, baixa o binário e chama `alteraConteudo`. Em seguida dispara `Events.raiseEvent(Eventos.EVENTO_AUTORIDADES_CERTIFICADORAS_ALTERADAS)` se algo mudou.

### 14.4 Consumer RabbitMQ

`AutoridadesCertificadorasConsumer` (`amqp/consumers`, `@Startup`, APPLICATION):

- Fila exclusiva por instância: `CloudEventUtil.generateInstanceOnlyQueueNameFromSuffix("autoridadesCertificadoras.queue")`. Exclusive e autoDelete, para cada nó receber a mensagem.
- Routing key: `*.*.autoridades-certificadoras.AutoridadesCertificadoras.POST`.
- Habilitado por `isRabbitAutoridadesCertificadorasConsumer()` (`ENV_PJE2_CLOUD_RABBIT_AUTORIDADES_CERTIFICADORAS_CONSUMER` ou `pje2.cloud.rabbit.autoridadesCertificadoras.consumer`).
- `process()` só age se `payload.getAtivo()` for verdadeiro; então chama `gerenciador.validarAtualizacaoAutoridadesCertificadoras(payload)`.

### 14.5 Fluxo

1. O serviço de ACs publica o CloudEvent com os novos checksums.
2. O consumer recebe e chama `validar...()`.
3. O gerenciador compara os hashes.
4. Para cada zip diferente, chama `GET /binarios/{tipo}/{hash}` pelo gateway e troca o conteúdo.
5. Dispara o evento interno `EVENTO_AUTORIDADES_CERTIFICADORAS_ALTERADAS`. Quem consome esse evento não foi investigado.

No startup, o mesmo caminho roda usando a consulta de metadados do dia.

---

## 15. Sinapses

### 15.1 O que é

Serviço de IA que sugere movimentações processuais. O uso foi confirmado em `MovimentacaoSugeridaService` (`nucleo/service`), que injeta o cliente e chama `recuperarMovimetacoesSugeridas(mensagem, caminhoModelo)`.

### 15.2 Cliente

`SinapsesClient` (`br.jus.cnj.pje.webservice.client`, `Serializable`, escopo EVENT). Não é `BaseRestClient`: usa JAX-RS puro e fecha o client em `@Destroy`.

- URL: `ConfiguracaoIntegracaoCloud.getSinapsesUrl()` (`ENV_SINAPSES_URL`).
- Autenticação: Basic com `getSinapsesUsername()` e `getSinapsesPassword()` (`ENV_SINAPSES_USERNAME` e `ENV_SINAPSES_PASSWORD`).
- Rota: `POST {url}/rest/modelo/executarServico/{path}`. A variante com unidade de domínio, modelo e versão usa `/{unidadeDominio}/{modelo}/{versao}`.
- Corpo: `Mensagem`. Resposta: `MovimentacaoSugeridaResponse`.
- Erros: qualquer exceção vira `PJeRestException`. Status diferente de 200 tenta ler `PjeErrorDetail` e lança `PJeRestException(status, detalhe)`.
- Ponto de limpeza: há um `System.out.println` do JSON enviado, que deveria ser removido.
- `MovimentacaoSugeridaService` captura `PJeRestException` e trata a resposta como `null`.

Qual tela exibe a sugestão não foi verificado.

---

## 16. Corporativo, Redis e Repositório

### 16.1 Corporativo (CNJ)

`CorporativoClient` (`corporativoRestClient`, escopo EVENT, estende `AbstractRestClient` do pacote `br.jus.pje.webservice.client`, que não foi lido).

- `getServiceId()` retorna `corporativo-proxy`; `getBearerToken()` retorna `null` aqui.
- Única rota: `GET /api/v1/orgaos-genericos/{codigo}`, que devolve `PjeResponse<OrgaoGenericoDTO>`.
- Erros: status diferente de "OK" lança `PJeBusinessException` com as mensagens do serviço; resultado nulo lança "Órgão de código X não encontrado no CNJ - Corporativo."; outra exceção vira "Erro ao pesquisar o órgão de código X. Favor tentar novamente."
- Uso: `OrgaoJulgadorHome` (`infox/cliente/home`, ~linha 822) para preencher `nomeOrgaoCorporativo` a partir do `codigoCorporativo` do órgão julgador. Atenção: faz `new CorporativoClient()` em vez de injeção Seam.

### 16.2 Redis

`PjeRedisClient`: singleton estático (`getInstance()`), não é componente Seam. Usa Lettuce e conecta na URI `ParametroUtil.getUriConexaoRedis()` (parâmetro `PJE_REDIS_URI`), que devolve `null` com aviso se faltar.

- Operações: `set`, `set` com TTL (`setex`), `get`, `exists` e `delete`. Sem tratamento de exceção interno.
- `getInstance()` reconecta se a conexão estiver inválida.
- A conexão é aberta no construtor estático. Uma URI nula ou inválida pode derrubar a inicialização da classe (comportamento não testado).
- Uso: `ConsultaProcessualAction.consultaViaRedis()` controla o limite diário de consultas de terceiros. Chave `AcessoTerceiro_<instância>_<yyyyMMdd>_<idUsuario>`. Lê o contador, incrementa, regrava com TTL de 86400 s e devolve o total. Em erro, mostra mensagem e devolve 0, o que na prática libera a consulta. O incremento não é atômico (`get` e `set` separados).
- Existem também `consultaViaBanco` e uma variante com `PjeRedisManager`. Qual é usada, e qual parâmetro escolhe, não foi verificado.

### 16.3 Repositório (`repositorio.url`)

`RepositorioRestClient` (`repositorioRestClient`, escopo EVENT, Apache HttpClient).

- URL: `ConfiguracaoIntegracaoCloud.getRepositorioUrl()` (`ENV_REPOSITORIO_URL`, propriedade `repositorio.url`), lida em constante estática (só uma vez, ao carregar a classe).
- Autenticação: Bearer com `ssoTokenRestClient.getTokenSso()` (token em cache).
- Fluxo de `getFile(contexto, hash)`:
  1. `GET {url}{contexto}?hash=...` com redirecionamento desligado. O repositório responde 302 e o cliente lê o header `Location`.
  2. `GET` na `Location`, sem token. Devolve os bytes se o status for 200.
- Se a primeira resposta não for 302, retorna `null`. Se a `Location` for nula, não faz a segunda chamada. Qualquer exceção vira `PJeRuntimeException`. Na primeira etapa, o `HttpClient` não é fechado.
- Uso: `PortalService` (~linha 259): para cada `DocumentoDTO`, chama `repositorio.getFile("portal", documento.getHash())`.

---

## 17. Microserviço de Sessão de Julgamento

### 17.1 Ativação

Parâmetro `microServicoSessaoJulgamento` (`Parametros.MS_SESSAO_JULGAMENTO`), lido por `ParametroUtil.isMicroServicoMSAtivo()` (`Boolean.parseBoolean`). Em produção está `false`; no ambiente h06 está `true` (Mantis 0173545).

### 17.2 Comportamento quando ativo

| Ponto | O que muda |
|---|---|
| `SessaoJulgamentoService` (~346) | chama `sessaoPautaProcessoTrfHome.lancaConclusaoParaJulgamentoSeNecessario(spp, ms)` |
| `SessaoJulgamentoService` (~365) | chama `notificarMicrosservico(isMicroServicoMSAtivo(), spp)` |
| `SessaoJulgamentoService` (~929) | usa `obterComposicaoOrgaoColegiado(...)` em vez da composição do legado |
| `EditorLibreOfficeTarefaAction` (~317) | `sincronizarDocumentoMS` notifica o serviço se a pauta estiver fechada |

`SessaoPautaProcessoTrfManager.notificarMicrosservico(deveNotificar, spp)`: se deve notificar, o `sessaoPautaProcesso` existe e `dataExclusaoProcessoTrf` é nulo, chama `AMQPEventManager.enviarMensagem(spp, SessaoPautaProcessoTrfCloudEvent.class)`. Ou seja, o legado fala com o serviço por RabbitMQ.

Ao pautar um processo (`pautarProcesso`, ~470): cria `SessaoPautaProcessoTrf`, realoca os documentos de sessão, faz flush, movimenta o processo e só notifica se a pauta já estiver fechada (`getDataFechamentoPauta != null`).

Conversão do payload: `SessaoJulgamentoConverter` (`br.jus.pje.api.converters`); `toProcessoLegacyDTO` monta `ProcessoLegacyDTO` com a data da última distribuição ou redistribuição. `SessaoJulgamentoManager.toProcessoDocumentoLegacyDTO` filtra por `isSincronizaSessaoMS()`.

Outros eventos para o serviço: `SessaoCloudEvent` (`SessaoManager`, `SessaoJulgamentoManager`, `SessaoJulgamentoService`), `SessaoAssinaturaCloudEvent`, `SessaoAssinaturaRemoveCloudEvent`, `RetirarProcessoPautaCloudEvent` e `ExclusaoDocumentoSessaoCloudEvent`.

### 17.3 Direção inversa (o serviço chama o legado)

`SessaoJulgamentoRestController` (`br.jus.pje.api.controllers.v1`, `@Path("/pje-legacy/api/v1/sessao-julgamento")`, nome Seam `sessaoJulgamentoRestControllerV1`). Respostas em `PjeResponse<T>` (status OK ou ERROR, código, mensagens, resultado). Todos validam permissão em `SessaoJulgamentoService`.

| Verbo e rota | Função |
|---|---|
| `PUT /{idSessaoLegacy}/documento/{nomeDocumentoWopi}/remover-assinatura` | remove todas as assinaturas do documento |
| `PUT /{idSessaoLegacy}/documento/{nomeDocumentoWopi}/mudar-visualizacao` | muda visualização |
| `POST /{idSessaoLegacy}/documento/sincronizar-documento` | sincroniza documento |
| `DELETE /excluir-documento` | exclui documento da sessão |
| `POST /sincronizar-documentos-ms-legacy` | sincroniza documentos do serviço para o legado |
| `POST /upload-arquivo-assinado` | grava a assinatura, libera o documento e sinaliza o serviço com `SessaoAssinaturaCloudEvent` |
| `POST /upload-certidao-assinado` | idem para certidão |
| `GET /documento-ms` | busca documento por processo e tipo |
| `PUT /encerrar-sessao`, `POST /liberar-processo`, `PUT /retirar-processo-pauta` | operações da sessão |
| `GET /modelo-documento`, `POST /{idProcesso}/sentencas-recursos` | modelos e sentenças |
| `GET /procuradores-sessao`, `GET /magistrados/{idOrgaoJulgador}`, `GET /magistrados-disponiveis` | pessoas da sessão |
| `GET /processo-mesa/lista/{idSessao}`, `GET /processo-mesa/inclusao/{idSessao}/{idProcesso}` | processos em mesa |
| `GET /magistrado-substituto/{idUsuario}/{idOrgaoJulgadorColegiado}/{idOrgaoJulgador}/{siglaCargo}/{descricaoCargo}` | substituto |
| `POST /informacoes-composicao-sessao/{idSessao}` | composição |

Outros endpoints existem depois da linha ~682 e não foram lidos.

### 17.4 Exemplo

O magistrado assina um voto no editor LibreOffice da sessão. O endpoint `upload-arquivo-assinado` grava a assinatura no legado, libera o documento (`EditorLibreOfficeTarefaManager.bloquearVisualizacao(false)`) e publica `SessaoAssinaturaCloudEvent` para o serviço de sessão saber.

### 17.5 Riscos conhecidos (Mantis 0173545)

- Com o serviço ativo, NPE no converter e no filtro `Boolean` de `isSincronizaSessaoMS` marcam a transação para rollback. A gravação do `AMQPEvent` falhava com "IJ031070 STATUS_MARKED_ROLLBACK".
- Erros `ACCESS_REFUSED` do RabbitMQ vinham de `ENV_PJE2_CLOUD_RABBIT_*` ausentes no ambiente.

---

## 18. RabbitMQ (mensageria e jobs distribuídos)

### 18.1 Para que serve

- Eventos de domínio: o legado publica "CloudEvents" (envelope JSON) para informar serviços e o pje2 sobre mudanças.
- Jobs distribuídos: o legado divide trabalho pesado entre nós do cluster.

Pacote `br.jus.cnj.pje.amqp`. As classes `CloudEvent`, `CloudEventPayload`, `CloudEventVerbEnum` e `RoutingKey` (pacote `br.jus.cnj.pje.pjecommons.model.amqp`) vêm de um JAR externo (pje-commons).

Campos do CloudEvent: uuid, appName, appVersion, timestamp, payload, payloadHash, hashAlgorithm, payloadHashSigned, signatureAlgorithm e routingKey.

### 18.2 Configuração (`ConfiguracaoIntegracaoCloud`)

Cada chave tem duas fontes: a variável `ENV_*` (lida via `ParametroUtil.getParametro`, tem precedência) e a propriedade `pje2.cloud.rabbit.*`.

| Variável | Função |
|---|---|
| `ENV_PJE2_CLOUD_RABBIT_HOST`, `_PORT`, `_VIRTUALHOST`, `_USERNAME`, `_PASSWORD` | conexão |
| `_EXCHANGENAME` | exchange de publicação |
| `_DEAD_LETTER_EXCHANGENAME` | exchange de dead letter |
| `_QUEUENAME` | nome de fila (aparece só no status) |
| `_CONNECTION_REQUIRED` | se verdadeiro, falha na conexão derruba o consumidor (`IOException` em `BaseConsumer.init`) |
| `_PUBLISH_MESSAGES` | liga a publicação (também publica se `isAplicacaoModoProducao()`) |
| `_ASYNCHRONOUS_MESSAGES` | escolhe envio assíncrono ou síncrono |
| `_CONSUMER_MAX_DELIVERY_MESSAGES` | prefetch (`basicQos`) |
| `_JOBS_PUBLISHER` | este nó publica jobs distribuídos (só uma instância deve ser publicadora) |
| `_JOBS_CONSUMER` | este nó consome jobs distribuídos |
| `_JOB_DJE_ENABLED` | habilita o job do DJE distribuído |
| `_AUTORIDADES_CERTIFICADORAS_CONSUMER` | consumer de ACs |

Os valores (senha mascarada) aparecem em `StatusRestController` (~linhas 187 a 197) e em `SanidadeHome` (~335 a 343).

### 18.3 Publicação (padrão outbox)

1. O código de negócio chama `AMQPEventManager.instance().enviarMensagem(entidade, XxxCloudEvent.class[, CloudEventVerbEnum])`. Verbo padrão: `POST`. Outros: `PUT`, `PATCH`.
2. `novaMensagem` só age se `isPublishMessages()` ou modo produção. Usa `CloudEventBuilder`: instancia o payload por reflexão, gera o uuid, calcula o `payloadHash` em MD5, assina o hash com DES (`ProjetoUtil.getChaveCriptografica()`) e monta a `RoutingKey(appName, orgaoJustica, grau, entityName, verbo)`. Formato: `<orgao>.<grau>.<app>.<Entidade>.<VERBO>`.
3. O evento é gravado na tabela do `AMQPEvent` (outbox), com deduplicação por `routingKey + payloadHash`.
4. Depois do commit da transação do negócio (`raiseTransactionSuccessEvent`), o envio acontece:
   - `enviarMensagemAssincrona`: roda em `AmqpExecutor` (pool de 2 a 10 threads, fila de 200), reabre contexto Seam e transação, publica e remove o `AMQPEvent`.
   - `enviarMensagemSincrona`: publica na própria thread.
5. `RabbitMQClient` (APPLICATION, conexão AMQP com recuperação automática): `sendMessage` faz `exchangeDeclarePassive`, abre canal com `txSelect` e publica com content-type `application/json`. O `txCommit` ou `txRollback` acontece em um `Synchronization` do JTA.
6. Se o envio falha, `registrarErro` grava `errorMessage` e incrementa `quantidadeTentativas`. `AMQPEventManager.consultarEventosComErro` e `AMQPService` servem para reenvio.
7. `RabbitmqHealthIndicator` publica uma mensagem "test" para o health check.

### 18.4 Eventos publicados e quem publica

| Grupo | Eventos e origem |
|---|---|
| Cadastros | `EspecialidadeCloudEvent` (EspecialidadeHome), `OrgaoJulgadorCloudEvent` (OrgaoJulgadorHome), `ProfissaoCloudEvent` (ProfissaoHome), `PessoaDocumentoIdentificacaoCloudEvent` (PessoaDocumentoIdentificacaoListener) |
| Processo | `ProcessoClasseCloudEvent` e `ProcessoAssuntoCloudEvent` (ProcessoTrfHome), `ProcessoRedistribuicaoCloudEvent` (ProcessoTrfRedistribuicaoHome), `ProcessoParteCloudEvent` (ProcessoParteManager, ProcessoLocalFatoAction, ProcessoProcedimentoOrigemAction), `ProcessoEventoCloudEvent` (LancadorMovimentosService, a cada movimento) |
| Perícia | `AprovacaoPericiaCloudEvent` (ProcessoPericiaHome) |
| Sessão | `SessaoCloudEvent` (SessaoManager, SessaoJulgamentoManager, SessaoJulgamentoService, SessaoHome), `SessaoPautaProcessoTrfCloudEvent`, `SessaoAssinaturaCloudEvent`, `SessaoAssinaturaRemoveCloudEvent`, `RetirarProcessoPautaCloudEvent`, `ExclusaoDocumentoSessaoCloudEvent` |
| Outros DTOs do pacote | `LembreteCloudEvent`, `LembretePermissaoCloudEvent`, `PessoaCloudEvent`, `TagCloudEvent`, `ProcessoTagCloudEvent`, `SalaCloudEvent`, `SalaHorarioCloudEvent`, `TipoVotoCloudEvent`, `TipoParteCloudEvent`, `CompetenciaCloudEvent`, `ClasseJudicialCloudEvent`, `AssuntoTrfCloudEvent` |
| E-mail | `EnvioEmailCloudEvent` (PessoaFisicaService, só se for publicador de jobs) |
| PSE | `EditarAdolescenteProducer` |
| Jobs (subpacote `jobs/`) | `CienciaAutomaticaCloudEvent`, `DecursoPrazoCloudEvent`, `ProsseguimentoSemPrazoCloudEvent`, `MateriaPublicadaDJECloudEvent`, `LocalizaMateriasPublicadasDJECloudEvent`, `RequisitorioCloudEvent`, `NomeacaoPeritoCloudEvent`, `SolicitacaoPagamentoPericiaCloudEvent` (lote identificado por `CloudEventBulkIdentificatioin(uuidLote, tamanhoLote, numJob)`) |

Os consumidores dos eventos de domínio (serviço de sessão, pje2) ficam fora do repositório.

### 18.5 Consumidores no legado (`amqp/consumers`)

Todos herdam `BaseConsumer<T>`. Quase todos ficam ativos com `isRabbitJobsConsumer()`; o de ACs usa `isRabbitAutoridadesCertificadorasConsumer()`.

| Consumer | Fila | Ação |
|---|---|---|
| `DecursoPrazoConsumer` | `<app>.decursoPrazo.queue` (routing `DecursoPrazoCloudEvent.POST`) | `AtoComunicacaoService.registrarDecursoPrazo` para cada expediente do lote, flush e eventos Seam `EVENTO_ESTOURO_PRAZO`, `EVENTO_PRECLUSAO_MANIFESTACAO`, `EVENTO_EXPEDIENTE_FECHADO` |
| `CienciaAutomaticaConsumer` | `cienciaAutomatica.queue` | ciência automática; também republica `DecursoPrazoCloudEvent` |
| `ProsseguimentoSemPrazoConsumer` | `prosseguimentoSemPrazoCloudEvent.queue` | prosseguimento sem prazo |
| `MateriaPublicadaDJEConsumer` | `materiaPublicadaDJE.queue` | matéria publicada no DJE |
| `LocalizaMateriasPublicacaoDJEConsumer` | `localizaMateriasPublicadasDJE.queue` | localiza matérias no DJE |
| `RequisitorioConsumer` | `requisitorio.queue` | requisitórios |
| `EnvioEmailConsumer` | `envioEmail.queue` (não autodelete) | envia e-mails |
| `NomeacaoPeritoConsumer` | `ComunicacaoPericiaAjgDto.queue` (routing `ComunicacaoPericiaAjgDto.PUT`) | nomeação de perito (AJG) |
| `SolicitacaoPagamentoPericiaConsumer` | `ComunicacaoPagamentoAjgDto.queue` (routing `ComunicacaoPagamentoAjgDto.PUT`) | pagamento de perícia (AJG) |
| `AutoridadesCertificadorasConsumer` | fila exclusiva por instância | atualiza ACs (seção 14) |

Os nomes são montados em `CloudEventUtil`: `generateQueueNameFromSuffix` gera `<appName>.<sufixo>`; `generateRoutingKeyFromSuffix` gera `<orgao>.<grau>.<appName>.<sufixo>`.

### 18.6 Ciclo do consumidor (`BaseConsumer`)

- `@Create init()`, se `isConsumerEnabled()`: cria o canal, `basicQos(max)`, declara a fila com o argumento `x-dead-letter-exchange` (`getRabbitDeadLetterExchangeName()`), faz o bind exchange/routingKey e `basicConsume` sem auto-ack.
- `handleDelivery`: inicia contexto Seam e transação, desserializa o `CloudEvent`, valida a assinatura (DES com `ProjetoUtil.getChaveCriptografica()`, ou RSA com chave pública vinda no evento) e o hash MD5 do payload, e chama `process(...)`. Se retornar `true`, faz commit e `basicAck`. Se retornar `false` ou lançar exceção, faz rollback e `basicNack` com `requeue = !redelivered`: a primeira falha reenfileira; na segunda, a mensagem vai para o dead letter exchange.
- Não há consumidor de dead letter no legado.

### 18.7 Jobs distribuídos (publisher e consumer)

Exemplo: decurso de prazo.

- O job Quartz `VerificadorPeriodicoDecursoPrazo` decide o modo:
  - `isRabbitJobsPublisher()` falso: `registrarDecursoPrazoLocal` processa tudo na própria JVM.
  - Verdadeiro: `registrarDecursoPrazoDistribuido` agrupa os expedientes expirados por id de processo, gera um `loteUUID`, cria um `DecursoPrazoCloudEvent(dataDecurso, idProcessoTrf, listaExpedientes, CloudEventBulkIdentificatioin)` por processo e publica.
  - Os nós com `_JOBS_CONSUMER=true` consomem a fila e processam cada lote com `DecursoPrazoConsumer`.
- O mesmo padrão vale em `VerificadorPeriodico` (ciência automática, decurso, prosseguimento sem prazo, DJE) e `VerificadorPeriodicoCienciaAutomatizadaDiarioEletronico`.
- Job do DJE: só distribui se `isRabbitJobsPublisher() && isRabbitJobDJEEnabled()` (linhas ~191 e ~230). Há trechos de publicação comentados (~270 e ~288).
- Parâmetro `pje:jobs:suspensos` suspende jobs pelo nome.
- E-mail: `PessoaFisicaService` retorna sem fazer nada se o nó não for publicador. Sendo publicador, publica `EnvioEmailCloudEvent` e `EnvioEmailConsumer` envia.

```mermaid
flowchart LR
    Q[Job Quartz] -->|publisher=false| LOC[processa local]
    Q -->|publisher=true| PUB[publica lotes no RabbitMQ]
    PUB --> FILA[(fila)]
    FILA --> N1[no consumidor 1]
    FILA --> N2[no consumidor 2]
    N1 & N2 --> ACT[AtoComunicacaoService.registrarDecursoPrazo]
```

---

## 19. SSO (Keycloak) e segurança das rotas REST

### 19.1 Configuração (`ENV_SSO_*`)

`ENV_SSO_AUTHSERVER_URL`, `ENV_SSO_REALM`, `ENV_SSO_CLIENT_ID`, `ENV_SSO_CLIENT_SECRET`, `ENV_SSO_SSL_REQUIRED`, `ENV_SSO_CONFIDENTIAL_PORT`, `ENV_SSO_AUTHENTICATION_ENABLED` (liga o login via SSO) e `ENV_SSO_AUTHORIZATION_ENABLED`. Fallback em `sso.authentication.enabled`, `sso.authserver.url` etc.

### 19.2 Peças

| Peça | Papel |
|---|---|
| `SSOFilter` (`br.jus.cnj.pje.nucleo`) | estende `KeycloakOIDCFilter`; pula `OPTIONS`; pula URLs do `skipPattern`; se o header `X-no-sso` estiver presente, segue sem Keycloak; aplica o Keycloak se SSO estiver habilitado ou houver cookie Keycloak; em qualquer exceção segue a cadeia sem SSO (fail-open) |
| `web.xml` | "Keycloak Filter" em `/login.seam` e `/seam/resource/rest/pje-legacy/*`; `skipPattern`: `^/.*(loginOld.seam|pje-legacy/api/v1/mobile/|pje-legacy/usuario/senha|servico-intercomunicacao).*` |
| `SSOConfigResolver` | monta o `KeycloakDeployment` a partir das `ENV_SSO_*` (cliente confidencial, `useResourceRoleMappings=true`) |
| `SsoTokenRestClient` | `POST {SSO_AUTHSERVER_URL}/realms/{realm}/protocol/openid-connect/token` com `client_credentials`. `getTokenSso` guarda o token em `ApplicationContext` (chave `sso.token`) e renova ao expirar; `gerarTokenSso` gera um novo a cada chamada |
| `SsoServiceClient` e `KeycloakSsoServiceClient` | logout; só age se SSO habilitado e `Authenticator.isSSOAuthentication()`; lê `/WEB-INF/keycloak.json` |
| `KeycloakServiceClient` | cliente administrativo (não aprofundado) |
| `Authenticator` | com SSO grava o cookie `Constantes.SSO_COOKIE_NAME`; lê o username de `ksc.getToken().getPreferredUsername()`; lê a claim `SSO_LOGIN_COM_CERTIFICADO`; há fluxo de bearer token |

Exemplo: o pje2-web faz login no Keycloak e chama `/seam/resource/rest/pje-legacy/api/v1/...` com `Authorization: Bearer`. O `SSOFilter` valida o token e o `Authenticator` cria o usuário logado. O app mobile (`pje-legacy/api/v1/mobile/`) não passa pelo SSO.

### 19.3 Filtros das rotas `pje-legacy`

Ordem e mapeamento no `web.xml`. Todos sob `/seam/resource/rest/pje-legacy/*`, exceto o `AutosTokenFilter`, mais restrito, e o `LocalNetworkPolicyFilter`, que vale para `/*`.

| Filtro | Função |
|---|---|
| `CorsFilter` (`br.jus.cnj.pje.integracao.pje2`) | se **não** vier o header `x-pje-gateway-request` (chamada direta do navegador), define `Access-Control-Allow-Origin` = origin, somente se a origin estiver contida em `getUrlPje2Cliente() + getSSOAuthServerUrl() + getPjeDocsUrl()` (checagem por `String.contains`); `Allow-Credentials=true`; métodos GET, POST, PUT, DELETE, OPTIONS, HEAD; headers permitidos: origin, content-type, accept, authorization, x-pje-legacy-app, x-no-sso, X-pje-cookies, X-pje-usuario-localizacao, X-pje-authorization, X-pje-legacy-url, X-pje-autos-token, X-pje-ca-processo; expõe X-pje-autos-token e X-pje-ca-processo; força `ISO-8859-1`; responde 200 no preflight. Se o header do gateway vier, o CORS fica por conta do gateway. Flag auxiliar: `isCorsEnabled()` (`ENV_PJE2_CORS_ENABLED`) |
| Keycloak Filter (`SSOFilter`) | seção 19.2 |
| `RestFilter` | chama `FacesUtil.novoFacesContext(request, response)` para os controllers REST usarem código dependente de JSF/Seam (`Authenticator`, `Contexts`) |
| `AutosTokenFilter` (`.../pesquisaprocessual/authententication`), em `/seam/resource/rest/pje-legacy/autos-digitais/*` | exige o header `X-pje-autos-token` (401 sem ele); extrai do path o id do processo e o `JSESSIONID`; valida com `AutosTokenService.verify(token, idProcesso, jsessionId)`; amarra o token ao processo e à sessão |
| Outros | `SoapFilter` (`/intercomunicacao/*`), `LogFilter` (`/*`), `LocalNetworkPolicyFilter` (`/*`, injeta `Permissions-Policy` com a URL do pje2 cliente), `PjeFilter` (`/*`) |

---

## 20. Storage de documentos (JCR e alternativas)

### 20.1 Como funciona

`DocumentoBinManager` injeta `StorageService` (`br.jus.cnj.pje.extensao.servico`) com `@In(create=true)`. A implementação vem de um JAR do profile Maven ativo.

| Método | Ação |
|---|---|
| `getData(numeroDocumentoStorage)` | `retrieve` e devolve `byte[]` |
| `getInputStream(numeroDocumentoStorage)` | `retrieve` e devolve o stream aberto (quem chama precisa fechar) |
| `persist(byte[] data, String mimeType)` | `persist(InputStream)` e devolve o identificador (`nr_documento_storage`) |

Regras: dados vazios geram `PJeBusinessException`; `StorageService` nulo gera "Componente StorageService não instanciado".

### 20.2 Profiles Maven (`pje-web/pom.xml`)

| Profile | Ativo por padrão | Dependência |
|---|---|---|
| `jcr-storage` | sim | `br.jus.cnj.pje:jcr-storage-client` (versão `pje-jcr-storage.version=1.3.2`) |
| `db-storage-postgres` | não | `db-storage-postgres` (versão `pje-db-storage.version=1.2.3`), datasource `pjeBinDs` |
| `db-storage-oracle` | não | `db-storage-oracle`, datasource `pjeBinDs` |

### 20.3 Onde a referência fica

`core.tb_processo_documento_bin.nr_documento_storage`. Documentos HTML só recebem esse valor na assinatura (`ProcessoDocumentoBinManager.finalizaProcessoDocumentoBin`); documentos binários recebem no upload. Ver o steering `pje-documento-html-storage`.

Outros usuários do `StorageService`: `ContestacaoPadraoDocumentoManager`, `EditorLibreOfficeTarefaAction`, `PortalService` e `PjeIdentity`.

---

## 21. API REST exposta pelo legado

Prefixo real: `/seam/resource/rest/pje-legacy/api/v1/...`. Controllers em `br.jus.pje.api.controllers.v1`. Resposta padrão: `PjeResponse` (`br.jus.cnj.pje.pjecommons.model.services`), serializada por `PjeJSONProvider`. A maioria usa `@Restrict("#{identity.loggedIn}")`.

| Controller | Path | Funções |
|---|---|---|
| `LembreteRestController` | `/lembretes` | `POST /save`, `POST /save-permissao`, `DELETE /delete-permissao/{id}` |
| `ParametroRestController` | `/parametros` | `GET /parametros/{nomeVariavel}` |
| `PessoaRestController` | `/pessoas` | `GET /pessoas` |
| `PessoaFisicaRestController` | `/pessoas-fisicas` | `GET /pessoas-fisicas/{numeroDocumento}` e `GET /pessoas-fisicas` |
| `PessoaJuridicaRestController` | `/pessoas-juridicas` | por documento, listagem, `secao-judiciaria` e `inss` |
| `ProcessoJudicialRestController` | `/processos-judiciais` | `GET /{numeroProcesso}` (CabecalhoProcessual), `/dados-completos/{n}` (ProcessoTrfDTO), `/{n}/partes`, `/{n}/polos`, `/{n}/polos/ativos`, `/passivos`, `/terceiros`, `/{n}/assuntos` |
| `RequisitorioRestController` | `/requisitorios` | `DELETE /{id}` e `GET /{id}/assinatura` |
| `SessaoRestController` | raiz `/pje-legacy/api/v1` | `GET /sessoes` |
| `SessaoJulgamentoRestController` | `/sessao-julgamento` | seção 17.3 |
| `TpuRestController` | `/tpu-pje` | `GET /assuntos`, `/tipos-partes`, `/papeis`, `/usuarios`, `/localizacoes`, `/orgaos-julgadores` |
| `ImportacaoRestController` (`br.jus.tjpe...importacao.webservice`) | `pje-legacy` | importação (TJPE) |
| `InformacaoCriminalRestController` | `pje-legacy/informacoes-criminais` | rascunhos criminais |
| `WebhookBnmpService` | `/bnmp/documento` | webhook do BNMP |

Exemplo: o pje2-web chama `GET /seam/resource/rest/pje-legacy/api/v1/processos-judiciais/0000001-23.2024.8.17.2001/partes?simpleFilter={...}` e recebe `PjeResponse<List<Parte>>`.

Intercomunicação (MNI): SOAP em `IntercomunicacaoSoapImpl` (v222 e v223) e REST em `/pje-legacy/api/v1/servico-intercomunicacao-2.2.2` e `-2.2.3` (`/entregar-manifestacao-processual`, `/consultar-processo`).

---

## 22. Health checks

| Item | Onde | Teste |
|---|---|---|
| Agregado | `StatusRestController` (`/health`) | chaves `database`, `message-broker`, `dicovery-client`, `gateway`, `criminal`, `receita-cpf`, `frontend`, `sso`. O agregado devolve sempre `Status.UP`, e cada componente leva o seu estado nos detalhes |
| Gateway | `GatewayHealthIndicator` | verifica o gateway |
| Criminal | `CriminalHealthIndicator` | `GET {gateway}/criminal/actuator/health` |
| PSE | `SocioeducativoActuatorRestClient` | `GET {gateway}/sedu-api/actuator/health/custom` |
| RabbitMQ | `RabbitmqHealthIndicator` | publica mensagem "test" |
| Domicílio | `DomicilioEletronicoRestClient.isOnline()` | `GET` nas URLs de online-check |
| Eureka (do legado) | `/pje/seam/resource/rest/pje-legacy/status/health` | usado pelo Eureka |
| Sanidade TJPE | `SanidadeHome` | testa nuvem criminal com e sem autenticação, mostra variáveis de ambiente de integração |

---

## 23. Referência de configuração

### 23.1 Como o valor é resolvido

Quase tudo passa por `ConfiguracaoIntegracaoCloud` (`br.jus.cnj.pje.nucleo`). Padrão de cada chave: se existir o valor `ENV_*` (via `ParametroUtil.getParametro`), ele tem precedência; senão vale a propriedade de `integracao.properties` ou do profile Maven (`pom.xml`). `ParametroUtil.getParametro` resolve em ordem: variável de ambiente ou propriedade de sistema, depois banco (tabela de parâmetros), depois properties.

Alguns valores usam `System.getenv` diretamente: `ENV_LO_ONLINE_URL`, `ENV_WOPI_URL_INTERNO`, `ENV_WOPI_URL_EXTERNO`, `ENV_URL_CONVERSOR_PDF` e `ENV_WOPI_ACCESS_HEADER_KEY`.

### 23.2 Variáveis por assunto

| Assunto | Variáveis `ENV_*` |
|---|---|
| Aplicação | `ENV_PJE2_AUDITORIA_TIPO_PERSISTENCIA`, `ENV_PJE2_CLIENTE_URL`, `ENV_PJE2_CORS_ENABLED`, `ENV_PJE2_CLOUD_APP_NAME` |
| Gateway e Eureka | `ENV_PJE2_CLOUD_URL_GATEWAY`, `ENV_PJE2_CLOUD_REGISTRA_COM_IP`, `ENV_PJE2_CLOUD_REGISTRAR`, `ENV_EUREKA_SERVER_URL`, `ENV_EUREKA_CLIENT_HOSTNAME`, `ENV_EUREKA_CLIENT_SECURE_PORT`, `ENV_EUREKA_CLIENT_SECURE_PORT_ENABLED`, `ENV_EUREKA_CLIENT_NONSECURE_PORT`, `ENV_EUREKA_CLIENT_NONSECURE_PORT_ENABLED`, `ENV_EUREKA_SHOULD_USE_DNS` |
| RabbitMQ | `ENV_PJE2_CLOUD_RABBIT_*` (seção 18.2) |
| SSO | `ENV_SSO_*` (seção 19.1) |
| Criminal | `ENV_PJE2_CRIMINAL_USERNAME`, `ENV_PJE2_CRIMINAL_PASSWORD` |
| BNMP | `ENV_BNMP_API_URL`, `ENV_BNMP_WEB_URL`, `ENV_BNMP_API_CREDENTIALS_TOKEN`, `_USERNAME`, `_PASSWORD`, `_CLIENT_ID`, `_CODIGO_ORGAO` |
| Sinapses | `ENV_SINAPSES_URL`, `ENV_SINAPSES_USERNAME`, `ENV_SINAPSES_PASSWORD` |
| PJeDocs | `ENV_PJE_DOCS_URL`, `ENV_PJE_DOCS_AUTH_SECRET` |
| Repositório | `ENV_REPOSITORIO_URL` |
| Autoridades certificadoras | `ENV_PJE_UPDATE_AUTORIDADES_CERTIFICADORAS_ONSTARTUP`, `ENV_PJE2_CLOUD_RABBIT_AUTORIDADES_CERTIFICADORAS_CONSUMER` |
| PSE | `ENV_PSE_ENABLED`, `ENV_PSE_WEB_CLIENT_URL`, `ENV_PSE_SSO_*`, `ENV_PSE_CLOUD_RABBIT_*` |
| Edição e conversão | `ENV_LO_ONLINE_URL`, `ENV_WOPI_URL_INTERNO`, `ENV_WOPI_URL_EXTERNO`, `ENV_URL_CONVERSOR_PDF`, `ENV_WOPI_ACCESS_HEADER_KEY` |

### 23.3 Propriedades Maven (`pom.xml`, profiles)

`pje2.cliente.urlCliente`, `pje2.cors.enabled`, `pje2.cloud.appName` (`pje-legacy`), `pje2.cloud.urlGateway`, `pje2.cloud.registrar`, `pje2.cloud.registraComIp`, `pje2.cloud.rabbit.connection.required`, `eureka.serviceUrl.default` (`http://localhost:8761/eureka/`), `eureka.port` (8080), `eureka.shouldUseDns`, `pje2.eureka.client.hostname`, `pje2.eureka.client.securePort` (443), `pje2.eureka.client.securePort.enabled`, `pje2.eureka.client.nonSecurePort` (8080), `pje2.eureka.client.nonSecurePort.enabled`, `pje2.auditoria.tipoPersistencia` (`DB`).

### 23.4 Parâmetros no banco (tabela de parâmetros, tela `Parametro/listView.seam`)

| Parâmetro | Uso |
|---|---|
| `pdpj:integracao:DomicilioEletronico` e subchaves | seção 11.5 |
| `pdpj:integracao:bnmp:*` | de-para de tipos e sigilo do BNMP |
| `pdpj:url:marketplace`, `pdpj:notificacoes:secretToken` | PDPJ |
| `pje:DomicilioEletronico:fluxo:citacaoExpirada` | fluxo de citação expirada |
| `pje:jobs:suspensos` | suspende jobs pelo nome |
| `microServicoSessaoJulgamento` | liga o serviço de sessão |
| `PREVJUD_TIMEOUT` | timeout do PrevJud (ms) |
| `PJE_REDIS_URI` | URI do Redis |
| `nomeCliente` | nome enviado ao dossiê previdenciário |
| `sigilosoDossieMedico`, `GRUPO_ASSUNTO_DOSSIE_MEDICO`, `NOME_FLUXO_DOSSIE_MEDICO`, `nomeFluxoNotificacaoIntimacao` | dossiê médico e intimação INSS |
| `pje:download:tamanhoAssincrono` | tamanho a partir do qual o download é assíncrono |

### 23.5 Exemplo de execução local (README)

```bash
sudo docker run --rm -p 8080:8080 \
  -e ENV_PJE2_AUDITORIA_TIPO_PERSISTENCIA='DB' \
  -e ENV_PJE2_CLIENTE_URL='http://localhost:4200' \
  -e ENV_PJE2_CLOUD_URL_GATEWAY='http://localhost:8180' \
  -e ENV_PJE2_CLOUD_RABBIT_HOST='localhost' \
  -e ENV_PJE2_CLOUD_RABBIT_EXCHANGENAME='pje.exchange' \
  -e ENV_PJE2_CLOUD_RABBIT_USERNAME='pje-legacy' \
  -e ENV_PJE2_CLOUD_RABBIT_PASSWORD='pje-legacy' \
  -e ENV_PJE2_CLOUD_RABBIT_VIRTUALHOST='pje-homolog' \
  -e ENV_PJE2_CLOUD_RABBIT_PUBLISH_MESSAGES='false' \
  -e ENV_PJE2_CLOUD_APP_NAME='pje-legacy' \
  -e ENV_EUREKA_CLIENT_NONSECURE_PORT_ENABLED='true' \
  -e ENV_EUREKA_SERVER_URL='http://localhost:8761/eureka' \
  -e ENV_EUREKA_CLIENT_HOSTNAME='localhost' \
  -e ENV_EUREKA_CLIENT_SECURE_PORT_ENABLED='false' \
  -e ENV_EUREKA_CLIENT_SECURE_PORT='443' \
  pje2/pje-legacy
```

---

## 24. Pontos de atenção e riscos

| Tema | Risco | Onde |
|---|---|---|
| Gateway sem instância | `getUrlGatewayService` devolve `null`; vários clientes concatenam o resultado e podem gerar NPE ou URL `null/...` | `PjeEurekaRegister` |
| Registro no Eureka falha | o `catch` só faz `printStackTrace`; o legado sobe sem registro e sem aviso claro | `PjeEurekaRegister.init` |
| SSO fail-open | qualquer exceção no `SSOFilter` segue a cadeia sem SSO | `SSOFilter.doFilter` |
| CORS por `contains` | a origin é testada com `String.contains` contra uma string concatenada de URLs | `CorsFilter` |
| Clientes sem tratamento | alguns métodos de criminal deixam `WebApplicationException` subir | `TipoOrigemRestClient`, `DispositivoRestClient` etc. |
| Basic com usuário logado | o Basic usa o login do usuário logado e só a senha do serviço | `BaseRestClient.getBasicAuthCredentials` |
| `ENV_PJE2_CRIMINAL_*` | `getParametroEnviroment` faz `System.getenv` com o nome literal `pje2.criminal.username`; o mapeamento de `ENV_*` não foi confirmado | `ConfiguracaoIntegracaoCloud` |
| `PREVJUD_TIMEOUT` ausente | timeout 0 (sem limite) | `InssRestClient.init` |
| Mensagem nula | `listarServicosAtivos()` nunca preenche `mensagem` | `IntimacaoInssRestClient` |
| Cache de ACs silencioso | `catch` vazio no startup | `GerenciadorAutoridadesCertificadoras` |
| Redis não atômico | `get` e depois `set`; falha libera a consulta | `ConsultaProcessualAction` |
| Redis estático | falha de conexão no construtor pode quebrar a classe | `PjeRedisClient` |
| `new CorporativoClient()` | fora do ciclo de vida do Seam | `OrgaoJulgadorHome` |
| `HttpClient` não fechado | primeira etapa do `getFile` | `RepositorioRestClient` |
| URL em constante estática | `RepositorioRestClient.URL` lida uma vez | `RepositorioRestClient` |
| `System.out.println` | imprime o JSON enviado ao Sinapses | `SinapsesClient` |
| `in_enviado_domicilio` otimista | marcado `true` mesmo se o `POST` falhou (o reenvio corrige) | `DomicilioEletronicoService.enviarExpediente` |
| Job de prazos manual | cron `59 59 23 31 12 ? 2099`; só roda sob demanda | `AgendaServicosPeriodicos` |
| Outbox sem consumidor de DLQ | mensagens rejeitadas vão para o dead letter e ninguém no legado as lê | `BaseConsumer` |
| Rollback no serviço de sessão | erro ao montar evento marca a transação como rollback | Mantis 0173545 |
| Eventos de domínio sem consumidor visível | quem consome está fora do repositório | `AMQPEventManager` |
| Health agregado sempre UP | o agregado devolve `Status.UP` mesmo com componente DOWN | `StatusRestController` |
| Encoding | `.java`, `.xhtml`, `.xml` e `.properties` em ISO-8859-1 (CRLF); SQL de migration em UTF-8. Ver `editar-arquivos-iso8859` | repositório |

---

## 25. O que não foi verificado

- Os microserviços em si (criminal, sedu-api, previdenciário, PrevJud, Domicílio, Comunicação Processual, ACs, PJeDocs, gateway, Eureka, serviço de sessão): tudo vem do lado do cliente.
- Como o gateway roteia internamente e se usa o Eureka para os serviços atrás dele.
- O mapeamento de `ENV_PJE2_CRIMINAL_*` para os parâmetros `pje2.criminal.*`.
- Onde o vínculo evento criminal e movimento é aplicado ao lançar um movimento (o legado só cadastra).
- `isAuthenticated()` de alguns clientes PSE além de TribunalJurisdicao e Processo (Actuator retorna `false`).
- Autenticação do front PSE no iframe e o corpo de algumas Actions de guia e do `SocioeducativoCumprimentoMedidaManager`.
- Os corpos de `ProcessoIntegracaoBNMPAction`, `ManipulaPecaService`, `ComunicacaoProcessualDTO`, `HttpResponseInaptosJobDomEletronicoProcessorEnum` e `buscarNoCache` e `salvarNoCache`.
- Endpoints webhook do Domicílio que chamam o PJe (usam `PJEHolder.isWebhookAction()`) e o trecho final de `AtoComunicacaoService`.
- A frequência (cron) dos jobs `JobPrevjud*`.
- Quem consome o evento `EVENTO_AUTORIDADES_CERTIFICADORAS_ALTERADAS`.
- `AbstractRestClient`, `AuthenticationRestFilter` por dentro, `PjeFilter`, `AutosTokenService`, `KeycloakServiceClient` e `SessaoJulgamentoConverter` por completo.
- `SessaoJulgamentoRestController` depois da linha ~682.
- As variantes `consultaViaBanco` e `PjeRedisManager` e qual parâmetro escolhe entre elas.
- Qual tela exibe a sugestão do Sinapses.
- Os consumidores dos eventos de domínio (serviço de sessão, pje2).
- A definição dos fluxos jBPM que chamam `criarFluxoAssinaturaPecaBNMP`.
- Nada foi executado: a análise é só de leitura do código.

---

## 26. Glossário

| Termo | Significado |
|---|---|
| ACs | Autoridades Certificadoras (ICP-Brasil) |
| AJG | Assistência Judiciária Gratuita |
| BNMP | Banco Nacional de Medidas Penais |
| CloudEvent | Envelope JSON publicado no RabbitMQ, com hash e assinatura |
| DLQ / dead letter | Exchange para onde vão as mensagens que o consumidor não conseguiu processar |
| DJE | Diário de Justiça Eletrônico |
| DTO | Objeto de transferência de dados |
| Eureka | Servidor de descoberta de serviços (Netflix) |
| Gateway | Porta de entrada e roteamento dos microserviços |
| JCR | Java Content Repository |
| JWT | JSON Web Token |
| Keycloak | Servidor de identidade (SSO) |
| MNI | Modelo Nacional de Interoperabilidade |
| NPU | Número Único do Processo |
| Outbox | Padrão em que a mensagem é gravada no banco e só enviada depois do commit |
| PDPJ | Plataforma Digital do Poder Judiciário |
| PIA | Plano Individual de Atendimento (socioeducativo) |
| PPE | `ProcessoParteExpediente`, a comunicação a uma parte |
| PSE | Plataforma Socioeducativa |
| RJI | Registro Judicial Individual (BNMP) |
| Sticky session | Manter o usuário na mesma instância do servidor |
| WOPI | Protocolo usado pelo LibreOffice Online para editar documentos |

---

## 27. Fluxos para diagramar (resumo)

Lista de fluxos descritos neste documento, prontos para virar fluxograma, diagrama de sequência ou mapa mental:

1. Registro do legado no Eureka e descoberta do gateway (seções 3 a 5).
2. Chamada REST do legado a um microserviço pelo gateway (seção 6).
3. Distribuição de processo criminal (8.6) e retificação do local do fato (8.7).
4. PSE: guia definitiva (9.7), cumprimento de medida (9.8), edição de adolescente (9.9) e anexação de guia por RabbitMQ.
5. BNMP: peça pendente de assinatura e abertura de fluxo (10.2) e webhook de peça expedida (10.3).
6. Domicílio Eletrônico: intimar uma parte (11.12), cache de pessoas (11.6), reenvio por job (11.11) e job de prazos (11.13).
7. Dossiê médico (12.6) e intimação ao INSS (12.5).
8. PJeDocs: baixar autos completos (13.7).
9. Atualização de autoridades certificadoras (14.5).
10. Serviço de sessão de julgamento: pautar processo e assinar voto (17).
11. Publicação outbox no RabbitMQ (18.3), ciclo do consumidor (18.6) e job distribuído (18.7).
12. Autenticação: SSO no `SSOFilter`, token de serviço e autenticação por serviço (6.2, 9.3, 11.4, 12.1, 13.4, 19).
13. Gravação do documento no storage (20).

Mapa mental sugerido (raiz e ramos):

- PJe
  - Legado (pje-legacy): monolítico, Seam, jBPM, banco, API REST
  - Infraestrutura: Eureka, Gateway, RabbitMQ, Keycloak, Redis, Storage
  - Microserviços: Criminal, PSE, Previdenciário, PrevJud, Domicílio, Comunicação Processual, ACs, Sessão
  - Externos: BNMP, Sinapses, PJeDocs, Corporativo, Repositório, Receita, OAB, Correios, WOPI
  - Segurança: SSO, CORS, tokens, filtros
  - Operação: health, parâmetros, variáveis, jobs
