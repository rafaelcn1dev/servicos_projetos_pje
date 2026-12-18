---
inclusion: auto
name: mcp-banco-dados
description: MCP dos bancos PostgreSQL do PJe (homologacao, producao, T1), permissoes e rotina pandora/fn_update_assinaturas
---
# MCP dos bancos do PJe

## Servidores e permissões

| Grupo | Servidores | Permissão |
|---|---|---|
| Homologação | `pje-jud-homologacao-1g`, `pje-jud-homologacao-2g` | Somente leitura |
| Produção | `pje-producao-1g`, `pje-producao-2g` | Somente leitura |
| T1 e T2 1G | `pje-t1-1g`, `pje-t1-2g`, `pje-t2-1g` | Leitura + `run_write` (INSERT/UPDATE/DELETE/DROP) |

- Tools: `test_connection`, `list_schemas`, `list_tables`, `describe_table`, `run_query`; nos T1 também `run_write`.
- `run_query` é sempre somente leitura. Escrita só com `run_write`, só nos T1, um comando por chamada.
- `UPDATE`/`DELETE` exigem `WHERE`. DDL é recusada. Nunca contornar o bloqueio por outra conexão.
- Nunca ler, exibir ou pedir no chat o conteúdo de `~/.pje-db.json`. Credenciais ausentes ou inválidas:
  orientar a rodar `.kiro/mcp-servers/postgres/setup-postgres.bat` (ver README da pasta).

## Rotina "pandora" (T1 e T2 1G)

Quando o usuário pedir "faça o pandora do processo X" (NPU de 25 caracteres), vale para `pje-t1-1g`, `pje-t1-2g`
e `pje-t2-1g`. O `pje-t2-1g` usa o banco `pje_jud1g_t2` e segue o mesmo fluxo do 1º grau.

A `fn_update_assinaturas` **não fica instalada** em nenhum banco. Ela é criada, usada e removida em cada rodada.
O fonte está em `.kiro/scripts/fn_update_assinaturas.sql` (origem fixa `pje_jud1g_p_rep`; para 2º grau, trocar
`c_name_origem` por `pje_jud2g_p_rep` ao criar). O `run_write` aceita só `CREATE EXTENSION IF NOT EXISTS dblink`
e `CREATE OR REPLACE FUNCTION fn_update_assinaturas`, e cada chamada abre uma conexão nova, por isso não dá
para usar função temporária (`pg_temp`).

Passos, cada um em uma chamada de `run_write` no mesmo servidor:

1. Definir o grau. Se não foi dito, consultar `core.tb_processo` por `nr_processo` com `run_query`. Em dúvida, perguntar.
2. `select public.pandora('X')`.
   - Erro `duplicate key value violates unique constraint "sys_c005762"` significa que o NPU já existe no
     banco. Não é falha: seguir para o passo 3.
   - Qualquer outro erro: parar, mostrar o erro e não rodar os passos seguintes.
3. Script de assinatura: o `INSERT INTO tb_proc_doc_bin_pess_assin ... WHERE nr_processo = 'X'` da seção
   "Correção para um processo específico (por NPU)" do steering `pje-assinatura-documentos`
   (idempotente por causa do `NOT EXISTS`).
4. Criar a função: `CREATE EXTENSION IF NOT EXISTS dblink` (só se `pg_extension` não tiver) e depois
   `CREATE OR REPLACE FUNCTION fn_update_assinaturas ... $func$ ... $func$` com o conteúdo do `.sql`
   (sem os comentários e sem o `DROP`/`CREATE EXTENSION` iniciais).
5. `SELECT fn_update_assinaturas('tjpereports','tjpereports01','X')`.
6. Remover a função: `DROP FUNCTION IF EXISTS public.fn_update_assinaturas(text, text, text)`. Fazer isso mesmo
   se o passo 5 falhar.
7. Informar o retorno de cada passo (inseridas, e contagens de documentos, assinaturas e MD5).

Regras:

- Se o `pandora` for interrompido sem resultado, antes de repetir ver se ainda roda (`pg_stat_activity`) e se o
  processo já existe. Não repetir o `pandora` às cegas.
- O `run_write` aceita `INSERT`, `UPDATE`, `DELETE` e `DROP` nesses três bancos. Os demais `CREATE`, `ALTER` e
  `TRUNCATE` continuam bloqueados. Depois de mudar o `pg_readwrite.py`, o usuário precisa reconectar o MCP.
- Teto de 15 min por chamada de `pandora` e `fn_update_assinaturas`; passou disso, parar e avisar.
- `run_write` não tem aprovação automática: o usuário confirma cada execução.
