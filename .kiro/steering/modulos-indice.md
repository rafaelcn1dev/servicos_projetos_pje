---
inclusion: auto
name: pje-modulos-indice
description: Indice de modulos e telas do PJe por dominio funcional
---
# Índice de Módulos - PJe (v2.11.1.0)

## Mapa de Módulos por Domínio Funcional

O PJe possui **180+ telas** organizadas em módulos funcionais. Abaixo está o mapeamento completo, agrupado por domínio de negócio.

---

## 1. USUÁRIOS E AUTENTICAÇÃO
> Documentação detalhada: `modulo-usuarios.md`

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Cadastro de Usuários (Admin) | `useradmin/` | CRUD administrativo de usuários |
| Auto-Cadastro | `publico/` | Cadastro público com certificado |
| Senha | `Senha/` | Ativação e recuperação de senha |
| Trocar Senha | `trocarSenha.xhtml` | Alteração de senha |
| Login | `login.seam`, `loginOld.xhtml` | Autenticação |
| Certificado | `certificado/` | Gestão de certificados digitais |
| Usuário Mobile | `UsuarioMobile/` | Pareamento de dispositivos móveis |
| Pessoa Física | `PessoaFisica/` | Cadastro de pessoa física |
| Pessoa Jurídica | `PessoaJuridica/` | Cadastro de pessoa jurídica |
| Pessoa Advogado | `PessoaAdvogado/` | Cadastro/credenciamento de advogados |
| Pessoa Procurador | `PessoaProcurador/` | Cadastro de procuradores |
| Pessoa Servidor | `PessoaServidor/` | Cadastro de servidores |
| Pessoa Magistrado | `PessoaMagistrado/` | Cadastro de magistrados |
| Pessoa Oficial Justiça | `PessoaOficialJustica/` | Cadastro de oficiais |
| Pessoa Conciliador | `PessoaConciliador/` | Cadastro de conciliadores |
| Pessoa Autoridade | `PessoaAutoridade/` | Cadastro de autoridades |
| Assistente Advogado | `PessoaAssistenteAdvogado/` | Cadastro de assistentes |
| Assistente Procuradoria | `PessoaAssistenteProcuradoria/` | Cadastro de assistentes |
| Consulta Pessoa | `ConsultaPessoa/` | Busca de pessoas |
| Jus Postulandi | `JusPostulandi/` | Gestão de jus postulandi |
| Atuação Advogado | `AtuacaoAdvogado/` | Gestão de atuações |
| Push (Notificações) | `PessoaPush/`, `Push/` | Notificações push |

---

## 2. PROCESSO JUDICIAL
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Cadastro de Processo | `Processo/` | Autuação e cadastro de processos |
| Petição Inicial | `Peticao/` | Protocolo de petição |
| Consulta Processual | `Consulta/` | Consulta de processos (logado) |
| Consulta Pública | `ConsultaPublica/` | Consulta sem login |
| Pesquisa | `Pesquisa/` | Busca avançada de processos |
| Painel do Usuário | `Painel/` | Painel principal (tarefas) |
| Caixa | `Caixa/` | Caixas de processos |
| Caixa Advogado/Procurador | `CaixaAdvogadoProcurador/` | Caixas específicas |
| Prioridade Processo | `PrioridadeProcesso/` | Gestão de prioridades |
| Processo Peso Parte | `ProcessoPesoParte/` | Peso para distribuição |
| Desunificação | `Desunificacao/` | Desunificação de processos |
| Transitado em Julgado | `TransitadoJulgado/` | Registro de trânsito |
| Status | `Status/` | Status do processo |

---

## 3. DISTRIBUIÇÃO
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Relatório Distribuição | `RelatorioDistribuicao/` | Relatórios de distribuição |
| Distância Máxima | `DistanciaMaximaDistribuicao/` | Configuração de distância |
| Peso Prevenção | `PesoPrevencao/` | Pesos para prevenção |
| Peso Qtd Endereço | `PesoQtdEndereco/` | Pesos por endereço |
| Motivo Redistribuição | `MotivoRedistribuicao/` | Motivos de redistribuição |
| Tipo Redistribuição | `TipoRedistribuicao/` | Tipos de redistribuição |

