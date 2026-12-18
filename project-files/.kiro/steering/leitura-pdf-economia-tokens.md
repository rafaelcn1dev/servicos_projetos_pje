---
inclusion: auto
name: leitura-pdf-economia-tokens
description: Como ler PDF, DOCX, XLSX, PPTX e imagens convertendo para .md com markitdown/tesseract antes de ler, para economizar tokens
---
# Leitura de PDF, documentos e imagens com economia de tokens

Antes de abrir um PDF, documento Office ou imagem no contexto, converter para texto com o script `.kiro/scripts/doc2md.sh` e ler apenas o resultado.

## Script

```bash
bash .kiro/scripts/doc2md.sh "<arquivo>" [/tmp/doc2md/saida.md] [--ocr]
```

- PDF com texto: usa `markitdown` (rapido, ~0,3 s).
- PDF escaneado (menos de 200 caracteres por pagina): cai sozinho para OCR (`pdftoppm` 300 dpi + `tesseract -l por`), com marcador `## Pagina N` por pagina.
- `--ocr`: forca OCR mesmo em PDF com texto. Usar quando a informacao estiver dentro de capturas de tela ou quando a tabela sair embaralhada no markitdown.
- Imagem (png, jpg, tif, bmp, gif, webp): OCR direto.
- DOCX, XLSX, PPTX, HTML: `markitdown`.
- Saida padrao: `/tmp/doc2md/<nome>.md` (fora do workspace).

## Anexos do Mantis

Não precisa converter de novo: `mantis_anexo` já extrai o texto e faz OCR de imagem e PDF escaneado, salvando ao lado do anexo (`.txt`, `.ocr.md`, `.ocr.txt`). O fallback `scripts/mantis-anexo.sh` usa este `doc2md.sh`. Ver `mantis-integracao`.

## Ferramentas instaladas (sem admin)

- markitdown: `C:/Users/rafacTJ/.local/bin/markitdown.exe` (`uv tool install "markitdown[pdf,docx,xlsx,pptx]"`).
- Tesseract 5.4 + idioma `por` (cobre pt-BR): `C:/Users/rafacTJ/AppData/Local/Programs/Tesseract-OCR/`.
- Poppler (`pdftoppm`, `pdfinfo`): pasta WinGet `oschwartz10612.Poppler...`.

## Regras para economizar tokens

1. Converter, conferir o tamanho informado pelo script e so entao ler.
2. Buscar primeiro (`grep`) pelo termo de interesse e ler apenas o trecho em volta (`read_file` com `offset`/`limit`).
3. Nao anexar nem ler o PDF bruto quando o texto puder ser extraido. Imagem no chat so quando o aspecto visual importar (layout, cor, icone).
4. Documento reutilizavel (manual, especificacao): salvar o `.md` em `.kiro/docs/` para nao reconverter.
5. Documentos de processos reais ficam em `/tmp`; nao versionar. Apagar ao terminar.

## Resultado de referencia (manual Plenario Virtual, 14 paginas, 1,7 MB)

- markitdown: 12 KB de texto, acentos corretos. Tabelas perdem as colunas (celulas em sequencia).
- OCR `--ocr`: 24 KB, ~40 s, le tambem o texto das capturas de tela; tabela mantem as linhas lado a lado. Erros pequenos (`ª` vira `º`, letras trocadas em botoes).
