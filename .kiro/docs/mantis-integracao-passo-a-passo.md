# Integração Kiro + Mantis (TJPE): documentação e passo a passo do zero

## 1. Objetivo

Permitir que, ao pedir ao Kiro "leia o mantis 179927", ele consulte o chamado no Mantis do TJPE
e use a descrição, as notas e os campos como contexto, sem você colar nada no chat.

## 2. Como funciona

```
Você: "leia o mantis 0179927"
   |
   v
Kiro (regra .kiro/steering/mantis-integracao.md)
   |  executa: scripts/mantis-get.sh 179927
   v
scripts/mantis-get.sh
   |  lê usuário/senha de ~/.mantis.env (ou de variáveis de ambiente)
   |  POST SOAP mc_issue_get -> https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php
   |  perl converte o XML em texto legível
   v
Kiro lê a saída e analisa o chamado
```

## 3. Por que SOAP e não REST

Testado em 24/11/2026 no Mantis do TJPE:

| Tentativa | Resultado | Conclusão |
|---|---|---|
| `/mantis/api/rest/users/me` (com token) | 404 | REST sem reescrita de URL |
| `/mantis/api/rest/index.php/users/me` (com token) | 500 | REST existe, mas quebra no servidor |
| `/mantis/api/soap/mantisconnect.php?wsdl` | WSDL retornado | SOAP ativa |
| `mc_issue_get` com usuário e senha | chamado retornado | Funciona |

- A SOAP **não aceita token de API**, só usuário e senha.
- Se a SETIC corrigir a REST, dá para trocar por token (mais seguro). Ver seção 10.
- A página `view.php?id=N` exige sessão por cookie e não serve para automação.

## 4. Pré-requisitos

| Item | Detalhe |
|---|---|
| Git Bash | O terminal do Kiro neste ambiente é bash (MINGW64) |
| `curl` | Já vem com o Git Bash (`/mingw64/bin/curl`) |
| `perl` | Já vem com o Git Bash (`/usr/bin/perl`) |
| Conta no Mantis | Usuário e senha com acesso ao projeto "PJe Interno" |
| Rede | Acesso a `https://www.tjpe.jus.br` |

Não usar Python: no Windows, `python` aqui é só um stub da Microsoft Store.

## 5. Passo a passo do zero

### Passo 1: criar o script

Criar o arquivo `scripts/mantis-get.sh` na raiz do projeto (`c:\dev\pje`) com o conteúdo da
seção 11 e dar permissão de execução:

```bash
mkdir -p scripts
# (salvar o conteúdo da seção 11 em scripts/mantis-get.sh)
chmod +x scripts/mantis-get.sh
bash -n scripts/mantis-get.sh && echo sintaxe-ok
```

### Passo 2: impedir que o script vá para o git

O script não deve ser commitado. Usar a exclusão **local** do git, que não altera o
`.gitignore` do projeto:

```bash
printf '\n# Script de integracao com Mantis - local apenas, nunca commitar\n/scripts/mantis-get.sh\n' >> .git/info/exclude
git status --short                      # não deve listar scripts/
git check-ignore -v scripts/mantis-get.sh   # deve mostrar a linha do exclude
```

Observações:
- `.git/info/exclude` vale só para o seu clone. Em outra máquina, repetir este passo.
- Se `scripts/mantis-get.sh` já tiver sido adicionado ao git (`git add`), o exclude não o
  remove. Nesse caso: `git rm --cached scripts/mantis-get.sh` (mantém o arquivo no disco).
- O `.kiro/` também está no exclude local (`/.kiro/`), então a regra e esta documentação
  também não vão para commit.

### Passo 3: criar o arquivo de credenciais (fora do repositório)

No Git Bash, fora do chat. Trocar pelos seus dados:

```bash
cat > ~/.mantis.env <<'EOF'
MANTIS_USER='seu_usuario_mantis'
MANTIS_PASS='sua_senha'
EOF
chmod 600 ~/.mantis.env
ls -la ~/.mantis.env
```

- `~` é `C:\Users\<seu_usuario_windows>`. O arquivo fica em `C:\Users\<seu_usuario_windows>\.mantis.env`.
- Manter as aspas simples nos valores (protegem `$`, `&`, `!`).
- Senha com aspa simples (`'`): escapar como `'\''` dentro do valor.
- O usuário é o **login do Mantis** ("Minha Conta"), não necessariamente o e-mail.
- Alternativa sem arquivo: definir `MANTIS_USER` e `MANTIS_PASS` como variáveis de ambiente
  do usuário no Windows e reiniciar o Kiro.