---

## 4. DOCUMENTOS E EDITOR
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Editor | `Editor/` | Editor de documentos jurídicos |
| Modelo Documento | `ModeloDocumento/` | Templates de documentos |
| Grupo Modelo Documento | `GrupoModeloDocumento/` | Agrupamento de modelos |
| Tipo Processo Documento | `TipoProcessoDocumento/` | Tipos de documento |
| Tipo Modelo Documento | `TipoModeloDocumento/` | Tipos de modelo |
| CSS Documento | `CssDocumento/` | Estilos de documentos |
| Impressão Múltipla | `ImpressaoMultipla/` | Impressão em lote |
| Numeração Documento | `NumeracaoDocumento/` | Numeração sequencial |
| Upload | `upload/` | Upload de arquivos |
| Assinatura | `assinatura/` | Assinatura digital de documentos |
| Link Personalizável Autos | `LinkPersonalizavelAutosDigitais/` | Links nos autos |
| Manter XSL | `ManterXSL/` | Transformações XSL |

---

## 5. EXPEDIENTES E INTIMAÇÕES
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Expediente | `Expediente/` | Gestão de expedientes |
| Consulta Expediente | `ConsultaExpediente/` | Consulta de expedientes |
| Expedientes Não Enviados | `ConsultaExpedientesNaoEnviados/` | Pendências |
| Distribuir Expediente | `DistribuirExpediente/` | Distribuição |
| Redistribuir Expediente | `RedistribuirExpediente/` | Redistribuição |
| Registro Intimação | `RegistroIntimacao/` | Registro de intimações |
| Consulta Prazos | `ConsultaPrazos/` | Controle de prazos |
| Consulta Atos Vinculação | `ConsultaAtosVinculacaoExpedientes/` | Atos vinculados |
| Resposta Advogado | `RespostaAdvogado/` | Respostas a expedientes |
| E-Carta | `ECarta/` | Carta eletrônica |
| Especialização Meio Expedição | `EspecializacaoMeioExpedicao/` | Meios de expedição |

---

## 6. AUDIÊNCIAS
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Processo Audiência | `ProcessoAudiencia/` | Designação de audiências |
| Detalhamento Audiência | `DetalhamentoAudiencia/` | Detalhes da audiência |
| Sala Audiência | `SalaAudiencia/` | Gestão de salas |
| Sala Audiência Integração | `SalaAudienciaINTEGRACAO/` | Integração com AUD |
| Tipo Audiência | `TipoAudiencia/` | Tipos de audiência |
| Tempo Audiência | `TempoAudiencia/` | Configuração de duração |
| Reserva Horário | `ReservaHorario/` | Reserva de horários |
| Sala | `Sala/` | Cadastro de salas |

---

## 7. SESSÃO DE JULGAMENTO
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Sessão Julgamento | `SessaoJulgamento/` | Gestão de sessões |
| Sessão | `Sessao/` | Cadastro de sessões |
| Pauta Julgamento | `PautaJulgamento/` | Pauta de julgamento |
| Processo Pauta Julgamento | `ProcessoPautaJulgamento/` | Processos na pauta |
| Bloqueio Pauta | `BloqueioPauta/` | Bloqueio de pauta |
| Pendência Sessão | `PendenciaSessaoJulgamento/` | Pendências |
| Publicação Sessão | `PublicacaoSessaoJulgamento/` | Publicação de resultados |
| Consulta Pública Ata | `ConsultaPublicaAtaSessaoJulgamento/` | Ata pública |
| Modelo Proclamação | `ModeloProclamacaoJulgamento/` | Modelos de proclamação |
| Tipo Sessão | `TipoSessao/` | Tipos de sessão |
| Tipo Situação Julgamento | `TipoSituacaoJulgamento/` | Situações |
| Remover Votos | `RemoverVotos/` | Remoção de votos |
| Acordão | `Acordao/` | Acórdãos |
| Revisão | `Revisao/` | Revisão de processos |
| ng2/sessao | `ng2/` | Sessão (Angular) |

