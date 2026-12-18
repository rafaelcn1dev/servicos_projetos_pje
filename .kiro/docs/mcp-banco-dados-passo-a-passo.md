# Integração Kiro + bancos do PJe (MCP PostgreSQL): documentação e passo a passo

Complementa o `README.md` da pasta `.kiro/mcp-servers/postgres/` (referência de instalação e problemas comuns).
Este guia explica o porquê das decisões e como usar no dia a dia, incluindo a rotina do `pandora`.

## 1. Objetivo

Permitir que, no chat, você peça "o processo X existe na produção 1G?" ou "faça o pandora do processo X" e o
Kiro consulte (ou, nos bancos T1, grave) direto no PostgreSQL, sem você abrir cliente SQL.

## 2. Como funciona

```
Você: "liste as tabelas do schema client no pje-t1-1g"
   |
   v
Kiro (regra .kiro/steering/mcp-banco-dados.md)
   |  chama a tool do MCP "pje-t1-1g"
   v
uv run python pg_readwrite.py        (Homologação/Produção: pg_readonly.py)
   |  pg_common.database_uri():
   |     env do mcp.json  -> PJE_DB_GROUP, PJE_DB_HOST, PJE_DB_PORT, PJE_DB_NAME (sem senha)
   |     ~/.pje-db.json   -> usuário e senha do grupo (t1)
   v
PostgreSQL (psycopg2) -> resultado em JSON para o Kiro
```

## 3. Servidores e permissões

| Grupo | Servidores | Permissão |
|---|---|---|
| Homologação | `pje-jud-homologacao-1g`, `pje-jud-homologacao-2g` | Somente leitura |
| Produção | `pje-producao-1g`, `pje-producao-2g` | Somente leitura |
| T1 | `pje-t1-1g`, `pje-t1-2g` | Leitura + `run_write` (INSERT/UPDATE/DELETE e as funções pandora/fn_update_assinaturas) |

Detalhes das tools e dos bloqueios: seções 1, 4 e 5 do `README.md` da pasta `postgres`.

## 4. Decisões de projeto

| Decisão | Motivo |
|---|---|
| Servidor próprio, com `mcp==1.9.4` e `pydantic==2.10.6` fixos | Pacotes prontos quebraram com o SDK `mcp` 2.x, ou não faziam o url-decode da senha (`%40` -> `@`) |
| `psycopg2` e `DATABASE_URI` montada pelo `pg_common.py` | Faz o url-encode certo de `@`, `:` e `/` na senha |
| Senha em `~/.pje-db.json`, fora do `mcp.json` | O `mcp.json` é editado e copiado; a senha não deve ir junto. Trocar a senha não exige reconectar |
| Um usuário/senha por grupo (Homologação, Produção, T1) | É como as credenciais são distribuídas no TJPE |
| `run_query` sempre read-only, escrita só em `run_write` nos T1 | Produção e Homologação nunca recebem escrita; no T1 a escrita é explícita e confirmada |
| `run_write` sem aprovação automática | Cada gravação passa por confirmação do usuário |
| `UPDATE`/`DELETE` exigem `WHERE`; DDL recusada | Evita atualização em massa e alteração de estrutura |
| Whitelist só de `pandora` e `fn_update_assinaturas` | Funções que gravam dados, mas com forma fixa: um `SELECT` com literais, sem subselect nem `;` extra |
| Teto de 30 s por comando; 15 min para `pandora`/`fn_update_assinaturas` | O `pandora` copia dados por `dblink` e passou de 30 s na primeira execução (ver seção 7) |

## 5. Passo a passo do zero (cada pessoa da equipe)

