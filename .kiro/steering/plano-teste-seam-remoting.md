---
inclusion: manual
---
# Plano de Teste - Remoção do Seam Remoting + Correções de CORS

Cronograma e casos de teste para validar o cherry-pick do PJEII-28508 e as correções de CORS/login feitas em conjunto. Referência complementar ao resumo em `seguranca-seam-remoting-cors.md`.

---

## Cronograma

| Fase | Duração estimada | Atividade | Depende de |
|---|---|---|---|
| **Fase 0** | 15 min | Preparação do ambiente (build, deploy, dados de apoio) | — |
| **Fase 1** | 15 min | Testes de segurança (filtro de bloqueio do Remoting) | Fase 0 |
| **Fase 2** | 20 min | Teste da tela de login | Fase 0 |
| **Fase 3** | 40 min | Testes dos editores (Estrutura de Documento, Modelo por Magistrado) | Fase 0, dado de apoio (estilo CSS) |
| **Fase 4** | 40 min | Testes dos editores do Painel do Secretário de Sessão | Fase 0, sessão de julgamento aberta |
| **Fase 5** | 20 min | Testes de CORS com o front-end Angular (PJe 2.0) | Fase 0, Angular rodando |
| **Fase 6** | 10 min | Regressão rápida (build limpo + smoke test geral) | Fases 1-5 concluídas |

**Tempo total estimado: ~2h40min** (pode ser paralelizado entre fases 1-3 e 4-5 se houver mais de um testador).

---

## Fase 0 — Preparação do Ambiente

### Local
Terminal do projeto (`c:\dev\pje`).

### Como executar

```powershell
# 1. Build do módulo web
mvn clean package -DskipTests -pl pje-web -am

# 2. Subir o JBoss 1G (task do VS Code "Start JBoss 1G" ou:)
.vscode\start-dev.bat
```

### Critério de sucesso
- Build sem erro.
- Log do JBoss mostra `JBoss ... started` sem exceptions de deploy.
- `http://localhost:8080/pje/login.seam` carrega a tela de login.

---

## Fase 1 — Segurança: Filtro de Bloqueio do Seam Remoting

**Objetivo:** confirmar que os endpoints exploráveis do Seam Remoting (CVE-2013-6447, CVE-2013-6448, CVE-2014-0149) retornam 403, e que o recurso estático necessário (`remote.js`) continua acessível.

### Caso 1.1 — Bloqueio de `interface.js` (enumeração de classes)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/seam/resource/remoting/interface.js` |
| **Como forçar** | Requisição GET direta (navegador, `curl` ou Postman) |
| **Comando** | `curl -i http://localhost:8080/pje/seam/resource/remoting/interface.js` |
| **Resultado esperado** | `HTTP/1.1 403 Forbidden` |

### Caso 1.2 — Bloqueio de `execute` (XXE / execução remota)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/seam/resource/remoting/execute` |
| **Como forçar** | `curl -i -X POST http://localhost:8080/pje/seam/resource/remoting/execute` |
| **Resultado esperado** | `HTTP/1.1 403 Forbidden` |

### Caso 1.3 — Bloqueio de `poll` e `subscription` (XSS nos envelopes)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/seam/resource/remoting/poll` e `.../subscription` |
| **Como forçar** | `curl -i http://localhost:8080/pje/seam/resource/remoting/poll`<br>`curl -i http://localhost:8080/pje/seam/resource/remoting/subscription` |
| **Resultado esperado** | `HTTP/1.1 403 Forbidden` em ambos |

### Caso 1.4 — Liberação de `resource/remote.js` (não deve quebrar)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/seam/resource/remoting/resource/remote.js` |
| **Como forçar** | `curl -i http://localhost:8080/pje/seam/resource/remoting/resource/remote.js` |
| **Resultado esperado** | `HTTP/1.1 200 OK`, corpo com conteúdo JavaScript (usado pelo plugin `autotexto` do editor) |

---

## Fase 2 — Tela de Login (`loginOld.xhtml`)

**Objetivo:** validar a substituição do Seam Remoting por `a:jsFunction` no token de assinatura, e o fix do link "Modo de assinatura".

