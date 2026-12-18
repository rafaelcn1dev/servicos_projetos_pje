# Bancos do PJe no Kiro (MCP PostgreSQL)

Permite pedir ao Kiro, no chat, consultas nos bancos PostgreSQL do PJe, por exemplo
"liste as tabelas do schema `client` no pje-t1-1g" ou "o processo X existe na produção 1G?".
O acesso é **somente leitura**, exceto nos bancos **T1**, que aceitam escrita controlada (ver seção 3).

---

## 1. Servidores e permissões

| Grupo | Servidor MCP | Banco | Permissão |
|---|---|---|---|
| Homologação | `pje-jud-homologacao-1g` | `homologacao_integracao_nacional_pje_1g` (shdbpostg01) | Somente leitura |
| Homologação | `pje-jud-homologacao-2g` | `homologacao_integracao_nacional_pje_2g` (shdbpostg01) | Somente leitura |
| Produção | `pje-producao-1g` | `pje_jud1g_p` (spdbpostg1g03) | Somente leitura |
| Produção | `pje-producao-2g` | `pje_jud2g_p` (spdbpostg2g03) | Somente leitura |
| T1 | `pje-t1-1g` | `pje_jud1g_t1` (shdbpostg01) | Leitura + escrita controlada |
| T1 | `pje-t1-2g` | `pje_jud2g_t1` (shdbpostg01) | Leitura + escrita controlada |

Cada grupo tem **um** usuário e senha (o setup pergunta por grupo). O usuário do banco precisa ter
as permissões correspondentes; o MCP só restringe, nunca concede.

Tools de todos os servidores: `test_connection`, `list_schemas`, `list_tables`, `describe_table`,
`run_query` (aprovação automática). Nos servidores T1 existe também `run_write` (**sem** aprovação
automática: o Kiro pede confirmação a cada execução).

---

## 2. Requisitos

- Windows 10/11, com VPN/rede para `*.tjpe.gov.br`.
- Usuário e senha do banco de cada grupo que você vai usar (pode pular os outros).
- Kiro instalado, com o workspace do PJe aberto.
- Python 3: **não precisa instalar antes**. Se faltar, o setup instala o Python 3.12 para o seu
  usuário via `winget`, sem pedir administrador. O `uv` (executor dos servidores) também é instalado
  pelo setup, com `pip install --user uv`, se você aceitar. As bibliotecas (`mcp`, `pydantic`,
  `psycopg2-binary`) são baixadas pelo `uv` na primeira conexão.

---

## 3. Instalação (uma vez por pessoa)

1. Copie a pasta `postgres` inteira para o seu workspace, mantendo este caminho:

   ```
   <seu-workspace>\.kiro\mcp-servers\postgres\
   ```

   O setup deduz o workspace a partir desse caminho. Em outro lugar, a configuração vai para o local errado.

2. Copie também o steering, para o Kiro saber como usar os bancos:

   ```
   <seu-workspace>\.kiro\steering\mcp-banco-dados.md
   ```

3. Dê duplo clique em `setup-postgres.bat`. Para cada grupo (Homologação, Produção, T1) ele pergunta:

   | Pergunta | O que fazer |
   |---|---|
   | Configurar este grupo agora? | `S` para configurar, `n` para pular |
   | Usuário do banco | Digite seu usuário |
   | Senha do banco | Digite a senha (não aparece na tela) |
   | Gravar mesmo assim? | Só aparece se a validação falhar por rede/VPN |

4. O setup faz sozinho:
   - instala o Python 3.12 (se faltar) e o `uv` (se faltar);
   - valida usuário e senha conectando no primeiro banco do grupo;
   - grava `C:\Users\<voce>\.pje-db.json`, com permissão só para o seu usuário;
   - adiciona/atualiza os servidores em `<workspace>\.kiro\settings\mcp.json`, **sem senha**,
     preservando os outros servidores (ex.: `mantis`).

5. No Kiro, reconecte os servidores MCP: painel **MCP Server**, ou `Ctrl+Shift+P` e procurar por `MCP`.
   A primeira conexão demora mais, porque baixa as dependências uma vez.

6. Teste no chat: `teste a conexão com o banco pje-t1-1g`.

Se você já tinha esses servidores no `mcp.json` com `DATABASE_URI` e senha, o setup substitui
as entradas de mesmo nome pelas novas (sem senha no arquivo).

---

## 4. Escrita controlada nos bancos T1

Só `pje-t1-1g` e `pje-t1-2g` (script `pg_readwrite.py`). A tool `run_write`:

- aceita **um** comando por chamada: `INSERT`, `UPDATE` ou `DELETE`;
- `UPDATE` e `DELETE` exigem `WHERE`;
- recusa DDL (`DROP`, `TRUNCATE`, `ALTER`, `CREATE`...), `COPY`, `GRANT` e controle de transação;
- executa em transação, com commit no fim e rollback em caso de erro;
- aceita também, e **somente**, `SELECT [public.]pandora('...')` e
  `SELECT [public.]fn_update_assinaturas('...', '...', '...')`, com argumentos literais entre aspas simples
  (funções que gravam dados);
- tem teto de 30 s por comando, e de 15 min para `pandora`/`fn_update_assinaturas`.

`run_query` continua somente leitura, também nos T1.

---

## 5. Leitura nos demais bancos: garantias

Em Homologação e Produção (`pg_readonly.py`):

