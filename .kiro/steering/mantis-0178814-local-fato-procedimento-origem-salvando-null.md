---
inclusion: manual
---
# Mantis 0178814 - Telas "Local do Fato" e "Procedimento de Origem" salvando NULL quando não há comunicação com o CNJ (serviço Criminal)

## Mantis

**0178814** - Tela "LOCAL DO FATO e PROCEDIMENTO DE ORIGEM" salvando Null quando não há
comunicação com o CNJ.

---

## Reclamação (objetivo do usuário)

Não permitir que as telas **"Local do Fato"** e **"Procedimento de Origem"** (na
Retificação de Autuação de processo criminal) sejam preenchidas e salvas quando os dados
oriundos do **serviço do Criminal (PJe 2.0 / CNJ)** **não forem carregados**.

Quando isso ocorre, os dados persistidos na coluna
`client.tb_processo_rascunho.json_processo_criminal` ficam com **todos os campos NULL**,
gerando novos erros no PJe (inclusive o NPE de desmembramento tratado no mantis 0177600).

### Cenário de erro

1. Acessar os autos do processo → **Retificação de Autuação**.
2. As abas **"Local do Fato"** e **"Procedimento de Origem"** já tiveram seus dados
   cadastrados no ato do protocolamento (são pré-requisito para protocolar processo
   criminal).
3. Na aba **"Local do Fato"**, o PJe tenta se comunicar com o serviço do Criminal, mas os
   dados **não são recuperados** (aparece uma mensagem de **Alerta na tela do PJe**).
   Mesmo assim, o servidor preenche a aba e salva → os dados são persistidos no rascunho
   (`json_processo_criminal`) como **NULL**, sobrescrevendo o que havia sido preenchido no
   protocolamento.
4. **Segundo cenário**: o servidor tenta salvar mais de uma vez. Após o rascunho já estar
   NULL no banco, a tela estoura **NullPointerException**.

---

## Causa Raiz

Arquivo: `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoLocalFatoAction.java`

No `create()` da aba Local do Fato, no ramo de **retificação** (`isRetificacao()`), o PJe
chama `ProcessoCriminalRestClient.getResourceByProcesso(numeroProcesso)` para carregar os
dados do Criminal. Há três desfechos:

| Desfecho de `getResourceByProcesso` | `existeNuvem` | Fluxo de salvamento |
|---|---|---|
| **Sucesso com dados** | `true` | `updateResource` (correto) |
| **Sucesso sem registro** (retorna `null`) | `false` | `createResource` (correto) |
| **Falha de comunicação** (lança `PJeException`/`Exception`) | permanece `true` (default) | `updateResource` com DTO **vazio** → grava rascunho NULL |

No terceiro caso (o do chamado):

```java
}catch (PJeException pje) {
    FacesMessages.instance().add(Severity.ERROR, pje.getCode());   // exibe o Alerta
    log.error(...);
}catch (Exception e) {
    FacesMessages.instance().add(Severity.ERROR, "Ocorreu um erro: " + e.getLocalizedMessage());
    log.error(...);
}
```

O `catch` apenas exibia o alerta, mas:
- a flag `existeNuvem` **permanecia `true`** (valor default do campo);
- o `processoCriminalDTO` permanecia o `new ProcessoCriminalDTO()` vazio.

Ao salvar, com `existeNuvem == true`, caía no ramo `updateResource(...)` e **gravava no
rascunho um DTO essencialmente vazio** → `json_processo_criminal` com campos NULL. Como o
bean é `@Scope(CONVERSATION)`, o estado persistia na conversa, permitindo salvamentos
repetidos (segundo cenário).

---

## Solução

Bloqueio no **servidor** (independente do estado da UI), com feedback visual na tela.
A validação server-side é a garantia real; a desabilitação do botão é apenas conveniência.

### 1. `ProcessoLocalFatoAction.java` — flag de falha + bloqueio no salvar

| Alteração | Detalhe |
|---|---|
| Novo campo | `private boolean falhaComunicacaoCriminal = false;` |
| Reset | `falhaComunicacaoCriminal = false;` no início do ramo de retificação do `create()` (reentrada limpa) |
| Marcação da falha | `falhaComunicacaoCriminal = true;` nos **dois** `catch` do `create()` (`PJeException` e `Exception`), que são justamente onde o "Alerta na tela" é exibido |
| Bloqueio | Guarda no início de `salvar()`: se `isRetificacao() && falhaComunicacaoCriminal`, limpa mensagens, exibe erro e `return` **sem persistir** |
| Getter/setter | `isFalhaComunicacaoCriminal()` / `setFalhaComunicacaoCriminal(...)` (usados pelo XHTML) |