---

## 8. WORKFLOW (BPM)
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Fluxo | `Fluxo/` | Gestão de fluxos jBPM |
| Variável | `Variavel/` | Variáveis de fluxo |
| Evento | `Evento/` | Eventos/movimentações |
| Solicitação Nó Desvio | `SolicitacaoNoDesvio/` | Desvios de fluxo |
| Filtro Dinâmico | `filtroDinamico/` | Filtros dinâmicos |

---

## 9. ESTRUTURA ORGANIZACIONAL
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Órgão Julgador | `OrgaoJulgador/` | Varas, Turmas |
| Órgão Julgador Colegiado | `OrgaoJulgadorColegiado/` | Turmas, Câmaras |
| Órgão Julgador Pessoa | `OrgaoJulgadorPessoa/` | Vínculo pessoa-OJ |
| Órgão Julgador Usuário | `OrgaoJulgadorUsuario/` | Vínculo usuário-OJ |
| Órgão Justiça | `OrgaoJustica/` | Tribunais |
| Localização | `Localizacao/` | Estrutura hierárquica |
| Modelo Localização | `ModeloLocalizacaoEstruturada/` | Templates |
| Cargo | `Cargo/` | Cargos |
| Jurisdição | `Jurisdicao/` | Jurisdições |
| Competência | `Competencia/` | Competências |
| Dimensão Funcional | `DimensaoFuncional/` | Dimensões |
| Dimensão Pessoal | `DimensaoPessoal/` | Dimensões pessoais |
| Gestão Diretorias Servidor | `GestaoDiretoriasServidor/` | Diretorias |
| Substituição Magistrado | `SubstituicaoMagistrado/` | Substituições |
| Impedimento/Suspeição | `ImpedimentoSuspeicao/` | Impedimentos |
| Calendário Evento | `CalendarioEvento/` | Feriados/eventos |
| Eleição | `Eleicao/` | Eleições internas |

---

## 10. TABELAS PROCESSUAIS UNIFICADAS (TPU)
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Classe Judicial | `ClasseJudicial/` | Classes processuais |
| Assunto TRF | `AssuntoTrf/` | Assuntos processuais |
| Agrupamento | `Agrupamento/` | Agrupamentos |
| Agrupamento Classe | `AgrupamentoClasseJudicial/` | Agrupamento de classes |
| Aplicação Classe | `AplicacaoClasse/` | Aplicações |
| Área | `Area/` | Áreas do direito |
| Tipo Parte | `TipoParte/` | Tipos de parte |
| Tipo Pessoa | `TipoPessoa/` | Tipos de pessoa |
| Qualificação | `Qualificacao/` | Qualificações |
| Tipo Origem | `TipoOrigem/` | Origens |
| Tipo Procedimento Origem | `TipoProcedimentoOrigem/` | Procedimentos |

---

## 11. CRIMINAL
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Informação Criminal Relevante | `InformacaoCriminalRelevante/` | ICR |
| Informação Infracional | `InformacaoInfracionalRelevante/` | Infração |
| Norma Penal | `NormaPenal/` | Normas penais |
| Dispositivo Norma | `DispositivoNorma/` | Dispositivos |
| Tipo Evento Criminal | `TipoEventoCriminal/` | Eventos criminais |
| Tipo Pena | `TipoPena/` | Tipos de pena |
| Sujeito Ativo | `SujeitoAtivo/` | Sujeitos ativos |
| Unidade Prisional | `UnidadePrisional/` | Unidades prisionais |
| Medida Socioeducativa | `MedidaSocioeducativa/` | Medidas |
| Motivo Extinção Medida | `MotivoExtincaoMedidaSocioeducativa/` | Motivos |
| Motivo Retorno Evasão | `MotivoRetornoEvasao/` | Motivos |
| Visita | `Visita/` | Visitas |

