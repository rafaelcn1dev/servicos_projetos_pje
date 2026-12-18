#!/usr/bin/env bash
# Baixa anexos de um chamado do Mantis (TJPE) via SOAP e extrai o texto quando possivel.
#
# Uso:   scripts/mantis-anexo.sh <id_mantis>                 (lista anexos e baixa todos)
#        scripts/mantis-anexo.sh <id_mantis> <id_anexo>      (baixa apenas um anexo)
#
# Saida: .kiro/tmp/mantis/<id_mantis>/<arquivo>
#   - imagens (png/jpg/gif/webp): OCR via .kiro/scripts/doc2md.sh (<arquivo>.ocr.txt); sem OCR, so o caminho
#   - pdf: doc2md.sh (markitdown ou OCR se escaneado, <arquivo>.md); fallback pdftotext/PNG
#   - docx: texto extraido via unzip (<arquivo>.txt)
#   - txt/log/csv/sql/xml/json: conteudo exibido (limitado a 300 linhas)
#
# Credenciais: mesmas do mantis-get.sh (MANTIS_USER/MANTIS_PASS ou ~/.mantis.env).

set -euo pipefail

MANTIS_URL="${MANTIS_URL:-https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php}"
ENV_FILE="${MANTIS_ENV_FILE:-$HOME/.mantis.env}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOC2MD="$ROOT/.kiro/scripts/doc2md.sh"  # markitdown + OCR (tesseract por); opcional

ID="${1:-}"
ONLY="${2:-}"

if [[ -z "$ID" || ! "$ID" =~ ^[0-9]+$ || ( -n "$ONLY" && ! "$ONLY" =~ ^[0-9]+$ ) ]]; then
  echo "Uso: $0 <id_mantis> [id_anexo]" >&2
  exit 1
fi

if [[ -z "${MANTIS_USER:-}" || -z "${MANTIS_PASS:-}" ]]; then
  if [[ -f "$ENV_FILE" ]]; then
    # shellcheck disable=SC1090
    source "$ENV_FILE"
  fi
fi

if [[ -z "${MANTIS_USER:-}" || -z "${MANTIS_PASS:-}" ]]; then
  echo "Credenciais ausentes. Defina MANTIS_USER/MANTIS_PASS ou crie $ENV_FILE." >&2
  exit 2
fi

xml_escape() {
  local s="$1"
  s="${s//&/&amp;}"
  s="${s//</&lt;}"
  s="${s//>/&gt;}"
  printf '%s' "$s"
}

USER_X="$(xml_escape "$MANTIS_USER")"
PASS_X="$(xml_escape "$MANTIS_PASS")"

soap() { # $1=operacao  $2=corpo interno
  local body="<soapenv:Envelope xmlns:soapenv=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:man=\"http://futureware.biz/mantisconnect\"><soapenv:Body><man:$1><username>${USER_X}</username><password>${PASS_X}</password>$2</man:$1></soapenv:Body></soapenv:Envelope>"
  curl -s -X POST "$MANTIS_URL" -H "Content-Type: text/xml; charset=utf-8" \
    -H "SOAPAction: $1" --data-binary "$body"
}

fault() { # imprime erro se a resposta for fault
  if grep -q "<faultstring>" <<<"$1"; then
    echo "Erro do Mantis: $(perl -0777 -ne 'print $1 if /<faultstring>(.*?)<\/faultstring>/s' <<<"$1")" >&2
    return 0
  fi
  return 1
}

ISSUE="$(soap mc_issue_get "<issue_id>${ID}</issue_id>")" || { echo "Falha HTTP." >&2; exit 3; }
if fault "$ISSUE"; then exit 4; fi