```java
public void salvar() throws ClientErrorException, PJeException {
    if (isRetificacao() && falhaComunicacaoCriminal) {
        FacesMessages.instance().clear();
        FacesMessages.instance().add(Severity.ERROR,
                "Não foi possível recuperar os dados do Local do Fato junto ao serviço do Criminal. "
                + "Por isso, não é possível salvar a aba neste momento, para evitar gravação de dados inconsistentes. "
                + "Tente novamente mais tarde. Caso o problema persista, contate o administrador do sistema.");
        return;
    }
    if (beforePersistOrUpdate()) {
        ...
    }
}
```

Como o escopo é `CONVERSATION`, a flag permanece `true` durante toda a conversa enquanto
a carga do Criminal tiver falhado — cobrindo também o **segundo cenário** (salvar várias
vezes).

### 2. `abaProcessoLocalFato.xhtml` — aviso + botão desabilitado

Arquivo: `pje-web/src/main/webapp/Processo/CadastroProcessoLocalFato/abaProcessoLocalFato.xhtml`

- Bloco de aviso (`text-danger`) renderizado quando `falhaComunicacaoCriminal` é `true`.
- Botão **"Salvar"** com `disabled="#{processoLocalFatoAction.falhaComunicacaoCriminal}"`.

```xml
<s:div styleClass="col-sm-12"
    rendered="#{processoLocalFatoAction.falhaComunicacaoCriminal}">
    <h:outputText styleClass="text-danger"
        value="Não foi possível recuperar os dados do Local do Fato junto ao serviço do Criminal. O salvamento está bloqueado para evitar gravação de dados inconsistentes. Tente novamente mais tarde." />
</s:div>
<s:div styleClass="col-sm-10">
    <a:commandButton value="Salvar" styleClass="btn btn-primary"
        id="botaoSalvarProcesso" onclick="showLoading()"
        oncomplete="hideLoading()" reRender="formLocal"
        disabled="#{processoLocalFatoAction.falhaComunicacaoCriminal}"
        action="#{processoLocalFatoAction.salvar}" limitToList="true" />
    ...
</s:div>
```

### 3. Validação na origem (reaproveitada do mantis 0177600)

`ProcessoRascunhoManager.recuperarRascunhoProcessoCriminal` continua **lançando**
`PJeBusinessException` quando o rascunho existe mas está vazio
(`isRascunhoCriminalVazio == true`). Essa validação:
- **bloqueia o desmembramento** (fluxo onde o rascunho vazio quebra — mantis 0177600);
- nas telas de **retificação** (Local do Fato e Procedimento de Origem), é
  **intencionalmente capturada** pelo chamador, que segue com `new ProcessoCriminalDTO()`
  para permitir ao usuário **preencher** a aba (estado legítimo de aba ainda não
  preenchida).

```java
public ProcessoCriminalDTO recuperarRascunhoProcessoCriminal(ProcessoTrf processoTrf) throws PJeBusinessException {
    ProcessoRascunho processoRascunho = processoRascunhoDAO.findByProcessoTrf(processoTrf);
    if (processoRascunho == null) {
        return null;
    }
    ProcessoCriminalDTO processoCriminalDTO = processoRascunho.getJsonProcessoCriminal();
    if (isRascunhoCriminalVazio(processoCriminalDTO)) {
        throw new PJeBusinessException("Não foi possível recuperar o rascunho do processo criminal, "
            + "atualize o Local do Fato, em Retificação de atuação, possível problema de "
            + "comunicação com o serviço criminal! Caso continue o problema, favor entrar "
            + "em contato com o administrador do sistema");
    }
    return processoCriminalDTO;
}
```

> **Importante (distinção que gerou confusão no diagnóstico):** quando o rascunho está
> vazio, a `PJeBusinessException` **É lançada** corretamente pelo manager. O motivo de ela
> **não aparecer** para o usuário nas telas de retificação é que os chamadores a
> **capturam e engolem** de propósito (`catch { processoCriminalDTO = null; }`), para
> deixar o usuário preencher a aba. Esse é o comportamento desejado. Quem efetivamente
> **impede o salvamento com dados inconsistentes** nas telas de retificação é o bloqueio
> por `falhaComunicacaoCriminal` (itens 1 e 2), e **não** essa exceção.

