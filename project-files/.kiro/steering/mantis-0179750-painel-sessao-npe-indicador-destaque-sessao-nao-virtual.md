---
inclusion: manual
---
# Mantis 0179750 - Painel do usuário: erro ao visualizar sessão aberta (NPE no indicador de pedido de destaque)

## Situação atual

- Status no Mantis: TO-DO, responsável `rafactj`. Aguardando resposta do usuário.
- **Nenhuma alteração de código está aplicada.** Uma correção foi feita e depois revertida com `git checkout HEAD`. O working tree está limpo.
- Pendência: o usuário informou que o PJe mostra a sessão como fechada, mas no banco ela não está fechada. Isso não foi confirmado (ver "Pontos em aberto").

## Mantis

**0179750** - 113159943 - SUSIS-II - PAINEL DO USUÁRIO - ERRO NA VISUALIZAÇÃO DE PAUTAS DE SESSÕES ABERTAS.
Categoria Erro, prioridade medium, criado em 03/11/2026. Anexos: 3 prints (`ERRO_REPLICADO_1..3.png`).

## Sintoma

No painel do usuário interno (2G), o ícone "Sessões" lista as sessões. Ao clicar numa sessão aberta
(print: "37ª sessão presencial da 1ª Câmara Cível", 17/11/2026, "Em andamento sem pauta") aparece
"Erro inesperado, por favor tente novamente". Perfil afetado: Assessor de gabinete da 1ª Câmara Cível.

## Erro no log (produção 2G, `sessao.seam?idsess_=15184`)

```
/Painel/painel_usuario/sessao_v2.xhtml @172,198
rendered="#{definirPainelMagistradoSessaoAction.isExibirIndicadorJuntadaDocumentoPedidoDestaque(processoTrf, sessao)}"
Caused by: java.lang.NullPointerException
    at java.sql.Timestamp.compareTo(Timestamp.java:515)
    at br.jus.pje.nucleo.util.DateUtil.isDataComHoraMaiorIgual(DateUtil.java:550)
    at br.jus.cnj.pje.view.DefinirPainelMagistradoSessaoAction.isDocumentoJuntadoAte48hAntesDaSessao(DefinirPainelMagistradoSessaoAction.java:160)
    at br.jus.cnj.pje.view.DefinirPainelMagistradoSessaoAction.isExibirIndicadorJuntadaDocumentoPedidoDestaque(DefinirPainelMagistradoSessaoAction.java:111)
```

## Causa

`isDocumentoJuntadoAte48hAntesDaSessao` faz:

```java
DateUtil.isDataComHoraMaiorIgual(processoDocumento.getDataJuntada(), sessao.getDataFechamentoPauta())
```

`dataJuntada` já é testada contra null, então o argumento nulo é `sessao.getDataFechamentoPauta()`
(`tb_sessao.dt_fechamento_pauta`). A sessão está em `EASP` (sem pauta fechada), e o ponto de partida
da janela de 48h não existe. O `rendered` roda por processo; um único processo nessa situação derruba
a tela inteira.

O método é chamado por `isExibirIndicadorJuntadaDocumentoSustentacaoOral` e
`isExibirIndicadorJuntadaDocumentoPedidoDestaque`, usados só em `rendered` de
`sessao_v2.xhtml` (linhas 168 e 172) e `SecretarioSessao/sessaoAbertaContinuacaoPopUp.xhtml`
(linhas 201 e 205). O método é `private`; não há outros chamadores.

### Por que só algumas sessões quebram

O código só chega na comparação quando o processo tem documento do tipo 15536 juntado pelo usuário
plenário (`11431327000134`). Sessão sem pauta fechada e sem esse documento funciona. Sessão com pauta
fechada funciona.

| Pauta fechada | Doc de destaque do plenário | Resultado |
|---|---|---|
| sim | sim ou não | funciona |
| não | não | funciona |
| não | sim | NPE |

## Causa de fundo: falha de implementação do M163315

