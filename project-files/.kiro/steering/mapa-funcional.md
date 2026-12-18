---
inclusion: auto
name: pje-mapa-funcional
description: Mapa funcional dos modulos do PJe e dependencias entre eles
---
# Mapa Funcional Completo - PJe (v2.11.1.0)

## Arvore de Modulos

```
PJe (Sistema de Processo Judicial Eletronico)
|
+-- [A] NUCLEO PROCESSUAL
|   +-- [A1] Processo Judicial
|   +-- [A2] Distribuicao
|   +-- [A3] Prevencao
|   +-- [A4] Partes
|   +-- [A5] Movimentacao (Eventos)
|
+-- [B] DOCUMENTOS
|   +-- [B1] Editor de Documentos
|   +-- [B2] Modelos de Documento
|   +-- [B3] Assinatura Digital
|   +-- [B4] Autos Digitais
|
+-- [C] COMUNICACAO PROCESSUAL
|   +-- [C1] Expedientes e Intimacoes
|   +-- [C2] Prazos
|   +-- [C3] Mandados e Diligencias
|   +-- [C4] Publicacao (DJE)
|
+-- [D] JULGAMENTO
|   +-- [D1] Sessao de Julgamento
|   +-- [D2] Pauta
|   +-- [D3] Votos e Acordaos
|   +-- [D4] Composicao
|
+-- [E] AUDIENCIAS E PERICIAS
|   +-- [E1] Audiencias
|   +-- [E2] Pericias
|
+-- [F] WORKFLOW (BPM)
|   +-- [F1] Fluxos (jBPM)
|   +-- [F2] Tarefas
|   +-- [F3] Variaveis
|   +-- [F4] Atividades em Lote
|
+-- [G] USUARIOS E ACESSO
|   +-- [G1] Cadastro de Usuarios
|   +-- [G2] Autenticacao
|   +-- [G3] Autorizacao (Papeis)
|   +-- [G4] Localizacoes
|
+-- [H] ESTRUTURA ORGANIZACIONAL
|   +-- [H1] Orgaos Julgadores
|   +-- [H2] Localizacoes
|   +-- [H3] Jurisdicoes e Competencias
|   +-- [H4] Cargos e Magistrados
|
+-- [I] INTEGRACAO
|   +-- [I1] Intercomunicacao (MNI)
|   +-- [I2] PJe 2.0 (Microservicos)
|   +-- [I3] Keycloak (SSO)
|   +-- [I4] Receita Federal / OAB
|   +-- [I5] BacenJud / INSS
|
+-- [J] CRIMINAL
|   +-- [J1] Informacao Criminal Relevante
|   +-- [J2] Mandado de Prisao (BNMP)
|   +-- [J3] Medidas Socioeducativas
|
+-- [K] FINANCEIRO/REQUISITORIOS
|   +-- [K1] RPV (Requisicao Pequeno Valor)
|   +-- [K2] Precatorios
|
+-- [L] SUPORTE
|   +-- [L1] Parametros
|   +-- [L2] Tabelas Processuais (TPU)
|   +-- [L3] Cadastros Auxiliares
|   +-- [L4] Estatisticas
|   +-- [L5] Auditoria (Logs)
```

---

## Detalhamento por Modulo

---

### [A1] PROCESSO JUDICIAL

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Autuacao, consulta, tramitacao e encerramento de processos judiciais |
| **Telas** | `Processo/cadastrar.xhtml`, `Consulta/`, `ConsultaPublica/`, `Pesquisa/`, `Painel/` |
| **Entidades** | `Processo`, `ProcessoTrf`, `ProcessoAssunto`, `ProcessoTrfConexao`, `ProcessoSegredo` |
| **DAOs** | `ProcessoTrfDAO`, `ProcessoDAO`, `ProcessoAssuntoDAO` |
| **Services** | `ProcessoJudicialService`, `AutuacaoService`, `TramitacaoProcessualService`, `PesquisaService` |
| **Managers** | `ProcessoJudicialManager`, `ProcessoTrfManager` |
| **Integracoes** | MNI (intercomunicacao), Elasticsearch (pesquisa), RabbitMQ (eventos) |
| **Regras Criticas** | Numeracao unica (CNJ), prevenção, segredo de justica, nivel de acesso |
| **Workflows** | Fluxo principal do processo (jBPM), movimentacao entre tarefas |
| **Eventos** | `REDISTRIBUIR_PROCESSO`, `CONEXAO_PROCESSUAL_CRIADA`, `PROCESSO_AUTUADO` |
| **Dependencias** | Distribuicao, Partes, Documentos, Workflow, Estrutura Organizacional |