#### `isRascunhoCriminalVazio` — condição de "vazio"

```java
private boolean isRascunhoCriminalVazio(ProcessoCriminalDTO dto) {
    if (dto == null) {
        return false;
    }
    return dto.getId() == null
        && dto.getNrProcesso() == null
        && dto.getDtLocalFato() == null
        && dto.getDsLocalFato() == null
        && dto.getDsLongitude() == null
        && dto.getDsLatitude() == null
        && dto.getCep() == null
        && dto.getMunicipio() == null
        && dto.getNmBairro() == null
        && dto.getNmLogradouro() == null
        && dto.getNmNumero() == null
        && dto.getComplemento() == null
        && dto.getPjeOrigem() == null
        && dto.getTipoProcesso() == null
        && dto.getProcessoProcedimentoOrigemList() == null;
}
```

> Observação verificada em debug: no cenário real do rascunho NULL, `dto.getMunicipio()`
> chega **`null`** (a desserialização do JSON vazio não mantém o `new MunicipioDTO()`
> inicial). Portanto a comparação `dto.getMunicipio() == null` está correta e a cadeia
> `&&` avalia `true` como esperado. (Chegou-se a cogitar um auxiliar `isMunicipioVazio`
> partindo da hipótese de que o objeto nunca seria `null`; o debug mostrou que a hipótese
> era falsa e a ideia foi **descartada** — a comparação simples foi mantida.)

---

## Chamadores de `recuperarRascunhoProcessoCriminal` (3 pontos) — tratamento

Para que a validação na origem **não impeça o usuário de corrigir** a aba, cada chamada
nas telas de retificação é envolvida em `try/catch` que, ao capturar a exceção, segue com
`new ProcessoCriminalDTO()`:

| Arquivo | Método(s) | Exceção capturada |
|---|---|---|
| `ProcessoLocalFatoAction.java` | `create()` — ramo retificação (`processoRascunho != null`) **e** ramo `else` (não retificação) | `PJeBusinessException` (+ `log.warn`) |
| `ProcessoProcedimentoOrigemAction.java` | `create()` — ramo retificação **e** `recuperarDadosRascunhoProcessoCriminal()` | `PJeException` (superclasse) |

```java
try {
    processoCriminalDTO = processoRascunhoManager.recuperarRascunhoProcessoCriminal(getProcessoTrf());
} catch (PJeBusinessException e) {   // em ProcessoProcedimentoOrigemAction captura-se PJeException
    // Rascunho criminal vazio/incompleto: permite ao usuario preencher a aba.
    processoCriminalDTO = null;
}
if (processoCriminalDTO == null) {
    processoCriminalDTO = new ProcessoCriminalDTO();
}
```

---

## Fluxo Resultante (Local do Fato, retificação)

```
create() [retificacao]
   falhaComunicacaoCriminal = false
   getResourceByProcesso(NPU)
      ├── sucesso c/ dados  -> existeNuvem=true  -> (salvar: updateResource)   OK
      ├── retorna null      -> existeNuvem=false -> (salvar: createResource)   OK
      └── lanca excecao     -> catch:
                                 falhaComunicacaoCriminal = true
                                 exibe Alerta na tela
                                 botao "Salvar" fica DISABLED (xhtml)
   usuario tenta salvar()
      └── isRetificacao() && falhaComunicacaoCriminal == true
             -> exibe mensagem de bloqueio
             -> return (NAO persiste)   <-- impede rascunho NULL
```

---

## Como Diagnosticar / Confirmar

### Verificar o rascunho do processo no banco

```sql
SELECT id_processo_rascunho, id_processo_trf, json_processo_criminal
FROM client.tb_processo_rascunho
WHERE id_processo_trf = (
    SELECT id_processo FROM core.tb_processo WHERE nr_processo = :npu
);
```

- Sintoma do bug: `json_processo_criminal` gravado **NULL**/vazio após o usuário salvar a
  aba com o serviço do Criminal fora do ar.

### Confirmar que o processo existe/retorna no Criminal (SANIDADE)

