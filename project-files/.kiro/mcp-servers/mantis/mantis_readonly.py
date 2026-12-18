"""
Servidor MCP SOMENTE-LEITURA para o Mantis (TJPE).

Tools:
  - mantis_get(issue_id)                 -> resumo do chamado (campos, descricao, anexos, notas)
  - mantis_anexo(issue_id, anexo_id=None) -> baixa anexos e extrai texto (PDF/DOCX/texto);
                                            imagens e PDF escaneado passam por OCR local (Tesseract, por);
                                            sem Tesseract, viram PNG para read_file.

Somente as operacoes SOAP mc_issue_get e mc_issue_attachment_get sao usadas.
Nao existe nenhuma tool que crie, altere ou comente chamados.

Credenciais (nunca ficam no mcp.json nem sao retornadas pelas tools):
  1) variaveis de ambiente MANTIS_USER / MANTIS_PASS, ou
  2) arquivo ~/.mantis.env (MANTIS_USER='...' / MANTIS_PASS='...'), criado pelo setup-mantis.bat.
O arquivo e relido a cada chamada, entao trocar a senha nao exige reconectar o MCP.

Variaveis opcionais: MANTIS_URL, MANTIS_ENV_FILE, MANTIS_OUT_DIR.
"""

import base64
import os
import re
import shlex
import shutil
import subprocess
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from mcp.server.fastmcp import FastMCP

MANTIS_URL = os.environ.get("MANTIS_URL", "https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php")
ENV_FILE = Path(os.environ.get("MANTIS_ENV_FILE", str(Path.home() / ".mantis.env")))
OUT_DIR = Path(os.environ.get("MANTIS_OUT_DIR", str(Path.cwd() / ".kiro" / "tmp" / "mantis")))
MAX_TEXT_CHARS = 20000

# Unicas operacoes SOAP que este servidor pode chamar (leitura).
_ALLOWED_OPS = {"mc_issue_get", "mc_issue_attachment_get"}

mcp = FastMCP("mantis-readonly-tjpe")


class MantisError(Exception):
    pass


# ----------------------------------------------------------------- credenciais
def _load_credentials():
    user = os.environ.get("MANTIS_USER")
    pwd = os.environ.get("MANTIS_PASS")
    if (not user or not pwd) and ENV_FILE.is_file():
        vals = {}
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, raw = line.partition("=")
            try:
                parts = shlex.split(raw, posix=True)
            except ValueError:
                parts = [raw.strip("'\"")]
            vals[key.strip()] = parts[0] if parts else ""
        user = user or vals.get("MANTIS_USER")
        pwd = pwd or vals.get("MANTIS_PASS")
    if not user or not pwd:
        raise MantisError(
            "Credenciais ausentes. Execute .kiro/mcp-servers/mantis/setup-mantis.bat "
            "para informar usuario e senha do Mantis."
        )
    return user, pwd


# ----------------------------------------------------------------------- SOAP
def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child(el, name):
    if el is None:
        return None
    for c in el:
        if _local(c.tag) == name:
            return c
    return None


def _text(el, name="") -> str:
    node = _child(el, name) if name else el
    return (node.text or "").strip() if node is not None else ""


def _name(el, name) -> str:
    return _text(_child(el, name), "name")


def _items(el, name):
    node = _child(el, name)
    return [c for c in node if _local(c.tag) == "item"] if node is not None else []


