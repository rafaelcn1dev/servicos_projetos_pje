---
inclusion: manual
---
# Mantis 0178928 - Melhoria no código do MNI: filtro de situação em `consultarAvisosPendentes` por sigla no `idConsultante`

## Mantis

**0178928** - Melhoria no código do Modelo Nacional de Interoperabilidade (MNI).

---

## Objetivo

Permitir que a operação SOAP **`consultarAvisosPendentes`** (MNI v2.2.2) filtre os
expedientes retornados por **tipo de situação**, de acordo com uma **sigla** embutida no
campo `idConsultante` da requisição. Antes, a consulta sempre usava um único tipo de
situação fixo (`PENDENTES_CIENCIA`); agora o consultante pode escolher entre três
comportamentos via sigla.

Serviço afetado:
`http://<host>:8080/pje/intercomunicacao` → operação `consultarAvisosPendentes`.

---

## O que mudou

### 1. Novo valor no enum `TipoSituacaoExpedienteEnum`

Arquivo: `pje-comum/src/main/java/br/jus/pje/nucleo/enums/TipoSituacaoExpedienteEnum.java`

Acrescentado o valor `PENDENTES_RESPOSTA`:

```java
RESPONDIDOS("Respondidos nos últimos 10 dias"),
PENDENTES_RESPOSTA("Pendentes de resposta");   // <-- novo
```

Lista completa do enum após a mudança:

| Valor | Label |
|---|---|
| `PENDENTES_CIENCIA_RESPOSTA` | Pendentes de ciência ou de resposta |
| `PENDENTES_CIENCIA` | Apenas pendentes de ciência |
| `CIENCIA_DESTINATARIO` | Ciência dada pelo destinatário direto ou indireto - pendente de resposta |
| `CIENCIA_JUDICIARIO` | Ciência dada pelo Judiciário - pendente de resposta |
| `PRAZO` | Cujo prazo findou nos últimos 10 dias - sem resposta |
| `SEM_PRAZO` | Sem prazo |
| `RESPONDIDOS` | Respondidos nos últimos 10 dias |
| `PENDENTES_RESPOSTA` (novo) | Pendentes de resposta |

### 2. Novo método `retornaTipoSituacaoExpedienteEnum` e uso em `consultarAvisosPendentes`

Arquivo: `pje-web/src/main/java/br/jus/cnj/pje/intercomunicacao/v222/servico/IntercomunicacaoService.java`

Antes, `consultarAvisosPendentes` chamava `consultarExpedientes(...)` fixando
`TipoSituacaoExpedienteEnum.PENDENTES_CIENCIA`. Agora ele deriva o tipo de situação a
partir do `idConsultante`:

```java
// consultarAvisosPendentes(...)
TipoSituacaoExpedienteEnum tipoSituacaoExpedienteEnum =
        retornaTipoSituacaoExpedienteEnum(parametro.getIdConsultante());

expedientes = consultarExpedientes(
        dataInicio,
        dataFim,
        parametro.getIdRepresentado(),
        null,
        null,
        tipoSituacaoExpedienteEnum);   // <-- antes era PENDENTES_CIENCIA fixo
```

Novo método auxiliar:

```java
public TipoSituacaoExpedienteEnum retornaTipoSituacaoExpedienteEnum(String valor) {
    String tipoPendencia = ArrayUtil.get(valor, "/", 1);

    TipoSituacaoExpedienteEnum tipoSituacaoExpedienteEnum = null;
    if (StringUtil.isNotEmpty(tipoPendencia)) {
        if (tipoPendencia.equals("AM")) {
            tipoSituacaoExpedienteEnum = TipoSituacaoExpedienteEnum.PENDENTES_CIENCIA_RESPOSTA;
        } else if (tipoPendencia.equals("PC")) {
            tipoSituacaoExpedienteEnum = TipoSituacaoExpedienteEnum.PENDENTES_CIENCIA;
        } else if (tipoPendencia.equals("PR")) {
            tipoSituacaoExpedienteEnum = TipoSituacaoExpedienteEnum.PENDENTES_RESPOSTA;
        }
    } else {
        tipoSituacaoExpedienteEnum = TipoSituacaoExpedienteEnum.PENDENTES_CIENCIA;
    }

    if (tipoSituacaoExpedienteEnum == null) {
        throw new NegocioException(String.format(
            "TipoSituacaoExpediente não cadastrada para a sigla informada: %s.", tipoPendencia));
    }

    return tipoSituacaoExpedienteEnum;
}
```