O Mantis **163315** (Novo Requisito, deployed) criou o alerta. A atualização após a reunião de
20/10/2025 diz que os ícones **só aparecem em sessões virtuais**, e só para documentos juntados pelo
Plenário Virtual (usuário `loginUsuarioPlenario`). O manual do Plenário Virtual (magistrados e
servidores, item 11 da seção 2) repete a regra: ícones só em sessões virtuais, para documentos
juntados entre o fechamento da pauta e 48h antes da sessão.

O código entregue em 28/01/2026 (commit `6eb22a31b20`, Fabio Cruz Tavares) não aplica a regra de
sessão virtual: não usa `TipoSessao.isVirtual()` e os dois XHTML não têm condição de sessão virtual.

### Caso concreto (produção 2G)

Processo `0024594-88.2026.8.17.9000` (`id_processo_trf = 1053015`):

| Sessão | Data | Tipo | Virtual | Status | Pauta fechada em |
|---|---|---|---|---|---|
| 15133 | 04/11/2026 | Ordinária - Virtual | sim | RE | 21/10/2026 |
| **15193** | **17/11/2026** | **Ordinária** | **não** | **EASP** | **null** |
| 15291 | 24/11/2026 | Ordinária | não | RE | 11/11/2026 |
| 15379 | 15/12/2026 | Ordinária | não | EACP | 01/12/2026 |

O documento de pedido de destaque (`id_processo_documento = 68323638`, tipo CNJ 15536) foi juntado
em 28/10/2026 pelo plenário, dentro da janela da sessão virtual 15133. Foi legítimo. O destaque
encaminhou o processo para sessões presenciais (manual, seção 3). Na sessão presencial 15193 o
código compara esse documento antigo com uma pauta que não existe.

Sessão da captura de produção: `id_sessao = 15184` (16/02/2027, Ordinária, EASP, 5 de 23 processos com
destaque do plenário). Sessão de 17/11/2026: `id_sessao = 15193` (1 processo).

Tipos de sessão (`client.tb_tipo_sessao`): 2 Ordinária (não virtual), 3 Extraordinária (não virtual),
4 Ordinária - Virtual, 5 Extraordinária - Virtual.

Levantamento de sessões abertas de nov/2026 em diante com processos com destaque do plenário: 37
sessões "Ordinária" em EASP sem pauta fechada, 16 sessões "Ordinária - Virtual" em EASP sem pauta
fechada. O risco de repetir o erro é alto.

## Parâmetros envolvidos (`tb_parametro`)

| Parâmetro | Valor |
|---|---|
| `loginUsuarioPlenario` | `11431327000134` |
| `pje:painel:magistrado:sessao:tiposDocumentosSustentacaoOral:codigosCNJ` | `15276` |
| `pje:painel:magistrado:sessao:tiposDocumentosPedidoDestaque:codigosCNJ` | `15536` |

## Consultas usadas (somente leitura)

```sql
-- Sessão
select id_sessao, dt_sessao, nr_horario_inicio, cd_status_sessao, dt_fechamento_pauta, in_continua
from client.tb_sessao where id_sessao = 15193;

-- Processos da sessão com destaque juntado (cd_documento = 15536)
select p.id_processo_trf, pd.id_processo_documento, pd.dt_juntada, ul.ds_login
from client.tb_sessao_pauta_proc_trf p
join tb_processo_documento pd on pd.id_processo = p.id_processo_trf and pd.in_ativo
join tb_tipo_processo_documento t on t.id_tipo_processo_documento = pd.id_tipo_processo_documento
                                 and t.cd_documento = '15536'
left join tb_usuario_login ul on ul.id_usuario = pd.id_usuario_juntada
where p.id_sessao = 15193;

-- Sessões pelas quais o processo passou
select s.id_sessao, s.dt_sessao, s.cd_status_sessao, s.dt_fechamento_pauta, s.in_continua, ts.ds_tipo_sessao
from client.tb_sessao_pauta_proc_trf p
join client.tb_sessao s on s.id_sessao = p.id_sessao
join client.tb_tipo_sessao ts on ts.id_tipo_sessao = s.id_tipo_sessao
where p.id_processo_trf = 1053015 order by s.dt_sessao;
```

