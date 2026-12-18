"""
Servidor MCP PostgreSQL (PJe) com escrita DML controlada. Usar SOMENTE nos bancos T1.

- Le a connection string da variavel de ambiente DATABASE_URI.
- Tools de leitura (test_connection, list_*, describe_table, run_query) iguais ao pg_readonly.py:
  rodam em transacao read-only.
- Tool extra `run_write`: permite apenas INSERT / UPDATE / DELETE, um statement por chamada.
    * UPDATE e DELETE exigem clausula WHERE.
    * Tambem aceita SELECT [public.]pandora('...') e SELECT [public.]fn_update_assinaturas('...', ...)
      (funcoes que gravam dados; nenhuma outra funcao e permitida).
    * DDL e demais comandos (DROP, TRUNCATE, ALTER, GRANT, COPY, etc.) sao rejeitados.
    * Executa em transacao com commit; em caso de erro faz rollback.
"""

import os
import re
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from mcp.server.fastmcp import FastMCP

DATABASE_URI = os.environ.get("DATABASE_URI")

mcp = FastMCP("postgres-readwrite-pje-t1")

_ALLOWED_READ = ("select", "with", "explain", "show", "table", "values")
_FORBIDDEN_READ = re.compile(
    r"\b(insert|update|delete|truncate|drop|create|alter|grant|revoke|"
    r"comment|merge|call|do|copy|vacuum|reindex|cluster|lock|"
    r"refresh\s+materialized|set\s+(?!transaction)|reset|begin|commit|"
    r"rollback|savepoint|prepare|execute|deallocate|listen|notify|unlisten)\b",
    re.IGNORECASE,
)
_ALLOWED_WRITE = ("insert", "update", "delete", "drop")
_FORBIDDEN_WRITE = re.compile(
    r"\b(truncate|create|alter|grant|revoke|comment|merge|call|do|copy|"
    r"vacuum|reindex|cluster|lock|refresh|set|reset|begin|commit|rollback|"
    r"savepoint|prepare|execute|deallocate|listen|notify|unlisten)\b",
    re.IGNORECASE,
)


def _strip_sql_comments(sql: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    no_line = re.sub(r"--[^\n]*", " ", no_block)
    return no_line.strip()


def _single_statement(sql: str) -> str:
    cleaned = _strip_sql_comments(sql)
    if not cleaned:
        raise ValueError("SQL vazio.")
    body = cleaned[:-1] if cleaned.endswith(";") else cleaned
    if ";" in body:
        raise ValueError("Apenas um comando por chamada.")
    return body


def _assert_read_only(sql: str) -> None:
    body = _single_statement(sql)
    first = body.lstrip("(").split(None, 1)[0].lower()
    if first not in _ALLOWED_READ:
        raise ValueError("Comando nao permitido em run_query. Use SELECT, WITH, EXPLAIN, SHOW, TABLE ou VALUES.")
    if _FORBIDDEN_READ.search(body):
        raise ValueError("Detectado comando de escrita/DDL em run_query. Use run_write para INSERT/UPDATE/DELETE.")


# Chamadas permitidas a funcoes que gravam dados: SELECT [public.]funcao('lit', 'lit', ...)
_ALLOWED_FUNC_CALL = re.compile(
    r"^select\s+(public\.)?(pandora|fn_update_assinaturas)\s*\(\s*"
    r"'[^']*'(\s*,\s*'[^']*')*\s*\)(\s+as\s+\w+)?$",
    re.IGNORECASE,
)


# DDL permitido (somente estes): CREATE EXTENSION IF NOT EXISTS dblink e
# CREATE OR REPLACE FUNCTION [public.]fn_update_assinaturas(...) com corpo entre $func$ ... $func$.
_ALLOWED_CREATE_EXT = re.compile(r"^create\s+extension\s+if\s+not\s+exists\s+dblink$", re.IGNORECASE)
_ALLOWED_CREATE_FN = re.compile(
    r"^create\s+or\s+replace\s+function\s+(public\.)?fn_update_assinaturas\s*\(", re.IGNORECASE
)


def _is_create_fn(sql: str) -> bool:
    cleaned = _strip_sql_comments(sql)
    body = cleaned[:-1].rstrip() if cleaned.endswith(";") else cleaned
    return (
        bool(_ALLOWED_CREATE_FN.match(body))
        and body.count("$func$") == 2
        and body.endswith("$func$")
    )


def _assert_write(sql: str) -> None:
    if _is_create_fn(sql):
        return
    body = _single_statement(sql)
    if _ALLOWED_CREATE_EXT.match(body):
        return
    if _ALLOWED_FUNC_CALL.match(body):
        return
    first = body.split(None, 1)[0].lower()
    if first not in _ALLOWED_WRITE:
        raise ValueError("Comando nao permitido em run_write. Somente INSERT, UPDATE ou DELETE.")
    if _FORBIDDEN_WRITE.search(body):
        raise ValueError("Detectado comando proibido (DDL/controle de transacao) em run_write.")
    if first in ("update", "delete") and not re.search(r"\bwhere\b", body, re.IGNORECASE):
        raise ValueError("UPDATE/DELETE sem WHERE nao e permitido.")


def _connect(readonly: bool):
    if not DATABASE_URI:
        raise RuntimeError("DATABASE_URI nao definida no ambiente.")
    conn = psycopg2.connect(DATABASE_URI, connect_timeout=15)
    conn.set_session(readonly=readonly, autocommit=False)
    return conn


def _run(sql: str, params=None, max_rows: int = 1000):
    _assert_read_only(sql)
    conn = _connect(True)
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SET statement_timeout = 30000")
            cur.execute(sql, params if params else None)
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
    """Executa uma consulta SOMENTE LEITURA (SELECT/WITH/EXPLAIN/SHOW) e retorna as linhas."""
    return _json(_run(sql, None, max_rows))


@mcp.tool()
def run_write(sql: str) -> str:
    """Executa UM comando INSERT, UPDATE ou DELETE (com commit) e retorna o rowcount.
    UPDATE/DELETE exigem WHERE. DDL e outros comandos sao rejeitados.
    Se houver RETURNING, as linhas retornadas sao incluidas."""
    _assert_write(sql)
    # Funcoes pandora/fn_update_assinaturas copiam muitos dados: teto maior (15 min).
    # INSERT/UPDATE/DELETE comuns continuam com 30s.
    timeout_ms = 30000 if _is_create_fn(sql) else (
        900000 if _ALLOWED_FUNC_CALL.match(_single_statement(sql)) else 30000
    )
    conn = _connect(False)
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SET statement_timeout = %d" % timeout_ms)
            cur.execute(sql)
            result = {"rowcount": cur.rowcount}
            if cur.description is not None:
                result["rows"] = [dict(r) for r in cur.fetchall()]
        conn.commit()
        return _json(result)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()
