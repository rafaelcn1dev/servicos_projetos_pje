---
inclusion: manual
---
# Remoção do Seam Remoting (PJEII-28508) + Correções de CORS - Resumo e Guia de Teste

## Contexto

Cherry-pick do commit `ace8f88bfa824a76c501e1e5153ddcfeaee73745` ([PJEII-28508] [Seguranca] Remocao do Seam Remoting exposto - CVE-2013-6447/6448, CVE-2014-0149) para a branch `2.11.1.0_TJPE_v11.1.0.10.194_M176370`, seguido de investigação e correção de bugs de CORS e de um bug funcional na tela de login descobertos durante os testes locais.

---

## 1. Cherry-pick do PJEII-28508

### O que o commit original faz

| Mudança | Arquivo(s) |
|---|---|
| Estilos dos editores migrados de Seam Remoting para EL server-side (`getEstilosJson()` via `JSONUtil`) | `EstruturaDocumentoHome.java`, `ModeloMagistradoAction.java`, `conteudo.xhtml` (2x), `conteudoDispSessao.xhtml`, `conteudoDispVoto.xhtml` |
| `@WebRemote` removido | `AdvogadoLocalizacaoCabecalhoAction.java`, `EstruturaDocumentoHome.java`, `ModeloMagistradoAction.java` |
| `DocumentoAction` (editor estruturado legado, PJEII-1141) marcado `@Deprecated`; 24 `@WebRemote` removidos | `DocumentoAction.java` |
| `EstruturaDocumentoHome` marcado `@AutoCreate` (resolve EL nas telas do Secretário de Sessão) | `EstruturaDocumentoHome.java` |
| `loginOld.xhtml`: `getTextoAssinaturaRemote` (remoting) substituído por `a:jsFunction reRender="tokenAssinatura"` (a4j) | `loginOld.xhtml` |
| Novo filtro `SeamRemotingBlockFilter`: HTTP 403 em `execute/poll/subscription/interface.js`, libera apenas `resource/*` (necessário para `remote.js`) | `SeamRemotingBlockFilter.java` (novo) |

**Resultado:** 0 métodos `@WebRemote` no projeto; endpoints exploráveis (XXE, enumeração de classes, XSS) bloqueados no container.

### Conflito no cherry-pick

Único conflito: `loginOld.xhtml`, na função `updateToken()`. A branch TJPE já tinha um wrapper `if (SSO_HABILITADO) { ... }` em volta do `document.getElementById('ssoFrame').src = ...` que não existia no commit original. Resolução: manter o wrapper `if (SSO_HABILITADO)` e aplicar a remoção das funções `updateToken`/`updateTokenCallback` (Seam Remoting) do commit original.

### Verificação de integridade

Cada um dos 11 arquivos foi validado comparando o diff introduzido pelo cherry-pick (`89329c8eb42` → commit resultante) contra o diff do commit original (`beff0a37e99...` → `ace8f88bfa8`) — resultado idêntico em todos, exceto deslocamento de números de linha por causa de código de contexto diferente entre as branches (feature de nome social, já presente na branch TJPE e não relacionada a este commit).

**Importante:** por instrução do usuário, nenhum commit final foi deixado no histórico local — as mudanças ficaram staged (`git reset --soft HEAD~1` após o `git cherry-pick --continue`). O commit e o push devem ser feitos manualmente pelo desenvolvedor.

---

## 2. Bug encontrado em `loginOld.xhtml` (não relacionado ao cherry-pick)

O link "Modo de assinatura" estava com `onclick="ENV_PJE2_CLIENTE_URL()"` — isso é o nome de uma variável de ambiente, não uma função JS, então o clique não fazia nada. Corrigido para `onclick="mostrarMpModoOperacao()"` (confirmado via `git log`/`git show` do histórico, commit `eb13c1255aa`).

---

## 3. Bugs de CORS corrigidos em `CorsFilter.java`

### Bug 1 — Preflight (`OPTIONS`) repassado para o Seam

O filtro setava os headers `Access-Control-Allow-*` mas depois chamava `chain.doFilter(...)` mesmo para requisições `OPTIONS`. Isso fazia o `OPTIONS` seguir até o `RestFilter`/`SeamResourceServlet`/JAX-RS, onde o Seam tentava resolver o bean `Application` fora de contexto (`IllegalStateException: No application context active` / `No active event context`), quebrando a resposta do preflight no servidor e fazendo o navegador descartar os headers de CORS já setados.

