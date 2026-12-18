# Integração Kiro + Mantis (TJPE)

Permite pedir ao Kiro, no chat, coisas como "leia o mantis 179927" ou "analise os anexos do
chamado 180542". O Kiro busca o chamado no Mantis e usa o conteúdo na análise, sem você copiar e colar.

**Somente leitura:** a integração não cria, altera nem comenta chamados.

---

## 1. Visão geral

```
Kiro (chat) --tool--> MCP "mantis" (mantis_readonly.py) --SOAP/HTTPS--> https://www.tjpe.jus.br/mantis
                              |
                              +-- lê credenciais de ~/.mantis.env (C:\Users\<voce>\.mantis.env)
```

| Tool | Parâmetros | O que faz |
|---|---|---|
| `mantis_get` | `issue_id` | Retorna resumo, projeto, status, prioridade, relator/responsável, campos customizados, descrição, lista de anexos (com id) e notas |
| `mantis_anexo` | `issue_id`, `anexo_id` (opcional) | Baixa anexos para `.kiro/tmp/mantis/<id>/` e extrai o texto. Sem `anexo_id`, baixa todos |

Extração por tipo de anexo:

| Tipo | Resultado |
|---|---|
| PDF com texto (200 caracteres ou mais por página) | Texto extraído e salvo em `<anexo>.txt` |
| PDF escaneado | OCR local em português (Tesseract, até 30 páginas), salvo em `<anexo>.ocr.md` com `## Pagina N`. Sem Tesseract, páginas viram PNG (até 15) |
| DOCX | Texto extraído |
| txt, log, csv, sql, xml, json, java, xhtml, properties, md | Conteúdo (até 20.000 caracteres) |
| png, jpg, gif, webp | OCR local, salvo em `<anexo>.ocr.txt`. Sem texto reconhecível ou sem Tesseract, o Kiro lê a imagem |
| Outros (ex.: .doc antigo) | Salvo no disco, sem extração automática |

A resposta da tool traz no máximo 20.000 caracteres. O texto completo fica no arquivo salvo ao lado do anexo; o restante se lê com `grep` ou `read_file` com `offset`/`limit`.

O OCR é opcional e roda na máquina, sem enviar nada para fora. O servidor procura o `tesseract.exe` em `TESSERACT_EXE`, no PATH, em `%LOCALAPPDATA%\Programs\Tesseract-OCR` e em `C:\Program Files\Tesseract-OCR`. Precisa do idioma `por` em `tessdata` (ver steering `leitura-pdf-economia-tokens`). Depois de alterar o servidor, reconecte o MCP `mantis` na aba MCP Servers.

O servidor só chama duas operações SOAP do Mantis: `mc_issue_get` e `mc_issue_attachment_get`.
Qualquer outra é bloqueada no código.

---

## 2. Requisitos

- Windows 10/11.
- Rede ou VPN com acesso a `https://www.tjpe.jus.br/mantis`.
- Usuário e senha do Mantis, com acesso aos projetos que você quer consultar.
- Kiro instalado, com o workspace do PJe aberto.
- Python 3: **não precisa instalar antes**. Se faltar, o setup instala o Python 3.12 para o seu
  usuário via `winget`, sem pedir administrador.

---

## 3. Instalação (uma vez por pessoa)

