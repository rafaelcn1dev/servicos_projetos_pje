---
inclusion: manual
---
# Mantis 0178476 - Desmembramento: "Erro ao desmembrar o processo: null" (ID nulo retornado pelo microserviço Criminal)

## Mantis

**0178476** - 113142738 - UNJPE - DESMEMBRAMENTO - ERRO AO DESMEMBRAR O PROCESSO:
NULL /N/ - processo `0001068-26.2013.8.17.1280`
(NPU sem formatação: `00010682620138171280`).

---

## Reclamação

Ao realizar a retificação de autuação de um processo criminal (fluxo que, para a
usuária, aparecia como "desmembramento"), ao salvar o **Local do Fato** o sistema
exibia a tela de erro genérica (`errorUnexpected.seam`) com a mensagem
`Erro ao realizar operação: For input string: "null"` e **Status 400**.

- **Login:** 05387344424 (DANIELA FONTES LIMA DE ABREU)
- **Perfil:** 1ª Vara da Comarca de São Bento do Una / Direção da Secretaria /
  Diretor de Secretaria Criminal
- **URL:** `https://pje.cloud.tjpe.jus.br/1g/Processo/RetificacaoAutuacao/updateRetificacaoAutuacao.seam`
- **Data/Hora:** 30-09-2026 16:08:59

O erro **não era reproduzível** no ambiente de desenvolvimento — depende do estado
do dado daquele processo específico na base do microserviço Criminal.

---

## Stacktrace (trecho relevante)

```
br.jus.cnj.pje.webservice.client.criminal.ProcessoCriminalRestClient.inserirInformacoesCriminaisAoProcessoCriminal(ProcessoCriminalRestClient.java:137)
br.com.infox.cliente.home.ProcessoLocalFatoAction.criarInformacaoCriminalNuvem(ProcessoLocalFatoAction.java:324)
br.com.infox.cliente.home.ProcessoLocalFatoAction.salvar(ProcessoLocalFatoAction.java:221)
...
Caused by: br.jus.cnj.pje.nucleo.PJeException:
  Erro:Erro ao realizar operação.
  Mensagem: Erro ao realizar operação: For input string: "null"
  Status: 400
```

---

## Conclusão (resposta ao chamado)

**Não é bug no código do PJe (legado 1G).** A causa raiz está no **retorno do
microserviço Criminal (PJe 2.0)**, que fica fora do ambiente do tribunal.

Ao consultar o processo pelo número no serviço do Criminal, ele retornava o
registro **com o campo `id` nulo**. O PJe apenas propagou esse `null` até o POST
seguinte, que então falhou com HTTP 400 ao tentar converter `"null"` em número no
path da URL.

**Status atual:** resolvido com a usuária. Acredita-se que o time do microserviço
Criminal corrigiu o retorno (passou a devolver o `id` corretamente para o
processo). Documentação mantida para consulta futura caso o sintoma reapareça.

---

## O que é o `id` e de onde deveria vir

| Campo (ProcessoCriminalDTO) | Significado |
|---|---|
| `id` (Integer) | **PK do processo na base do microserviço Criminal (PJe 2.0)** — gerado e mantido pelo Criminal, não pelo PJe 1G |
| `nrProcesso` (String) | NPU (número CNJ do processo) |

O PJe identifica o processo pelo **NPU**; o Criminal tem sua **própria tabela** com
PK numérica própria (`id`). Esse `id` nasce no banco do Criminal e volta ao PJe pela
resposta REST — o PJe **nunca** gera esse id, apenas reenvia o que o Criminal informou.

---

## Causa Raiz (detalhada)

### Fluxo que gerou o erro

Arquivos:
- `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoLocalFatoAction.java`
- `pje-web/src/main/java/br/jus/cnj/pje/webservice/client/criminal/ProcessoCriminalRestClient.java`

```
[1] Abertura da tela de Local do Fato (retificação) → ProcessoLocalFatoAction.create()
      processoCriminalDTO = processoCriminalRestClient.getResourceByProcesso(NPU);
          GET /criminal/api/v2/processos/numero/00010682620138171280
          → Criminal responde 200, mas com id = null no corpo
      if (processoCriminalDTO == null) { existeNuvem = false; ... }   // <- NÃO entra: DTO não é nulo
      // existeNuvem permanece true (valor default), com id = null

[2] salvar() (ProcessoLocalFatoAction.java:221) → ramo existeNuvem = true
      → criarInformacaoCriminalNuvem(...) (linha 324)
          → ProcessoCriminalRestClient.inserirInformacoesCriminaisAoProcessoCriminal(...) (linha 137)

[3] Montagem da URL do POST (linha 137):
      webTarget = client.target(getGatewayPath())
          .path(getServicePathV1() + "/" + processoCriminalDTO.getId() + "/informacoes-criminais");
      // getId() == null  →  "" + null  →  "null"
      → POST /criminal/processos/null/informacoes-criminais

[4] O microserviço Criminal recebe "null" no path, tenta converter para Integer,
    e retorna HTTP 400 "For input string: null"  ← erro que derruba a operação
```

### O ponto-chave no código do PJe

O `create()` só trata "não existe na nuvem" quando o **DTO inteiro** vem nulo:

```java
processoCriminalDTO = processoCriminalRestClient.getResourceByProcesso(...);
if (processoCriminalDTO == null) {   // só cobre DTO totalmente nulo
    existeNuvem = false;
    ...
}
```

O caso real foi um **DTO não-nulo com `id` nulo** — situação intermediária não
prevista. Por isso `existeNuvem` ficou `true`, o fluxo seguiu como se o processo
existisse corretamente no Criminal, e o `id` nulo foi carregado até o POST.