def _soap(operation: str, inner: str):
    if operation not in _ALLOWED_OPS:
        raise MantisError("Operacao nao permitida (servidor somente-leitura): " + operation)
    user, pwd = _load_credentials()
    body = (
        '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:man="http://futureware.biz/mantisconnect"><soapenv:Body>'
        "<man:%s><username>%s</username><password>%s</password>%s</man:%s>"
        "</soapenv:Body></soapenv:Envelope>"
    ) % (operation, escape(user), escape(pwd), inner, operation)
    req = urllib.request.Request(
        MANTIS_URL,
        data=body.encode("utf-8"),
        headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": operation},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
    except urllib.error.HTTPError as e:
        data = e.read()  # SOAP Fault costuma vir com HTTP 500
    except urllib.error.URLError as e:
        raise MantisError("Falha de rede ao acessar o Mantis (VPN/rede?): %s" % e.reason)
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        raise MantisError("Resposta invalida do Mantis (nao e XML).")
    for el in root.iter():
        if _local(el.tag) == "faultstring":
            raise MantisError(
                "Erro do Mantis: %s (verifique usuario/senha ou acesso ao projeto do chamado)."
                % (el.text or "").strip()
            )
    for el in root.iter():
        if _local(el.tag) == "return":
            return el
    raise MantisError("Resposta do Mantis sem conteudo.")


def _check_id(value, label):
    s = str(value).strip().lstrip("0") or "0"
    if not re.fullmatch(r"\d+", s):
        raise MantisError("%s deve ser numerico." % label)
    return s


# ---------------------------------------------------------------------- tools
@mcp.tool()
def mantis_get(issue_id: str) -> str:
    """Le um chamado do Mantis (somente leitura): resumo, projeto, status, campos customizados,
    descricao, lista de anexos (com ids) e notas. issue_id e o numero do mantis (zeros a esquerda sao ignorados)."""
    try:
        issue = _soap("mc_issue_get", "<issue_id>%s</issue_id>" % _check_id(issue_id, "issue_id"))
    except MantisError as e:
        return str(e)

    out = []
    sep = "=" * 70
    out += [sep, "MANTIS %s - %s" % (_text(issue, "id"), _text(issue, "summary")), sep]
    out.append("Projeto   : %s" % _name(issue, "project"))
    out.append("Categoria : %s" % _text(issue, "category"))
    out.append("Status    : %s" % _name(issue, "status"))
    out.append("Prioridade: %s  | Severidade: %s" % (_name(issue, "priority"), _name(issue, "severity")))
    out.append("Relator   : %s  | Responsavel: %s" % (_name(issue, "reporter"), _name(issue, "handler")))
    out.append("Criado em : %s  | Atualizado: %s" % (_text(issue, "date_submitted"), _text(issue, "last_updated")))

    custom = [(_name(i, "field"), _text(i, "value")) for i in _items(issue, "custom_fields")]
    custom = [(n, v) for n, v in custom if v]
    if custom:
        out.append("\n--- Campos customizados (preenchidos) ---")
        out += ["%s: %s" % (n, v) for n, v in custom]

    out.append("\n--- Descricao ---\n" + _text(issue, "description"))

    atts = _items(issue, "attachments")
    if atts:
        out.append("\n--- Anexos ---")
        for a in atts:
            out.append("- [%s] %s (%s bytes)" % (_text(a, "id"), _text(a, "filename"), _text(a, "size")))
        out.append("(Para ler o conteudo: tool mantis_anexo com issue_id e anexo_id)")

    for n, note in enumerate(_items(issue, "notes"), 1):
        out.append("\n--- Nota %d (%s, %s) ---\n%s" % (
            n, _name(note, "reporter"), _text(note, "date_submitted"), _text(note, "text")))
    return "\n".join(out)


def _safe_name(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", name) or "anexo"


MIN_CHARS_POR_PAGINA = 200  # abaixo disso o PDF e tratado como escaneado


def _tesseract_exe():
    cands = [os.environ.get("TESSERACT_EXE", ""), shutil.which("tesseract") or ""]
    for base in (os.environ.get("LOCALAPPDATA", ""), ):
        cands.append(os.path.join(base, "Programs", "Tesseract-OCR", "tesseract.exe"))
    cands.append(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    return next((c for c in cands if c and os.path.isfile(c)), None)


def _ocr(img: Path) -> str:
    """OCR local (portugues) via Tesseract. Retorna '' se indisponivel ou sem texto."""
    exe = _tesseract_exe()
    if not exe:
        return ""
    try:
        r = subprocess.run([exe, str(img), "stdout", "-l", "por", "--psm", "4"],
                           capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _texto_salvo(dest: Path, titulo: str, txt: str, sufixo: str) -> str:
    """Grava o texto completo ao lado do anexo e devolve no maximo MAX_TEXT_CHARS."""
    arq = dest.with_name(dest.name + sufixo)
    arq.write_text(txt, encoding="utf-8")
    cab = "--- %s (%s, %d caracteres) ---\n" % (titulo, arq, len(txt))
    if len(txt) > MAX_TEXT_CHARS:
        return cab + txt[:MAX_TEXT_CHARS] + "\n[... truncado; ler o restante com grep/read_file no arquivo acima]"
    return cab + txt


def _extract(dest: Path) -> str:
    ext = dest.suffix.lower().lstrip(".")
    if ext in ("png", "jpg", "jpeg", "gif", "webp"):
        txt = _ocr(dest)
        if len(re.findall(r"\w", txt)) >= 20:
            return (_texto_salvo(dest, "OCR da imagem", txt, ".ocr.txt")
                    + "\n[imagem original no caminho acima: ler com read_file so se o aspecto visual importar]")
        return "[imagem sem texto reconhecivel ou Tesseract ausente] ler com read_file no caminho acima."
    if ext in ("txt", "log", "csv", "sql", "xml", "json", "java", "xhtml", "properties", "md"):
        raw = dest.read_bytes()
        try:
            txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            txt = raw.decode("iso-8859-1")
        return "--- conteudo ---\n" + txt[:MAX_TEXT_CHARS]
    if ext == "docx":
        try:
            with zipfile.ZipFile(dest) as z:
                xml = z.read("word/document.xml").decode("utf-8")
        except Exception as e:  # noqa: BLE001
            return "[docx ilegivel: %s]" % e
        xml = re.sub(r"</w:p>|<w:br/>", "\n", xml)
        xml = xml.replace("<w:tab/>", "\t")
        txt = re.sub(r"<[^>]+>", "", xml)
        for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")):
            txt = txt.replace(a, b)
        return "--- texto do DOCX ---\n" + txt[:MAX_TEXT_CHARS]
    if ext == "pdf":
        try:
            import fitz  # PyMuPDF
        except ImportError:
            return "[pdf: PyMuPDF indisponivel; abra o arquivo manualmente]"
        try:
            doc = fitz.open(str(dest))
            text = "\n".join(page.get_text() for page in doc)
            if len(text.strip()) >= MIN_CHARS_POR_PAGINA * max(doc.page_count, 1):
                return _texto_salvo(dest, "texto do PDF", text, ".txt")
            if _tesseract_exe():
                partes = []
                for i, page in enumerate(doc, 1):
                    if i > 30:
                        partes.append("[... paginas acima de 30 nao processadas]")
                        break
                    png = dest.with_name("%s.ocr-%d.png" % (dest.name, i))
                    page.get_pixmap(dpi=300, colorspace=fitz.csGRAY).save(str(png))
                    partes.append("## Pagina %d\n\n%s" % (i, _ocr(png)))
                    png.unlink(missing_ok=True)
                ocr = "\n\n".join(partes)
                if len(re.findall(r"\w", ocr)) >= 20:
                    return _texto_salvo(dest, "OCR do PDF escaneado", ocr, ".ocr.md")
            if re.search(r"\w", text):
                return _texto_salvo(dest, "texto do PDF", text, ".txt")
            paginas = []
            for i, page in enumerate(doc, 1):
                if i > 15:
                    break
                png = dest.with_name("%s.pag-%d.png" % (dest.name, i))
                page.get_pixmap(dpi=110).save(str(png))
                paginas.append(str(png))
            return "[pdf sem texto (scan)] paginas convertidas em PNG (ler com read_file):\n" + "\n".join(paginas)
        except Exception as e:  # noqa: BLE001
            return "[pdf ilegivel: %s]" % e
    return "[tipo .%s sem extrator automatico; abrir o arquivo manualmente]" % ext


@mcp.tool()
def mantis_anexo(issue_id: str, anexo_id: str = "") -> str:
    """Baixa anexos de um chamado do Mantis (somente leitura) para uma pasta temporaria e extrai o texto
    (PDF, DOCX, txt/log/sql/xml/json). Imagens e PDFs escaneados passam por OCR local; o texto completo fica
    salvo ao lado do anexo (.txt/.ocr.md). Sem OCR, sao convertidos em PNG: use read_file nos caminhos retornados. anexo_id vazio baixa todos; informe o id (listado por mantis_get) para um so."""
    try:
        issue_id = _check_id(issue_id, "issue_id")
        only = _check_id(anexo_id, "anexo_id") if str(anexo_id).strip() else ""
        issue = _soap("mc_issue_get", "<issue_id>%s</issue_id>" % issue_id)
        atts = [(_text(a, "id"), _safe_name(_text(a, "filename"))) for a in _items(issue, "attachments")]
        if not atts:
            return "Chamado %s nao possui anexos." % issue_id
        out_dir = OUT_DIR / issue_id
        out_dir.mkdir(parents=True, exist_ok=True)
        out = ["Anexos do mantis %s:" % issue_id]
        for aid, fname in atts:
            if only and aid != only:
                continue
            out += ["=" * 62, "Anexo %s - %s" % (aid, fname)]
            try:
                ret = _soap("mc_issue_attachment_get", "<issue_attachment_id>%s</issue_attachment_id>" % aid)
                content = base64.b64decode("".join((ret.text or "").split()))
            except (MantisError, ValueError) as e:
                out.append("Nao foi possivel baixar: %s" % e)
                continue
            if not content:
                out.append("Nao foi possivel baixar (vazio ou sem permissao).")
                continue
            dest = out_dir / ("%s_%s" % (aid, fname))
            dest.write_bytes(content)
            out.append("Salvo em: %s (%d bytes)" % (dest, len(content)))
            out.append(_extract(dest))
        return "\n".join(out)
    except MantisError as e:
        return str(e)


if __name__ == "__main__":
    mcp.run()