---

### [A2] DISTRIBUICAO

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Distribuir processos entre orgaos julgadores respeitando regras de peso e prevencao |
| **Telas** | `RelatorioDistribuicao/`, `DistanciaMaximaDistribuicao/`, `PesoPrevencao/` |
| **Entidades** | `HistoricoDistribuicao`, `ModificacaoParametroDistribuicao`, `PesoPrevencao`, `PesoQtdEndereco` |
| **DAOs** | `DistribuicaoDAO`, `HistoricoDistribuicaoDAO` |
| **Services** | `DistribuicaoService` (2500+ linhas), `PrevencaoService` |
| **Regras Criticas** | Sorteio aleatorio ponderado, prevencao por partes/assuntos, redistribuicao |
| **Workflows** | Distribuicao automatica na autuacao, redistribuicao manual |
| **Dependencias** | Processo, Partes, Estrutura Organizacional, Prevencao |

---

### [A3] PREVENCAO

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Identificar processos conexos que devem ir para o mesmo juizo |
| **Telas** | `detalheProcessoPrevento.xhtml` |
| **Entidades** | `ProcessoTrfConexao`, `PrevencaoHostsWebservice` |
| **Services** | `PrevencaoService`, `PrevencaoServiceSynchronized` |
| **Regras Criticas** | Busca por partes comuns, assuntos, classes; consulta entre instancias |
| **Dependencias** | Processo, Distribuicao, Partes |

---

### [A4] PARTES

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Gerenciar partes do processo (autor, reu, terceiros, advogados) |
| **Telas** | `Pessoa/`, `PessoaAdvogado/`, `Procuradoria/` |
| **Entidades** | `ProcessoParte`, `ProcessoParteAdvogado`, `ProcessoParteRepresentante`, `ProcessoParteEndereco` |
| **DAOs** | `ProcessoParteDAO`, `ProcessoParteAdvogadoDAO` |
| **Services** | `ProcessoParteService`, `AproveitarAdvogadosService` |
| **Regras Criticas** | Polo ativo/passivo, parte principal, sigilo de parte, jus postulandi |
| **Dependencias** | Processo, Usuarios, Expedientes |

---

### [A5] MOVIMENTACAO (EVENTOS)

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Registrar movimentacoes processuais (CNJ) |
| **Telas** | `Evento/` |
| **Entidades** | `ProcessoEvento`, `Evento`, `TarefaEvento`, `TarefaTransicaoEvento` |
| **Services** | `MovimentacaoSugeridaService`, `AtividadesLoteService` |
| **Regras Criticas** | Codigos nacionais (SGT), complementos obrigatorios, vinculacao a tarefas |
| **Dependencias** | Processo, Workflow, Documentos |

---

### [B1] EDITOR DE DOCUMENTOS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Criar e editar documentos juridicos (peticoes, decisoes, despachos) |
| **Telas** | `Editor/`, tags `pje:ckEditor`, `pje:editorLibreOffice` |
| **Entidades** | `ProcessoDocumento`, `ProcessoDocumentoBin`, `DocumentoEstruturado` |
| **DAOs** | `ProcessoDocumentoDAO`, `ProcessoDocumentoBinDAO` |
| **Services** | `EditorTextoService`, `EditorEstiloService`, `ConsolidadorDocumentosService` |
| **Integracoes** | CKEditor (inline), LibreOffice Online (LOOL), PJe Office (desktop) |
| **Regras Criticas** | Assinatura obrigatoria, juntada, vinculacao a tarefa, sigilo |
| **Dependencias** | Processo, Assinatura, Workflow |

