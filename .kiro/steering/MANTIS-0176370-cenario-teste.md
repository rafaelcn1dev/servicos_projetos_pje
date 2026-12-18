---
inclusion: manual
---
# Cenário de Teste - Mantis 0176370 / Jira PJEII-28508

## Vulnerabilidade no Seam Remoting exposto (CVE-2013-6447 / CVE-2013-6448 / CVE-2014-0149)

> Documento preparado para o Analista de Testes Nível 1 (não é necessário conhecimento de programação para executar este roteiro).

---

## 1. O que é o problema (em linguagem simples)

O PJe usa um framework antigo chamado **JBoss Seam**. Esse framework tinha um recurso chamado **"Seam Remoting"**, que permitia que o navegador do usuário chamasse funções do servidor diretamente, por um caminho de internet chamado `/seam/resource/remoting/...`.

O problema é que esse caminho ficava **aberto e acessível por qualquer pessoa na internet**, mesmo sem estar logada no sistema. Isso é perigoso porque:

- Um atacante poderia **descobrir informações internas do sistema** (quais telas e funções existem) só acessando esse endereço.
- Em alguns casos, seria possível **enviar dados maliciosos** para o servidor por esse caminho (ataques conhecidos como XXE e XSS).
- Esses problemas têm identificadores públicos de segurança (CVE) reconhecidos internacionalmente: **CVE-2013-6447**, **CVE-2013-6448** e **CVE-2014-0149**.

## 2. O que foi corrigido

A equipe de desenvolvimento fez duas coisas:

1. **Bloqueou o acesso** a esse caminho perigoso (`/seam/resource/remoting/...`) — agora, quem tentar acessar recebe uma mensagem de **"Acesso Negado"** (erro 403), impedindo o ataque.
2. **Trocou a forma como algumas telas buscam informação no servidor** — antes usavam esse caminho perigoso, agora usam um caminho normal e seguro (a informação já vem pronta junto com a página, sem chamada extra).

**Importante:** essa correção é "por baixo dos panos". As telas afetadas devem continuar funcionando exatamente como antes, do ponto de vista visual. O que muda é que, por trás, elas não usam mais o caminho vulnerável.

---

## 3. Ambiente necessário para o teste

| Item | Detalhe |
|---|---|
| Ambiente | Homologação/Teste com a correção aplicada |
| Navegador | Google Chrome ou Microsoft Edge (recomendado) |
| Perfis de usuário necessários | 1 usuário Administrador, 1 usuário Magistrado (ou Servidor) |
| Pré-condição | Deve existir pelo menos um processo cadastrado no sistema para os testes dos editores |

---

## 4. Casos de Teste

### Caso de Teste 1 — Confirmar que o caminho perigoso está bloqueado

**Objetivo:** Verificar que o ponto de entrada da vulnerabilidade não está mais acessível.

**Como executar:**
1. Abra o navegador.
2. Cole o seguinte endereço na barra de endereços e pressione Enter:
   ```
   http://<endereco-do-ambiente>/pje/seam/resource/remoting/interface.js
   ```
   *(substitua `<endereco-do-ambiente>` pelo endereço real do ambiente de teste, por exemplo `localhost:8080` ou o domínio de homologação)*
3. Observe a resposta na tela.

**Resultado esperado:**
✅ A página deve mostrar uma mensagem de erro do tipo **"HTTP Status 403 – Forbidden"** ou **"Acesso Negado"**.

**Indica problema (reprovar o teste) se:**
❌ A página carregar normalmente, mostrando algum conteúdo de código ou texto sem erro.

---

### Caso de Teste 2 — Confirmar que outro caminho relacionado também está bloqueado

**Objetivo:** Repetir a verificação em um segundo ponto de entrada da mesma vulnerabilidade.

**Como executar:**
1. Cole o seguinte endereço na barra do navegador:
   ```
   http://<endereco-do-ambiente>/pje/seam/resource/remoting/poll
   ```
2. Observe a resposta.

**Resultado esperado:**
✅ Mensagem de erro **"HTTP Status 403 – Forbidden"** ou **"Acesso Negado"**.

**Indica problema (reprovar o teste) se:**
❌ A página carregar normalmente.

---

### Caso de Teste 3 — Login no sistema continua funcionando normalmente

