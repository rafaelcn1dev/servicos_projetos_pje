---
inclusion: manual
---
```
# Fix: Verificação de Sigilo na Visualização de Documento sem Login (Mantis 0175782)

## Mantis

**0175782** — [PJe] Implantar ações de segurança 1/2 ConsultaDocumento

---

## Problema

A página `documentoSemLoginHTML.seam` (consulta pública de documento HTML) não verificava
se o documento pertencia a um processo sigiloso ou se o próprio documento estava marcado
como sigiloso. Qualquer pessoa com um token `ca` válido (chave de acesso criptografada com
DES + session ID) conseguia visualizar o conteúdo HTML do documento, mesmo que ele fosse
sigiloso ou pertencesse a um processo sob segredo de justiça.

### Fluxo vulnerável

```
/Processo/ConsultaDocumento/listView.seam?x=<codigo_validacao>
    │  [exige login]
    │
    ▼
consultaDocumentoPorQr() → consultarProcessoDocumento(false)
    │  Verifica sigilo via ProcessoDocumentoBinHome.verificaSegredo()
    │  ⚠ MAS: se pje:consultadocumentossigilosos = "true", bypass total
    │
    ▼ (se passou)
consultaNumeroDocumento.xhtml gera link:
    openPopUp(documentoSemLoginHTML.seam?ca=<DES(id:sessionId)>&idProcessoDoc=<id>)
    │
    ▼
documentoSemLoginHTML.seam
    [login-required=false]
    [valida apenas token ca + sessionId]
    [SEM verificação de sigilo] ← VULNERABILIDADE
    → exibia conteúdo HTML do documento independente de sigilo
```

### Cenários problemáticos

1. Parâmetro do sistema `pje:consultadocumentossigilosos` configurado como `"true"` — bypass
   total da verificação de sigilo em `consultarProcessoDocumento`, permitindo que o link para
   `documentoSemLoginHTML.seam` fosse gerado para qualquer documento, incluindo sigilosos.

2. Mesmo com o parâmetro como `"false"`, a página `documentoSemLoginHTML.seam` não fazia
   verificação própria de sigilo — a segurança era delegada inteiramente ao fluxo anterior
   (que podia ser contornado).

---

## Solução

Adicionada verificação de sigilo diretamente na página `documentoSemLoginHTML.xhtml`, usando
os métodos **já existentes** do `ProcessoDocumentoBinHome`:

- `verificaSegredo()` — retorna string vazia se o documento pode ser visualizado, ou uma
  mensagem de bloqueio se for sigiloso ou pertencer a processo sigiloso.
- `isProcessoDocumentoSigiloso()` — verifica se algum `ProcessoDocumento` vinculado ao
  binário tem `documentoSigiloso = true` (verificação in-memory).
- `pertenceAProcessoSigiloso()` — verifica se algum `ProcessoTrf` associado tem
  `segredoJustica = true` (consulta ao banco).

### Abordagem

A verificação é feita no **render da página** (via atributo `rendered` do `s:fragment` do
Seam), não na action do `page.xml`. Isso garante que:

1. O `ProcessoDocumentoBin` já está carregado (pela action existente do `page.xml`).
2. A verificação ocorre independentemente de como o usuário chegou à página.
3. Não foi necessário alterar nenhum arquivo Java — apenas o XHTML.

---

## Arquivo Modificado

### `documentoSemLoginHTML.xhtml`

**Caminho:** `pje-web/src/main/webapp/ConsultaPublica/DetalheProcessoConsultaPublica/documentoSemLoginHTML.xhtml`

**Mudanças:**

| Elemento | Antes | Depois |
|---|---|---|
| Conteúdo HTML (s:fragment) | `rendered="#{not empty processoDocumentoBinHome.instance}"` | `rendered="#{not empty processoDocumentoBinHome.instance and empty processoDocumentoBinHome.verificaSegredo()}"` |
| Mensagem de bloqueio | Não existia | Novo `s:fragment` exibindo `#{processoDocumentoBinHome.verificaSegredo()}` em vermelho |
| Botões Imprimir/Gerar PDF | Sempre visíveis (dentro do `c:if isModelo`) | Envolvidos em `s:fragment` com mesma condição de `empty verificaSegredo()` |