**Correção:** adicionado `return;` após `response.setStatus(HttpServletResponse.SC_OK)` no bloco `OPTIONS`, impedindo que o preflight chegue ao Seam/JAX-RS.

### Bug 2 — Comparação de whitelist case-sensitive

`ENV_PJE2_CLIENTE_URL` é montado a partir de `%COMPUTERNAME%.%USERDNSDOMAIN%` no `start-dev.bat`, que no Windows retorna em **MAIÚSCULAS** (`TJPE295846.TJPE.GOV.BR`). O navegador sempre normaliza o host do header `Origin` para minúsculas (`tjpe295846.tjpe.gov.br`). O filtro fazia `whitelist.contains(origin)` (case-sensitive), então a comparação nunca casava e o header `Access-Control-Allow-Origin` nunca era enviado — mesmo com a origin "correta" configurada.

**Correção:** comparação alterada para `whitelist.toLowerCase().contains(origin.toLowerCase())`.

### Diagnóstico usado

```powershell
# Testar preflight diretamente contra o servidor, sem passar pelo navegador
$h=@{'Origin'='http://tjpe295846.tjpe.gov.br:4200';'Access-Control-Request-Method'='GET'}
Invoke-WebRequest -Uri 'http://localhost:8080/pje/seam/resource/rest/pje-legacy/usuario/currentUser' -Method OPTIONS -Headers $h -UseBasicParsing
# Verificar se o header Access-Control-Allow-Origin aparece na resposta
```

---

## 4. Erro do TinyMCE (`Cannot read properties of undefined (reading 'conteudo')`) — não é bug de código

Ocorre no plugin `formatparagraph` (`Editor/js/plugins/formatparagraph/editor_plugin_src.js`) quando o combo de estilos de parágrafo (`formatparagraph_styles`, alimentado por `getEstilosJson()`) está **vazio**. O plugin procura um estilo marcado como `padrao: true` no array; se o array estiver vazio, o loop não executa, `estilo` fica `undefined`, e o `execCommand('FormatParagraph', false, undefined, ...)` quebra ao acessar `estilo.conteudo`.

**Causa raiz:** a tabela `tb_css_documento` (entidade `CssDocumento`) não tem nenhuma migração de seed — bancos locais novos ficam sem nenhum "Estilo de Parágrafo" cadastrado. Isso ocorreria mesmo com o Seam Remoting antigo; **não é uma regressão da migração para EL**.

**Correção (dado, não código):** cadastrar pelo menos um estilo em `CssDocumento/listView.seam` (tela oculta do menu, `rendered=false`, acessar por URL direta), marcando um deles como "Padrão".

---

## 5. Regras de processo registradas

Criado `.kiro/steering/git-regras.md`:
- Nunca fazer `git commit` ou `git push` sem pedido explícito do usuário.
- Se uma operação (cherry-pick, merge, etc.) gerar commit automático inevitável, desfazer com `git reset --soft` preservando o staged.
- Todas as respostas devem ser em português do Brasil.

---

## Guia de Teste Completo

### Pré-requisitos

- [ ] JBoss 1G rodando (`start-dev.bat` ou task "Start JBoss 1G" do VS Code)
- [ ] Build atualizado: `mvn clean package -DskipTests -pl pje-web -am` executado após qualquer mudança em `.java`
- [ ] Acesso a pelo menos um usuário administrador e um usuário comum (para testar `CssDocumento` e as telas de editor)

---

### Passo 1 — Cadastrar um estilo de parágrafo (pré-requisito para os testes do editor)

> Sem isso, o TinyMCE quebra ao abrir qualquer tela de editor com o plugin `formatparagraph`.

1. Acesse `http://localhost:8080/pje/CssDocumento/listView.seam` (URL direta, tela não aparece no menu).
2. Clique em **Novo**.
3. Preencha:
   - Nome: `Padrão`
   - CSS: `font-family: Arial; font-size: 12pt;`
   - Marque a checkbox **Padrão**
   - Situação: **Ativo**
4. Clique em **Incluir**.
5. Confirme que o registro aparece na listagem.

---

### Passo 2 — Testar a tela de login (`loginOld.xhtml`)