---

### [B2] MODELOS DE DOCUMENTO

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Templates de documentos com variaveis dinamicas |
| **Telas** | `ModeloDocumento/`, `GrupoModeloDocumento/`, `TipoModeloDocumento/` |
| **Entidades** | `ModeloDocumento`, `GrupoModeloDocumento`, `TipoModeloDocumento`, `Variavel` |
| **Managers** | `ModeloDocumentoManager` |
| **Regras Criticas** | Variaveis EL resolvidas em runtime, vinculacao a papel/localizacao |
| **Dependencias** | Editor, Processo, Usuarios |

---

### [B3] ASSINATURA DIGITAL

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Assinar documentos com certificado digital ICP-Brasil |
| **Telas** | `assinatura/`, tags `pje:assinatura`, `pje:pjeOffice` |
| **Entidades** | `ProcessoDocumentoBinPessoaAssinatura` |
| **Services** | `AssinaturaDigitalService`, `CertificadoDigitalService` |
| **Integracoes** | PJe Office (desktop), Signer Applet (legado), ICP-Brasil |
| **Regras Criticas** | Validacao de certificado (CA, CRL), co-assinatura, assinatura em lote |
| **Dependencias** | Documentos, Usuarios (certificado) |

---

### [C1] EXPEDIENTES E INTIMACOES

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Comunicacao processual (intimacoes, citacoes, notificacoes) |
| **Telas** | `Expediente/`, `ConsultaExpediente/`, `DistribuirExpediente/`, `RegistroIntimacao/` |
| **Entidades** | `ProcessoExpediente`, `ProcessoParteExpediente`, `ProcessoExpedienteCentralMandado` |
| **Services** | `AtoComunicacaoService`, `UnificadorAtoComunicacaoService`, `DomicilioEletronicoService` |
| **Regras Criticas** | Prazo legal, ciencia, resposta, domicilio eletronico, intimacao pessoal |
| **Workflows** | Fluxo de expediente (criacao -> envio -> ciencia -> resposta) |
| **Dependencias** | Processo, Partes, Documentos, Prazos |

---

### [C2] PRAZOS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Controle de prazos processuais |
| **Telas** | `ConsultaPrazos/` |
| **Services** | `PrazosProcessuaisService`, `DateService` |
| **Regras Criticas** | Dias uteis, feriados, suspensao, prazo em dobro, dias de graca |
| **Dependencias** | Expedientes, Calendario, Processo |

---

### [C3] MANDADOS E DILIGENCIAS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Gestao de mandados judiciais e central de mandados |
| **Telas** | `CentralMandado/`, `GrupoOficialJustica/`, `PlantaoOficialJustica/` |
| **Entidades** | `CentralMandado`, `Diligencia`, `ProcessoExpedienteCentralMandado`, `OficialJusticaCentralMandado` |
| **Regras Criticas** | Distribuicao por area, plantao, resultado da diligencia |
| **Dependencias** | Expedientes, Usuarios (Oficial de Justica), Estrutura Organizacional |

---

### [D1] SESSAO DE JULGAMENTO

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Gestao de sessoes de julgamento em orgaos colegiados |
| **Telas** | `SessaoJulgamento/`, `Sessao/`, `ng2/sessao.xhtml` (Angular) |
| **Entidades** | `Sessao`, `SessaoPautaProcessoTrf`, `SessaoComposicaoOrdem`, `SessaoProcessoDocumento` |
| **Services** | `SessaoJulgamentoService`, `SessaoService`, `ComposicaoJulgamentoService` |
| **Managers** | `SessaoManager`, `VotoManager`, `PautaSessaoManager`, `ComposicaoSessaoManager` |
| **Regras Criticas** | Quorum, composicao, proclamacao, voto vencido, destaque, divergencia |
| **Dependencias** | Processo, Documentos, Estrutura Organizacional, Votos |

---