Também foi adicionado o import `br.jus.pje.nucleo.util.ArrayUtil`.

### Mapeamento sigla → tipo de situação

| Sigla no `idConsultante` | TipoSituacaoExpedienteEnum | Significado |
|---|---|---|
| `AM` | `PENDENTES_CIENCIA_RESPOSTA` | Pendentes de ciência **ou** de resposta (pendentes de manifestação) |
| `PC` | `PENDENTES_CIENCIA` | Apenas pendentes de ciência |
| `PR` | `PENDENTES_RESPOSTA` | Pendentes de resposta |
| (vazio / sem sigla) | `PENDENTES_CIENCIA` | Comportamento padrão (fallback) |
| qualquer outro valor não vazio | — | Lança `NegocioException` ("sigla não cadastrada") |

---

## Como a sigla é extraída do `idConsultante` (ponto crítico)

> Desatualizado: o código atual lê a sigla no campo 3 (`ArrayUtil.get(valor, "/", 3)`), formato `cnpj/idLocalizacao//SIGLA`. Ver "Atualização (09/12/2026)" no fim do arquivo.

O método usa `ArrayUtil.get(valor, "/", 1)`, que faz `valor.split("/")` e retorna o
**índice 1** (o **segundo** token). Comportamento de `ArrayUtil.get`
(`pje-comum/.../util/ArrayUtil.java`):

- Se `string` ou `separador` vierem vazios/nulos, retorna a própria string de entrada
  **sem fazer split**.
- Se o índice existir, retorna `array[indice]`.
- Se o índice estiver além do tamanho do array, retorna `null`.
- `String.split("/")` do Java descarta os tokens vazios **no final** da string.

**Consequência importante para o formato do `idConsultante`:** a sigla
(`AM`/`PC`/`PR`) precisa ser o **segundo token** separado por `/`. Ou seja, o formato
esperado é algo como:

```
<identificador>/<SIGLA>
```

Exemplo que funciona (seleciona PENDENTES_RESPOSTA):

```
24417065000103/PR
```

### Atenção: o formato de exemplo `CNPJ/registro//UF` NÃO é compatível