### Trecho adicionado — Mensagem de bloqueio

```xml
<!-- Mensagem de bloqueio quando documento ou processo e sigiloso -->
<s:fragment rendered="#{not empty processoDocumentoBinHome.instance and not empty processoDocumentoBinHome.verificaSegredo()}">
    <div style="padding: 40px; text-align: center;">
        <h:outputText value="#{processoDocumentoBinHome.verificaSegredo()}" style="font-size: 14px; color: #a94442;" />
    </div>
</s:fragment>
```

### Trecho alterado — Condição do conteúdo

```xml
<!-- ANTES -->
<s:fragment rendered="#{not empty processoDocumentoBinHome.instance}">

<!-- DEPOIS -->
<s:fragment rendered="#{not empty processoDocumentoBinHome.instance and empty processoDocumentoBinHome.verificaSegredo()}">
```

### Trecho adicionado — Proteção dos botões

```xml
<!-- Botoes de impressao/PDF somente se nao for sigiloso -->
<s:fragment rendered="#{not empty processoDocumentoBinHome.instance and empty processoDocumentoBinHome.verificaSegredo()}">
    <center>
        <!-- botões Imprimir e Gerar PDF existentes -->
    </center>
</s:fragment>
```

---

## Comportamento por Cenário

| Cenário | Resultado |
|---|---|
| Documento **não** sigiloso + processo **não** sigiloso | Exibe conteúdo normalmente + botões Imprimir/Gerar PDF |
| Documento **sigiloso** (`documentoSigiloso = true`) | Exibe mensagem: "O Documento 'XXX' é VÁLIDO mas sua visualização está indisponível no momento, pois está sob sigilo." |
| Processo sob **segredo de justiça** (`segredoJustica = true`) | Exibe mensagem: "O Documento 'XXX' é VÁLIDO mas sua visualização está indisponível no momento, pois ele pertence a um processo que está sob segredo de justiça." |
| `processoDocumentoBinHome.instance` é `null` (ca inválido) | Página em branco (restrict do page.xml já bloqueia antes) |

---

## Fluxo Corrigido

```
/Processo/ConsultaDocumento/listView.seam?x=<codigo_validacao>
    │  [exige login]
    │
    ▼
consultaDocumentoPorQr() → consultarProcessoDocumento(false)
    │  Verifica sigilo (com bypass possível via pje:consultadocumentossigilosos)
    │
    ▼ (se passou)
consultaNumeroDocumento.xhtml gera link:
    openPopUp(documentoSemLoginHTML.seam?ca=<DES(id:sessionId)>&idProcessoDoc=<id>)
    │
    ▼
documentoSemLoginHTML.seam
    [login-required=false]
    [valida token ca + sessionId]
    [carrega ProcessoDocumentoBin via action do page.xml]
    │
    ▼
    ✅ verificaSegredo() — NOVA VERIFICAÇÃO
    │
    ├── Retorno vazio → exibe conteúdo + botões
    └── Retorno com mensagem → exibe mensagem de bloqueio, oculta conteúdo e botões
```

---

## Métodos Existentes Reutilizados (sem alteração Java)

### `ProcessoDocumentoBinHome.verificaSegredo()` (linha 686)

```java
public String verificaSegredo() {
    String codigo = ValidacaoAssinaturaProcessoDocumento.instance()
        .getCodigoValidacaoDocumento(getInstance());
    if (this.isProcessoDocumentoSigiloso()) {
        return "O Documento '" + codigo + "' é VÁLIDO mas sua visualização está "
             + "indisponível no momento, pois está sob sigilo.";
    } else {
        if (this.pertenceAProcessoSigiloso()) {
            return "O Documento '" + codigo + "' é VÁLIDO mas sua visualização está "
                 + "indisponível no momento, pois ele pertence a um processo que está "
                 + "sob segredo de justiça.";
        } else {
            return "";
        }
    }
}
```

### `isProcessoDocumentoSigiloso()` (linha 755)

