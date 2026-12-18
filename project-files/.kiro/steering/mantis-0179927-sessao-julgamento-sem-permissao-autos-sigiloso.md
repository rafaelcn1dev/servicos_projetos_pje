---
inclusion: manual
---
# Mantis 0179927 - Sessão de Julgamento: "Sem permissão para acessar a página" ao abrir autos de processo sigiloso pautado

## Mantis

**0179927** - 113195297 - SUSIS-II - SESSÃO DE JULGAMENTO - SEM PERMISSÃO PARA ACESSAR A
PÁGINA - processo `0023061-94.2026.8.17.9000` (`id_processo_trf = 1045139`).

---

## Reclamação

Durante a sessão de julgamento, a magistrada **não conseguia abrir os autos digitais** de
um processo **sigiloso** que estava pautado na sessão que ela própria presidia. A tela
exibia erro de autorização ("sem permissão para acessar a página").

- **Login:** 22393374434 (DAISY MARIA DE ANDRADE COSTA PEREIRA, `id_pessoa = 313555`)
- **Perfil:** 3ª Câmara Criminal - Recife / 3ª Câmara Criminal - 2º Gabinete /
  Desa. Daisy Maria de Andrade Costa Pereira (3CCRIM) (Titular) / Magistrado
- **Ambiente:** 2G (`:8081/pje`)
- **URL:** `/pje/Processo/ConsultaProcesso/Detalhe/listAutosDigitais.seam`
- **Parâmetros:** `idProcesso=1045139  idSessao=15169  ca=05aa77b9...`

### Erro no log

```
org.jboss.seam.security.AuthorizationException: Authorization check failed for expression
    [#{processoTrfHome.beforeCheckVisibilidadeProcesso()}]
    at org.jboss.seam.security.Identity.checkRestriction(Identity.java:222)
    at br.jus.cnj.pje.nucleo.identity.PjeIdentity.checkRestriction(PjeIdentity.java:87)
    at org.jboss.seam.navigation.Page.checkPermission(Page.java:263)
    ...
```

---

## Causa Raiz

A página `listAutosDigitais.seam` protege o acesso com, no `listAutosDigitais.page.xml`:

```xml
<restrict>#{processoTrfHome.beforeCheckVisibilidadeProcesso()}</restrict>
```

Quando `beforeCheckVisibilidadeProcesso()` retorna `false`, o Seam lança
`AuthorizationException` (o "sem permissão para acessar a página").

Para **processo sigiloso**, o método `beforeCheckVisibilidadeProcesso()` só concedia acesso
por dois caminhos:

1. `permiteAbrirTarefa()` — existe tarefa jBPM do processo na localização/lotação do usuário; ou
2. `recuperarProcessoComVisibilidade()` — regra de **cargo/localização** (row-level
   security) + visibilidade explícita em `tb_proc_visibilida_segredo`.

```java
// ProcessoTrfHome.beforeCheckVisibilidadeProcesso() - ANTES
if(Boolean.TRUE.equals(procTrfAcessado.getSegredoJustica())) {
    if(Boolean.TRUE.equals(permiteAbrirTarefa())) {
        isPodeVisualizar = true;
    } else {
        isPodeVisualizar = recuperarProcessoComVisibilidade(procTrfAcessado);
    }
}
```

**O método ignorava completamente o parâmetro `idSessao` da URL.** Ou seja, não havia
caminho de autorização pela atuação do magistrado na **sessão de julgamento**.

### Por que a magistrada era barrada (dados do caso)

| Item | Valor |
|---|---|
| Processo `1045139` | sigiloso (`in_segredo_justica = true`), `cd_nivel_acesso = 1` |
| Órgão julgador do processo | **199** (gabinete do Des. Eudes) |
| Cargo do processo | **585** (Des. Eudes dos Prazeres França - 3CCRIM) |
| Colegiado do processo | **56** (3ª Câmara Criminal) |
| Visibilidade de cargo da Desa. Daisy no colegiado 56 | **582** (gabinete dela, OJ 198) |

O processo sigiloso está no **cargo do colega** (585). A visibilidade de cargo da magistrada
cobre apenas o **próprio cargo** (582). Logo:

- O filtro de segredo (`ProcessoFilter` / `SituacaoProcessoFilter`, ver
  `seguranca-row-level.md`) montou a condição com `id_orgao_julgador_cargo IN (582)` e
  **excluiu** o processo (que está no 585);
- Ela **não é parte** do processo (`tb_processo_parte` não retorna a pessoa 313555);
- Ela **não é relatora/revisora** (`id_pessoa_relator_processo` e
  `id_orgao_julgador_revisor` vazios);
- Não há linha em `tb_proc_visibilida_segredo` para ela.

Então todos os caminhos existentes retornavam `false` → `AuthorizationException`.

**Mas o acesso é legítimo:** ela **preside** a sessão 15169 (colegiado 56) e o processo
está **pautado** nessa sessão (mesmo colegiado 56). O que faltava era o método considerar a
visibilidade por sessão de julgamento.

### A lógica correta já existia (método irmão)

O método irmão `checkVisibilidadeProcesso(boolean desabilitarFiltros, Integer idSessao)` do
próprio `ProcessoTrfHome` **já tratava** o caso: quando há `idSessao`, ele libera para
secretário de sessão (`Authenticator.isPapelPermissaoSecretarioSessao()`) ou chama
`ProcessoJudicialManager.recuperaProcessoPautaSessaoPessoa(idSessao, processo)`, que concede
acesso quando:

- o processo está pautado naquela sessão (`SessaoPautaProcessoTrf` /
  `client.tb_sessao_pauta_proc_trf`); **e**
- a sessão é do colegiado do processo; **e**
- o usuário logado atua nesse mesmo colegiado (`Authenticator.getOrgaoJulgadorColegiadoAtual()`).

O `beforeCheckVisibilidadeProcesso()` (usado no `<restrict>` da tela) simplesmente **não
reaproveitava** essa regra.

---

## Queries de Diagnóstico (as que validaram o caso)

```sql
-- 1) Processo é sigiloso? Qual o nível de acesso?
SELECT id_processo_trf, in_segredo_justica, cd_nivel_acesso
FROM client.tb_processo_trf
WHERE id_processo_trf = 1045139;
-- -> in_segredo_justica = true, cd_nivel_acesso = 1

-- 2) A pessoa 313555 é parte do processo?
SELECT pp.id_processo_parte, pp.in_situacao, pp.in_participacao, tp.ds_tipo_parte
FROM client.tb_processo_parte pp
JOIN client.tb_tipo_parte tp ON tp.id_tipo_parte = pp.id_tipo_parte
WHERE pp.id_processo_trf = 1045139 AND pp.id_pessoa = 313555;
-- -> nada (não é parte)

-- 3) De quem são os cargos 582 e 585?
SELECT id_orgao_julgador_cargo, id_orgao_julgador, ds_cargo, in_ativo
FROM client.tb_orgao_julgador_cargo
WHERE id_orgao_julgador_cargo IN (582, 585);
-- -> 582 = Desa. Daisy (OJ 198); 585 = Des. Eudes (OJ 199)

-- 4) Qual a visibilidade de cargo da magistrada 313555?
SELECT ulv.id_usu_localzacao_visibilidade,
       ulv.id_org_julg_cargo_visibilidade,
       ulv.id_ojc_cargo,
       ulv.dt_inicio,
       ulv.dt_final,
       ulms.id_orgao_julgador            AS oj_ulms,
       ulms.id_orgao_julgador_colegiado  AS ojc_ulms,
       ulms.id_orgao_julgador_cargo      AS cargo_ulms,
       ulms.in_magistrado_titular,
       ul.id_usuario,
       ul.id_localizacao_fisica,
       pap.ds_identificador AS papel
FROM core.tb_usuario_localizacao ul
JOIN client.tb_usu_local_mgtdo_servdor ulms
      ON ulms.id_usu_local_mgstrado_servidor = ul.id_usuario_localizacao
LEFT JOIN client.tb_usu_local_visibilidade ulv
      ON ulv.id_usu_local_mgstrado_servidor = ulms.id_usu_local_mgstrado_servidor
LEFT JOIN acl.tb_papel pap
      ON pap.id_papel = ul.id_papel
WHERE ul.id_usuario = 313555;
-- -> visibilidade de cargo vigente no colegiado 56 é apenas o cargo 582 (não cobre o 585)

-- 5) Ela é relatora/revisora deste processo?
SELECT id_processo_trf, id_pessoa_relator_processo, id_orgao_julgador_revisor
FROM client.tb_processo_trf WHERE id_processo_trf = 1045139;
-- -> ambos vazios (não é relatora nem revisora)

-- 6) Ela compõe/preside a sessão 15169?
SELECT * FROM client.tb_sessao_composicao_ordem
WHERE id_sessao = 15169;
-- -> id_magistrado_presente_sessao = 313555, in_presidente = true,
--    id_orgao_julgador = 198, id_orgao_julgador_revisor = 199 (ela PRESIDE)

-- 7) (QUERY DECISIVA) O processo está na pauta da sessão 15169?
--    ATENÇÃO: a tabela correta é tb_sessao_pauta_proc_trf (NÃO tb_sessao_pauta_processo_trf)
SELECT sppt.id_sessao_pauta_processo_trf, sppt.id_sessao, sppt.id_processo_trf,
       s.id_orgao_julgador_colegiado
FROM client.tb_sessao_pauta_proc_trf sppt
JOIN client.tb_sessao s ON s.id_sessao = sppt.id_sessao
WHERE sppt.id_processo_trf = 1045139 AND sppt.id_sessao = 15169;
-- -> id_sessao_pauta_processo_trf = 881068, id_sessao = 15169,
--    id_processo_trf = 1045139, id_orgao_julgador_colegiado = 56
--    (processo PAUTADO na sessão do colegiado 56, em que a magistrada atua/preside)
```