1. Acesse `http://localhost:8080/pje/loginOld.seam`.
2. Abra o DevTools (F12) → aba Console.
3. Clique no link **"Modo de assinatura"**.
   - ✅ Esperado: abre o modal de seleção de modo de operação (Applet/PJeOffice), sem erro no console.
   - ❌ Se nada acontecer: bug do `onclick="ENV_PJE2_CLIENTE_URL()"` ainda presente (não deveria mais ocorrer).
4. Digite no console do navegador: `updateToken()`.
   - ✅ Esperado: retorna `undefined` no console (chamada AJAX assíncrona via `a:jsFunction`, sem retorno síncrono) — isso é normal, não é erro.
   - Aguarde ~1s e confirme que o campo oculto `tokenAssinatura` foi atualizado (inspecionar elemento).

---

### Passo 3 — Testar o editor de Estrutura de Documento

1. Acesse `http://localhost:8080/pje/Editor/EstruturaDocumento/listView.seam`.
2. Clique em **Novo** ou edite uma estrutura existente.
3. Na seção "Seleção de Tópicos", adicione um tópico da lista da direita (ícone de seta) ou edite um já vinculado (ícone de lápis).
4. No modal que abre (`mpEditarTopico`), observe o iframe com o editor TinyMCE.
   - ✅ Esperado: editor carrega com a barra de formatação completa (bold, itálico, tabela, `formatparagraph`), sem erros no console.
   - ❌ Se aparecer `Cannot read properties of undefined (reading 'conteudo')`: volte ao **Passo 1**, o estilo padrão não foi cadastrado corretamente.
5. Digite um texto no editor, clique em **Salvar**.
6. Reabra o mesmo tópico e confirme que o texto foi persistido.

---

### Passo 4 — Testar o editor de Modelo de Tópicos por Magistrado

1. Acesse `http://localhost:8080/pje/Editor/ModeloMagistrado/listView.seam`.
2. Selecione um magistrado no combo.
3. Na árvore "Tópicos disponíveis", clique em um tópico.
4. Confirme que o editor no painel direito carrega sem erros no console.
5. Teste o botão **"Utilizar modelo padrão"** e o botão **Salvar**.

---

### Passo 5 — Testar os editores do Painel do Secretário de Sessão

> Requer uma sessão de julgamento aberta com pelo menos um processo pautado, e um usuário com papel de secretário de sessão (ou magistrado).

1. Login com usuário secretário de sessão.
2. Acesse `Painel/SecretarioSessao/painelSecretarioSessao.seam`.
3. Abra uma sessão do dia e apregoe/selecione um processo.
4. No popup que abre (`popupPainelSecretarioSessao.xhtml`), confirme que os dois editores (dispositivo da sessão e dispositivo do voto) carregam sem erros no console.
5. Digite texto em cada editor e confirme (via DevTools) que os campos ocultos `hidConteudoDispSessao`/`hidConteudoDispVoto` são atualizados ao digitar (evento `onchange_callback`).

**Rota alternativa mais rápida** (via magistrado, sem precisar ser secretário):
`PautaJulgamento/voto/popupVotoProcessoPauta.seam?idProcesso=<id>&idPautaSessao=<id>` — abre a mesma tela de editores quando o voto ainda não está assinado.

---

### Passo 6 — Testar o filtro `SeamRemotingBlockFilter` (segurança)

1. Com o servidor rodando, acesse diretamente pelo navegador ou via `curl`/Postman:
   ```
   GET http://localhost:8080/pje/seam/resource/remoting/interface.js
   ```
   - ✅ Esperado: **HTTP 403 Forbidden**.
2. Teste também:
   ```
   GET http://localhost:8080/pje/seam/resource/remoting/execute
   GET http://localhost:8080/pje/seam/resource/remoting/poll
   ```
   - ✅ Esperado: **HTTP 403** em todos.
3. Teste que o recurso estático ainda funciona (usado pelo plugin `autotexto`):
   ```
   GET http://localhost:8080/pje/seam/resource/remoting/resource/remote.js
   ```
   - ✅ Esperado: **HTTP 200**, conteúdo JS servido normalmente.

---

### Passo 7 — Testar CORS com o front-end Angular (PJe 2.0)

> Requer o Angular rodando em `localhost:4200` e o `ENV_PJE2_CLIENTE_URL` configurado corretamente (ver `.vscode/start-dev.bat`).

