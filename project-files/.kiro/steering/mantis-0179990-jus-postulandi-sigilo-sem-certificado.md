---
inclusion: manual
---
# Mantis 0179990 - Jus Postulandi (login/senha) ainda visualiza processos sigilosos

## Status

**Correção mínima IMPLEMENTADA e COMMITADA pelo desenvolvedor, atrás de parâmetro desligado por padrão.**
- Commit: `a1a33a7085b` na branch `2.11.1.0_TJPE_v11.1.0.141.18672_M179990` (6 arquivos, +47/-2).
- A migration foi renomeada no commit para `PJE_2.11.1.0_097__DML_CRIA_PARAMETRO_BLOQUEAR_JUS_POSTULANDI_SIGILOSO_SEM_CERTIFICADO.sql`
  (o `_094` estava ocupado por outra migration na branch atual). Onde esta doc diz `_094`, ler `_097`.
- A branch de trabalho em que a doc foi gerada (`...141.18763`) NÃO contém essa alteração; ela está só na branch `..._M179990`.
Ver seção "Implementação realizada". O restante da proposta (acervo, documentos/expedientes
em processo público) continua pendente das "Decisões pendentes".

## Mantis

**0179990** - USUÁRIO JUS POSTULANDI - ALTERAÇÃO DAS PERMISSÕES DE ACESSO A PROCESSOS SIGILOSOS
(Projeto PJe Interno, categoria Erro, TO-DO, relator jasantj, SUSIS-II, sem script/Flyway).

- Origem: o **0171442** (retificação das permissões do Jus Postulandi) foi **negado pela
  gerência**. O 0179990 reabre o tema pedindo a restrição de sigilo.
- Anexos (baixar com `scripts/mantis-anexo.sh 179990 <id>`): 70393 `1G.png`, 70394 `2G.png`,
  70395 PDF da IN TJPE 20/2021.

### Regra normativa (IN TJPE 20/2021, art. 1º)

| § | Restrição para Jus Postulandi com login e senha, sem certificado |
|---|---|
| 1º | Consulta apenas processos em que figura como parte |
| 2º | **Não pode ver documentos, expedientes, partes ou processos sigilosos, mesmo constando na lista de visibilidade** |
| 3º | Não assina petições/documentos, não protocola, não responde expedientes (fora do escopo do 0179990) |
| 4º | Sem serviços externos que exijam certificado (OAB, Receita) |

### Reprodução (relator)

1. 1G ou 2G de homologação, usuário `04769750420` (perfil JusPostulandi).
2. Painel > painel do representante processual > menu Acervo.
3. Abrir `0094659-61.2023.8.17.2001` (1G) e `0019858-61.2025.8.17.9000` (2G).
4. Resultado: autos abrem, com cronologia e documentos (URL `listProcessoCompletoAdvogado.seam`).

## Dados confirmados em homologação (consulta somente leitura)

| | 1G | 2G |
|---|---|---|
| `id_processo_trf` | 5560484 | 853346 |
| `in_segredo_justica` / `cd_nivel_acesso` | true / 1 | true / 1 |
| `cd_processo_status` | D | D |
| Usuário em `tb_proc_visibilida_segredo` | sim | sim |
| Usuário em `tb_processo_parte` | polo ativo, parte principal, ativo | polo ativo, parte principal, ativo |
| `id_usuario` | 4309686 | 977629 |

Os dois processos são sigilosos e o usuário é parte **e** visualizador explícito. Não foi
verificado se o login dos prints usou certificado (não há indício: é o perfil login/senha).

## Causa raiz (hipótese sustentada pelo código)

Não existe, no fluxo de autos, a regra "Jus Postulandi sem certificado não vê sigiloso".

