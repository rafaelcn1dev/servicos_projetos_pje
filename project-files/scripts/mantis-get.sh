#!/usr/bin/env bash
# Consulta um chamado do Mantis (TJPE) via SOAP e imprime um resumo legivel.
#
# Uso:   scripts/mantis-get.sh <id_do_mantis>   (ex.: scripts/mantis-get.sh 179927)
#        scripts/mantis-get.sh <id> --raw       (imprime o XML cru)
#
# Credenciais (nunca colocar no repositorio nem no chat):
#   1) Variaveis de ambiente MANTIS_USER e MANTIS_PASS, ou
#   2) Arquivo ~/.mantis.env com o conteudo:
#        MANTIS_USER='seu_usuario'
#        MANTIS_PASS='sua_senha'
#      (proteja com: chmod 600 ~/.mantis.env)

set -euo pipefail

MANTIS_URL="${MANTIS_URL:-https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php}"
ENV_FILE="${MANTIS_ENV_FILE:-$HOME/.mantis.env}"

ID="${1:-}"
RAW="${2:-}"

if [[ -z "$ID" || ! "$ID" =~ ^[0-9]+$ ]]; then
  echo "Uso: $0 <id_numerico_do_mantis> [--raw]" >&2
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

# Escapa caracteres especiais de XML (&, <, >) para nao quebrar o envelope.
xml_escape() {
  local s="$1"
  s="${s//&/&amp;}"
  s="${s//</&lt;}"
  s="${s//>/&gt;}"
  printf '%s' "$s"
}

USER_X="$(xml_escape "$MANTIS_USER")"
PASS_X="$(xml_escape "$MANTIS_PASS")"

BODY="<soapenv:Envelope xmlns:soapenv=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:man=\"http://futureware.biz/mantisconnect\"><soapenv:Body><man:mc_issue_get><username>${USER_X}</username><password>${PASS_X}</password><issue_id>${ID}</issue_id></man:mc_issue_get></soapenv:Body></soapenv:Envelope>"

RESP="$(curl -s --fail-with-body -X POST "$MANTIS_URL" \
  -H "Content-Type: text/xml; charset=utf-8" \
  -H "SOAPAction: mc_issue_get" \
  --data-binary "$BODY")" || {
  echo "Falha na chamada HTTP ao Mantis." >&2
  exit 3
}

if [[ "$RAW" == "--raw" ]]; then
  printf '%s\n' "$RESP"
  exit 0
fi

if grep -q "<faultstring>" <<<"$RESP"; then
  FAULT="$(perl -0777 -ne 'print $1 if /<faultstring>(.*?)<\/faultstring>/s' <<<"$RESP")"
  echo "Erro do Mantis: $FAULT" >&2
  echo "(Verifique usuario/senha ou se voce tem acesso ao projeto do chamado.)" >&2
  exit 4
fi

printf '%s' "$RESP" | perl -CS -0777 -ne '
  sub dec {
    my $t = shift;
    $t =~ s/&#13;//g;
    $t =~ s/&lt;/</g; $t =~ s/&gt;/>/g; $t =~ s/&quot;/"/g;
    $t =~ s/&apos;/\x27/g; $t =~ s/&amp;/&/g;
    return $t;
  }
  sub tag { my ($x,$n)=@_; return $x =~ /<$n[^>]*>(.*?)<\/$n>/s ? dec($1) : ""; }
  sub nm  { my ($x,$n)=@_; return $x =~ /<$n[^>]*>.*?<name[^>]*>(.*?)<\/name>/s ? dec($1) : ""; }

  my $r = $_;
  # Remove blocos para nao confundir os campos de topo
  my ($notes) = $r =~ /<notes[^>]*>(.*?)<\/notes>/s;
  my ($custom) = $r =~ /<custom_fields[^>]*>(.*?)<\/custom_fields>/s;
  my ($atts) = $r =~ /<attachments[^>]*>(.*?)<\/attachments>/s;
  (my $top = $r) =~ s/<notes[^>]*>.*?<\/notes>//s;
  $top =~ s/<custom_fields[^>]*>.*?<\/custom_fields>//s;
  $top =~ s/<attachments[^>]*\/>//s;
  $top =~ s/<attachments[^>]*>.*?<\/attachments>//s;

  print "=" x 70, "\n";
  print "MANTIS ", tag($top,"id"), " - ", tag($top,"summary"), "\n";
  print "=" x 70, "\n";
  print "Projeto   : ", nm($top,"project"), "\n";
  print "Categoria : ", tag($top,"category"), "\n";
  print "Status    : ", nm($top,"status"), "\n";
  print "Prioridade: ", nm($top,"priority"), "  | Severidade: ", nm($top,"severity"), "\n";
  print "Relator   : ", nm($top,"reporter"), "  | Responsavel: ", nm($top,"handler"), "\n";
  print "Criado em : ", tag($top,"date_submitted"), "  | Atualizado: ", tag($top,"last_updated"), "\n";

  if ($custom) {
    print "\n--- Campos customizados (preenchidos) ---\n";
    while ($custom =~ /<item[^>]*>(.*?)<\/item>/sg) {
      my $it = $1;
      my $n = nm($it,"field"); my $v = tag($it,"value");
      print "$n: $v\n" if $v ne "";
    }
  }

  print "\n--- Descricao ---\n", tag($top,"description"), "\n";

  if ($atts) {
    print "\n--- Anexos ---\n";
    while ($atts =~ /<item[^>]*>(.*?)<\/item>/sg) {
      my $it = $1;
      print "- [", tag($it,"id"), "] ", tag($it,"filename"), " (", tag($it,"size"), " bytes)\n";
    }
    print "(Para baixar/ler: scripts/mantis-anexo.sh <id_mantis> [id_anexo])\n";
  }

  if ($notes) {
    my $i = 0;
    while ($notes =~ /<item[^>]*>(.*?)<\/item>/sg) {
      my $it = $1; $i++;
      print "\n--- Nota $i (", nm($it,"reporter"), ", ", tag($it,"date_submitted"), ") ---\n";
      print tag($it,"text"), "\n";
    }
  }
'