Verifica se algum `ProcessoDocumento` da lista `getInstance().getProcessoDocumentoList()`
tem `documentoSigiloso = true`. Verificação in-memory, sem acesso ao banco.

### `pertenceAProcessoSigiloso()` (linha 777)

Para cada `ProcessoDocumento`, busca o `ProcessoTrf` associado e verifica
`segredoJustica = true`. Faz query no banco: `select o from ProcessoTrf o where
o.processo.idProcesso = <id>`.

---

## Observação sobre o Parâmetro `pje:consultadocumentossigilosos`

O parâmetro do sistema `pje:consultadocumentossigilosos` controla o comportamento da tela
`ConsultaDocumento/listView.seam` — quando configurado como `"true"`, o método
`verificaSegredo()` é bypassed no `consultarProcessoDocumento()`, permitindo que o link para
`documentoSemLoginHTML.seam` seja gerado mesmo para documentos sigilosos.

**Com esta correção**, mesmo que o parâmetro esteja como `"true"` e o link seja gerado,
a página `documentoSemLoginHTML.seam` agora faz sua própria verificação e bloqueia a
visualização. Isso cria uma **segunda camada de proteção** independente do parâmetro.

Para verificar o valor atual do parâmetro:

```sql
SELECT ds_valor
FROM client.tb_parametro
WHERE ds_parametro = 'pje:consultadocumentossigilosos';
```

Ou acessar: `Parametro/listView.seam` e buscar por `consultadocumentossigilosos`.

---

## Páginas Relacionadas com o Mesmo Padrão

Outras páginas que usam `documentoSemLoginHTML.page.xml` ou padrão similar de acesso via
token `ca` (podem precisar da mesma verificação de sigilo):

| Página | page.xml | Token | Verificação de sigilo |
|---|---|---|---|
| `documentoSemLoginHTML.seam` | `login-required=false`, restrict por `ca` | DES(idBin:sessionId) | ✅ Adicionada neste fix |
| `popupProcessoDocumento.seam` | `login-required=false`, restrict por `ca` | DES(idBin:sessionId) | ⚠ A verificar |
| `documentoHTML.seam` | `login-required=false`, restrict por `ca` | DES(idBin:sessionId) | ⚠ A verificar (usa `loadInstance` que tem lógica de autorização) |

---

## Decodificação do Parâmetro `x` da URL de ConsultaDocumento

O parâmetro `x` na URL `/Processo/ConsultaDocumento/listView.seam?x=26052409005791500000234502269`
é um **código de validação composto**, decodificado por `ValidacaoAssinaturaProcessoDocumento`:

| Trecho | Tamanho | Formato | Significado |
|---|---|---|---|
| `260524090057915` | 15 chars | `yyMMddHHmmssSSS` | Data de inclusão do binário no banco |
| `00000234502269` | Restante | Numérico com zeros | `idProcessoDocumentoBin` |

A decodificação busca no banco com dupla verificação (ID + data):

```sql
SELECT o FROM ProcessoDocumentoBin o
WHERE o.idProcessoDocumentoBin = :id
  AND DATE_TRUNC('second', o.dataInclusao) = :data
```

---

## Arquivos de Referência

| Arquivo | Papel |
|---|---|
| `documentoSemLoginHTML.xhtml` | Página alterada — adicionada verificação de sigilo |
| `documentoSemLoginHTML.page.xml` | page.xml da página — `login-required=false`, action carrega bin por `ca` |
| `ProcessoDocumentoBinHome.java` | Contém `verificaSegredo()`, `isProcessoDocumentoSigiloso()`, `pertenceAProcessoSigiloso()` |
| `ProcessoDocumentoHome.java` | Contém `consultaDocumentoPorQr()`, `consultarProcessoDocumento()` (fluxo original) |
| `ValidacaoAssinaturaProcessoDocumento.java` | Decodifica código de validação `x` em `ProcessoDocumentoBin` |
| `SecurityTokenControler.java` | Gera/valida token `ca` (DES + sessionId) |
| `consultaNumeroDocumento.xhtml` | Componente que gera o link `openPopUp` para `documentoSemLoginHTML.seam` |

```