| Ponto | Arquivo | Comportamento atual |
|---|---|---|
| Restrição da página | `listProcessoCompletoAdvogado.page.xml` | `processoTrfHome.beforeCheckVisibilidadeProcesso() and consultaProcessualAction.verificarVisualizacaoProcesso(...)` |
| Sigilo na página | `ProcessoTrfHome.beforeCheckVisibilidadeProcesso` | Sigiloso: libera se `permiteAbrirTarefa()` ou se `recuperarProcessoComVisibilidade` achar o processo |
| Critério de sigilo | `ProcessoJudicialManager.limitarSigilosos` | Externo sem procuradoria: `naoSigiloso OR visualizadores.idPessoa IN (usuário) OR representante de visualizador`. Sem teste de Jus Postulandi/certificado |
| Verificação de acesso | `ConsultaProcessualAction.verificarVisualizacaoProcesso(Integer)` e `RecuperarUrlAutosDigitaisService.verificarVisualizacaoProcesso` | Para Jus Postulandi só checa se é parte ou tem expediente aberto (afeta aviso de terceiro/limite diário). Não trata sigilo nem certificado |
| Link dos autos | `RecuperarUrlAutosDigitaisService.recuperar` | Se for parte, vai para autos completos (`getUrlUsuarioExterno`); só cai na consulta pública (`getUrlJusPostulandi`) quando `verificarVisualizacaoProcesso` retorna true |
| Painel/acervo | `ProcessoFilter.CONDITION_JUS_POSTULANDI` + filtro de segredo | Mostra processo em que é parte sem representante; segredo libera quem está na visibilidade explícita. Sem certificado |
| `beforeCheckVisibilidadeProcessoAutos` | `ProcessoTrfHome` | Mesmo `recuperarProcesso`, sem certificado (usado por `RecuperarUrlAutosDigitaisController`) |

Checagens de certificado hoje existentes (`Authenticator.isLogouComCertificado()`, que lê
`PjeIdentity.logouComCertificado`) são pontuais e não cobrem este caso:
`ProcessoDocumentoManager` (~l.1020, exclui documentos sigilosos), MNI
(`IntercomunicacaoService` v222/v223), `ConsultaProcessualAction`/`ConsultaProcessoTrfSemFiltroAction`
(só advogado terceiro). Nesses, o perfil Jus Postulandi não é tratado.

Detecção de perfil: `Authenticator.isJusPostulandi()` -> `PapelService.isJusPostulandi()`
(papel atual). Há também `Authenticator.hasRole(Papeis.JUS_POSTULANDI)`.

## Proposta de correção (não aplicada)

Criar critério único, por exemplo em `Authenticator`:
`isJusPostulandiSemCertificado() = isJusPostulandi() && !Boolean.TRUE.equals(isLogouComCertificado())`.

1. `ProcessoJudicialManager.limitarSigilosos`: nesse caso, aplicar só `naoSigiloso`.
   Cobre `recuperarProcesso` e, por consequência, os dois `beforeCheckVisibilidade*`.
2. `ProcessoTrfHome.beforeCheckVisibilidadeProcesso` (e `...Autos`): negar processo sigiloso
   para esse perfil, inclusive o ramo `permiteAbrirTarefa()`.
3. Acervo/painel: não listar (ou não abrir) sigilosos para esse perfil. Verificar como o
   filtro `segredoJustica` e a consulta do painel são montados antes de decidir.
4. Documentos, expedientes e partes sigilosos dentro de processo público (§2º cita esses itens):
   reaproveitar o padrão de `ProcessoDocumentoManager` (~l.1020).
5. `RecuperarUrlAutosDigitaisService.recuperar`: avaliar encaminhar para a consulta pública
   quando o processo for sigiloso e o perfil for Jus Postulandi sem certificado.

Atenção (regras do projeto): arquivos `.java` são ISO-8859-1 (editar via programa Java
auxiliar, ver `editar-arquivos-iso8859`); `createNativeQuery` não aplica Hibernate Filters
(ver `seguranca-row-level`); sem commit/push automático.

## Decisões pendentes (relator/usuário)

- Alcance: só processos sigilosos, ou também documentos/expedientes/partes sigilosos em
  processo público?
