"""
Configura os servidores MCP de banco de dados do PJe (PostgreSQL) para o Kiro.

O que faz:
  1. Localiza (ou instala) o 'uv', usado para rodar os servidores MCP.
  2. Pede usuario e senha de cada grupo de bancos: HOMOLOGACAO, PRODUCAO e T1
     (a senha nao aparece na tela). Cada grupo pode ser pulado.
  3. Valida as credenciais conectando no banco (se a rede/VPN permitir).
  4. Grava ~/.pje-db.json (acesso restrito ao seu usuario do Windows).
  5. Registra os servidores em <workspace>/.kiro/settings/mcp.json, sem senha,
     preservando os demais servidores ja configurados.

Permissoes (nao mudam):
  - Homologacao e Producao: SOMENTE LEITURA (pg_readonly.py).
  - T1: leitura + INSERT/UPDATE/DELETE controlados e as funcoes pandora/fn_update_assinaturas
    (pg_readwrite.py).

Somente biblioteca padrao do Python 3. Pode ser executado quantas vezes quiser
(ex.: para trocar a senha).
"""

import getpass
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

CRED_FILE = Path(os.environ.get("PJE_DB_CRED_FILE", str(Path.home() / ".pje-db.json")))

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]  # <workspace>/.kiro/mcp-servers/postgres
MCP_JSON = WORKSPACE / ".kiro" / "settings" / "mcp.json"

SRV_READONLY = HERE / "pg_readonly.py"
SRV_READWRITE = HERE / "pg_readwrite.py"

AUTO_APPROVE = ["test_connection", "list_schemas", "list_tables", "describe_table", "run_query"]

# grupo -> (titulo, servidor python, [(nome do MCP, host, porta, banco), ...])
GRUPOS = {
    "homologacao": (
        "HOMOLOGACAO (somente leitura)",
        SRV_READONLY,
        [
            ("pje-jud-homologacao-1g", "shdbpostg01.tjpe.gov.br", "5432", "homologacao_integracao_nacional_pje_1g"),
            ("pje-jud-homologacao-2g", "shdbpostg01.tjpe.gov.br", "5432", "homologacao_integracao_nacional_pje_2g"),
        ],
    ),
    "producao": (
        "PRODUCAO (somente leitura)",
        SRV_READONLY,
        [
            ("pje-producao-1g", "spdbpostg1g03.tjpe.gov.br", "5432", "pje_jud1g_p"),
            ("pje-producao-2g", "spdbpostg2g03.tjpe.gov.br", "5432", "pje_jud2g_p"),
        ],
    ),
    "t1": (
        "T1 (leitura + INSERT/UPDATE/DELETE controlados)",
        SRV_READWRITE,
        [
            ("pje-t1-1g", "shdbpostg01.tjpe.gov.br", "5432", "pje_jud1g_t1"),
            ("pje-t1-2g", "shdbpostg01.tjpe.gov.br", "5432", "pje_jud2g_t1"),
        ],
    ),
}

# Teste de conexao executado via 'uv run' (psycopg2 nao e biblioteca padrao).
# Credenciais vao por variavel de ambiente, nunca na linha de comando.
CHECK = (
    "import os,psycopg2;"
    "c=psycopg2.connect(host=os.environ['CK_H'],port=os.environ['CK_P'],dbname=os.environ['CK_D'],"
    "user=os.environ['CK_U'],password=os.environ['CK_W'],connect_timeout=15);c.close()"
)


def fwd(p) -> str:
    return str(p).replace("\\", "/")


# ----------------------------------------------------------------------------- uv

def achar_uv():
    uv = shutil.which("uv")
    if uv:
        return uv
    candidatos = []
    try:
        import site
        candidatos.append(Path(site.getuserbase()) / "Scripts" / "uv.exe")
        candidatos.append(Path(site.getuserbase()) / "bin" / "uv")
    except Exception:  # noqa: BLE001
        pass
    appdata = os.environ.get("APPDATA")
    if appdata:
        for d in sorted(Path(appdata, "Python").glob("Python*/Scripts"), reverse=True):
            candidatos.append(d / "uv.exe")
    candidatos.append(Path.home() / ".local" / "bin" / "uv.exe")
    for c in candidatos:
        if c.is_file():
            return str(c)
    return None


def garantir_uv():
    uv = achar_uv()
    if uv:
        return uv
    print("\nO 'uv' (executa os servidores MCP) nao foi encontrado.")
    if input("Instalar agora com 'pip install --user uv'? [S/n] ").strip().lower() in ("", "s", "sim", "y"):
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", "uv"], check=False)
        return achar_uv()
    return None


# ------------------------------------------------------------------- credenciais