### Caso 2.1 — Link "Modo de assinatura" funcional

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/loginOld.seam` |
| **Como forçar** | Abrir DevTools (F12) → Console. Clicar no link **"Modo de assinatura"** (perto do botão "Certificado Digital"). |
| **Resultado esperado** | Abre o modal de escolha de modo de operação (Java Applet / PJeOffice). Nenhum erro no console. |
| **Se falhar** | Nada abre ao clicar → verificar se `onclick` do link ainda é `ENV_PJE2_CLIENTE_URL()` em vez de `mostrarMpModoOperacao()`. |

### Caso 2.2 — Atualização assíncrona do token de assinatura

| | |
|---|---|
| **Local** | Mesma página, Console do DevTools |
| **Como forçar** | Digitar `updateToken();` no console e pressionar Enter. |
| **Resultado esperado** | Console mostra `undefined` como retorno (normal, é chamada assíncrona via a4j). Após ~1s, inspecionar o elemento `tokenAssinatura` (Elements/Inspecionar) e confirmar que o valor foi atualizado/renderizado. |
| **Se falhar** | Erro `updateToken is not defined` → função `a:jsFunction` não foi carregada; verificar se o formulário `editorForm`/`h:form` do topo da página está presente no HTML renderizado. |

---

## Fase 3 — Editores com Estilos via EL (não mais Seam Remoting)

**Objetivo:** validar que `getEstilosJson()` alimenta corretamente o TinyMCE nas 4 telas migradas.

### Dado de apoio obrigatório (executar uma vez antes de tudo)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/CssDocumento/listView.seam` (URL direta — tela oculta do menu) |
| **Como forçar** | Login como administrador → acessar a URL diretamente → clicar **Novo** → preencher Nome=`Padrão`, CSS=`font-family: Arial; font-size: 12pt;`, marcar checkbox **Padrão**, Situação=**Ativo** → **Incluir**. |
| **Resultado esperado** | Registro aparece na listagem. Sem este passo, os casos 3.x e 4.x falham com `Cannot read properties of undefined (reading 'conteudo')`. |

### Caso 3.1 — Editor de Estrutura de Documento

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/Editor/EstruturaDocumento/listView.seam` |
| **Como forçar** | Clicar **Novo** (ou editar existente) → na seção "Seleção de Tópicos", clicar na seta (adicionar tópico da lista à direita) ou no lápis (editar tópico já vinculado) → modal `mpEditarTopico` abre com iframe do editor. |
| **Resultado esperado** | TinyMCE carrega com barra completa (bold, itálico, tabela, `formatparagraph`). Sem erros no console. Digitar texto → Salvar → reabrir o tópico → texto persistido. |
| **Se falhar** | Erro no console mencionando `estilo.conteudo` → dado de apoio (estilo padrão) não foi cadastrado. |

### Caso 3.2 — Editor de Modelo de Tópicos por Magistrado

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/Editor/ModeloMagistrado/listView.seam` |
| **Como forçar** | Selecionar um magistrado no combo → clicar em um item na árvore "Tópicos disponíveis" → editor carrega no painel direito. |
| **Resultado esperado** | Editor renderiza sem erro. Testar botão **"Utilizar modelo padrão"** e botão **Salvar**. |

---

## Fase 4 — Editores do Painel do Secretário de Sessão

**Objetivo:** validar `conteudoDispSessao.xhtml` e `conteudoDispVoto.xhtml`, que exigem contexto de sessão de julgamento ativa.

### Pré-requisito
Sessão de julgamento aberta na data atual, com ao menos 1 processo pautado. Usuário com papel de secretário de sessão OU magistrado.

### Caso 4.1 — Via Painel do Secretário (fluxo completo)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/Painel/SecretarioSessao/painelSecretarioSessao.seam` |
| **Como forçar** | Login como secretário de sessão → abrir a sessão do dia → apregoar/selecionar um processo → popup `popupPainelSecretarioSessao.xhtml` abre com os dois editores (dispositivo da sessão + dispositivo do voto). |
| **Resultado esperado** | Ambos editores carregam sem erro no console. Digitar texto em cada um → inspecionar (DevTools) os campos ocultos `hidConteudoDispSessao` e `hidConteudoDispVoto` no formulário pai → valor deve mudar conforme digitado (evento `onchange_callback`). |

### Caso 4.2 — Via Magistrado (rota alternativa, mais rápida para testar)

| | |
|---|---|
| **Local** | `http://localhost:8080/pje/PautaJulgamento/voto/popupVotoProcessoPauta.seam?idProcesso=<ID>&idPautaSessao=<ID>` |
| **Como forçar** | Substituir `<ID>` pelos IDs de um processo pautado ainda sem voto assinado. Acessar a URL logado como magistrado. |
| **Resultado esperado** | Mesma tela de editores (`tabsDocumentosSecretario.xhtml`) carrega sem erro, quando `authenticator.getOrgaoJulgadorAtual() == null` e o voto não está assinado. |

---

## Fase 5 — CORS com o Front-end Angular (PJe 2.0)

**Objetivo:** validar as duas correções no `CorsFilter.java` (preflight não repassado ao Seam; comparação de origin case-insensitive).