- Comportamento ao negar: sumir do acervo ou listar sem permitir abrir (o mesmo de quem não é parte)?
- §3º (assinar, protocolar, responder expedientes) fica fora deste mantis, pois estava no 0171442 (negado). Confirmar.
- Relação com o 0170833 (acesso do Jus Postulandi a sigilosos só com expediente) e com o
  0171442: confirmar a versão em que o relator esperava a restrição ("junho/2026"). Não foi
  encontrado commit dessa correção no branch `2.11.1.0_TJPE_v11.1.0.141.18672`.

## Como validar após implementar

1. Jus Postulandi (login/senha) em processo sigiloso em que é parte e visualizador: não abre
   os autos (1G e 2G), nem por URL direta com `ca`.
2. Mesmo usuário com certificado: comportamento sem regressão.
3. Jus Postulandi em processo não sigiloso em que é parte: continua abrindo.
4. Advogado, servidor, magistrado e procurador em sigilosos: sem alteração.
5. Conferir painel/acervo, `listProcessoCompletoAdvogado.seam`, `ng2 autos-digitais` e
   `ConsultaPublica/DetalheProcessoConsultaPublica`.

## Arquivos relacionados

| Arquivo | Papel |
|---|---|
| `pje-web/.../Processo/ConsultaProcesso/Detalhe/listProcessoCompletoAdvogado.page.xml` | Restrição da página de autos |
| `pje-web/.../cliente/home/ProcessoTrfHome.java` (`beforeCheckVisibilidadeProcesso*`) | Decisão de acesso ao processo |
| `pje-web/.../nucleo/manager/ProcessoJudicialManager.java` (`limitarSigilosos`, `recuperarProcesso`) | Critério de sigilo |
| `pje-web/.../view/ConsultaProcessualAction.java` | `verificarVisualizacaoProcesso` |
| `pje-web/.../nucleo/manager/pesquisaprocessual/RecuperarUrlAutosDigitaisService.java` | URL dos autos por perfil |
| `pje-web/.../nucleo/manager/ProcessoDocumentoManager.java` (~l.1020) | Padrão de filtro por certificado |
| `pje-comum/.../entidades/filters/ProcessoFilter.java` (`CONDITION_JUS_POSTULANDI`) | Filtro row-level do perfil |
| `pje-web/.../ibpm/home/Authenticator.java` | `isJusPostulandi`, `isLogouComCertificado` |

Ver também: `seguranca-row-level`, `mantis-0179927-sessao-julgamento-sem-permissao-autos-sigiloso`,
`fix-sigilo-documento-sem-login`.

## Como a lista de visibilidade é preenchida (verificado no código)

Gravação centralizada em `ProcessoJudicialService.acrescentaVisualizador(processo, pessoa, procuradoria[, flush])`:
só grava se o processo é segredo de justiça e a pessoa ainda não está na lista. **Não há
regra por tipo de perfil** (advogado, Jus Postulandi, procuradoria): quem entra é decidido
pelo chamador, e só a procuradoria é guardada junto.

| Quando | Quem entra | Onde |
|---|---|---|
| Processo vira sigiloso | Magistrado logado + **todas as partes do polo ativo** + fiscal da lei (NR 451) | `ProcessoTrfHome.definirVisibilidadeSegredoJustica` -> `habilitarVisibilidadePartesPoloAtivoFiscalLei` |
| Autuação/protocolo de processo sigiloso | Partes do polo ativo + fiscal da lei | `ProcessoTrfHome` (~l.7395) |
| Parte cadastrada/reativada em processo sigiloso | Só se a parte for do **polo ativo** (ou fiscal da lei) | `ProcessoParteHome.habilitarVisualizacaoSegredoJustica` (~l.3253) -> `habilitarVisibilidadeSePartePoloAtivoFiscalLei` |
| Representante cadastrado | Só se marcado `cadastraVisualizador` na tela | `ProcessoParteHome` (~l.1262) |
| Intimação/expediente em processo sigiloso | Destinatário e advogados, se `nivelAcesso <= pje:nivelSigiloLimiteParaAcrescimoDestinatario` | `AtoComunicacaoService` (~l.1332 e ~3513) |
| API de cadastro de partes | Parte do polo ativo | `CadastroPartesRestController` (~l.604) |
| Ações manuais | Qualquer pessoa/OJ/todas as partes | `ProcessoJudicialAction`, `liberarVisualizacaoTodasPartes` |
| Processo deixa de ser sigiloso | Todos removidos | `removerTodosVisualizadores` |