- Ao criar pelo Bloco de Notas, o Windows pode salvar como `.mantis.env.txt`. Conferir o nome.

### Passo 4: testar manualmente

```bash
scripts/mantis-get.sh 179927
```

Resultado esperado: cabeçalho `MANTIS 179927 - ...`, projeto, status, descrição e notas.

Erros comuns:

| Mensagem | Causa | Correção |
|---|---|---|
| `Credenciais ausentes...` (exit 2) | `~/.mantis.env` não existe ou está vazio | Refazer o Passo 3 |
| `Erro do Mantis: Access denied` (exit 4) | Usuário/senha errados, ou sem acesso ao projeto do chamado | Conferir login em "Minha Conta"; testar o login no navegador |
| `Falha na chamada HTTP` (exit 3) | Rede, proxy ou certificado | Testar `curl -I https://www.tjpe.jus.br/mantis/` |
| Saída vazia ou truncada | XML inesperado | Rodar com `--raw` para ver o XML |

Diagnóstico adicional sem expor a senha:

```bash
# versão do Mantis (não exige login)
curl -s -X POST "https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php" \
  -H "Content-Type: text/xml; charset=utf-8" -H "SOAPAction: mc_version" \
  --data-binary '<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:man="http://futureware.biz/mantisconnect"><soapenv:Body><man:mc_version/></soapenv:Body></soapenv:Envelope>'

# confirma se o login está correto (lista projetos acessíveis)
curl -s -X POST "https://www.tjpe.jus.br/mantis/api/soap/mantisconnect.php" \
  -H "Content-Type: text/xml; charset=utf-8" -H "SOAPAction: mc_projects_get_user_accessible" \
  --data-binary "<soapenv:Envelope xmlns:soapenv=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:man=\"http://futureware.biz/mantisconnect\"><soapenv:Body><man:mc_projects_get_user_accessible><username>$MANTIS_USER</username><password>$MANTIS_PASS</password></man:mc_projects_get_user_accessible></soapenv:Body></soapenv:Envelope>"
```

(O segundo comando exige `MANTIS_USER`/`MANTIS_PASS` no ambiente: `source ~/.mantis.env` antes.)

### Passo 5: ensinar o Kiro a usar o script

Criar o arquivo `.kiro/steering/mantis-integracao.md` com o conteúdo da seção 12. Esse
steering é carregado automaticamente e faz o Kiro executar o script sempre que você pedir para
ler/acessar/analisar um mantis.

### Passo 6: validar com o Kiro

Em um chat novo, pedir:

> leia o mantis 0179927

O Kiro deve executar `scripts/mantis-get.sh 179927` e resumir o chamado, sem pedir para você
colar nada.

## 6. Uso

```bash
scripts/mantis-get.sh <id>            # resumo legível
scripts/mantis-get.sh <id> --raw      # XML cru da SOAP
```

- `<id>` sem zeros à esquerda (`0179927` vira `179927`).
- Variáveis opcionais: `MANTIS_URL` (outro endpoint SOAP) e `MANTIS_ENV_FILE` (outro arquivo
  de credenciais).

Pedidos que o Kiro entende: "leia o mantis X", "acesse o mantis X", "analise o chamado X",
"veja o mantis X".

## 7. O que o script retorna

- Id e resumo, projeto, categoria, status, prioridade, severidade, relator, responsável, datas.
- Campos customizados **preenchidos** (Unidade Solicitante, Origem da Demanda etc.).
- Descrição completa e notas, em ordem.
- Lista de anexos (nome e tamanho).

## 8. Limitações

- **Anexos não são baixados.** Só aparecem nome e tamanho. Para ler o conteúdo, baixar pelo
  navegador e colocar no workspace, ou implementar `mc_issue_attachment_get`.
- Somente leitura. Não cria nem altera chamados.
- Autenticação por senha (a SOAP não aceita token).
- Se o chamado estiver em projeto privado sem acesso à sua conta, o Mantis responde
  "Access denied", igual a uma senha errada.

## 9. Segurança

