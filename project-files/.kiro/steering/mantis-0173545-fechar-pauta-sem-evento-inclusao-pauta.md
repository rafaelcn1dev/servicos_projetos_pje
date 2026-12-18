---
inclusion: manual
---
# Mantis 0173545 - Fechamento de pauta (2G) não gera o movimento de inclusão em pauta

Chamado: `scripts/mantis-get.sh 173545`. Movimentos: 12115 presencial (id_evento 353) e 12116 virtual (id_evento 354).
O tipo vem de `tb_sessao.in_continua` (`true` = virtual = 12116).

## Status

**Corrigido e validado no h06 em 25/11/2026** (sessão 14683, colegiado 25, presencial, sem intimação automática):
pauta fechada às 09:59:57 e 12115 lançado nos 21 processos ativos. Alterações sem commit (build OK).

## Causa raiz

`SessaoJulgamentoService.fecharPauta` → `registrarMovimentoSessao` → `registrarMovimentoFechamento` usa
`lancarMovimento(false)`: só faz `persist`, sem flush. No fim do `fecharPauta` há `EntityUtil.getSession().clear()`,
que descarta o que não foi gravado. O movimento só sobrevivia se algo depois fizesse flush (sinalização de fluxo ou
intimação). Sem isso, perdia-se sem erro, com a pauta fechada e o commit feito. O outro chamador
(`SessaoHome`, linha ~1383) já fazia `flush()` depois de `registrarMovimentoFechamento`, por isso não tinha o problema.

Evidências (h06): sessões fechadas sem 12115/12116; perda pela ordem do loop (214824, 214826: só os primeiros
processos receberam); colegiados sem intimação automática (25, 30, 54): nenhum movimento.

## Problemas secundários (só com o microsserviço de sessão ativo, `microServicoSessaoJulgamento = true`, caso do h06)

Em produção o MS está `false`, então esses erros não aparecem lá. `notificarMicrosservico` →
`SessaoPautaProcessoTrfCloudEvent` → `SessaoJulgamentoConverter.toProcessoLegacyDTO`:

1. **NPE no converter (~linha 108):** `recuperaUltimaMovimentacao` retornava null porque `idEventoDistribuicao`=191
   (cd 973) e `idEventoRedistribuicao`=193 (cd 1043) apontavam para eventos errados no 2G (valores do 1G).
   Corretos no 2G: 245 (cd 26) e 246 (cd 36). **Já corrigido por UPDATE no h06.** Produção continua 191/193: avaliar
   com o negócio (afeta também `ProcessoTrfHome.executarDistribuicao` e `TipoRedistribuicaoList`).
2. **NPE em `SessaoJulgamentoManager.toProcessoDocumentoLegacyDTO` (~linha 504):** o filtro
   `.filter(s -> s.getProcessoDocumento().isSincronizaSessaoMS())` desempacota `Boolean` nulo.
   `tb_processo_documento.in_sincroniza_sessao_ms` aceita NULL no banco (h06 e produção; default false) e documentos
   antigos têm NULL.

Qualquer NPE ali marca a transação para rollback: os erros seguintes (`IJ031070 STATUS_MARKED_ROLLBACK` em
`tb_amqp_event`, "Não foi possível criar CloudEvent", "Falha ao fechar a pauta") são consequência.

Erros de RabbitMQ (`ACCESS_REFUSED`, NPE em `AMQPEventManager.registrarErro`) eram de ambiente: variáveis
`ENV_PJE2_CLOUD_RABBIT_*` ausentes. Resolvido configurando as variáveis. Não têm relação com o mantis.

## Alterações aplicadas (sem commit, `mvn -o -q -DskipTests compile -pl pje-web -am` OK)

| Arquivo | Mudança |
|---|---|
| `pje-web/.../nucleo/service/SessaoJulgamentoService.java` | `EntityUtil.getEntityManager().flush()` logo após `registrarMovimentoFechamento` em `registrarMovimentoSessao` (correção do mantis) |
| `pje-web/.../api/converters/SessaoJulgamentoConverter.java` | `setDataDistribuicaoRedistribuicao` só se o movimento não for nulo |
| `pje-web/.../nucleo/manager/SessaoJulgamentoManager.java` | filtro com `Boolean.TRUE.equals(...isSincronizaSessaoMS())` |

### Code review (resumo)

- **Flush no loop:** `fecharPauta` também é chamado pelo job `VerificadorPeriodico.fecharPautaAutomaticamente`
  (`force=false`). O flush vale para os dois caminhos. Custo: 1 flush por processo da pauta (dirty-check do contexto);
  aceitável. Erros de banco que antes só apareciam no commit agora aparecem no loop e caem no `catch` do
  `fecharPauta` ("Falha ao fechar a pauta"), o que é desejável. Fechar a mesma pauta duas vezes já é barrado
  (`dataPrevista.before(dataFechamento)` retorna false).
- **Converter:** `dataDistribuicaoRedistribuicao` pode ir nula para o MS quando não há movimento de
  distribuição/redistribuição. Antes estourava NPE; nulo é o comportamento mais seguro.
- **`Boolean.TRUE.equals`:** semântica igual para `true`/`false`; `null` passa a ser tratado como `false` (igual ao
  default da coluna). O método também é usado em qualquer envio de `SessaoPautaProcessoTrfCloudEvent` (inclusão em
  pauta etc.), que se beneficia da mesma proteção. Um `||` com o valor original não resolveria: o unboxing do primeiro
  operando estoura antes de avaliar o OU.