Conclusão: o Jus Postulandi entra na lista **por ser parte do polo ativo** (e pela intimação,
se o nível de sigilo for <= 1). Isso é regra geral do PJe (NR 451) e explica o estado dos
dois processos dos prints. O MNI (`IntercomunicacaoService`) não grava a lista; só usa
`isLogouComCertificado()` para não devolver o binário de documento sigiloso.

## Parâmetros existentes (homologação 1G) - nenhum cobre este caso

| Parâmetro | Valor (hml 1G) | Efeito real |
|---|---|---|
| `PJE_BLOQUEAR_ADVOGADO_TERCEIRO_SEM_CERTIFICADO` | true | Só **advogado terceiro** (não parte) sem certificado. `ConsultaProcessualAction` (~l.355) e `ConsultaProcessoTrfSemFiltroAction` (~l.296). Não afeta a lista nem o Jus Postulandi |
| `pje:nivelSigiloLimiteParaAcrescimoDestinatario` | 1 | Até qual nível o destinatário de ato de comunicação entra na lista |
| `pje:juspostulandi:possuiRepresentante:registrarCiencia` | false | Jus Postulandi com representante registrar ciência |
| `modoRegistraAdvogadoVisualizadorProcesso` | true | Só liga o log de inclusão/remoção de visualizador (advogado) |
| `pje:nivelAcessoRemoverVisualizacaoSegredoJustica` | (não listado) | Consumidores não verificados |
| `pje:conteudo:sigiloso` / `pje:consultadocumentossigilosos` | -/true | Conteúdo sigiloso na consulta pública (não verificado para este caso) |
| `loginComCertificado` | false | Não verificado onde é lido |

Não existe parâmetro "Jus Postulandi sem certificado não vê sigiloso". A correção exige
código (ou um parâmetro novo para ligar/desligar a regra, se a gerência quiser
flexibilidade, nos moldes de `PJE_BLOQUEAR_ADVOGADO_TERCEIRO_SEM_CERTIFICADO`).

## Opção de implementação

Além do critério por perfil em `limitarSigilosos` / `beforeCheckVisibilidadeProcesso`,
**não** convém só deixar de gravar o Jus Postulandi na lista: a lista também vale quando ele
loga com certificado, e dados antigos já estão gravados. O bloqueio deve ser na leitura.

## Implementação realizada (mínima, com liga/desliga)

Parâmetro novo: **`pje:juspostulandi:bloquearSigilosoSemCertificado`** (`true`/`false`).
Ausente ou `false` = comportamento atual. Migration insere com `false`; o tribunal ativa
em `Parametro/listView.seam` quando quiser aplicar a IN.

Regra: `Authenticator.isJusPostulandi() && !isLogouComCertificado() && parâmetro = true`
=> processo sigiloso é tratado como não visível, mesmo sendo parte e visualizador.

| Arquivo | Alteração |
|---|---|
| `pje-web/.../nucleo/Parametros.java` | Constante `PJE_BLOQUEAR_JUS_POSTULANDI_SIGILOSO_SEM_CERTIFICADO` |
| `pje-web/.../cliente/util/ParametroUtil.java` | `isBloqueioJusPostulandiSigilosoSemCertificado()` (estático, padrão false) |
| `pje-web/.../ibpm/home/Authenticator.java` | `isBloqueadoSigilosoJusPostulandiSemCertificado()` |
| `pje-web/.../nucleo/manager/ProcessoJudicialManager.java` | `limitarSigilosos`: usa só `naoSigiloso` quando a regra vale (cobre `recuperarProcesso` e `beforeCheckVisibilidadeProcessoAutos`) |
| `pje-web/.../cliente/home/ProcessoTrfHome.java` | `beforeCheckVisibilidadeProcesso`: em processo sigiloso, nega antes de `permiteAbrirTarefa()` |
| `pje-comum/.../migrations/2.11.1.0/PJE_2.11.1.0_094__DML_CRIA_PARAMETRO_BLOQUEAR_JUS_POSTULANDI_SIGILOSO_SEM_CERTIFICADO.sql` | Cria o parâmetro (idempotente, `false`) |