- Usuário e senha ficam **apenas** em `~/.mantis.env` (fora do repositório) ou em variáveis
  de ambiente. Nunca no chat, em arquivos do projeto ou em commits.
- O Kiro tem regra explícita de nunca ler nem exibir `~/.mantis.env`.
- Não colar a saída de `echo $MANTIS_PASS` em lugar nenhum. Para conferir se existe, usar
  só o tamanho: `echo "${#MANTIS_PASS} chars"`.
- Se uma senha ou token for exposto (ex.: colado em chat), trocar a senha e revogar o token em
  "Minha Conta" > "Tokens de API".
- Se possível, usar uma conta com permissão somente de leitura.
- O conteúdo dos chamados passa pelo Kiro. Confirmar com a SETIC se a política do tribunal
  permite, principalmente para chamados com dados sensíveis.

## 10. Alternativa futura: REST com token

Se a SETIC corrigir a REST (hoje retorna 500 em `/api/rest/index.php/...`):

1. Gerar o token em "Minha Conta" > "Tokens de API".
2. Guardar em `MANTIS_TOKEN` (variável de ambiente ou `~/.mantis.env`).
3. Consultar: `curl -s -H "Authorization: $MANTIS_TOKEN" "https://www.tjpe.jus.br/mantis/api/rest/issues/179927"`.
4. Adaptar o script para usar JSON em vez de SOAP. O token é revogável e dispensa a senha.

## 11. Conteúdo do `scripts/mantis-get.sh`

```bash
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
      print "- ", tag($it,"filename"), " (", tag($it,"size"), " bytes)\n";
    }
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
```

## 12. Conteúdo do `.kiro/steering/mantis-integracao.md`

```markdown
# Integração com o Mantis (TJPE)

## Regra

Quando o usuário pedir para **ler, acessar, abrir, consultar, analisar ou ver** um mantis
(ex.: "leia o mantis 179927", "acesse o mantis 0179927", "analise o chamado 179927"),
**executar o script** e ler a saída:

    scripts/mantis-get.sh <id>

- `<id>` é o número do mantis **sem zeros à esquerda** (`0179927` -> `179927`).
- Executar com a ferramenta de terminal (`execute_bash`), com `cwd` em `c:\dev\pje`.
- Usar a saída (resumo, descrição, campos customizados, anexos e notas) como contexto
  para a análise. Não pedir ao usuário para colar o conteúdo do chamado.
- Para ver o XML cru: `scripts/mantis-get.sh <id> --raw`.

## Credenciais

- Ficam em `~/.mantis.env` (`C:\Users\<usuario>\.mantis.env`) ou nas variáveis
  `MANTIS_USER` e `MANTIS_PASS`. O script as carrega sozinho.
- **Nunca** ler, exibir ou ecoar o conteúdo de `~/.mantis.env`, nem pedir usuário/senha no chat.
- Se o script retornar "Credenciais ausentes" ou "Access denied", informar o usuário
  para conferir o `~/.mantis.env`. Não tentar contornar.

## Git

- `scripts/mantis-get.sh` está no `.git/info/exclude` (exclusão local) e **nunca deve ser
  commitado**. Não removê-lo do exclude, não usar `git add -f` nele.
- Não incluí-lo em commits, nem alterar o `.gitignore` do projeto por causa dele.

## Mantis são somente leitura

O script só consulta (`mc_issue_get`). Não criar, alterar nem comentar chamados.
```

## 13. Checklist de reinstalação

- [ ] `scripts/mantis-get.sh` criado e com `chmod +x` (seção 11)
- [ ] `scripts/mantis-get.sh` no `.git/info/exclude`; `git status` não o lista
- [ ] `~/.mantis.env` criado com `MANTIS_USER` e `MANTIS_PASS`, `chmod 600`
- [ ] `scripts/mantis-get.sh <id>` retorna o chamado no terminal
- [ ] `.kiro/steering/mantis-integracao.md` criado (seção 12)
- [ ] Pedido "leia o mantis X" no Kiro executa o script
- [ ] Nenhuma senha ou token em chat, arquivos do projeto ou commits
- [ ] Token de API antigo colado no chat foi revogado

## 14. Histórico

- 24/11/2026: integração criada. REST testada (404/500), SOAP validada com os mantis 179927
  e 173545.