def ler_cred() -> dict:
    try:
        return json.loads(CRED_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def gravar_cred(data: dict) -> None:
    CRED_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        if os.name == "nt":
            subprocess.run(
                ["icacls", str(CRED_FILE), "/inheritance:r", "/grant:r", "%s:F" % os.environ.get("USERNAME", "")],
                capture_output=True, check=False,
            )
        else:
            os.chmod(CRED_FILE, 0o600)
    except Exception:  # noqa: BLE001
        print("Aviso: nao foi possivel restringir as permissoes de %s." % CRED_FILE)


def validar(uv: str, host, port, db, user, pwd):
    """Retorna (True|False|None, msg). None = nao deu para validar (rede/VPN/uv)."""
    env = dict(os.environ, CK_H=host, CK_P=port, CK_D=db, CK_U=user, CK_W=pwd)
    try:
        r = subprocess.run(
            [uv, "run", "--quiet", "--with", "psycopg2-binary", "python", "-c", CHECK],
            env=env, capture_output=True, text=True, timeout=180,
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "Nao foi possivel testar: %s" % e
    if r.returncode == 0:
        return True, "ok"
    err = (r.stderr or "").strip().splitlines()
    msg = err[-1] if err else "erro desconhecido"
    low = (r.stderr or "").lower()
    if "authentication failed" in low or "password" in low and "failed" in low:
        return False, msg
    return None, msg


def pedir_grupo(uv: str, chave: str, titulo: str, bancos: list, atual: dict):
    """Retorna {'user','pass'} ou None (pulou/manteve)."""
    print("\n" + "-" * 60)
    print(" %s" % titulo)
    for nome, host, _port, db in bancos:
        print("   - %s  (%s / %s)" % (nome, host, db))
    print("-" * 60)

    if atual.get(chave, {}).get("user"):
        print("Ja configurado com o usuario '%s'." % atual[chave]["user"])
        if input("Reconfigurar este grupo? [s/N] ").strip().lower() not in ("s", "sim", "y"):
            return None
    else:
        if input("Configurar este grupo agora? [S/n] ").strip().lower() in ("n", "nao"):
            return None

    _nome, host, port, db = bancos[0][0], bancos[0][1], bancos[0][2], bancos[0][3]
    while True:
        user = input("Usuario do banco: ").strip()
        pwd = getpass.getpass("Senha do banco (nao sera exibida): ")
        if not user or not pwd:
            print("Usuario e senha sao obrigatorios.\n")
            continue
        print("Validando conexao em %s ..." % db)
        ok, msg = validar(uv, host, port, db, user, pwd)
        if ok:
            print("Credenciais validas.")
            return {"user": user, "pass": pwd}
        if ok is None:
            print("Nao foi possivel validar (VPN/rede?): %s" % msg)
            if input("Gravar mesmo assim? [s/N] ").strip().lower() in ("s", "sim", "y"):
                return {"user": user, "pass": pwd}
        else:
            print("O banco recusou as credenciais: %s" % msg)
        if input("Tentar novamente? [S/n] ").strip().lower() in ("n", "nao"):
            print("Grupo pulado; nada foi gravado para ele.")
            return None


# ---------------------------------------------------------------------- mcp.json

def entrada_mcp(uv: str, servidor: Path, grupo: str, host: str, port: str, db: str) -> dict:
    return {
        "command": fwd(uv),
        "args": [
            "run", "--with", "mcp==1.9.4", "--with", "pydantic==2.10.6", "--with", "psycopg2-binary",
            "python", fwd(servidor),
        ],
        "env": {
            "PJE_DB_GROUP": grupo,
            "PJE_DB_HOST": host,
            "PJE_DB_PORT": port,
            "PJE_DB_NAME": db,
        },
        "disabled": False,
        "autoApprove": AUTO_APPROVE,
    }


def registrar_mcp(uv: str, grupos: list) -> bool:
    novas = {}
    for chave in grupos:
        _titulo, servidor, bancos = GRUPOS[chave]
        for nome, host, port, db in bancos:
            novas[nome] = entrada_mcp(uv, servidor, chave, host, port, db)

    MCP_JSON.parent.mkdir(parents=True, exist_ok=True)
    cfg = {"mcpServers": {}}
    if MCP_JSON.is_file():
        try:
            cfg = json.loads(MCP_JSON.read_text(encoding="utf-8"))
        except ValueError:
            print("\nNao consegui ler %s (JSON invalido). Adicione manualmente em mcpServers:" % MCP_JSON)
            print(json.dumps(novas, indent=2))
            return False
    cfg.setdefault("mcpServers", {}).update(novas)
    MCP_JSON.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def main() -> int:
    print("=" * 60)
    print(" Configuracao dos bancos do PJe (MCP PostgreSQL) para o Kiro")
    print("=" * 60)
    print("Workspace: %s" % WORKSPACE)
    print("Homologacao e Producao ficam SOMENTE LEITURA. T1 aceita escrita controlada.")

    for f in (SRV_READONLY, SRV_READWRITE, HERE / "pg_common.py"):
        if not f.is_file():
            print("\nArquivo ausente: %s\nCopie a pasta 'postgres' completa e tente de novo." % f)
            return 1

    uv = garantir_uv()
    if not uv:
        print("\nSem o 'uv' nao e possivel configurar o MCP. Instale com: py -m pip install --user uv")
        print("e execute este setup novamente.")
        return 1
    print("uv: %s" % uv)

    cred = ler_cred()
    configurados = []
    alterou = False
    for chave, (titulo, _srv, bancos) in GRUPOS.items():
        novo = pedir_grupo(uv, chave, titulo, bancos, cred)
        if novo:
            cred[chave] = novo
            alterou = True
        if cred.get(chave, {}).get("user"):
            configurados.append(chave)

    if alterou:
        gravar_cred(cred)
        print("\nCredenciais gravadas em %s" % CRED_FILE)

    if not configurados:
        print("\nNenhum grupo configurado. Nada foi registrado no Kiro.")
        return 1

    if registrar_mcp(uv, configurados):
        print("Servidores registrados em %s:" % MCP_JSON)
        for chave in configurados:
            for nome, *_ in GRUPOS[chave][2]:
                print("   - %s" % nome)

    print("\nPronto! Proximos passos:")
    print(" 1. No Kiro, reconecte os servidores MCP (painel 'MCP Server' ou Ctrl+Shift+P > MCP).")
    print(" 2. Teste no chat: \"teste a conexao com o banco pje-t1-1g\".")
    print("Para trocar a senha, execute este setup novamente (nao precisa reconectar o MCP).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado.")
        sys.exit(1)