1. A sessão é aberta em modo read-only no PostgreSQL.
2. O SQL é validado: só `SELECT`, `WITH`, `EXPLAIN`, `SHOW`, `TABLE` e `VALUES`, um comando por chamada,
   sem palavras de escrita ou DDL.
3. Teto de 30 s por consulta e 1.000 linhas por padrão (`max_rows`), com o aviso `truncated`.

Recomendação: peça ao DBA que o usuário desses bancos tenha só `SELECT`. Assim a leitura fica
garantida pelo MCP e pelo próprio banco.

---

## 6. Trocar usuário ou senha

Rode o `setup-postgres.bat` de novo e responda `s` em "Reconfigurar este grupo". As credenciais ficam em
`~/.pje-db.json` e são relidas a cada conexão, então **não precisa reconectar o MCP**.

---

## 7. Segurança

- A senha fica só em `C:\Users\<voce>\.pje-db.json`. Ela não vai para o `mcp.json` e não é retornada pelas tools.
- Nunca compartilhe, versione ou envie por e-mail o `.pje-db.json`. Cada pessoa usa a própria credencial.
- `.kiro/` fica fora do git (`.git/info/exclude`). Não use `git add -f` nesses arquivos.
- Ao empacotar a pasta para a equipe, não inclua o seu `mcp.json` nem o `.pje-db.json`.
- Produção é somente leitura. Escrita só existe nos T1.

---

## 8. Problemas comuns

| Sintoma | Causa provável | Solução |
|---|---|---|
| "Credenciais ausentes" / "Sem credenciais do grupo" | `.pje-db.json` não existe ou falta o grupo | Rodar `setup-postgres.bat` |
| `password authentication failed` | Usuário/senha incorretos | Rodar o setup de novo e reconfigurar o grupo |
| Setup diz que não validou | Sem VPN/rede para o host | Conectar à VPN; ou gravar mesmo assim e testar depois |
| Servidor não aparece no Kiro | MCP não reconectado, ou grupo pulado | Reconectar o MCP; conferir `mcp.json` e rodar o setup para o grupo |
| "Não consegui ler `mcp.json` (JSON inválido)" | Erro de sintaxe no arquivo | Corrigir o JSON, ou colar o bloco que o setup imprime em `mcpServers` |
| "winget não está disponível" | Windows sem winget | Instalar o Python em python.org (marcar "Add python.exe to PATH") e rodar o setup de novo |
| `uv` não encontrado | Instalação do `uv` recusada | `py -m pip install --user uv` e rodar o setup de novo |
| `Comando nao permitido` | Escrita/DDL em servidor somente leitura, ou comando fora da regra do `run_write` | Esperado. Use um T1 para escrita |
| `canceling statement due to statement timeout` | Consulta passou de 30 s | Refinar a consulta (índices/filtros) |
| `permission denied` no T1 | O usuário do banco não tem o privilégio | Pedir ao DBA; o MCP não concede permissão |

---

## 9. Arquivos da pasta

| Arquivo | Função |
|---|---|
| `setup-postgres.bat` | Ponto de entrada: acha ou instala o Python e chama o setup |
| `setup_postgres.py` | Pede usuário/senha por grupo, valida, grava `.pje-db.json`, instala `uv`, registra o MCP |
| `pg_common.py` | Monta a `DATABASE_URI` a partir do `mcp.json` (sem senha) e do `.pje-db.json` |
| `pg_readonly.py` | Servidor MCP somente leitura (Homologação e Produção) |
| `pg_readwrite.py` | Servidor MCP com `run_write` controlado (T1) |
| `README.md` | Esta documentação |

Entrada gerada no `mcp.json` (valores variam por máquina; exemplo T1 2G):

```json
"pje-t1-2g": {
  "command": "C:/Users/<voce>/AppData/Roaming/Python/Python313/Scripts/uv.exe",
  "args": ["run", "--with", "mcp==1.9.4", "--with", "pydantic==2.10.6", "--with", "psycopg2-binary",
           "python", "C:/dev/pje/.kiro/mcp-servers/postgres/pg_readwrite.py"],
  "env": { "PJE_DB_GROUP": "t1", "PJE_DB_HOST": "shdbpostg01.tjpe.gov.br",
           "PJE_DB_PORT": "5432", "PJE_DB_NAME": "pje_jud2g_t1" },
  "disabled": false,
  "autoApprove": ["test_connection", "list_schemas", "list_tables", "describe_table", "run_query"]
}
```

Variáveis opcionais: `DATABASE_URI` (usa direto, ignora o `.pje-db.json`) e `PJE_DB_CRED_FILE` (outro caminho de credenciais).

---

## 10. Para quem mantém

- Dependências fixadas: `mcp==1.9.4` e `pydantic==2.10.6`. O SDK `mcp` 2.x removeu a API usada, e pacotes
  prontos de MCP para Postgres quebraram por isso ou não fazem o url-decode da senha (`%40` -> `@`).
  O `pg_common.py` faz o url-encode correto.
- Para liberar outra função que grava dados nos T1, inclua-a no regex `_ALLOWED_FUNC_CALL` do `pg_readwrite.py`.
  Não afrouxe a regra do `UPDATE`/`DELETE` com `WHERE`.
- Para empacotar para a equipe, compacte só a pasta `postgres` (sem `__pycache__`) e o steering `mcp-banco-dados.md`.
- Há cópias antigas `pg_readonly.py` e `pg_readwrite.py` em `.kiro/mcp-servers/` (uso legado, com `DATABASE_URI`
  no `mcp.json`). A versão mantida é a desta pasta.
