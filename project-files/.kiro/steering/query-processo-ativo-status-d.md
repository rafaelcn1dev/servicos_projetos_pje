---
inclusion: auto
name: pje-processo-status-d
description: Significado de cd_processo_status D e criterios de processo ativo/arquivado
---
# Query "Processo Ativo" via cd_processo_status = 'D' — Caso de Uso Real (CDA/Execução Fiscal)

## Origem

Commit `3abd05e4aecdf944ff27e34ce93d2909b3bbd17a` na branch
`2.7.0.0_TJPE_v7.0.0.28.961_M147625` (Mantis M147625), autor rafael.cunha
(THOMAZDEAQUINO\rafacTJ), 12/11/2025.

Mensagem do commit:
> "Criado um metodo existeValorComplementoClasseProcessoTrf para validar se um
> CDA já está em uso em algum processo, caso tenha não deixará protocolar um
> novo processo"

Arquivo alterado: `pje-web/src/main/java/br/com/infox/cliente/home/ProcessoTrfHome.java`

---

## Contexto de Negócio

CDA = **Certidão de Dívida Ativa**, usada em processos de **Execução Fiscal**.
O número/valor do CDA é armazenado como um **complemento de classe judicial**
(`ComplementoClasseProcessoTrf` / tabela `client.tb_complem_classe_proc_trf`),
não como campo próprio da entidade `ProcessoTrf`.

Regra de negócio implementada: **não permitir protocolar um novo processo com
um CDA que já esteja associado a outro processo**, desde que esse outro
processo esteja **ativo/em tramitação** (não fora de tramitação, não em
elaboração).

Esse é um cenário fiscal, mais restrito do que o cenário genérico de
"processo arquivado" documentado em `problemas-recorrentes.md` e nas queries
públicas de consulta de movimentação (que usam `tb_situacao_processual` /
`pje:processo:foraTramitacao`).

---

## O Código (validação introduzida)

```java
// ProcessoTrfHome.java
private void validarComplementoClasse(StringBuilder erros) {
    Integer tamVetor = this.getComplementoClasseProcessoTrfList().size();
    for (int i = 0; i < tamVetor; i++) {
        if (this.getComplementoClasseProcessoTrfList().get(i).getComplementoClasse().getObrigatorio()
                && this.getComplementoClasseProcessoTrfList().get(i).getValorComplementoClasseProcessoTrf() == null) {
            erros.append("Existe um complemento obrigatório que não foi preenchido. \n");
        }
    }
    boolean existeProcessoComCcpt = this.existeValorComplementoClasseProcessoTrf(this.getComplementoClasseProcessoTrfList());
    if (existeProcessoComCcpt) {
        erros.append("Não é permitido mais de um processo com o mesmo complemento de classe processual. \n");
    }
}

private boolean existeValorComplementoClasseProcessoTrf(List<ComplementoClasseProcessoTrf> complementoClasseProcessoTrfList) {
    if (complementoClasseProcessoTrfList == null || complementoClasseProcessoTrfList.isEmpty()) {
        return false;
    }

    for (ComplementoClasseProcessoTrf ccpt : complementoClasseProcessoTrfList) {
        String valorComplementoClasseProcessoTrf = ccpt.getValorComplementoClasseProcessoTrf() == null ? "" : ccpt.getValorComplementoClasseProcessoTrf();

        String sql =
                "select tp.nr_processo " +
                        "from client.tb_processo_trf tpt " +
                        "inner join client.tb_complem_classe_proc_trf tccpt on tpt.id_processo_trf = tccpt.id_processo_trf " +
                        "inner join core.tb_processo tp on tpt.id_processo_trf = tp.id_processo " +
                        "where tpt.cd_processo_status ilike 'D' and tccpt.ds_complemento_classe ilike :valorComplementoClasseProcessoTrf";

        Query q = getEntityManager().createNativeQuery(sql);
        q.setParameter("valorComplementoClasseProcessoTrf", valorComplementoClasseProcessoTrf);

        List<String> numeros = q.getResultList();
        if (!numeros.isEmpty()) {
            this.processoComCdaAssociado = numeros.stream()
                    .filter(Objects::nonNull)
                    .distinct()
                    .collect(Collectors.joining(", "));
            FacesMessages.instance().clear();
            FacesMessages.instance().add(Severity.ERROR, "CDA já existe no(s) processo(s): " + this.processoComCdaAssociado + "!");
            return true;
        }
    }
    return false;
}
```

`validarComplementoClasse` é chamada por `validarAutuacao(ProcessoTrf proc)`,
que por sua vez é acionada em:

- `AutuacaoService.autuarProcesso()` — quando o processo ainda não foi validado
  (`default` do switch sobre `ProcessoStatusEnum`)
- `DistribuicaoService` — antes de distribuir o processo
- `ConsultaProcessoHome` — ao checar consistência de um processo para autuação
- `ProcessoTrfHome.protocolarProcesso()` — fluxo de protocolo (seta status `V`
  e chama `update()`, que dispara a cadeia de validações)

