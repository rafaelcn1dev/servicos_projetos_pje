"""
Monta a DATABASE_URI dos servidores MCP PostgreSQL (PJe).

Ordem de resolucao:
  1. Variavel DATABASE_URI (uso legado / teste manual).
  2. Variaveis PJE_DB_GROUP, PJE_DB_HOST, PJE_DB_PORT, PJE_DB_NAME (definidas no mcp.json,
     sem senha) + usuario/senha do grupo lidos de ~/.pje-db.json (criado pelo setup-postgres.bat).

O arquivo de credenciais e relido a cada conexao: trocar a senha NAO exige reconectar o MCP.
"""

import json
import os
from pathlib import Path
from urllib.parse import quote

CRED_FILE = Path(os.environ.get("PJE_DB_CRED_FILE", str(Path.home() / ".pje-db.json")))


def database_uri() -> str:
    uri = os.environ.get("DATABASE_URI")
    if uri:
        return uri

    group = os.environ.get("PJE_DB_GROUP")
    host = os.environ.get("PJE_DB_HOST")
    port = os.environ.get("PJE_DB_PORT", "5432")
    name = os.environ.get("PJE_DB_NAME")
    if not (group and host and name):
        raise RuntimeError("Servidor mal configurado: defina PJE_DB_GROUP, PJE_DB_HOST e PJE_DB_NAME (ou DATABASE_URI).")

    try:
        data = json.loads(CRED_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise RuntimeError("Credenciais ausentes (%s). Execute o setup-postgres.bat." % CRED_FILE)
    except ValueError:
        raise RuntimeError("Arquivo de credenciais invalido (%s). Execute o setup-postgres.bat." % CRED_FILE)

    cred = data.get(group) or {}
    user, pwd = cred.get("user"), cred.get("pass")
    if not user or not pwd:
        raise RuntimeError("Sem credenciais do grupo '%s'. Execute o setup-postgres.bat." % group)

    # quote(safe="") escapa @, :, / etc.; o libpq/psycopg2 faz o url-decode.
    return "postgresql://%s:%s@%s:%s/%s" % (quote(user, safe=""), quote(pwd, safe=""), host, port, name)