Tela `TJPE/sanidade/painel.seam`, verificação **"Existe Processo na Base Criminal"**,
passando o NPU. Se o Criminal responde corretamente, o defeito estava no **rascunho
local**; se o Criminal falha/instável, é o cenário que o bloqueio agora cobre.

---

## Teste

1. Simular indisponibilidade do serviço do Criminal (ou usar processo cujo
   `getResourceByProcesso` falhe).
2. Abrir **Retificação de Autuação** → aba **Local do Fato**.
   - Esperado: aparece o Alerta de falha; o botão **"Salvar"** fica **desabilitado**; a
     mensagem de bloqueio é exibida se o salvamento for forçado (ex.: via submit).
   - O rascunho **não** é gravado como NULL.
3. Tentar salvar múltiplas vezes na mesma conversa: permanece bloqueado (flag persiste no
   escopo CONVERSATION).
4. Com o serviço do Criminal **disponível**: a aba carrega os dados, o botão fica
   habilitado e o salvamento funciona normalmente (ramos `updateResource`/`createResource`
   inalterados).
5. Regressão: processo **não criminal** e aba **Procedimento de Origem** continuam
   permitindo preencher quando o rascunho está legitimamente vazio (catch que engole a
   `PJeException` preservado).

---

## Arquivos Alterados

| Arquivo | Mudança |
|---|---|
| `pje-web/.../home/ProcessoLocalFatoAction.java` | Flag `falhaComunicacaoCriminal` (reset no `create`, marcação nos 2 `catch`), bloqueio no `salvar()`, getter/setter; try/catch do mantis 0177600 nos 2 pontos de `recuperarRascunhoProcessoCriminal` |
| `pje-web/.../webapp/Processo/CadastroProcessoLocalFato/abaProcessoLocalFato.xhtml` | Aviso `text-danger` + botão "Salvar" `disabled` quando `falhaComunicacaoCriminal` |
| `pje-web/.../home/ProcessoProcedimentoOrigemAction.java` | try/catch em volta de `recuperarRascunhoProcessoCriminal` em `create()` e `recuperarDadosRascunhoProcessoCriminal()` (captura `PJeException`, segue com DTO novo) |
| `pje-web/.../manager/ProcessoRascunhoManager.java` | `recuperarRascunhoProcessoCriminal` lança `PJeBusinessException` para rascunho vazio; auxiliar `isRascunhoCriminalVazio` |

---

## Observações de Processo

- Encoding dos `.java`/`.xhtml` do PJe é **ISO-8859-1** com quebras **CRLF**. As edições
  foram feitas via programa Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando
  **0** sequências de corrupção (`EF BF BD`), acentos íntegros e chaves/parênteses
  balanceados — conforme `editar-arquivos-iso8859.md` e `git-regras.md`.
- **Build não validado via Maven neste ambiente**: o `pje-web/pom.xml` possui um problema
  **pré-existente e não relacionado** (`spring-boot-starter-actuator` sem `<version>`,
  linha 15) que impede o Maven de ler o POM. Recomenda-se resolver essa pendência e rodar
  `mvn -o -q -DskipTests compile -pl pje-web -am` (com o settings do ambiente) antes do
  deploy. A verificação feita aqui foi estática (balanceamento de chaves/parênteses,
  símbolos/imports já existentes, encoding).
- Nenhum commit/push foi realizado — as alterações ficaram no working tree para revisão e
  commit manual pelo desenvolvedor.

---

## Relação com Outros Mantis

- **`mantis-0177600-desmembramento-rascunho-criminal-null.md`**: trata o **sintoma** do
  rascunho NULL — o NPE no **desmembramento** ao acessar
  `getProcessoProcedimentoOrigemList()`. A validação na origem
  (`recuperarRascunhoProcessoCriminal` lançando `PJeBusinessException`) nasceu lá. **Este
  mantis (0178814) ataca a causa**: impedir que o rascunho seja **gravado NULL** quando o
  serviço do Criminal está indisponível, bloqueando o salvamento das abas Local do Fato e
  Procedimento de Origem na retificação.
- **`mantis-0178476-desmembramento-id-criminal-null.md`**: cenário correlato em que o
  **retorno do microserviço Criminal** vinha com `id` nulo (defeito do lado do Criminal) —
  origem e correção distintas.