1. Suba o Angular (`ng serve` ou equivalente) e o JBoss 1G.
2. Acesse `http://<hostname>:4200/#/painel-usuario-interno` com um usuário magistrado/servidor.
3. Abra o DevTools → Console e Network.
4. Confirme que as chamadas para:
   ```
   GET /pje/seam/resource/rest/pje-legacy/usuario/currentUser
   GET /pje/seam/resource/rest/pje-legacy/usuario/visibilidade
   ```
   retornam com sucesso (status 200), **sem** erro de CORS no console (`No 'Access-Control-Allow-Origin' header is present...`).
5. Inspecione a resposta do preflight (`OPTIONS`) dessas rotas no Network e confirme a presença do header `Access-Control-Allow-Origin` com o valor da origin do Angular.
6. Se aparecer erro de CORS: confirmar que o `CorsFilter.java` compilado no WAR já contém as duas correções (bug 1 e bug 2 da seção 3) — pode ser necessário rebuild + redeploy + restart do JBoss.

---

### Checklist Final

| Item | Status esperado |
|---|---|
| Estilo padrão cadastrado em `CssDocumento` | ✅ Feito antes de testar editores |
| Link "Modo de assinatura" no login | ✅ Abre modal, sem erro |
| `updateToken()` atualiza `tokenAssinatura` | ✅ Sem erro no console |
| Editor de Estrutura de Documento | ✅ Carrega e salva sem erro |
| Editor de Modelo por Magistrado | ✅ Carrega e salva sem erro |
| Editores do Painel do Secretário (voto/sessão) | ✅ Carregam e sincronizam campos ocultos |
| `/seam/resource/remoting/interface.js` | ✅ HTTP 403 |
| `/seam/resource/remoting/execute` \| `poll` | ✅ HTTP 403 |
| `/seam/resource/remoting/resource/remote.js` | ✅ HTTP 200 |
| CORS com Angular (`currentUser`, `visibilidade`) | ✅ Sem erro de CORS, header `Access-Control-Allow-Origin` presente |

---

## Arquivos Modificados (resumo)

| Arquivo | Tipo de mudança |
|---|---|
| `pje-web/.../editor/action/AdvogadoLocalizacaoCabecalhoAction.java` | Cherry-pick (remoção `@WebRemote`) |
| `pje-web/.../editor/action/DocumentoAction.java` | Cherry-pick (`@Deprecated`, remoção `@WebRemote`) |
| `pje-web/.../editor/action/ModeloMagistradoAction.java` | Cherry-pick (`getEstilosJson`) |
| `pje-web/.../editor/home/EstruturaDocumentoHome.java` | Cherry-pick (`getEstilosJson`, `@AutoCreate`) |
| `pje-web/.../ibpm/home/Authenticator.java` | Cherry-pick (2 linhas removidas) |
| `pje-web/.../nucleo/SeamRemotingBlockFilter.java` | Cherry-pick (novo arquivo) |
| `pje-web/.../integracao/pje2/CorsFilter.java` | Correção de bugs (preflight + case-sensitivity), fora do cherry-pick |
| `pje-web/webapp/Editor/EstruturaDocumento/conteudo.xhtml` | Cherry-pick (EL em vez de Seam Remoting) |
| `pje-web/webapp/Editor/ModeloMagistrado/conteudo.xhtml` | Cherry-pick (EL em vez de Seam Remoting) |
| `pje-web/webapp/Painel/SecretarioSessao/include/conteudoDispSessao.xhtml` | Cherry-pick (EL em vez de Seam Remoting) |
| `pje-web/webapp/Painel/SecretarioSessao/include/conteudoDispVoto.xhtml` | Cherry-pick (EL em vez de Seam Remoting) |
| `pje-web/webapp/loginOld.xhtml` | Cherry-pick (resolução de conflito) + fix do `onclick` do link "Modo de assinatura" |
| `.vscode/start-dev.bat` | Ajustes de override de variáveis de ambiente (revertido para sempre sobrescrever, a pedido do usuário) |
| `.kiro/steering/git-regras.md` | Novo — regras de processo (sem commit/push automático, respostas em PT-BR) |

**Nota:** nenhum commit foi deixado no histórico local por este trabalho. Todas as mudanças relacionadas ao cherry-pick ficaram staged (`git status` mostra "Changes to be committed"). O commit e o push são de responsabilidade do desenvolvedor.