A query 7 é a que fecha o diagnóstico: é exatamente a condição que
`recuperaProcessoPautaSessaoPessoa(idSessao, processo)` verifica — processo na pauta +
sessão do colegiado do processo + usuário atuando nesse colegiado.

---

## Correção

Em `ProcessoTrfHome.beforeCheckVisibilidadeProcesso()`, no ramo do processo sigiloso, antes
de cair na checagem de cargo (`recuperarProcessoComVisibilidade`), passar a considerar
também a **visibilidade por sessão de julgamento**, reaproveitando a regra já consolidada em
`checkVisibilidadeProcesso(boolean, Integer)`.

### 1. Ramo do processo sigiloso (depois)

```java
if(Boolean.TRUE.equals(procTrfAcessado.getSegredoJustica())) {
    if(Boolean.TRUE.equals(permiteAbrirTarefa())) {
        isPodeVisualizar = true;
    } else if(permiteVisualizarPorSessao(procTrfAcessado)) {   // <-- NOVO
        isPodeVisualizar = true;
    } else {
        isPodeVisualizar = recuperarProcessoComVisibilidade(procTrfAcessado);
    }
}
```

### 2. Novo método auxiliar `permiteVisualizarPorSessao(...)`

```java
/**
 * Verifica se o usuário logado pode visualizar o processo sigiloso em razão de sua
 * atuação na sessão de julgamento informada na requisição (parâmetro idSessao).
 * Reaproveita a mesma regra de checkVisibilidadeProcesso(boolean, Integer): libera para
 * secretário de sessão ou para quem compõe a sessão do colégiado em que o processo está pautado.
 */
private boolean permiteVisualizarPorSessao(ProcessoTrf procTrfAcessado) {
    try {
        FacesContext context = FacesContext.getCurrentInstance();
        String idSessaoParam = context.getExternalContext().getRequestParameterMap().get("idSessao");
        if(idSessaoParam == null || idSessaoParam.trim().isEmpty()) {
            return false;
        }
        if(Authenticator.isPapelPermissaoSecretarioSessao()) {
            return true;
        }
        Integer idSessao = Integer.valueOf(idSessaoParam.trim());
        ProcessoTrf proc = ProcessoJudicialManager.instance().recuperaProcessoPautaSessaoPessoa(idSessao, procTrfAcessado);
        return (proc != null);
    } catch (Exception e) {
        log.warn("Não foi possível verificar a visibilidade por sessão (beforeCheckVisibilidadeProcesso). " + e.getMessage());
        return false;
    }
}
```

### Por que a regra de segredo continua intacta

`recuperaProcessoPautaSessaoPessoa(idSessao, processo)` (em `ProcessoJudicialManager`) só
retorna o processo quando **todas** estas condições são verdadeiras:

- `SessaoPautaProcessoTrf` com `sessao.idSessao = idSessao` **e** `processoTrf = processo`;
- `sessao.orgaoJulgadorColegiado = processoTrf.getOrgaoJulgadorColegiado()`;
- `sessao.orgaoJulgadorColegiado = Authenticator.getOrgaoJulgadorColegiadoAtual()`.

Ou seja, o acesso só é liberado quando o processo está **efetivamente pautado** na sessão do
**mesmo colegiado** em que o magistrado está atuando. Não abre o processo para quem não
compõe a sessão nem relaxa a visibilidade de cargo em nenhum outro contexto.

---

## Fluxo Resultante (processo sigiloso em `beforeCheckVisibilidadeProcesso`)

```
processo sigiloso?
  ├── permiteAbrirTarefa()?                       -> true  -> LIBERA
  ├── permiteVisualizarPorSessao()?  (NOVO)
  │     ├── sem idSessao na URL                   -> não decide (segue adiante)
  │     ├── é secretário de sessão                -> LIBERA
  │     └── processo pautado na sessão do colegiado
  │         em que o usuário atua                 -> LIBERA
  └── recuperarProcessoComVisibilidade()           -> regra de cargo/localização +
                                                       tb_proc_visibilida_segredo
```

---

## Arquivo Alterado

| Arquivo | Mudança |
|---|---|
| `pje-web/.../home/ProcessoTrfHome.java` | Ramo sigiloso de `beforeCheckVisibilidadeProcesso()` passa a chamar `permiteVisualizarPorSessao(...)`; novo método privado `permiteVisualizarPorSessao(ProcessoTrf)` |

### Abrangência

A correção está no método compartilhado `beforeCheckVisibilidadeProcesso()`, usado no
`<restrict>` de **várias** telas de Detalhe do processo (todas se beneficiam
automaticamente, sem alterar os `.page.xml`):

- `Processo/ConsultaProcesso/Detalhe/listAutosDigitais.page.xml`
- `Processo/ConsultaProcesso/Detalhe/paginator.page.xml`
- `Processo/ConsultaProcesso/Detalhe/listProcessoCompleto.page.xml`
- `Processo/ConsultaProcesso/Detalhe/listProcessoCompletoPainelSessao.page.xml`
- `Processo/ConsultaProcesso/Detalhe/listProcessoCompletoOutraSecao.page.xml`
- `Processo/ConsultaProcesso/Detalhe/listProcessoCompletoAcessoTerceiros.page.xml`
- `Processo/ConsultaProcesso/Detalhe/listProcessoAvulsas.page.xml`
- `Processo/ConsultaProcesso/Detalhe/detalheProcessoVisualizacao.page.xml`
- `detalheProcessoPrevento.page.xml`
- (`listProcessoCompletoAdvogado.page.xml` combina com `consultaProcessualAction.verificarVisualizacaoProcesso`)

---

## Arquivos de Referência

| Arquivo | Papel na análise |
|---|---|
| `pje-web/.../home/ProcessoTrfHome.java` | `beforeCheckVisibilidadeProcesso()` (restrict da tela), `permiteVisualizarPorSessao()` (novo), `checkVisibilidadeProcesso(boolean, Integer)` (lógica reaproveitada), `permiteAbrirTarefa()`, `recuperarProcessoComVisibilidade()` |
| `pje-web/.../manager/ProcessoJudicialManager.java` | `recuperaProcessoPautaSessaoPessoa(Integer, ProcessoTrf)` — regra de pauta/sessão/colegiado |
| `pje-web/.../ibpm/home/Authenticator.java` | `isPapelPermissaoSecretarioSessao()`, `getOrgaoJulgadorColegiadoAtual()` |
| `pje-comum/.../entidades/filters/ProcessoFilter.java` / `SituacaoProcessoFilter.java` | Filtro de segredo row-level (cargo/localização + `tb_proc_visibilida_segredo`) — ver `seguranca-row-level.md` |
| `client.tb_sessao_pauta_proc_trf` | Pauta da sessão (processo pautado) |
| `client.tb_sessao_composicao_ordem` | Composição da sessão (presidente/membros) |
| `client.tb_usu_local_visibilidade` / `tb_usu_local_mgtdo_servdor` | Visibilidade de cargo do magistrado |

