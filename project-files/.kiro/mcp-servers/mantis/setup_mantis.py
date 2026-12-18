"""
Configura a integracao com o Mantis (TJPE) para o Kiro, de forma interativa.

O que faz:
  1. Pede usuario e senha do Mantis (a senha nao aparece na tela).
  2. Valida as credenciais no Mantis (mc_login).
  3. Grava ~/.mantis.env (acesso restrito ao seu usuario do Windows).
  4. Localiza (ou instala) o 'uv', usado para rodar o servidor MCP.
  5. Registra o servidor 'mantis' em <workspace>/.kiro/settings/mcp.json,
     preservando os demais servidores ja configurados.

Somente biblioteca padrao do Python 3. Pode ser executado quantas vezes quiser
(ex.: para trocar a senha).
"""

import getpass
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

MANTIS_URL = os.environ.get("MANTIS_URL", "https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php")
ENV_FILE = Path(os.environ.get("MANTIS_ENV_FILE", str(Path.home() / ".mantis.env")))

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]  # <workspace>/.kiro/mcp-servers/mantis
SERVER = HERE / "mantis_readonly.py"
MCP_JSON = WORKSPACE / ".kiro" / "settings" / "mcp.json"
OUT_DIR = WORKSPACE / ".kiro" / "tmp" / "mantis"

AUTO_APPROVE = ["mantis_get", "mantis_anexo"]


def fwd(p) -> str:
    return str(p).replace("\\", "/")


def validar(user: str, pwd: str):
    """Retorna (ok, mensagem). Usa mc_login, que apenas autentica."""
    body = (
        '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:man="http://futureware.biz/mantisconnect"><soapenv:Body><man:mc_login>'
        "<username>%s</username><password>%s</password></man:mc_login></soapenv:Body></soapenv:Envelope>"
    ) % (escape(user), escape(pwd))
    req = urllib.request.Request(
        MANTIS_URL, data=body.encode("utf-8"), method="POST",
        headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": "mc_login"},
    )
    try:
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
        except urllib.error.HTTPError as e:
            data = e.read()
        root = ET.fromstring(data)
    except urllib.error.URLError as e:
        return None, "Nao foi possivel acessar o Mantis (VPN/rede?): %s" % e.reason
    except ET.ParseError:
        return None, "Resposta inesperada do Mantis."
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] == "faultstring":
            return False, (el.text or "").strip()
    return True, "ok"


def gravar_env(user: str, pwd: str) -> None:
    def q(v):  # aspas simples, compativel com bash (source) e com o servidor MCP
        return "'" + v.replace("'", "'\\''") + "'"

    ENV_FILE.write_text("MANTIS_USER=%s\nMANTIS_PASS=%s\n" % (q(user), q(pwd)), encoding="utf-8")
    try:
        if os.name == "nt":
            subprocess.run(
                ["icacls", str(ENV_FILE), "/inheritance:r", "/grant:r", "%s:F" % os.environ.get("USERNAME", "")],
                capture_output=True, check=False,
            )
        else:
            os.chmod(ENV_FILE, 0o600)
    except Exception:  # noqa: BLE001
        print("Aviso: nao foi possivel restringir as permissoes de %s." % ENV_FILE)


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
    print("\nO 'uv' (executa o servidor MCP) nao foi encontrado.")
    if input("Instalar agora com 'pip install --user uv'? [S/n] ").strip().lower() in ("", "s", "sim", "y"):
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", "uv"], check=False)
        return achar_uv()
    return None


def registrar_mcp(uv: str) -> bool:
    entrada = {
        "command": fwd(uv),
        "args": [
            "run", "--with", "mcp==1.9.4", "--with", "pydantic==2.10.6", "--with", "pymupdf",
            "python", fwd(SERVER),
        ],
        "env": {"MANTIS_OUT_DIR": fwd(OUT_DIR)},
        "disabled": False,
        "autoApprove": AUTO_APPROVE,
    }
    MCP_JSON.parent.mkdir(parents=True, exist_ok=True)
    cfg = {"mcpServers": {}}
    if MCP_JSON.is_file():
        try:
            cfg = json.loads(MCP_JSON.read_text(encoding="utf-8"))
        except ValueError:
            print("\nNao consegui ler %s (JSON invalido). Adicione manualmente em mcpServers:" % MCP_JSON)
            print(json.dumps({"mantis": entrada}, indent=2))
            return False
    cfg.setdefault("mcpServers", {})["mantis"] = entrada
    MCP_JSON.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def main() -> int:
    print("=" * 60)
    print(" Configuracao do Mantis (TJPE) para o Kiro")
    print("=" * 60)
    print("Workspace: %s\n" % WORKSPACE)

    while True:
        user = input("Usuario do Mantis: ").strip()
        pwd = getpass.getpass("Senha do Mantis (nao sera exibida): ")
        if not user or not pwd:
            print("Usuario e senha sao obrigatorios.\n")
            continue
        print("Validando no Mantis...")
        ok, msg = validar(user, pwd)
        if ok:
            print("Credenciais validas.")
            break
        if ok is None:
            print(msg)
            if input("Gravar mesmo assim? [s/N] ").strip().lower() in ("s", "sim", "y"):
                break
        else:
            print("Mantis recusou as credenciais: %s" % msg)
        if input("Tentar novamente? [S/n] ").strip().lower() in ("n", "nao"):
            print("Nada foi gravado.")
            return 1

    gravar_env(user, pwd)
    print("Credenciais gravadas em %s" % ENV_FILE)

    uv = garantir_uv()
    if not uv:
        print("\nSem o 'uv' nao e possivel registrar o MCP. Instale com: py -m pip install --user uv")
        print("e execute este setup novamente.")
        return 1
    print("uv: %s" % uv)

    if registrar_mcp(uv):
        print("Servidor 'mantis' registrado em %s" % MCP_JSON)

    print("\nPronto! Proximos passos:")
    print(" 1. No Kiro, reconecte os servidores MCP (painel 'MCP Server' ou Ctrl+Shift+P > MCP).")
    print(" 2. Peca ao Kiro: \"leia o mantis 179927\".")
    print("Para trocar a senha, execute este setup novamente.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado.")
        sys.exit(1)
