#!/usr/bin/env bash
# Converte PDF, Office ou imagem em .md/.txt para leitura economica pelo agente.
# Uso: doc2md.sh <arquivo> [saida.md] [--ocr]
#   --ocr  forca OCR em todas as paginas do PDF (ex.: texto dentro de capturas de tela)
# PDF com texto -> markitdown. PDF escaneado (pouco texto por pagina) ou --ocr -> pdftoppm + tesseract (por).
# Imagem (png/jpg/jpeg/tif/tiff/bmp/gif/webp) -> tesseract (por).
set -euo pipefail

MARKITDOWN="/c/Users/rafacTJ/.local/bin/markitdown.exe"
TESSERACT="/c/Users/rafacTJ/AppData/Local/Programs/Tesseract-OCR/tesseract.exe"
POPPLER="/c/Users/rafacTJ/AppData/Local/Microsoft/WinGet/Packages/oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe/poppler-26.09.0/Library/bin"
MIN_CHARS_POR_PAGINA=200

ENTRADA="${1:?Uso: doc2md.sh <arquivo> [saida.md] [--ocr]}"
SAIDA="${2:-/tmp/doc2md/$(basename "${ENTRADA%.*}").md}"
FORCAR_OCR="no"
for arg in "$@"; do [ "$arg" = "--ocr" ] && FORCAR_OCR="yes"; done
[ "$SAIDA" = "--ocr" ] && SAIDA="/tmp/doc2md/$(basename "${ENTRADA%.*}").md"

mkdir -p "$(dirname "$SAIDA")"
EXT="$(echo "${ENTRADA##*.}" | tr '[:upper:]' '[:lower:]')"

ocr_imagem() { "$TESSERACT" "$1" stdout -l por --psm 4 2>/dev/null; }

case "$EXT" in
  png|jpg|jpeg|tif|tiff|bmp|gif|webp)
    ocr_imagem "$ENTRADA" > "$SAIDA"
    echo "OCR imagem -> $SAIDA ($(wc -c < "$SAIDA") bytes)"
    exit 0 ;;
esac

if [ "$EXT" = "pdf" ]; then
  PAGINAS="$("$POPPLER/pdfinfo.exe" "$ENTRADA" 2>/dev/null | awk '/^Pages:/ {print $2}')"
  PAGINAS="${PAGINAS:-1}"
  if [ "$FORCAR_OCR" = "no" ]; then
    "$MARKITDOWN" "$ENTRADA" -o "$SAIDA"
    CHARS="$(wc -c < "$SAIDA")"
    if [ "$CHARS" -ge $((PAGINAS * MIN_CHARS_POR_PAGINA)) ]; then
      echo "markitdown -> $SAIDA ($CHARS bytes, $PAGINAS paginas)"
      exit 0
    fi
    echo "Pouco texto ($CHARS bytes em $PAGINAS paginas): PDF escaneado, usando OCR."
  fi
  TMP="$(mktemp -d)"
  "$POPPLER/pdftoppm.exe" -r 300 -gray -png "$ENTRADA" "$TMP/pg" 2>/dev/null
  : > "$SAIDA"
  N=0
  for img in "$TMP"/pg-*.png; do
    N=$((N + 1))
    { echo "## Pagina $N"; echo; ocr_imagem "$img"; echo; } >> "$SAIDA"
  done
  rm -rf "$TMP"
  echo "OCR PDF -> $SAIDA ($(wc -c < "$SAIDA") bytes, $N paginas)"
  exit 0
fi

# DOCX, XLSX, PPTX, HTML etc.
"$MARKITDOWN" "$ENTRADA" -o "$SAIDA"
echo "markitdown -> $SAIDA ($(wc -c < "$SAIDA") bytes)"