Ou seja, a checagem do CDA duplicado roda **antes/durante o protocolo/autuação
do processo**, exatamente no ponto em que o usuário está tentando cadastrar um
novo processo de execução fiscal.

---

## Por que `cd_processo_status = 'D'` faz sentido aqui

`ProcessoStatusEnum` (`br.jus.pje.nucleo.enums.ProcessoStatusEnum`) tem só 3 valores:

| Valor | Label | Significado |
|---|---|---|
| `E` | Elaboração | Processo em rascunho, ainda não protocolado |
| `V` | Verificado | Passou pela validação de autuação, prestes a ser distribuído |
| `D` | Distribuído | Processo efetivamente distribuído/protocolado, em tramitação |

O ciclo de vida é sequencial: `E → V → D`. Um processo só chega a `D` depois
de passar por `AutuacaoService.autuarProcesso()` (que seta `V`) e pela
distribuição em si (`DistribuicaoService`, que seta `D`).

Para o cenário do CDA, isso significa:

- **`E` ou `V`**: processo ainda não confirmado/distribuído. Um CDA vinculado
  a um processo nesse estado não bloqueia o novo protocolo — a regra de
  negócio entende que esse processo "concorrente" ainda pode ser descartado,
  corrigido ou nunca chegar a ser distribuído.
- **`D`**: processo efetivamente distribuído. Esse é o estado que representa
  "processo realmente ativo/em tramitação" para fins da regra do CDA — por
  isso o filtro usa exatamente `cd_processo_status ilike 'D'`.

**Importante — isso não é um campo genérico de "processo ativo" no PJe.**
`cd_processo_status` não modela arquivamento nem inativação; ele modela apenas
a fase de cadastro do processo (elaboração → verificado → distribuído). Um
processo com `cd_processo_status = 'D'` pode estar arquivado, suspenso,
sobrestado etc. — esses estados vivem em `client.tb_situacao_processual` (ver
`query-processo-ativo-status-d.md` complementado por
`problemas-recorrentes.md`/análise anterior sobre `tb_tipo_sit_processual` e
`pje:processo:foraTramitacao`).

Ou seja: `cd_processo_status = 'D'` responde **"o processo já passou pela
distribuição e existe formalmente no sistema"**, não **"o processo está
correndo/não foi arquivado"**. Para esse commit específico (evitar duplicidade
de CDA), esse é o critério certo, porque o que importa é não haver **dois
processos distribuídos** com o mesmo CDA — um processo ainda em elaboração
(`E`/`V`) pode ser abandonado sem problema.

---

## Query Equivalente Isolada (para consulta manual)

```sql
-- Verifica se um valor de CDA já está associado a algum processo DISTRIBUÍDO
select tp.nr_processo
from   client.tb_processo_trf tpt
       inner join client.tb_complem_classe_proc_trf tccpt
               on tpt.id_processo_trf = tccpt.id_processo_trf
       inner join core.tb_processo tp
               on tpt.id_processo_trf = tp.id_processo
where  tpt.cd_processo_status ilike 'D'
  and  tccpt.ds_complemento_classe ilike :valorComplementoClasseProcessoTrf;
```

- `client.tb_complem_classe_proc_trf` guarda o **valor** de cada complemento de
  classe (`ds_complemento_classe`) vinculado a um `ProcessoTrf`
  (`ComplementoClasseProcessoTrf`), incluindo o CDA quando a classe é de
  execução fiscal.
- O `ilike` (case-insensitive) é usado tanto no status quanto no valor do CDA,
  provavelmente para tolerar variação de caixa em digitação manual do usuário.

---

## Resumo — Quando Usar Cada Critério de "Processo Ativo"

| Critério | Tabela/Campo | O que realmente significa | Quando usar |
|---|---|---|---|
| `cd_processo_status = 'D'` | `client.tb_processo_trf.cd_processo_status` | Processo já foi distribuído (passou de rascunho para efetivo) | Regras que precisam excluir processos em elaboração/rascunho (ex: evitar duplicidade de CDA, de número de processo, etc.) |
| Ausência de `pje:processo:foraTramitacao` vigente | `client.tb_situacao_processual` + `client.tb_tipo_sit_processual` | Processo não está marcado como fora de tramitação (proxy de "arquivado") | Regras de negócio sobre tramitação/arquivamento real do processo (consulta pública, relatórios de movimentação, etc.) |
| Evento de arquivamento configurado (`ParametroUtil.getEventoArquivamento*`) | `core.tb_processo_evento` + `client.tb_evento` | Processo recebeu um evento específico de arquivamento (customizável por tribunal) | Estatísticas e regras que dependem do evento de arquivamento configurado localmente |

Os três critérios **não são substitutos entre si** — cada um responde uma
pergunta de negócio diferente. Este documento existe para não confundir
`cd_processo_status = 'D'` (distribuído) com "processo não arquivado", que é
uma pergunta de tramitação, não de fase de cadastro.