**Objetivo:** Garantir que a correção não afetou a tela de login.

**Como executar:**
1. Acesse a tela de login antiga do sistema:
   ```
   http://<endereco-do-ambiente>/pje/loginOld.seam
   ```
2. Informe usuário e senha válidos.
3. Clique em **Entrar**.
4. Na mesma tela, antes de logar, clique também no link **"Modo de assinatura"** (próximo à opção de certificado digital).

**Resultado esperado:**
✅ O login é realizado com sucesso e o usuário é direcionado ao painel do sistema.
✅ Ao clicar em "Modo de assinatura", deve abrir uma janela/modal perguntando se o modo de assinatura é via Java Applet ou PJeOffice.

**Indica problema (reprovar o teste) se:**
❌ O login falhar, apresentar erro na tela, ou o link "Modo de assinatura" não abrir nada ao ser clicado.

---

### Caso de Teste 4 — Editor de texto (Estrutura de Documento) continua funcionando

**Objetivo:** Confirmar que a tela que teve sua forma de buscar dados alterada continua funcionando normalmente para o usuário.

**Como executar:**
1. Faça login como usuário **Administrador**.
2. Acesse o endereço:
   ```
   http://<endereco-do-ambiente>/pje/Editor/EstruturaDocumento/listView.seam
   ```
3. Clique em **Novo** (ou selecione um registro já existente e clique em editar).
4. Na área de "Seleção de Tópicos", clique para adicionar ou editar um tópico.
5. Uma janela com um editor de texto deve abrir.
6. Digite um texto qualquer no editor de texto.
7. Clique em **Salvar**.

**Resultado esperado:**
✅ O editor de texto abre normalmente, com a barra de ferramentas (negrito, itálico, tabela, etc.) visível e funcional.
✅ É possível digitar texto sem erros na tela.
✅ Ao salvar e reabrir o mesmo tópico, o texto digitado deve continuar lá.

**Indica problema (reprovar o teste) se:**
❌ O editor não abrir, aparecer uma tela em branco, ou surgir alguma mensagem de erro na tela ao tentar digitar ou salvar.

---

### Caso de Teste 5 — Editor de Modelo de Tópicos por Magistrado

**Objetivo:** Confirmar outra tela de editor afetada pela mesma correção.

**Como executar:**
1. Ainda como Administrador, acesse:
   ```
   http://<endereco-do-ambiente>/pje/Editor/ModeloMagistrado/listView.seam
   ```
2. Selecione um magistrado na lista/combo apresentada.
3. Clique em um tópico na lista "Tópicos disponíveis".
4. O editor de texto deve abrir do lado direito da tela.

**Resultado esperado:**
✅ O editor abre e permite digitação normalmente, igual ao caso de teste anterior.

**Indica problema (reprovar o teste) se:**
❌ O editor não carregar corretamente.

---

### Caso de Teste 6 — Regressão geral (o sistema continua funcionando como um todo)

**Objetivo:** Garantir que a correção de segurança não quebrou nenhuma outra parte do sistema.

**Como executar:**
1. Faça login com um usuário Magistrado ou Servidor.
2. Acesse o **Painel do Usuário**.
3. Abra um processo qualquer já cadastrado.
4. Navegue pelas abas do processo (documentos, movimentações, etc.).

**Resultado esperado:**
✅ Todas as telas continuam carregando e funcionando normalmente, sem mensagens de erro.

**Indica problema (reprovar o teste) se:**
❌ Alguma tela do fluxo normal do sistema apresentar erro, tela branca, ou comportamento diferente do usual.

---

## 5. Resumo para Preenchimento do Resultado no Mantis/Jira

| # | Caso de Teste | Resultado (Aprovado/Reprovado) | Observação |
|---|---|---|---|
| 1 | Bloqueio de `interface.js` | | |
| 2 | Bloqueio de `poll` | | |
| 3 | Login e "Modo de assinatura" | | |
| 4 | Editor de Estrutura de Documento | | |
| 5 | Editor de Modelo por Magistrado | | |
| 6 | Regressão geral do sistema | | |

**Critério de aprovação final:** todos os 6 casos devem estar marcados como **Aprovado** para o Mantis 0176370 / Jira PJEII-28508 ser considerado validado e pronto para promoção ao próximo ambiente.
