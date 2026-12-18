"""
Servidor MCP somente-leitura para PostgreSQL (PJe).

- Le a connection string da variavel de ambiente DATABASE_URI.
- Conexao via psycopg2 (faz url-decode correto de caracteres como %40 -> @).
- Garantia de somente-leitura em dois niveis:
    1. Toda query roda numa transacao com default_transaction_read_only = on.
    2. Validacao do SQL: apenas SELECT / WITH / EXPLAIN / SHOW / TABLE / VALUES,
       um unico statement por chamada (bloqueia ';' extra e comandos de escrita).
"""

import os
import re
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from mcp.server.fastmcp import FastMCP

DATABASE_URI = os.environ.get("DATABASE_URI")

mcp = FastMCP("postgres-readonly-pje")

# Comandos permitidos (primeira palavra do statement, ja sem comentarios).
_ALLOWED_START = ("select", "with", "explain", "show", "table", "values")
# Palavras de escrita/DDL que, se aparecerem como comando, sao rejeitadas de cara.
_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|truncate|drop|create|alter|grant|revoke|"
    r"comment|merge|call|do|copy|vacuum|reindex|cluster|lock|"
    r"refresh\s+materialized|set\s+(?!transaction)|reset|begin|commit|"
    r"rollback|savepoint|prepare|execute|deallocate|listen|notify|unlisten)\b",
    re.IGNORECASE,
)


def _strip_sql_comments(sql: str) -> str:
    # remove comentarios de linha -- ... e de bloco /* ... */ para a validacao
    no_block = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    no_line = re.sub(r"--[^\n]*", " ", no_block)
    return no_line.strip()


def _assert_read_only(sql: str) -> None:
    cleaned = _strip_sql_comments(sql)
    if not cleaned:
        raise ValueError("SQL vazio.")

    # bloqueia multiplos statements (um ';' no fim e tolerado)
    body = cleaned[:-1] if cleaned.endswith(";") else cleaned
    if ";" in body:
        raise ValueError("Apenas um comando por chamada. Multiplos statements nao sao permitidos.")

    first = body.lstrip("(").split(None, 1)[0].lower() if body else ""
    if first not in _ALLOWED_START:
        raise ValueError(
            "Comando nao permitido. Somente leitura: use SELECT, WITH, EXPLAIN, SHOW, TABLE ou VALUES."
        )
    if _FORBIDDEN.search(body):
        raise ValueError("Detectado comando de escrita/DDL. Operacao bloqueada (somente leitura).")


def _connect():
    if not DATABASE_URI:
        raise RuntimeError("DATABASE_URI nao definida no ambiente.")
    conn = psycopg2.connect(DATABASE_URI, connect_timeout=15)
    conn.set_session(readonly=True, autocommit=False)
    return conn


def _run(sql: str, params=None, max_rows: int = 1000):
    _assert_read_only(sql)
    conn = _connect()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SET statement_timeout = 30000")  # 30s de teto por query
            # params=None evita que o psycopg2 interprete '%' literal como placeholder
            cur.execute(sql, params if params else None)
            if cur.description is None:
                return {"rows": [], "rowcount": cur.rowcount, "columns": []}
            cols = [d.name for d in cur.description]
            rows = cur.fetchmany(max_rows)
            truncated = cur.fetchone() is not None
            return {
                "columns": cols,
                "row_count": len(rows),
                "truncated": truncated,
                "rows": [dict(r) for r in rows],
            }
    finally:
        conn.rollback()
        conn.close()


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=str, indent=2)


@mcp.tool()
def test_connection() -> str:
    """Testa a conexao com o banco e retorna database, usuario e versao do servidor."""
    return _json(_run("SELECT current_database() AS database, current_user AS usuario, version() AS versao"))


@mcp.tool()
def list_schemas() -> str:
    """Lista os schemas (namespaces) do banco, exceto os internos do sistema."""
    sql = (
        "SELECT nspname AS schema FROM pg_namespace "
        "WHERE nspname NOT LIKE 'pg_%' AND nspname <> 'information_schema' "
        "ORDER BY nspname"
    )
    return _json(_run(sql))


@mcp.tool()
def list_tables(schema_name: str = "public") -> str:
    """Lista tabelas e views de um schema. Parametro: schema_name (padrao 'public')."""
    sql = (
        "SELECT table_name, table_type FROM information_schema.tables "
        "WHERE table_schema = %s ORDER BY table_type, table_name"
    )
    return _json(_run(sql, (schema_name,)))


@mcp.tool()
def describe_table(table: str, schema_name: str = "public") -> str:
    """Mostra as colunas de uma tabela (nome, tipo, nulidade, default). Parametros: table, schema_name (padrao 'public')."""
    sql = (
        "SELECT column_name, data_type, is_nullable, column_default "
        "FROM information_schema.columns "
        "WHERE table_schema = %s AND table_name = %s "
        "ORDER BY ordinal_position"
    )
    return _json(_run(sql, (schema_name, table)))


@mcp.tool()
def run_query(sql: str, max_rows: int = 1000) -> str:
    """Executa uma consulta SOMENTE LEITURA (SELECT/WITH/EXPLAIN/SHOW) e retorna as linhas.
    Parametros: sql (a consulta), max_rows (limite de linhas retornadas, padrao 1000).
    Qualquer comando de escrita ou DDL e rejeitado."""
    return _json(_run(sql, None, max_rows))


if __name__ == "__main__":
    mcp.run()