1. Receba o `postgres.zip` e extraia a pasta `postgres` em `<seu-workspace>\.kiro\mcp-servers\postgres\`.
   Copie o `mcp-banco-dados.md` para `<seu-workspace>\.kiro\steering\`.
2. Conecte-se à VPN do TJPE.
3. Dê duplo clique em `setup-postgres.bat`.
4. Para cada grupo, responda `S`, informe usuário e senha (a senha não aparece) e aguarde a validação.
   Pule (`n`) os grupos a que você não tem acesso. Se o setup não conseguir validar por rede, ele pergunta se deve gravar mesmo assim.
5. Se faltar Python ou `uv`, o setup instala (Python 3.12 por `winget`, sem administrador).
6. No Kiro, reconecte os servidores MCP (painel **MCP Server** ou `Ctrl+Shift+P` > `MCP`).
7. Teste: `teste a conexão com o banco pje-t1-1g`. A resposta deve trazer database, usuário e versão do servidor.

Trocar senha: rode o setup de novo e responda `s` em "Reconfigurar este grupo". Não precisa reconectar.

## 6. Uso no dia a dia

Exemplos de pedidos:

- `teste a conexão com o banco pje-producao-1g`
- `descreva a tabela tb_processo_documento_bin do schema core no pje-t1-2g`
- `quantos documentos tem o processo 0001873-44.2011.8.17.0990 na produção 1G?`
- `faça o pandora do processo 0001873-44.2011.8.17.0990`

### Rotina "pandora" (só T1)

O Kiro segue esta ordem:

1. Descobre o grau. Se você não disser, consulta `core.tb_processo` pelo NPU. Em dúvida, pergunta.
   O processo pode ainda não existir no T1: o `pandora` o traz da produção.
2. Executa `select public.pandora('NPU')` no T1 do grau correto.
3. Se terminar sem erro, executa `SELECT fn_update_assinaturas('tjpereports','tjpereports01','NPU')` no mesmo servidor.
   A função copia da réplica de produção (`pje_jud1g_p_rep` ou `pje_jud2g_p_rep`) as assinaturas e a cadeia de
   certificados dos documentos do processo e recalcula o `ds_md5_documento`.
4. Mostra o retorno de cada passo. Exemplo real (1G): `core.tb_processo_documento_bin atualizados:35,
   client.tb_proc_doc_bin_pess_assin atualizadas: 36 e core.tb_processo_documento_bin.ds_md5_documento corrigidos: 17`.
   O MD5 só é recalculado onde há `ds_modelo_documento`, por isso o número costuma ser menor.

Regras: se o `pandora` falhar, o Kiro para e não roda o `fn_update_assinaturas`. Se uma chamada for interrompida sem
resultado, ele confere `pg_stat_activity` e se o processo já existe no T1 antes de repetir.

As duas funções já existem nos dois T1 (e o `dblink` está instalado). O script de criação (`DROP`/`CREATE FUNCTION`) não
faz parte da rotina e o `run_write` o bloqueia.

## 7. Histórico e lições (02/12/2026)

| Ocorrência | Causa | Ajuste |
|---|---|---|
| `run_write` recusou `select public.pandora(...)` | O servidor ainda rodava o código antigo, sem a whitelist | Reconectar o MCP depois de editar o `.py` |
| `pandora` do 1G estourou `statement timeout` na criação da tabela temporária `i_jbpm_token` (via `dblink`) | Teto de 30 s do `run_write` | Teto de 15 min para as duas funções; a transação foi desfeita, sem dado gravado |
| Chamada do `pandora` interrompida no meio | Falha de comunicação com a ferramenta | Verificado: sem execução ativa e processo já presente no T1 (a execução tinha concluído); não repetido |
| Processo 0000243-10.2024.8.17.2990 só no T1 de 2º grau | Grau diferente do pedido (1G) | Conferir o grau consultando `core.tb_processo` antes de rodar |

## 8. Segurança

- A senha fica só em `C:\Users\<voce>\.pje-db.json`. Não vai para o `mcp.json`, para o chat nem para o git.
- O Kiro não lê esse arquivo e não pede senha no chat. Credencial ausente ou inválida: rodar o setup de novo.
- `.kiro/` está no `.git/info/exclude`. Nunca usar `git add -f` nesses arquivos.
- Ao distribuir o pacote, não inclua o seu `mcp.json` nem o `.pje-db.json`.
- Produção é somente leitura. O usuário do banco deveria ter só `SELECT` lá; peça isso ao DBA.

## 9. Arquivos

| Arquivo | Função |
|---|---|
| `.kiro/mcp-servers/postgres/setup-postgres.bat` | Acha ou instala o Python e chama o setup |
| `.kiro/mcp-servers/postgres/setup_postgres.py` | Pergunta credenciais por grupo, valida, grava `.pje-db.json`, registra o MCP |
| `.kiro/mcp-servers/postgres/pg_common.py` | Monta a `DATABASE_URI` |
| `.kiro/mcp-servers/postgres/pg_readonly.py` | Servidor somente leitura (Homologação e Produção) |
| `.kiro/mcp-servers/postgres/pg_readwrite.py` | Servidor com `run_write` controlado (T1) |
| `.kiro/mcp-servers/postgres/README.md` | Referência de instalação, segurança e problemas comuns |
| `.kiro/steering/mcp-banco-dados.md` | Regra que ensina o Kiro a usar os bancos e a rotina do pandora |
| `.kiro/mcp-servers/postgres.zip` | Pacote para distribuir à equipe |