### Pré-requisito
Angular rodando em `localhost:4200` (ou hostname configurado), JBoss 1G rodando, `ENV_PJE2_CLIENTE_URL` setado (ver `.vscode/start-dev.bat`).

### Caso 5.1 — Preflight isolado (sem navegador)

| | |
|---|---|
| **Local** | Terminal PowerShell |
| **Como forçar** | ```powershell<br>$h=@{'Origin'='http://tjpe295846.tjpe.gov.br:4200';'Access-Control-Request-Method'='GET'}<br>Invoke-WebRequest -Uri 'http://localhost:8080/pje/seam/resource/rest/pje-legacy/usuario/currentUser' -Method OPTIONS -Headers $h -UseBasicParsing``` |
| **Resultado esperado** | Resposta HTTP 200 com header `Access-Control-Allow-Origin` presente e igual à origin enviada (mesmo com host em minúsculas). |

### Caso 5.2 — Fluxo completo no navegador

| | |
|---|---|
| **Local** | `http://<hostname>:4200/#/painel-usuario-interno` |
| **Como forçar** | Login com usuário magistrado/servidor → abrir DevTools (Console + Network) → navegar até o painel. |
| **Resultado esperado** | Requisições `GET /pje/seam/resource/rest/pje-legacy/usuario/currentUser` e `.../usuario/visibilidade` retornam 200, sem mensagem `No 'Access-Control-Allow-Origin' header is present` no console. |
| **Se falhar** | Rebuild + redeploy + restart do JBoss (classe pode estar desatualizada no WAR). |

---

## Fase 6 — Regressão Rápida (Smoke Test)

**Objetivo:** garantir que nada mais quebrou fora do escopo direto das mudanças.

| Caso | Local | Como forçar | Resultado esperado |
|---|---|---|---|
| 6.1 | `http://localhost:8080/pje/login.seam` | Login normal com CPF/senha | Login funciona, redireciona ao painel |
| 6.2 | Painel do usuário | Abrir qualquer processo | Autos digitais abrem normalmente |
| 6.3 | `Processo/cadastrar.seam` | Cadastrar processo de teste | Fluxo de autuação sem erro |
| 6.4 | Qualquer tela com editor CKEditor (fora do escopo do cherry-pick) | Abrir editor de petição/minuta | Editor moderno (CKEditor) não foi afetado — deve continuar funcionando normalmente |

---

## Tabela-Resumo de Execução

| Fase | Caso | Local (URL) | Forçar via | Resultado |
|---|---|---|---|---|
| 1 | 1.1 | `/seam/resource/remoting/interface.js` | `curl` GET | 403 |
| 1 | 1.2 | `/seam/resource/remoting/execute` | `curl` POST | 403 |
| 1 | 1.3 | `/seam/resource/remoting/poll`, `/subscription` | `curl` GET | 403 |
| 1 | 1.4 | `/seam/resource/remoting/resource/remote.js` | `curl` GET | 200 |
| 2 | 2.1 | `/loginOld.seam` | Clique no link "Modo de assinatura" | Modal abre |
| 2 | 2.2 | `/loginOld.seam` (console) | `updateToken()` no DevTools | Campo atualizado |
| 3 | dado | `/CssDocumento/listView.seam` | Cadastro manual | Estilo padrão criado |
| 3 | 3.1 | `/Editor/EstruturaDocumento/listView.seam` | Editar tópico → editor abre | Sem erro, salva |
| 3 | 3.2 | `/Editor/ModeloMagistrado/listView.seam` | Selecionar magistrado + tópico | Sem erro, salva |
| 4 | 4.1 | `/Painel/SecretarioSessao/painelSecretarioSessao.seam` | Apregoar processo em sessão | Editores sincronizam |
| 4 | 4.2 | `/PautaJulgamento/voto/popupVotoProcessoPauta.seam?...` | Acesso direto via magistrado | Editores carregam |
| 5 | 5.1 | Terminal (PowerShell) | `Invoke-WebRequest -Method OPTIONS` | Header CORS presente |
| 5 | 5.2 | `<host>:4200/#/painel-usuario-interno` | Navegação normal + DevTools | Sem erro CORS |
| 6 | 6.1-6.4 | Diversos | Uso normal do sistema | Sem regressão |

---

## Critério de Aceite Final

A implementação é considerada validada quando:
- [ ] Todos os casos da Fase 1 retornam os códigos HTTP esperados (403/200).
- [ ] Fase 2 sem erros de JS no console.
- [ ] Fase 3 e 4: todos os editores carregam e persistem conteúdo sem exceptions.
- [ ] Fase 5: nenhum erro de CORS no console do Angular.
- [ ] Fase 6: nenhuma regressão perceptível no fluxo normal do sistema.