### [D3] VOTOS E ACORDAOS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Registro de votos e elaboracao de acordaos |
| **Telas** | `Acordao/`, `RemoverVotos/`, `Revisao/` |
| **Entidades** | `SessaoPautaProcessoVoto`, `SessaoProcessoDocumentoVoto`, `VotoBloco` |
| **Managers** | `VotoManager`, `DocumentoVotoManager`, `DerrubadaVotoManager` |
| **Regras Criticas** | Tipo de voto, placar, proclamacao, voto antecipado |
| **Dependencias** | Sessao de Julgamento, Documentos |

---

### [E1] AUDIENCIAS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Designacao e realizacao de audiencias |
| **Telas** | `ProcessoAudiencia/`, `DetalhamentoAudiencia/`, `SalaAudiencia/` |
| **Entidades** | `ProcessoAudiencia`, `ProcessoAudienciaPessoa`, `Sala`, `SalaHorario`, `ReservaHorario` |
| **Services** | `SalaService` |
| **Integracoes** | AUD (sistema de audiencias externo) |
| **Regras Criticas** | Conflito de horario, tempo minimo, pauta de audiencia |
| **Dependencias** | Processo, Partes, Estrutura Organizacional |

---

### [F1] FLUXOS (jBPM)

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Motor de workflow para tramitacao processual |
| **Telas** | `Fluxo/`, `Variavel/`, `Painel/` (tarefas) |
| **Entidades** | `Fluxo`, `ProcessoInstance`, `Tarefa`, `TarefaJbpm`, `JbpmVariavelLabel` |
| **Services** | `FluxoService`, `NoDeDesvioService`, `AtividadesLoteService` |
| **Integracoes** | jBPM 3.2.6.SP1 (embarcado) |
| **Regras Criticas** | Transicoes, variaveis de fluxo, nos de desvio, atividades em lote |
| **Dependencias** | Processo, Movimentacao, Documentos, Usuarios |

---

### [G1] CADASTRO DE USUARIOS

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Ciclo de vida completo de usuarios do sistema |
| **Telas** | `useradmin/`, `PessoaServidor/`, `PessoaMagistrado/`, `PessoaAdvogado/`, `Senha/` |
| **Entidades** | `UsuarioLogin`, `Usuario`, `Pessoa`, `PessoaFisica`, `PessoaJuridica` |
| **DAOs** | `UsuarioDAO`, `UsuarioLoginDAO` |
| **Services** | `UsuarioService`, `PessoaService`, `PessoaFisicaService`, `PessoaMagistradoService` |
| **Managers** | `UsuarioManager`, `AbstractUsuarioManager` |
| **Integracoes** | Receita Federal, CNA/OAB, Keycloak |
| **Regras Criticas** | BCrypt, senha 180 dias, bloqueio 5 falhas, certificado digital |
| **Dependencias** | Autenticacao, Localizacoes, Papeis |

---

### [G2] AUTENTICACAO

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Login e verificacao de identidade |
| **Telas** | `login.seam`, `loginOld.xhtml`, `certificado/` |
| **Services** | `Authenticator`, `PJeIdentityStore`, `SSOFilter` |
| **Integracoes** | Keycloak (OIDC), ICP-Brasil (certificado), BCrypt (senha) |
| **Regras Criticas** | 3 metodos de login, bloqueio, expiração, SSO |
| **Dependencias** | Usuarios, Localizacoes |

---

### [H1] ORGAOS JULGADORES

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Estrutura de varas, turmas, camaras e tribunais |
| **Telas** | `OrgaoJulgador/`, `OrgaoJulgadorColegiado/`, `Cargo/` |
| **Entidades** | `OrgaoJulgador`, `OrgaoJulgadorColegiado`, `OrgaoJulgadorCargo`, `OrgaoJulgadorColegiadoOrgaoJulgador` |
| **Services** | `OrgaoJulgadorService`, `TribunalService` |
| **Regras Criticas** | Hierarquia, vinculacao de magistrados, competencia |
| **Dependencias** | Localizacoes, Usuarios (Magistrados), Processo |

---