## Correção proposta (não aplicada)

Alinhada ao M163315 e ao manual. No início de `isDocumentoJuntadoAte48hAntesDaSessao`
(`pje-web/.../br/jus/cnj/pje/view/DefinirPainelMagistradoSessaoAction.java`):

```java
if (!isSessaoVirtualComPautaFechada(sessao)) {
    return false;
}

private boolean isSessaoVirtualComPautaFechada(Sessao sessao) {
    return sessao != null
            && sessao.getTipoSessao() != null
            && sessao.getTipoSessao().isVirtual()
            && sessao.getDataFechamentoPauta() != null;
}
```

- A checagem de sessão virtual corrige a causa de fundo. A de pauta fechada evita o NPE nas sessões
  virtuais em EASP e equivale ao status EACP ou Aberta do manual.
- Versão mínima: só esse guard. Versão completa, opcional: montar o array de ids sem posições `null`
  (hoje fica com `null` se algum código CNJ do parâmetro não existir em `tb_tipo_processo_documento`),
  calcular a data limite uma vez fora do loop e usar `sessao.getMomentoInicio()`.
- `getMomentoInicio()` usa os campos do `Calendar` e o horário da sala quando `nr_horario_inicio` é
  nulo. O cálculo atual usa `Time.getTime()`, que pode depender do fuso do JVM (3h de diferença em
  UTC-3). Isso é uma suspeita e não foi verificado em produção. `getMomentoInicio()` só falha se
  `nr_horario_inicio` e a sala forem nulos.
- Opcional: log em `debug` quando a sessão não for avaliada. Não mostrar mensagem ao usuário: o
  método roda por processo no `rendered`, geraria mensagens repetidas, e a situação (processo
  destacado para sessão presencial) é normal e sem ação possível para quem vê o painel.

### Alternativas descartadas

Alterar dados (preencher `dt_fechamento_pauta` direto no banco, fechar a pauta pelo PJe ou inativar o
documento do plenário) contorna só uma sessão, altera estado ou dados legítimos, e o erro volta em
qualquer sessão nova com a mesma combinação.

## Pontos em aberto

1. **Sessão "fechada" na tela e no banco.** O usuário relatou que o PJe mostra a sessão como
   fechada, mas no banco não está. Não foi confirmado: a sessão 15193 está `EASP` no banco e "Em
   andamento sem pauta" no print do Mantis, os dois coincidem. Falta saber a que o usuário se refere
   (a tela do painel, o Plenário Virtual ou outra tela) e em qual ambiente.
2. **Ambiente do print.** O print é do ambiente de teste (`t02-2g`); as consultas foram feitas em
   produção 2G. A sessão e o processo do teste podem ser outros, a causa é a mesma.
3. **Regra de negócio (confirmar com o solicitante do M163315).** O documento de destaque não é
   amarrado à sessão. A janela `[fechamento da pauta, início - 48h]` atenua, e só falha se as janelas
   de duas sessões virtuais se sobrepuserem.
4. Registrar no Mantis 179750 que o processo foi destacado de uma sessão virtual para sessões
   presenciais, e que o erro é lacuna do M163315.

## Próximos passos ao retomar

1. Ler a resposta do usuário no Mantis 179750 e resolver o ponto em aberto 1.
2. Decidir entre a versão mínima e a completa da correção.
3. Aplicar a edição no `.java` com o programa auxiliar ISO-8859-1 (ver `editar-arquivos-iso8859`),
   conferir ausência de bytes `EF BF BD` e `git diff` só com as linhas da mudança.
4. Compilar o `pje-web` e testar a sessão de 17/11 (ou outra sessão não virtual sem pauta com destaque
   do plenário) e uma sessão virtual com pauta fechada, para confirmar que o ícone continua aparecendo.
5. Sem commit nem push automáticos (ver `git-regras`).