---

## Teste

1. Rebuild do `pje-web` e redeploy no **2G**
   (`mvn -o -q -DskipTests compile -pl pje-web -am`, com o settings do ambiente).
2. Login como a magistrada (ou usuário que **compõe/preside** a sessão), abrir os autos
   digitais do processo sigiloso **pautado** na sessão:
   `.../listAutosDigitais.seam?idProcesso=1045139&idSessao=15169&ca=...`
   - Esperado: autos abrem normalmente (sem `AuthorizationException`).
3. Regressão — garantir que a regra de segredo **não** foi afetada:
   - Processo sigiloso **não pautado** na sessão informada → continua barrado.
   - Usuário que **não compõe** a sessão do colegiado → continua barrado.
   - Acesso sem `idSessao` → comportamento anterior preservado (cai na regra de
     cargo/`tb_proc_visibilida_segredo`).
   - Secretário de sessão → liberado (como já era em `checkVisibilidadeProcesso`).

---

## Observações de Processo

- Encoding dos `.java` do PJe é **ISO-8859-1** com quebras **CRLF**. A edição foi feita via
  programa Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando **0** ocorrências
  de bytes `EF BF BD` (sem corrupção de acentos) — conforme `editar-arquivos-iso8859.md` e
  `git-regras.md`. Diff limpo, apenas as duas adições.
- `get_diagnostics` do arquivo não acusou erros após a alteração (apenas warnings
  pré-existentes e não relacionados).
- Nenhum commit/push foi realizado — a alteração ficou no working tree para revisão e commit
  manual pelo desenvolvedor.

---

## Relação com Outros Documentos

- `fix-visibilidade-processo-nao-sigiloso-outra-vara.md` (M176309): trata o mesmo método
  `beforeCheckVisibilidadeProcesso`, mas para o ramo **não sigiloso** (visibilidade entre
  varas). Este mantis (0179927) complementa com o ramo **sigiloso + sessão de julgamento**.
- `seguranca-row-level.md`: detalha os Hibernate Filters de cargo/localização/segredo que
  legitimamente excluíam o processo do cargo do colega — o que motivou a necessidade do
  caminho por sessão.

---

## Reprodução Concreta (09/11/2026) — Um Processo Abre e o Outro Não (Mesma Sessão)

Novo caso que ilustra, lado a lado, exatamente a mesma causa deste mantis — e deixa
evidente qual critério decide o acesso hoje (antes de qualquer correção de código).

> **Importante:** a correção de código descrita acima (`permiteVisualizarPorSessao`)
> **NÃO foi autorizada/aplicada** neste atendimento. O estado atual do
> `beforeCheckVisibilidadeProcesso()` no working tree é o **ANTES** (sem o caminho por
> sessão). Esta seção documenta apenas o diagnóstico e o comportamento observado.

### Cenário

- **Usuária:** 22393374434 (Desa. Daisy, `id_pessoa = 313555`)
- **Perfil ativo:** 3ª Câmara Criminal - Recife / 3ª Câmara Criminal - 2º Gabinete /
  Desa. Daisy (3CCRIM) (Titular) / Magistrado — **localização física 43058**
- **Ambiente:** 2G
- **Sessão em comum:** 15252 (colegiado 56, 3ª Câmara Criminal)

| | 0001619-51.2022.8.17.2230 (ABRE) | 0024139-26.2026.8.17.9000 (NÃO ABRE) |
|---|---|---|
| id_processo_trf | 949999 | 1050879 |
| Sigiloso / nível | true / 1 | true / 1 |
| Status | D (distribuído) | D (distribuído) |
| Órgão julgador | 197 | 199 |
| Cargo do processo | 1108 (Des. André Vicente – 3CCRIM) | 585 (Des. Eudes dos Prazeres – 3CCRIM) |
| Colegiado | 56 | 56 |
| Relator/Revisor | ambos nulos | ambos nulos |
| Pautado na sessão 15252 (colegiado 56) | sim | sim |
| Visibilidade de cargo da Daisy cobre o cargo do processo? | não (cobre só o 582) | não (cobre só o 582) |
| Visibilidade explícita (`tb_proc_visibilida_segredo`) p/ 313555 | não | não |
| **Tarefa aberta na localização 43058 (gabinete da Daisy)** | **SIM** (`Minutar voto - Vogal [ACDJ2G]`) | **NÃO** (só na 43060 – 3º Gabinete) |