> O PJe apenas propaga o `null` que o Criminal informou. O defeito de dado/retorno
> está no microserviço Criminal (provável inconsistência, comum em processos
> migrados: o registro responde pelo NPU, mas sem `id`).

---

## Distinção importante: 404 (origem) x 400 (erro final)

- **400 Bad Request** (`For input string: "null"`): é o erro **que aparece no log** e
  que interrompe a operação. Ocorre no **POST** `/criminal/processos/null/informacoes-criminais`,
  quando o Criminal tenta parsear `"null"` como número.
- A **origem** é o **GET** `/processos/numero/<NPU>` ter retornado o processo com
  `id` nulo (no Swagger, o `id` vinha `null`). Esse é o sintoma na raiz; o 400 é a
  consequência de o fluxo seguir com o id nulo.

---

## Como Diagnosticar / Confirmar (via tela de Sanidade TJPE)

A tela de sanidade `TJPE/sanidade/painel.seam` tem a verificação **"Existe Processo
na Base Criminal"**, que é a forma ideal de **confirmar a causa raiz sem reproduzir**
o fluxo de retificação.

| Aspecto | Detalhe |
|---|---|
| Tela | `pje-web/src/main/webapp/TJPE/sanidade/painel.xhtml` (painel "Existe Processo na Base Criminal") |
| Action | `SanidadeAction.executarExisteProcessoBaseCriminal()` |
| Home | `SanidadeHome.testarExisteProcessoBaseCriminal(numeroProcesso)` |
| Chamada REST | `ProcessoCriminalRestClient.getResourceByProcesso(numeroProcesso)` |

**Importante:** a sanidade executa **apenas o GET** (passando o **NPU** no path),
exatamente o mesmo `GET /criminal/api/v2/processos/numero/<NPU>`. Ela usa
`numeroProcesso`, **nunca o `id`**, portanto **não monta** a URL
`/criminal/processos/null/informacoes-criminais`. A URL com `null` só é produzida
pelo POST da retificação (`inserirInformacoesCriminaisAoProcessoCriminal`), que a
sanidade **não** aciona.

### Desfechos possíveis na sanidade (com o NPU `00010682620138171280`)

| Resultado exibido | Interpretação |
|---|---|
| `Processo encontrado - id:null - nrProcesso:...` | **Confirma o bug**: Criminal retorna DTO não-nulo com `id` nulo → é o que depois faz o POST virar `.../null/...` e dar 400 |
| `Processo Não encontrado` | GET devolveu DTO nulo → na retificação `existeNuvem` iria para `false` e o fluxo criaria o registro (`createResource`) |
| Erro / stacktrace | GET retornou status de erro (404/500) e lançou exceção |

Pelo observado no Swagger (id vindo `null`), o resultado esperado era o **primeiro
caso**, provando no próprio ambiente que o problema está no retorno do microserviço
Criminal.

### Teste direto no Swagger / gateway

```
GET https://gateway.stg.cloud.pje.jus.br/criminal/api/v2/processos/numero/00010682620138171280
```

- Antes da correção: resposta trazia `id: null`.
- Após a correção (do lado do Criminal): deve trazer o `id` preenchido.

---

## Solução

**Correção do lado do microserviço Criminal (PJe 2.0)** — fora do repositório do
tribunal. O serviço deve garantir que a consulta por número do processo
(`/processos/numero/<NPU>`) retorne o registro com o `id` corretamente preenchido
(ou não retorne um registro inconsistente sem `id`). Acredita-se que isso foi feito.

### Observação sobre blindagem no PJe (NÃO aplicada neste chamado)

Caso o sintoma reapareça e se queira blindar o PJe para não propagar o `null`
(defesa em profundidade), os pontos seriam:

1. `ProcessoCriminalRestClient.inserirInformacoesCriminaisAoProcessoCriminal`: barrar
   a chamada quando `processoCriminalDTO == null || processoCriminalDTO.getId() == null`,
   lançando mensagem clara em vez de deixar o `"null"` chegar ao serviço.
2. `ProcessoLocalFatoAction.create()`: tratar "DTO sem id" como "não existe na nuvem"
   (`existeNuvem = false`), fazendo o fluxo cair em `createResource` (que repopula o
   `id` corretamente).

Essas mudanças **não foram feitas**, pois a correção foi assumida pelo time do
Criminal. Ficam registradas apenas como alternativa de contingência.

---

## Arquivos de Referência

| Arquivo | Papel na análise |
|---|---|
| `pje-web/.../home/ProcessoLocalFatoAction.java` | `salvar()` (linha 221), `criarInformacaoCriminalNuvem()` (linha 324), `create()` (checagem `existeNuvem`) |
| `pje-web/.../webservice/client/criminal/ProcessoCriminalRestClient.java` | `getResourceByProcesso()` (GET por número), `inserirInformacoesCriminaisAoProcessoCriminal()` (POST, linha 137 - monta URL com o `id`) |
| `pje-comum/.../dto/ProcessoCriminalDTO.java` | Campo `id` (PK no Criminal) e `nrProcesso` (NPU) |
| `pje-web/.../criminal/error/PjeErrorDetail.java` | Monta a mensagem `Erro:... Mensagem:... Status:...` a partir da resposta do Criminal |
| `pje-web/.../webservice/client/BaseRestClient.java` | Base REST (createResource/updateResource/getResourceById) |
| `pje-web/.../webapp/TJPE/sanidade/painel.xhtml` | Painel "Existe Processo na Base Criminal" (diagnóstico) |
| `pje-web/.../tjpe/pje/sanidade/SanidadeAction.java` | `executarExisteProcessoBaseCriminal()` |
| `pje-web/.../tjpe/pje/sanidade/SanidadeHome.java` | `testarExisteProcessoBaseCriminal()` → chama o GET por número |