- **Risco remanescente (não alterado):** no mesmo método, `getUltimaAssinaturaDocumento(...)` pode retornar null quando
  há data de assinatura sem registro em `tb_proc_doc_bin_pess_assin` (ver `assinatura-documentos.md`).

## Reteste (h06, sempre pela tela do PJe)

Usuário: **01363639463 (GUILHERME LEAL BEZERRA CAVALCANTI)**, papel Secretário da Sessão, localização modelo
`Secretaria 2Grau`, lotado nos colegiados 25, 28 e 68.

| Sessão | Colegiado | Tipo | Intimação automática | Processos | Movimento esperado | Perfil |
|---|---|---|---|---|---|---|
| 14683 | 25 - 1ª Câmara Cível | presencial | não | 21 | 12115 | **validado** |
| 14749 | 28 - 4ª Câmara Cível | virtual | não | 9 | 12116 | `4ª Câmara Cível - Recife / Secretaria 2Grau / Secretário da Sessão` |
| 14771 | 68 - 8ª Câmara Cível Especializada | presencial | sim | 2 | 12115 + expediente | `8ª Câmara Cível Especializada - Recife / Secretaria 2Grau / Secretário da Sessão` |
| 14773 | 68 - 8ª Câmara Cível Especializada | virtual | sim | 7 | 12116 + expediente | idem |

### Antes de fechar

```sql
-- Situação da sessão
select s.id_sessao, s.dt_sessao, s.dt_fechamento_pauta, s.in_continua,
       case when s.in_continua then '12116 (virtual)' else '12115 (presencial)' end as movimento_esperado,
       ojc.ds_orgao_julgador_colegiado, ojc.in_intimacao_automatica,
       (select count(*) from tb_sessao_pauta_proc_trf p where p.id_sessao = s.id_sessao and p.dt_exclusao_processo is null) as qtd_processos
from tb_sessao s
join tb_orgao_julgador_colgiado ojc on ojc.id_orgao_julgador_colegiado = s.id_orgao_julgador_colegiado
where s.id_sessao = :id_sessao;

-- Linha de base por processo
select pr.nr_processo,
       (select count(*) from tb_processo_evento pe where pe.id_processo = p.id_processo_trf and pe.id_evento in (353,354)) as qtd_inclusao_pauta,
       (select max(pe.dt_atualizacao) from tb_processo_evento pe where pe.id_processo = p.id_processo_trf and pe.id_evento in (353,354)) as ultima_inclusao,
       (select count(*) from tb_processo_expediente e where e.id_processo_trf = p.id_processo_trf) as qtd_expedientes
from tb_sessao_pauta_proc_trf p
join tb_processo pr on pr.id_processo = p.id_processo_trf
where p.id_sessao = :id_sessao and p.dt_exclusao_processo is null
order by pr.nr_processo;
```

### Depois de fechar

```sql
-- 1) Pauta fechada?
select id_sessao, dt_fechamento_pauta from tb_sessao where id_sessao = :id_sessao;

-- 2) Movimento por processo (esperado: 1 linha com cd_evento preenchido por processo)
select pr.nr_processo, ev.cd_evento, pe.dt_atualizacao
from tb_sessao_pauta_proc_trf p
join tb_processo pr on pr.id_processo = p.id_processo_trf
left join tb_processo_evento pe on pe.id_processo = p.id_processo_trf and pe.id_evento in (353, 354)
     and pe.dt_atualizacao >= (select dt_fechamento_pauta from tb_sessao where id_sessao = :id_sessao)
left join tb_evento ev on ev.id_evento = pe.id_evento
where p.id_sessao = :id_sessao and p.dt_exclusao_processo is null
order by pr.nr_processo;

-- 3) Resumo (esperado: com_movimento = total)
select count(*) as total,
       count(*) filter (where exists (
           select 1 from tb_processo_evento pe
           where pe.id_processo = p.id_processo_trf and pe.id_evento in (353, 354)
             and pe.dt_atualizacao >= (select dt_fechamento_pauta from tb_sessao where id_sessao = :id_sessao))) as com_movimento
from tb_sessao_pauta_proc_trf p
where p.id_sessao = :id_sessao and p.dt_exclusao_processo is null;

-- 4) Expedientes criados no fechamento (só colegiados com intimação automática)
select pr.nr_processo, e.id_processo_expediente, e.dt_criacao_expediente
from tb_sessao_pauta_proc_trf p
join tb_processo pr on pr.id_processo = p.id_processo_trf
join tb_processo_expediente e on e.id_processo_trf = p.id_processo_trf
     and e.dt_criacao_expediente >= (select dt_fechamento_pauta from tb_sessao where id_sessao = :id_sessao)
where p.id_sessao = :id_sessao and p.dt_exclusao_processo is null
order by pr.nr_processo;
```

## Notas

- MCP `pje_jud_2g` = h06 2G; `pje_producao_2g` = produção (somente leitura). O filtro do MCP bloqueia a palavra "create" no SQL.
- `.java` em ISO-8859-1: editar via programa Java (`editar-arquivos-iso8859.md`).
- Nenhum commit/push foi feito.