### O critério que decide: `criterioFluxoDeslocado`

Como ambos são sigilosos, o acesso depende de `recuperarProcessoComVisibilidade()` →
`ProcessoJudicialManager.limitarSigilosos()`, que para magistrado (interno, visualiza
sigiloso) monta o OR:

```
naoSigiloso  OR  (criteriaAndLocalizacao OR criterioFluxoDeslocado)  OR  visibilidadeAtribuida
```

Para a Daisy, nos DOIS processos:
- `naoSigiloso` → falso (são sigilosos);
- `visibilidadeAtribuida` → falso (não está em `tb_proc_visibilida_segredo`);
- `criteriaAndLocalizacao` → falso (o cargo do processo — 1108/585 — não está na
  visibilidade de cargo dela, que é só o 582);
- `criterioFluxoDeslocado` → **é o que diferencia**: verifica se existe tarefa
  (`SituacaoProcesso` = `tb_processo_tarefa`) com `id_localizacao` nas localizações do
  usuário (43058), com `nivelAcesso <= 1`.

Resultado:
- **949999 abre** porque tem a tarefa `Minutar voto - Vogal` na localização **43058**
  (gabinete da Daisy — ela vota como vogal) → `criterioFluxoDeslocado = true`.
- **1050879 não abre** porque sua única tarefa (`Aguardando a sessão`) está na **43060**
  (3º Gabinete, do relator) → `criterioFluxoDeslocado = false`, e todos os outros ramos
  também falsos → `AuthorizationException`.

O `idSessao` da URL **não influencia** (o ramo sigiloso do `beforeCheckVisibilidadeProcesso`
ainda o ignora, por estar no estado ANTES). Portanto a diferença é 100% a localização da
tarefa.

### Query comparativa (reproduz o `criterioFluxoDeslocado`)

`SituacaoProcesso` = `tb_processo_tarefa`; campos `sp.idLocalizacao` = `id_localizacao` e
`cab.idLocalizacaoOj` = `tb_cabecalho_processo.id_localizacao_oj`; `nivelAcesso <= 1`.

```sql
WITH alvo AS (
    SELECT 949999 AS id_processo_trf UNION ALL SELECT 1050879
),
-- localizacoes do perfil atual da magistrada (3a CCrim 2o Gabinete = 43058, sem filhas)
loc_usuario AS (
    SELECT 43058 AS id_localizacao
),
tarefas AS (
    SELECT pt.id_processo_trf, pt.nm_tarefa, pt.id_localizacao, loc.ds_localizacao,
           CASE WHEN pt.id_localizacao IN (SELECT id_localizacao FROM loc_usuario)
                THEN 'SIM' ELSE 'nao' END AS tarefa_na_loc_da_magistrada
    FROM client.tb_processo_tarefa pt
    LEFT JOIN core.tb_localizacao loc ON loc.id_localizacao = pt.id_localizacao
    WHERE pt.id_processo_trf IN (SELECT id_processo_trf FROM alvo)
)
SELECT p.nr_processo, a.id_processo_trf, t.nm_tarefa, t.id_localizacao, t.ds_localizacao,
       t.tarefa_na_loc_da_magistrada,
       EXISTS (
           SELECT 1 FROM client.tb_processo_tarefa sp
           LEFT JOIN client.tb_cabecalho_processo cab ON cab.id_processo_trf = sp.id_processo_trf
           WHERE sp.id_processo_trf = a.id_processo_trf
             AND ( sp.id_localizacao IN (SELECT id_localizacao FROM loc_usuario)
                OR cab.id_localizacao_oj IN (SELECT id_localizacao FROM loc_usuario) )
             AND sp.cd_nivel_acesso <= 1
       ) AS criterio_fluxo_deslocado,
       EXISTS (
           SELECT 1 FROM client.tb_proc_visibilida_segredo v
           WHERE v.id_processo_trf = a.id_processo_trf AND v.id_pessoa = 313555
       ) AS visibilidade_explicita_daisy
FROM alvo a
JOIN core.tb_processo p ON p.id_processo = a.id_processo_trf
LEFT JOIN tarefas t ON t.id_processo_trf = a.id_processo_trf
ORDER BY a.id_processo_trf, t.id_localizacao;
```