Verificado: compilação dos 5 `.java` com `javac` contra `target/classes` e jars do `.m2`
(o `mvn -o` não resolve plugins offline); sem bytes `EF BF BD`; diff só com as linhas da mudança.
Não verificado: execução na aplicação, migration no Flyway e testes funcionais.

Fora do escopo desta entrega (pendente de decisão): listagem do acervo/painel, documentos,
expedientes e partes sigilosos dentro de processo público, e o redirecionamento do link
(`RecuperarUrlAutosDigitaisService`). O processo ainda pode aparecer no acervo; ao abrir, é negado.

### Teste

1. Parâmetro `false`: nada muda (Jus Postulandi ainda abre o sigiloso).
2. Parâmetro `true`, Jus Postulandi login/senha: `0094659-61.2023.8.17.2001` (1G) e
   `0019858-61.2025.8.17.9000` (2G) não abrem os autos.
3. Parâmetro `true`, mesmo usuário com certificado: abre normalmente.
4. Parâmetro `true`, processo não sigiloso em que é parte: abre.
5. Advogado, servidor, magistrado: sem alteração.

## Usuários de teste (homologação 1G, processo 0094659-61.2023.8.17.2001, `id_processo_trf` 5560484)

Para validar `beforeCheckVisibilidadeProcesso` sem quebrar as validações existentes (parâmetro
desligado = estado inicial). O processo estava na tarefa "Arquivo definitivo [AV]", localização
12339 (4ª Vara de Família e Registro Civil da Capital, OJ 139). Logins são os CPFs (`ds_login`).

| Objetivo | Usuário | Motivo |
|---|---|---|
| `permiteAbrirTarefa` = true | `01033969508` LUCIANO ALMEIDA LIMA (`AssesFam`, 4ª Vara de Família) | Localização bate com a tarefa; `AssesFam` tem `pje:visualizaSigiloso` |
| `permiteAbrirTarefa` = false e `recuperarProcessoComVisibilidade` = true | `07968014441` AMANDA PINTO RODRIGUES DE SIQUEIRA (advogada, polo passivo); alternativa `93349580491` Paulo Marcelo Bacelar Paiva | Estão na lista de visibilidade e não têm localização interna |
| Ambos false | `39319913854` RHUAN DERGLEY DA SILVA (advogado); alternativas `00500584281`, `77323777704` | Não são parte nem visualizador |
| Servidor com `permiteAbrirTarefa` = false | `04352979457` BLANIA LEUCHTEMBERG DE OLIVEIRA (`AssesFam`, 1ª Vara de Família) | Tem o papel de sigilo, mas outra vara |
| Variação | `05320671423`, `07378931411` (`Asses`, 4ª Vara) | Sem `pje:visualizaSigiloso`, daria false mesmo na localização certa |
| Regra do 0179990 | `04769750420` WILTON BERNARDINO DA SILVA (Jus Postulandi, polo ativo, visualizador) | Parâmetro `true` + sem certificado: os dois métodos devem dar false |

Limites: papéis cruzados pela tabela de grupos de papéis (`acl.tb_papel_grupo`); não confirmei
outras localizações dos usuários, nem se estão ativos para login. A tarefa do processo pode
ter mudado desde a consulta (`select * from client.tb_processo_tarefa where id_processo_trf = 5560484`).
Os métodos não foram executados; é uma seleção por código e banco.

## Texto sugerido para o Mantis

Resumo em linguagem não técnica (causa, correção, parâmetro, roteiro de teste e limites)
foi redigido na conversa e pode ser reaproveitado. Pontos-chave: o Jus Postulandi entra pela
lista de visibilidade por ser parte; o bloqueio é por perfil + ausência de certificado; o
parâmetro vem `false`; acervo/painel ainda lista o processo e a abertura é negada; §3º/§4º
da IN ficaram fora.