# Lista "idanexo|nomearquivo" (um por linha)
LIST="$(printf '%s' "$ISSUE" | perl -CS -0777 -ne '
  if (/<attachments[^>]*>(.*?)<\/attachments>/s) {
    my $a = $1;
    while ($a =~ /<item[^>]*>(.*?)<\/item>/sg) {
      my $it = $1;
      my ($i) = $it =~ /<id[^>]*>(\d+)<\/id>/;
      my ($f) = $it =~ /<filename[^>]*>(.*?)<\/filename>/s;
      $f =~ s/&amp;/&/g; $f =~ s/&lt;/</g; $f =~ s/&gt;/>/g; $f =~ s/&quot;/"/g;
      $f =~ s/[\\\/:*?"<>|]/_/g;
      print "$i|$f\n" if $i;
    }
  }')"

if [[ -z "$LIST" ]]; then
  echo "Chamado $ID nao possui anexos."
  exit 0
fi

OUT="$ROOT/.kiro/tmp/mantis/$ID"
mkdir -p "$OUT"

echo "Anexos do mantis $ID:"
while IFS='|' read -r AID FNAME; do
  [[ -n "$ONLY" && "$AID" != "$ONLY" ]] && continue
  echo "=============================================================="
  echo "Anexo $AID - $FNAME"
  RESP="$(soap mc_issue_attachment_get "<issue_attachment_id>${AID}</issue_attachment_id>")" || { echo "Falha HTTP." >&2; continue; }
  if fault "$RESP"; then continue; fi

  DEST="$OUT/${AID}_${FNAME}"
  printf '%s' "$RESP" | perl -0777 -ne 'print $1 if /<return[^>]*>(.*?)<\/return>/s' | tr -d ' \r\n\t' | base64 -d > "$DEST" 2>/dev/null || true
  if [[ ! -s "$DEST" ]]; then
    echo "Nao foi possivel baixar (vazio ou sem permissao)." >&2
    rm -f "$DEST"
    continue
  fi
  echo "Salvo em: $DEST ($(wc -c < "$DEST") bytes)"

  EXT="${FNAME##*.}"
  EXT="$(printf '%s' "$EXT" | tr 'A-Z' 'a-z')"
  case "$EXT" in
    png|jpg|jpeg|gif|webp)
      if [[ -f "$DOC2MD" ]] && bash "$DOC2MD" "$DEST" "$DEST.ocr.txt" >/dev/null 2>&1 && [[ $(grep -o '[[:alnum:]]' "$DEST.ocr.txt" | wc -l) -ge 20 ]]; then
        echo "--- OCR da imagem ($DEST.ocr.txt) ---"
        head -n 300 "$DEST.ocr.txt"
        echo "[imagem original no caminho acima: ler com read_file so se o aspecto visual importar]"
      else
        echo "[imagem] ler com read_file no caminho acima."
      fi ;;
    pdf)
      if [[ -f "$DOC2MD" ]] && bash "$DOC2MD" "$DEST" "$DEST.md" 2>/dev/null && [[ $(grep -o '[[:alnum:]]' "$DEST.md" | wc -l) -ge 20 ]]; then
        echo "--- texto do PDF ($DEST.md, $(wc -c < "$DEST.md") bytes) ---"
        head -n 300 "$DEST.md"
      elif pdftotext -enc UTF-8 -layout "$DEST" "$DEST.txt" 2>/dev/null && [[ -s "$DEST.txt" ]] && grep -q '[[:alnum:]]' "$DEST.txt"; then
        echo "--- texto do PDF ($DEST.txt) ---"
        head -n 300 "$DEST.txt"
      else
        echo "[pdf sem texto extraivel (provavel scan)] convertendo paginas em PNG..."
        PPM="$(command -v pdftoppm || true)"
        if [[ -z "$PPM" ]]; then
          LA="$(cygpath -u "${LOCALAPPDATA:-$HOME/AppData/Local}" 2>/dev/null || echo "$HOME/AppData/Local")"
          for cand in "$LA"/Microsoft/WinGet/Packages/oschwartz10612.Poppler_*/poppler-*/Library/bin/pdftoppm.exe; do
            [[ -x "$cand" ]] && PPM="$cand" && break
          done
        fi
        if [[ -n "$PPM" ]]; then
          "$PPM" -r 110 -png "$DEST" "$DEST.pag"
          echo "Paginas (ler com read_file):"
          ls -1 "$DEST".pag*.png
        else
          echo "pdftoppm nao encontrado (instalar: winget install oschwartz10612.Poppler)." >&2
        fi
      fi ;;
    docx)
      unzip -p "$DEST" word/document.xml 2>/dev/null | perl -CS -0777 -pe '
        s/<\/w:p>/\n/g; s/<w:tab\/>/\t/g; s/<w:br\/>/\n/g; s/<[^>]+>//g;
        s/&lt;/</g; s/&gt;/>/g; s/&quot;/"/g; s/&apos;/\x27/g; s/&amp;/&/g;' > "$DEST.txt" || true
      echo "--- texto do DOCX ($DEST.txt) ---"
      head -n 300 "$DEST.txt" ;;
    txt|log|csv|sql|xml|json|java|xhtml|properties|md)
      echo "--- conteudo ---"
      head -n 300 "$DEST" ;;
    *)
      echo "[tipo .$EXT sem extrator automatico]" ;;
  esac
done <<<"$LIST"