O exemplo clássico de `idConsultante` usado em outras operações é
`24417065000103/1930512//PR` (CNPJ/registro//UF). Fazendo `split("/")` nesse valor:

| Índice | Token |
|---|---|
| 0 | `24417065000103` (CNPJ) |
| 1 | `1930512` (registro) |
| 2 | `` (vazio, entre as duas barras) |
| 3 | `PR` (UF) |

Como o método lê o **índice 1**, ele obteria `1930512` — que **não** é `AM`/`PC`/`PR` —
e o código lançaria `NegocioException("TipoSituacaoExpediente não cadastrada para a sigla
informada: 1930512.")`.

Portanto, para usar a seleção por sigla desta melhoria, o `idConsultante` deve ter a
sigla no **segundo** campo (`<id>/PR`), e **não** no formato `CNPJ/registro//UF`.

> Observação sobre a colisão de letras "PR": no formato antigo `...//PR`, `PR` é a UF
> (Paraná) no índice 3. No esquema desta melhoria, `PR` é a sigla de tipo de pendência
> (PENDENTES_RESPOSTA) no índice 1. São conceitos diferentes que coincidentemente usam as
> mesmas letras — não confundir.

---

## Como a situação vira filtro de expedientes

`consultarExpedientes(...)` coloca o enum em `PesquisaExpedientesVO.tipoSituacaoExpediente`
e chama `ProcessoParteExpedienteManager.getExpedientes(...)`, que delega para o DAO. O DAO
monta o WHERE em
`ProcessoParteExpedienteDAO.limitarExpedientesPorSituacao(TipoSituacaoExpedienteEnum)`
(alias `ppe` = `tb_proc_parte_expediente`):

| Enum | Filtro SQL (resumo) |
|---|---|
| `PENDENTES_CIENCIA` | `in_fechado=false AND dt_ciencia_parte IS NULL AND (in_tipo_prazo='S' OR dt_prazo_legal_parte >= CURRENT_TIMESTAMP)` |
| `CIENCIA_DESTINATARIO` | `in_fechado=false AND dt_prazo_legal_parte>=now AND dt_ciencia_parte IS NOT NULL AND in_ciencia_sistema=false` |
| `CIENCIA_JUDICIARIO` | igual ao anterior, mas `in_ciencia_sistema=true` |
| `PRAZO` | `in_fechado=true AND in_tipo_prazo!='S' AND id_resposta IS NULL AND dt_prazo_legal_parte BETWEEN (hoje-10d) AND now` |
| `SEM_PRAZO` | `in_fechado=false AND in_tipo_prazo='S' AND dt_ciencia_parte IS NOT NULL` |
| `RESPONDIDOS` | `in_fechado=true AND id_resposta IS NOT NULL AND EXISTS(resposta registrada nos últimos 10 dias)` |
| `PENDENTES_CIENCIA_RESPOSTA` / default | `in_fechado=false AND (dt_ciencia_parte IS NULL OR id_resposta IS NULL) AND (in_tipo_prazo='S' OR dt_prazo_legal_parte >= CURRENT_TIMESTAMP)` |

### Limitação conhecida: `PENDENTES_RESPOSTA` ainda não tem filtro próprio

> Desatualizado: ver a seção "Atualização (09/12/2026)" no fim do arquivo. No DAO, `PENDENTES_RESPOSTA` já tem `case`, mas `AM` passou a usar o mesmo filtro de `PR`.

**O novo valor `PENDENTES_RESPOSTA` não possui `case` dedicado** nem em
`ProcessoParteExpedienteDAO.limitarExpedientesPorSituacao` (builder SQL usado por esta
consulta MNI) nem em `ProcessoParteExpedienteManager.limitarExpedientesPorSituacao`
(builder por Criteria, usado por `listExpedientes`). Em ambos ele cai no **`default`**, que
produz exatamente o mesmo filtro de `PENDENTES_CIENCIA_RESPOSTA`.

Ou seja, hoje a sigla `PR` (PENDENTES_RESPOSTA) e a sigla `AM` (PENDENTES_CIENCIA_RESPOSTA)
retornam **o mesmo conjunto** de expedientes. Para que `PR` realmente filtre apenas
"pendentes de resposta" (ex.: `in_fechado=false AND dt_ciencia_parte IS NOT NULL AND
id_resposta IS NULL AND dentro do prazo`), é necessário adicionar um `case PENDENTES_RESPOSTA`
nos dois builders com o SQL/Criteria específico. **Esse `case` não faz parte desta
alteração** e fica como pendência caso o comportamento distinto seja requerido.

---

## Exemplo de requisição SOAP

Para selecionar PENDENTES_RESPOSTA (`PR`), o `idConsultante` precisa ter a sigla no
segundo campo:

```xml
<soapenv:Envelope
    xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:ser="http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/"
    xmlns:tip="http://www.cnj.jus.br/tipos-servico-intercomunicacao-2.2.2">
   <soapenv:Header/>
   <soapenv:Body>
      <ser:consultarAvisosPendentes>
         <tip:idConsultante>24417065000103/PR</tip:idConsultante>
         <tip:senhaConsultante>123</tip:senhaConsultante>
         <tip:dataReferencia>20260726000000</tip:dataReferencia>
      </ser:consultarAvisosPendentes>
   </soapenv:Body>
</soapenv:Envelope>
```

- `.../PC` → apenas pendentes de ciência
- `.../AM` → pendentes de ciência ou de resposta
- `.../PR` → pendentes de resposta (hoje equivalente a `AM`, ver limitação acima)
- sem segundo token → fallback para `PENDENTES_CIENCIA`

---

## Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `pje-comum/.../nucleo/enums/TipoSituacaoExpedienteEnum.java` | Novo valor `PENDENTES_RESPOSTA("Pendentes de resposta")` |
| `pje-web/.../intercomunicacao/v222/servico/IntercomunicacaoService.java` | Novo método `retornaTipoSituacaoExpedienteEnum`; `consultarAvisosPendentes` passou a usar o tipo derivado do `idConsultante` em vez do fixo `PENDENTES_CIENCIA`; import de `ArrayUtil` |

### Arquivos de referência (não alterados, mas relevantes ao fluxo)

| Arquivo | Papel |
|---|---|
| `pje-comum/.../nucleo/util/ArrayUtil.java` | `get(String, String, int)` — split + índice (índice 1 = segundo token) |
| `pje-web/.../business/dao/ProcessoParteExpedienteDAO.java` | `limitarExpedientesPorSituacao` — SQL por tipo de situação; `PENDENTES_RESPOSTA` cai no default |
| `pje-web/.../nucleo/manager/ProcessoParteExpedienteManager.java` | `getExpedientes`/`limitarExpedientesPorSituacao` (Criteria) — `PENDENTES_RESPOSTA` também cai no default |

---

## ALERTA CRÍTICO DE ENCODING (precisa ser corrigido antes do commit)

Durante a análise foi detectado que o arquivo
`pje-web/.../intercomunicacao/v222/servico/IntercomunicacaoService.java` no **working
tree** está com o **encoding corrompido**:

- A versão em **HEAD** tem **0** bytes de corrupção.
- A versão atual no working tree tem **833 ocorrências** do byte `EF BF BD` (caractere de
  substituição UTF-8), espalhadas por todo o arquivo.

Isso indica que o arquivo — que é **ISO-8859-1** (regra `editar-arquivos-iso8859` /
`git-regras`) — foi salvo como UTF-8, corrompendo **todos os acentos do arquivo inteiro**
(comentários, mensagens, javadoc). Por isso o `git diff` mostra ~683 linhas alteradas,
sendo a imensa maioria **ruído de encoding**, e não a mudança funcional (que é pequena:
1 novo método + 1 ajuste de chamada + 1 import).

O arquivo do enum (`TipoSituacaoExpedienteEnum.java`) está **íntegro** (ISO-8859-1
correto, 0 corrupção) — apenas o `IntercomunicacaoService.java` foi afetado.

### Como corrigir

1. Reverter o `IntercomunicacaoService.java` para o HEAD:
   `git checkout HEAD -- pje-web/src/main/java/br/jus/cnj/pje/intercomunicacao/v222/servico/IntercomunicacaoService.java`
2. Reaplicar **apenas** a mudança funcional (import do `ArrayUtil`, o método
   `retornaTipoSituacaoExpedienteEnum` e a troca do parâmetro em `consultarAvisosPendentes`)
   via programa Java auxiliar com `Charset.forName("ISO-8859-1")`, conforme
   `editar-arquivos-iso8859.md`.
3. Validar: contar ocorrências de `EF BF BD` no arquivo (deve ser **0**) e conferir que o
   `git diff` contém só as linhas realmente relacionadas à melhoria.

Sem essa correção, o build/exibição quebra os acentos e o diff fica impossível de revisar.

---

## Teste

1. Rebuild do `pje-web` (após corrigir o encoding) e redeploy.
2. Chamar `consultarAvisosPendentes` com `idConsultante` terminando em `/PC`, `/AM` e `/PR`
   e conferir que a lista de avisos muda conforme o filtro (lembrando que, hoje, `PR` e `AM`
   retornam o mesmo conjunto — ver limitação).
3. Chamar com `idConsultante` sem segundo token → deve usar `PENDENTES_CIENCIA` (fallback).
4. Chamar com `idConsultante` cujo segundo token não seja `AM`/`PC`/`PR` (ex.:
   `.../XYZ`) → deve retornar `NegocioException` com a mensagem
   "TipoSituacaoExpediente não cadastrada para a sigla informada: XYZ.".

---

## Observações de processo

- Nenhum commit/push foi realizado — as alterações estão no working tree para revisão e
  commit manual pelo desenvolvedor (regra `git-regras`).
- Antes do commit, resolver o problema de encoding descrito acima no
  `IntercomunicacaoService.java`.

---

## Validação em ambiente (24/11/2026) — Achados e Pendências

Origem: e-mail da Defensoria (Ricardo Melo, 07/05/2026) sobre o retorno
"Não foi possível recuperar o responsável pela Pessoa Jurídica" em
`consultarTeorComunicacao`, e teste da melhoria em `consultarAvisosPendentes`
(branch `2.11.1.0_TJPE_v11.1.0.37.14782_M178928`).

### 1. Validação do idConsultante `24417065000103`

| Item | Resultado (banco 1G) |
|---|---|
| Quem é | MINISTÉRIO PÚBLICO DO ESTADO DE PERNAMBUCO (`id_usuario` 61552), PJ ativa, órgão público |
| Não é a Defensoria | Defensoria PE = `02899512000167` (`id_usuario` 221816) |
| CPF do responsável (MPPE) | 591.151.904-63 → pessoa física 96088 encontrada |
| CPF do responsável (Defensoria) | 041.053.664-40 → pessoa física 237009 encontrada |

- A mensagem do e-mail vem de `AtoComunicacaoService.obterRepresentantePessoaJuridica`
  (`numeroCpfResponsavel` nulo ou `PessoaFisicaManager.findByCPF` sem resultado).
- `findByCPF` busca o CPF **mascarado** (`InscricaoMFUtil.mascararCpf`) em
  `tb_pess_doc_identificacao`. No 1G os dois responsáveis existem nesse formato.
- O erro da Defensoria não reproduz na base 1G consultada; deve ocorrer em outro
  ambiente (ex.: base 2G/produção). Pendente: repetir a consulta no 2G.
- Esse erro é de `consultarTeorComunicacao`; este mantis não altera esse fluxo.

### 2. Problema A — sigla colide com a localização (campo 1)

O login (`MNIUtil.obterLocalizacao`) interpreta o **campo 1** do `idConsultante`
como `idUsuarioLocalizacao` (`Integer.parseInt`). A melhoria lê a sigla também no
**campo 1** (`ArrayUtil.get(valor, "/", 1)`).

| idConsultante | Resultado |
|---|---|
| `cnpj/PR` | Falha no login (campo 1 não numérico): "Erro ao realizar login via MNI..." |
| `cnpj/1824291` | Login OK, mas a sigla lida é `1824291` → "sigla não cadastrada" |

### 3. Problema B — idConsultante é sobrescrito na autenticação

`IntercomunicacaoAbstract.consultarAvisosPendentes` chama `autenticar(parametro)`
antes do service. Em `autenticar`, `atribuirLogin(requisicao)` faz
`MNIUtil.atribuirLogin`, que regrava `idConsultante` com o login do usuário
logado (só o CNPJ). Quando o service lê `parametro.getIdConsultante()`, a sigla
já se perdeu e o fallback `PENDENTES_CIENCIA` é sempre aplicado.

Evidência: com `24417065000103/1824291//PR` o retorno foi sucesso com
"Consultados 0 de 0", e no método chegava apenas `24417065000103`.

### 4. Proposta de correção (NÃO aplicada, aguardando decisão)

1. Em `IntercomunicacaoAbstract.consultarAvisosPendentes`, capturar o
   `idConsultante` original **antes** de `autenticar(parametro)` e repassá-lo ao
   service (overload `consultarAvisosPendentes(parametro, idConsultanteOriginal)`;
   o método antigo delega ao novo).
2. Em `retornaTipoSituacaoExpedienteEnum`, ler a sigla no **campo 3**
   (`ArrayUtil.get(valor, "/", 3)`), seguindo o formato já usado pela Defensoria:

| Campo | Conteúdo |
|---|---|
| 0 | CNPJ/CPF |
| 1 | `idUsuarioLocalizacao` |
| 2 | vazio |
| 3 | sigla (`AM`, `PC`, `PR`) |

   Sem o campo 3, vale o fallback `PENDENTES_CIENCIA`.

Não guardar a sigla dentro de `autenticarPeloConsultanteEhSenha`: o método é
compartilhado por 5 operações, não é executado no login por certificado e o Impl
do CXF é singleton (campo de instância misturaria requisições).

Decisões pendentes: confirmar o campo 3; aplicar também na v223; criar `case
PENDENTES_RESPOSTA` real nos filtros (hoje `PR` = `AM`).

### 5. Roteiro de teste (após a correção)

Endpoint 1G: `http://localhost:8080/pje/intercomunicacao`. Criar a request dentro
da operação `consultarAvisosPendentes` (usar `SOAPAction` vazio; request criada na
operação errada gera "Expected ... consultarTeorComunicacao").

```xml
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ser="http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/" xmlns:tip="http://www.cnj.jus.br/tipos-servico-intercomunicacao-2.2.2">
  <soapenv:Header/>
  <soapenv:Body>
    <ser:consultarAvisosPendentes>
      <tip:idConsultante>24417065000103/1824291//PR</tip:idConsultante>
      <tip:senhaConsultante>SENHA_REAL</tip:senhaConsultante>
      <tip:dataReferencia>20260726000000</tip:dataReferencia>
    </ser:consultarAvisosPendentes>
  </soapenv:Body>
</soapenv:Envelope>
```

| idConsultante | Esperado |
|---|---|
| `cnpj/1824291//PC` | Apenas pendentes de ciência |
| `cnpj/1824291//AM` | Pendentes de ciência ou resposta |
| `cnpj/1824291//PR` | Pendentes de resposta (hoje igual a `AM`) |
| `cnpj/1824291` ou `cnpj` | Fallback `PENDENTES_CIENCIA` |
| `cnpj/1824291//XYZ` | Erro "sigla não cadastrada: XYZ" |

---

## Atualização (09/12/2026) - Estado do código e query de teste

Fonte: leitura do código na branch `2.11.1.0_TJPE_v11.1.0.37.14782_M178928`. A branch `2.11.1.0_TJPE_v11.1.0.154.18984` não contém essas alterações (sem `retornaTipoSituacaoExpedienteEnum` nem `PENDENTES_RESPOSTA`).

### Mudanças em relação ao texto acima

| Ponto | Estado atual |
|---|---|
| Posição da sigla | Campo 3: `ArrayUtil.get(valor, "/", 3)`. Formato `cnpj/idLocalizacao//SIGLA`. A proposta da seção 4 foi aplicada. |
| `idConsultante` original | Repassado ao service (`idConsultanteOriginal`), porque `MNIUtil.atribuirLogin` o sobrescreve na autenticação. |
| `ProcessoParteExpedienteDAO.limitarExpedientesPorSituacao` | `PENDENTES_CIENCIA_RESPOSTA` e `PENDENTES_RESPOSTA` compartilham o mesmo `case` e chamam `adicionarPendentesResposta`. O `default` usa `adicionarPendentesCienciaResposta`. |
| `ProcessoParteExpedienteManager.limitarExpedientesPorSituacao` (Criteria) | `PENDENTES_RESPOSTA` continua sem `case` e cai no `default`, que equivale a `PENDENTES_CIENCIA_RESPOSTA`. |

### Filtro SQL efetivo por sigla (caminho SQL do DAO, usado pelo MNI)

| Sigla | Filtro |
|---|---|
| `PC` | `in_fechado=false AND dt_ciencia_parte IS NULL AND (in_tipo_prazo='S' OR dt_prazo_legal_parte >= CURRENT_TIMESTAMP)` |
| `PR` | `in_fechado=false AND (dt_ciencia_parte IS NOT NULL AND id_resposta IS NULL) AND (in_tipo_prazo='S' OR dt_prazo_legal_parte >= CURRENT_TIMESTAMP)` |
| `AM` | Mesmo filtro de `PR` hoje. O filtro "ciência ou resposta" (`dt_ciencia_parte IS NULL OR id_resposta IS NULL`) só roda no `default`. |

Pendência: confirmar com o solicitante se `AM` deve trazer pendentes de ciência e de resposta. Se deve, separar o `case` de `PENDENTES_CIENCIA_RESPOSTA` para chamar `adicionarPendentesCienciaResposta`. Os dois builders (DAO e Manager) também divergem para `PR` e `AM`.

### Query de teste (para o suporte)

Lista expedientes abertos e dentro do prazo, com a indicação das siglas em que cada um entra. Não aplica as restrições de representação e visibilidade do consultante (`limitarRepresentacao` e `limitarVisibilidade`), então serve para checar massa de dados e não para reproduzir a consulta do serviço. Não foi executada em banco.

```sql
SELECT ppe.id_processo_parte_expediente,
       ptf.id_processo_trf,
       ppe.in_fechado,
       ppe.dt_ciencia_parte,
       ppe.id_resposta,
       ppe.in_tipo_prazo,
       ppe.dt_prazo_legal_parte,
       (ppe.dt_ciencia_parte IS NULL)                                AS entra_em_pc,
       (ppe.dt_ciencia_parte IS NOT NULL AND ppe.id_resposta IS NULL) AS entra_em_pr,
       (ppe.dt_ciencia_parte IS NOT NULL AND ppe.id_resposta IS NULL) AS entra_em_am
FROM tb_proc_parte_expediente ppe
JOIN tb_processo_trf ptf ON ptf.id_processo_trf = ppe.id_processo_trf
WHERE ptf.cd_processo_status = 'D'
  AND ppe.in_fechado = false
  AND (ppe.in_tipo_prazo = 'S' OR ppe.dt_prazo_legal_parte >= CURRENT_TIMESTAMP)
  AND (ppe.dt_ciencia_parte IS NULL OR ppe.id_resposta IS NULL)
ORDER BY ppe.id_processo_parte_expediente DESC
LIMIT 20;
```

Para testar os três cenários é preciso ter expedientes sem ciência (PC) e com ciência e sem resposta (PR e AM).