1. Copie a pasta `mantis` para dentro do seu workspace, mantendo exatamente este caminho:

   ```
   <seu-workspace>\.kiro\mcp-servers\mantis\
   ```

   Exemplo: `C:\dev\pje\.kiro\mcp-servers\mantis\`. O setup deduz o workspace a partir
   desse caminho. Se a pasta estiver em outro lugar, a configuração vai para o local errado.

2. Copie também o steering, para o Kiro saber quando usar as tools:

   ```
   <seu-workspace>\.kiro\steering\mantis-integracao.md
   ```

3. Dê duplo clique em `setup-mantis.bat` e siga as perguntas:

   | Pergunta | O que fazer |
   |---|---|
   | Usuário do Mantis | Digite seu usuário |
   | Senha do Mantis | Digite a senha (não aparece na tela) |
   | Instalar `uv` agora? | Responda `S`, se perguntar |

4. O setup faz sozinho:
   - instala o Python 3.12, se não existir;
   - valida usuário e senha no Mantis antes de gravar;
   - cria `C:\Users\<voce>\.mantis.env`, com permissão só para o seu usuário;
   - instala o `uv` (executor do servidor MCP), se não existir;
   - adiciona a entrada `mantis` em `<workspace>\.kiro\settings\mcp.json`, mantendo os outros servidores.

5. No Kiro, reconecte os servidores MCP: painel **MCP Server**, ou `Ctrl+Shift+P` e procurar por `MCP`.
   A primeira conexão é mais lenta, porque baixa as dependências (mcp, pydantic, pymupdf) uma vez.

6. Teste no chat: `leia o mantis 179927`.

### Se o Python acabou de ser instalado

O setup localiza o Python direto na pasta do usuário, então não precisa reabrir a janela.
Se aparecer "o Python ainda não foi localizado", feche a janela e rode o `setup-mantis.bat` de novo.

---

## 4. Uso

Exemplos de pedidos ao Kiro:

- `leia o mantis 179927`
- `analise o chamado 0179927` (zeros à esquerda são aceitos)
- `leia os anexos do mantis 180542`
- `leia só o anexo 4521 do mantis 180542`

As tools estão com aprovação automática, então o Kiro não pergunta a cada leitura.

---

## 5. Trocar a senha ou o usuário

Rode o `setup-mantis.bat` de novo e informe os novos dados. Ele sobrescreve o `.mantis.env`.
O servidor relê o arquivo a cada chamada, então **não precisa reconectar o MCP**.

---

## 6. Segurança

- A senha fica só em `~/.mantis.env` (ou nas variáveis de ambiente `MANTIS_USER` e `MANTIS_PASS`).
  Ela não vai para o `mcp.json` e nunca é retornada pelas tools.
- Não compartilhe nem versione o `.mantis.env`. Cada pessoa usa a própria credencial.
- `.kiro/` fica fora do git (`.git/info/exclude`). Não use `git add -f` nesses arquivos.
- Não envie a pasta `mantis` compactada junto com o seu `.mantis.env` ou com o seu `mcp.json`.
  O `mcp.json` pode ter senhas de banco e caminhos da sua máquina.
- Os anexos baixados ficam em `.kiro/tmp/mantis/<id>/`. Apague a pasta quando não precisar mais.

---

## 7. Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| "Credenciais ausentes" | `.mantis.env` não existe | Rodar `setup-mantis.bat` |
| "Erro do Mantis: Access denied" | Usuário/senha incorretos, ou sem acesso ao projeto do chamado | Rodar o setup de novo; pedir acesso ao projeto |
| "Falha de rede ao acessar o Mantis" | Sem VPN/rede | Conectar à VPN do TJPE |
| Servidor `mantis` não aparece no Kiro | MCP não reconectado, ou `mcp.json` sem a entrada | Reconectar o MCP; conferir `.kiro/settings/mcp.json` |
| "Não consegui ler `mcp.json` (JSON inválido)" | Arquivo com erro de sintaxe | Corrigir o JSON, ou colar manualmente o bloco que o setup imprime em `mcpServers` |
| "winget não está disponível" | Windows sem winget | Instalar o Python em python.org (marcar "Add python.exe to PATH") e rodar o setup de novo |
| `uv` não encontrado | Instalação do `uv` recusada | Rodar `py -m pip install --user uv` e o setup de novo |
| Primeira conexão demora ou falha | Download das dependências | Aguardar e reconectar; conferir acesso à internet/proxy |
| Anexo `.doc` sem texto | Formato antigo sem extrator | Abrir o arquivo em `.kiro/tmp/mantis/<id>/` manualmente |

---

## 8. Arquivos da pasta

| Arquivo | Função |
|---|---|
| `setup-mantis.bat` | Ponto de entrada: acha ou instala o Python e chama o setup |
| `setup_mantis.py` | Pede credenciais, valida, grava `.mantis.env`, instala `uv`, registra o MCP |
| `mantis_readonly.py` | Servidor MCP com as tools `mantis_get` e `mantis_anexo` |
| `README.md` | Esta documentação |

Entrada gerada no `mcp.json` (valores variam por máquina):

```json
"mantis": {
  "command": "C:/Users/<voce>/AppData/Roaming/Python/Python312/Scripts/uv.exe",
  "args": ["run", "--with", "mcp==1.9.4", "--with", "pydantic==2.10.6", "--with", "pymupdf",
           "python", "C:/dev/pje/.kiro/mcp-servers/mantis/mantis_readonly.py"],
  "env": { "MANTIS_OUT_DIR": "C:/dev/pje/.kiro/tmp/mantis" },
  "disabled": false,
  "autoApprove": ["mantis_get", "mantis_anexo"]
}
```

Variáveis opcionais do servidor: `MANTIS_URL`, `MANTIS_ENV_FILE`, `MANTIS_OUT_DIR`.

---

## 9. Para quem mantém

- Dependências fixadas: `mcp==1.9.4` e `pydantic==2.10.6` (o SDK `mcp` 2.x quebra a API usada; ver README do MCP PostgreSQL).
- Para liberar uma nova operação do Mantis, é preciso incluí-la em `_ALLOWED_OPS` no servidor.
  Mantenha a integração somente leitura.
- Para empacotar para a equipe, compacte apenas `setup-mantis.bat`, `setup_mantis.py`,
  `mantis_readonly.py`, `README.md` e o steering `mantis-integracao.md`.