### [I1] INTERCOMUNICACAO (MNI)

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Remessa de processos entre tribunais (Modelo Nacional de Interoperabilidade) |
| **Telas** | `Intercomunicacao/`, `MniClient/` |
| **Entidades** | `RemessaProcessoHistorico`, `ManifestacaoProcessual`, `ProtocoloExternoMni` |
| **Services** | `RemessaManifestacaoProcessualService`, `IntercomunicacaoService` (v222, v223) |
| **Integracoes** | SOAP (CXF), MNI 2.2.2 e 2.2.3 |
| **Regras Criticas** | Protocolo, validacao de dados, confirmacao de recebimento |
| **Dependencias** | Processo, Documentos, Partes |

---

### [I2] PJe 2.0 (MICROSERVICOS)

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Integracao com nova arquitetura de microservicos |
| **Telas** | `ng2/` (Angular via iframe) |
| **Services** | `AMQPService`, `MensagemAMQPService`, `PjeEurekaRegister` |
| **Integracoes** | RabbitMQ, Netflix Eureka, REST APIs |
| **Regras Criticas** | Publicacao de eventos, consumo de mensagens, service discovery |
| **Dependencias** | Todos os modulos (publica eventos de qualquer operacao) |

---

### [L5] AUDITORIA (LOGS)

| Aspecto | Detalhe |
|---|---|
| **Finalidade** | Rastreabilidade de todas as operacoes do sistema |
| **Entidades** | `EntityLog`, `EntityLogDetail`, `LogAcessoAutos`, `LogDownloadDocumentos`, `LogConsultaProcesso` |
| **Services** | `LogAcessoAutosDownloadsService`, `LogAcessoManager` |
| **Mecanismo** | Hibernate Event Listeners (post-insert/update/delete) |
| **Regras Criticas** | Persistence Unit separada, registro de IP, usuario, timestamp |
| **Dependencias** | Todos os modulos (intercepta todas as operacoes) |

---

## Fluxo entre Modulos

```
                    [AUTENTICACAO]
                         |
                         v
                    [PAINEL USUARIO]
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
    [PROCESSO]     [EXPEDIENTES]   [SESSAO JULGAMENTO]
     |  |  |           |                |
     |  |  |           v                v
     |  |  |      [PRAZOS]        [VOTOS/ACORDAOS]
     |  |  |           |                |
     |  |  +---------->+<---------------+
     |  |              |
     |  v              v
     | [DOCUMENTOS] [MANDADOS]
     |    |
     |    v
     | [ASSINATURA]
     |
     v
[DISTRIBUICAO] <---> [PREVENCAO]
     |
     v
[WORKFLOW/BPM] <---> [MOVIMENTACAO]
     |
     v
[INTERCOMUNICACAO] ---> [OUTROS TRIBUNAIS]
     |
     v
[RABBITMQ] ---> [PJe 2.0 MICROSERVICOS]

Transversal a todos:
- [AUDITORIA] intercepta todas as operacoes
- [ESTRUTURA ORGANIZACIONAL] define onde cada usuario atua
- [PARAMETROS] configura comportamento de todos os modulos
```

---

## Dependencias Criticas (Modulos que Param o Sistema se Falharem)

| Modulo | Se falhar... | Impacto |
|---|---|---|
| **Autenticacao** | Ninguem loga | Sistema inacessivel |
| **Workflow (jBPM)** | Processos nao tramitam | Paralisacao total |
| **EntityManager/Hibernate** | Nenhuma operacao de dados | Paralisacao total |
| **Processo Judicial** | Nao autua, nao consulta | Core indisponivel |
| **Distribuicao** | Processos nao sao distribuidos | Acumulo de pendencias |
| **Documentos** | Nao cria/assina documentos | Paralisacao parcial |
| **Expedientes** | Nao intima partes | Prazos nao correm |
| **Sessao Julgamento** | Nao julga processos | Atraso em colegiados |
| **Auditoria** | Sem rastreabilidade | Risco de compliance |
| **RabbitMQ** | Eventos nao propagam para PJe 2.0 | Degradacao gradual |