Resultado observado: `criterio_fluxo_deslocado = true` para o 949999 (tem tarefa na 43058)
e `false` para o 1050879 (só na 43060); `visibilidade_explicita_daisy = false` nos dois.

### Texto simples para o Mantis (sem jargão de código)

> Os dois processos são sigilosos (segredo de justiça, nível 1) e estão pautados na mesma
> sessão da 3ª Câmara Criminal. A diferença está na localização em que a tarefa de cada
> processo se encontra.
>
> - Processo 0001619-51.2022.8.17.2230 (abre): possui a tarefa "Minutar voto - Vogal"
>   aberta no gabinete da magistrada (3ª Câmara Criminal – 2º Gabinete). Como o processo
>   está fisicamente na localização dela, o sistema concede a visibilidade e a tela abre.
> - Processo 0024139-26.2026.8.17.9000 (não abre): está na tarefa "Aguardando a sessão"
>   somente no gabinete do relator (3ª Câmara Criminal – 3º Gabinete). Não há nenhuma
>   tarefa no gabinete da magistrada.
>
> Para processos sigilosos, a regra atual libera o acesso quando o processo/tarefa está na
> localização do usuário, quando o usuário tem visibilidade de cargo sobre o processo, ou
> quando há visibilidade explícita cadastrada. No processo que não abre, nenhuma dessas
> condições se aplica à magistrada: a tarefa está no gabinete do relator, o processo é do
> cargo de outro desembargador e não há visibilidade explícita para ela. Por isso o sistema
> nega o acesso ("sem permissão para acessar a página"). Embora a magistrada componha/atue
> na sessão em que o processo está pautado, a tela de visualização dos autos não considera
> a participação na sessão como critério de liberação para processos sigilosos.

### Contorno por dado (discutido, não aplicado como solução definitiva)

Como a correção de código não foi autorizada, avaliou-se liberar o acesso por **dado**.
Duas vias:

| Via | Tabela | Ramo do `limitarSigilosos` | Estável? | PK automático | Efeito colateral |
|---|---|---|---|---|---|
| **Recomendada** | `client.tb_proc_visibilida_segredo` (`id_processo_trf`, `id_pessoa`) | `visibilidadeAtribuida` | sim | sim (`sq_tb_proc_visiblidade_segredo`) | nenhum |
| Desaconselhada | `client.tb_processo_tarefa` (INSERT manual na localização 43058) | `criterioFluxoDeslocado` | **não** (jBPM pode sobrescrever) | **não** (`id_processo_tarefa` sem default) | cria "tarefa fantasma" no painel |

INSERT recomendado (idempotente):

```sql
INSERT INTO client.tb_proc_visibilida_segredo (id_processo_trf, id_pessoa)
SELECT 1050879, 313555
WHERE NOT EXISTS (
    SELECT 1 FROM client.tb_proc_visibilida_segredo
    WHERE id_processo_trf = 1050879 AND id_pessoa = 313555
);
```

Reverter o contorno por `tb_processo_tarefa` (caso tenha sido feito o INSERT manual na
43058 — desfaz a tarefa fantasma):

```sql
-- conferir primeiro (esperado: 1 linha, a inserida manualmente)
SELECT id_processo_tarefa, id_processo_trf, nm_tarefa, id_localizacao
FROM client.tb_processo_tarefa
WHERE id_processo_trf = 1050879 AND id_localizacao = 43058;

-- apagar (em transação)
BEGIN;
DELETE FROM client.tb_processo_tarefa
WHERE id_processo_trf = 1050879 AND id_localizacao = 43058;
COMMIT;  -- confirmar que removeu exatamente 1 linha antes do COMMIT
```

> Ambos os contornos resolvem **apenas este processo, para esta magistrada**. O problema de
> fundo (a tela não considerar a visibilidade por sessão de julgamento) persiste para
> outros processos sigilosos pautados — só a correção de código (seção "Correção" acima)
> resolve de forma definitiva, mas não foi autorizada neste atendimento.