---

## 12. MANDADOS E DILIGÊNCIAS
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Central Mandado | `CentralMandado/` | Central de mandados |
| Grupo Oficial Justiça | `GrupoOficialJustica/` | Grupos de oficiais |
| Plantão Oficial Justiça | `PlantaoOficialJustica/` | Plantões |
| Tipo Diligência | `TipoDiligencia/` | Tipos de diligência |
| Tipo Resultado Diligência | `TipoResultadoDiligencia/` | Resultados |

---

## 13. PERÍCIAS
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Cadastro Perito | `CadastroPerito/` | Cadastro de peritos |
| Pauta Perícia | `PautaPericia/` | Pauta de perícias |
| Solicitar Antecipação | `SolicitarAntecipacaoPericia/` | Antecipação |
| Perito Disponibilidade | `PessoaPeritoDisponibilidade/` | Disponibilidade |
| Perito Indisponibilidade | `PessoaPeritoIndisponibilidade/` | Indisponibilidade |
| Especialidade | `Especialidade/` | Especialidades |

---

## 14. REQUISITÓRIOS (RPV/Precatórios)
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Requisitório | `Requisitorio/` | Gestão de requisitórios |
| RPV | `Rpv/` | Requisição de Pequeno Valor |
| RPV Simulação | `RpvSimulacao/` | Simulação de RPV |
| Base Cálculo IR | `BaseCalculoIr/` | Base de cálculo |
| Salário Mínimo | `SalarioMinimo/` | Tabela de salários |
| Limite Depósito Recursal | `LimiteDepositoRecursal/` | Limites |
| Natureza Execução | `NaturezaExecucao/` | Naturezas |
| Natureza Liquidação | `NaturezaLiquidacao/` | Naturezas |

---

## 15. INTEGRAÇÃO E INTERCOMUNICAÇÃO
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Intercomunicação (MNI) | `Intercomunicacao/` | Remessa entre tribunais |
| MNI Client | `MniClient/` | Cliente MNI |
| Endereços WSDL | `EnderecosWSDL/` | Configuração de WS |
| Bacen | `Bacen/` | Integração BacenJud |
| Dossiê INSS | `DossieINSS/` | Integração INSS |
| Serviços | `Servicos/` | Serviços externos |
| Formulário Externo | `FormularioExterno/` | Formulários externos |
| PSE | `PSE/` | Processo Socioeducativo |
| CSJT | `csjt/` | Integrações CSJT |
| TJPE | `TJPE/` | Customizações TJPE |

---

## 16. ESTATÍSTICAS E RELATÓRIOS
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Estatística | `Estatistica/` | Estatísticas gerais |
| Estatística Processo | `EstatisticaProcesso/` | Estatísticas processuais |
| Estatística JF | `EstatisticaProcessoJusticaFederal/` | Justiça Federal |
| Relatório Distribuição | `RelatorioDistribuicao/` | Relatório de distribuição |

---

## 17. CONFIGURAÇÃO E ADMINISTRAÇÃO
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| Parâmetro | `Parametro/` | Parâmetros do sistema |
| Operações Administrativas | `OperacoesAdministrativas/` | Operações admin |
| Checkup | `Checkup/` | Verificação de saúde |
| Nível Acesso | `NivelAcesso/` | Níveis de acesso |
| Alerta | `Alerta/` | Alertas do sistema |
| Quadro Aviso | `QuadroAviso/` | Quadro de avisos |
| Tipo Pichação | `TipoPichacao/` | Tipos de pichação |
| Tópico Síntese | `TopicoSintese/` | Tópicos de síntese |

---

## 18. CADASTROS AUXILIARES
> Documentação detalhada: (a ser criada)

| Módulo/Tela | Diretório | Função |
|---|---|---|
| CEP | `Cep/` | Cadastro de CEPs |
| Bairro | `Bairro/` | Cadastro de bairros |
| Estado Civil | `EstadoCivil/` | Estados civis |
| Escolaridade | `Escolaridade/` | Escolaridades |
| Etnia | `Etnia/` | Etnias |
| Profissão | `Profissao/` | Profissões |
| Ramo Atividade | `RamoAtividade/` | Ramos de atividade |
| Relação Pessoal | `RelacaoPessoal/` | Relações pessoais |
| Tipo Relação Pessoal | `TipoRelacaoPessoal/` | Tipos de relação |
| Tipo Contato | `TipoContato/` | Tipos de contato |
| Meio Contato | `MeioContato/` | Meios de contato |
| Tipo Documento Identificação | `TipoDocumentoIdentificacao/` | Tipos de documento |
| Tipo Endereço | `TipoEndereco/` | Tipos de endereço |
| Tipo Certidão | `TipoCertidao/` | Tipos de certidão |
| Emitir Certidão | `EmitirCertidao/` | Emissão de certidões |
| Motivo Isenção | `MotivoIsencao/` | Motivos de isenção |
| Contestação Padrão | `ContestacaoPadrao/` | Contestações padrão |
| Entidade | `Entidade/` | Entidades |
| Defensoria | `Defensoria/` | Defensorias |
| Procuradoria | `Procuradoria/` | Procuradorias |
| Órgão Procedimento Originário | `OrgaoProcedimentoOriginario/` | Procedimentos |

---

## Resumo Quantitativo

| Domínio | Módulos/Telas | Complexidade |
|---|---|---|
| Usuários e Autenticação | 22 | 🔴 Alta |
| Processo Judicial | 13 | 🔴 Alta |
| Distribuição | 6 | 🟡 Média |
| Documentos e Editor | 12 | 🔴 Alta |
| Expedientes e Intimações | 11 | 🔴 Alta |
| Audiências | 8 | 🟡 Média |
| Sessão de Julgamento | 13 | 🔴 Alta |
| Workflow (BPM) | 5 | 🔴 Alta |
| Estrutura Organizacional | 16 | 🟡 Média |
| Tabelas Processuais (TPU) | 11 | 🟢 Baixa |
| Criminal | 12 | 🟡 Média |
| Mandados e Diligências | 5 | 🟡 Média |
| Perícias | 6 | 🟡 Média |
| Requisitórios (RPV) | 8 | 🟡 Média |
| Integração | 10 | 🔴 Alta |
| Estatísticas e Relatórios | 4 | 🟢 Baixa |
| Configuração e Admin | 8 | 🟢 Baixa |
| Cadastros Auxiliares | 20 | 🟢 Baixa |
| **TOTAL** | **~180** | — |

---

## Ordem de Documentação Sugerida (por criticidade)

1. ✅ `modulo-usuarios.md` — Concluído
2. ⬜ `modulo-processos.md` — Processo Judicial (core do sistema)
3. ⬜ `modulo-documentos.md` — Documentos e Editor
4. ⬜ `modulo-workflow.md` — Workflow/BPM (jBPM)
5. ⬜ `modulo-expedientes.md` — Expedientes e Intimações
6. ⬜ `modulo-sessao-julgamento.md` — Sessão de Julgamento
7. ⬜ `modulo-distribuicao.md` — Distribuição
8. ⬜ `modulo-audiencias.md` — Audiências
9. ⬜ `modulo-integracao.md` — Integração e Intercomunicação
10. ⬜ `modulo-criminal.md` — Criminal
11. ⬜ `modulo-estrutura-organizacional.md` — Estrutura Organizacional
12. ⬜ `modulo-mandados.md` — Mandados e Diligências
13. ⬜ `modulo-pericias.md` — Perícias
14. ⬜ `modulo-requisitorios.md` — Requisitórios (RPV)
15. ⬜ `modulo-estatisticas.md` — Estatísticas
16. ⬜ `modulo-configuracao.md` — Configuração e Admin
17. ⬜ `modulo-cadastros-auxiliares.md` — Cadastros Auxiliares
18. ⬜ `modulo-tpu.md` — Tabelas Processuais Unificadas
