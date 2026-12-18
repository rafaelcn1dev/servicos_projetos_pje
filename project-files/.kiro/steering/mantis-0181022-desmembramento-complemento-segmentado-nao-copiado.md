---
inclusion: manual
---
# Mantis 0181022 - Desmembramento não copia os complementos dos movimentos

## Resumo

- Mantis: **181022** (PJe Interno, UNJPE), criado em 27/11/2026, SCRIPT/FLYWAY: NÃO.
- Relato: depois do movimento "Desmembramento de Feitos" (evento 210, cd_evento 11008), o processo novo recebe
  todos os movimentos do original em `tb_processo_evento`, mas `tb_complemento_segmentado` fica vazia para ele.
- Exemplo do chamado: `0100813-08.2026.8.17.2190` (id 8059477), desmembrado do `0000351-77.2025.8.17.2190`
  (id 7007132).
- Status: causa confirmada, correção aplicada em `ProcessoTrfConexaoHome` e validada em homologação h06 1G com
  commit (ver "Validação em homologação").

## Causa

Fluxo: `ProcessoTrfConexaoHome.gravar()` -> `copiarMovimentacaoProcessoDesmembrado()` ->
`copiarMovimentoProcesso()`.

- `copiarMovimentoProcesso` clonava o evento com `EntityUtil.cloneEntity(movimentacao, false)` e trocava só o
  `processo`.
- `cloneEntity` copia apenas propriedades com `@Column`, `@ManyToOne` ou `@OneToOne`. Relações `@OneToMany` só
  entram com `copyLists = true`.
- Os complementos ficam em `ProcessoEvento.complementoSegmentadoList`
  (`@OneToMany(mappedBy = "movimentoProcesso", cascade = ALL)`). Com `copyLists = false` o evento novo nasce com a
  lista vazia e o cascade não tem o que gravar.

Por isso os movimentos aparecem no processo novo e os complementos não.

## Por que não usar `copyLists = true`

Copiaria as mesmas instâncias de `ComplementoSegmentado`, ainda ligadas ao evento original (mesmo id e mesmo
`movimentoProcesso`), e arrastaria as demais listas do `ProcessoEvento`. O correto é criar complementos novos
apontando para o evento novo.

## Correção

Em `copiarMovimentoProcesso` (método `private`, chamado só por `copiarMovimentacaoProcessoDesmembrado`, que por sua
vez só é chamado em `gravar()`):

```java
movimentacaoNova.setComplementoSegmentadoList(new ArrayList<ComplementoSegmentado>());
for (ComplementoSegmentado complemento : movimentacao.getComplementoSegmentadoList()) {
    ComplementoSegmentado complementoNovo = EntityUtil.cloneEntity(complemento, false);
    complementoNovo.setMovimentoProcesso(movimentacaoNova);
    movimentacaoNova.getComplementoSegmentadoList().add(complementoNovo);
}
```

- `cloneEntity(complemento, false)` copia `tipoComplemento`, `valorComplemento`, `texto`, `ordem`,
  `visibilidadeExterna` e `multivalorado`, sem o id.
- O `persist` do evento grava os complementos pelo cascade `ALL`.
- Import novo: `br.jus.pje.nucleo.entidades.lancadormovimento.ComplementoSegmentado`.
- Arquivo em ISO-8859-1 editado via programa Java; diff com 7 linhas adicionadas e nenhuma alterada.

## Evidências (homologação 1G, somente SELECT)

| Origem -> novo | Movimentos ativos origem / novo | Complementos origem / novo |
|---|---|---|
| 7007132 -> 8059477 (caso do chamado) | 41 / 42 | 36 / 0 |
| 5827789 -> 8060092 (reproduzido no servidor de homologação, código sem correção) | 70 / 71 | 61 / 0 |

O novo tem um movimento a mais (o próprio "Desmembramento de Feitos"). A cópia leva só movimentos `in_ativo = true`
(inclui sigilosos).

## Como testar

1. Processo em tarefa com a aba Desmembrar (`page:Processo_Fluxo_abaDesmembrar`). Em homologação só existem em
   fluxos CRI (`cri-Desmembrar processo [SEC|SECJECRIM|SECINFJ][CRI]`).
2. O processo precisa de ao menos 3 partes: a seleção exige parte nos dois polos e não pode levar todas as partes
   (`validarProcesso`). Selecionar também 1 assunto.
3. Classes criminais chamam `ProcessoTrfHome.criarProcessoCriminal` (POST `/criminal/api/v2/processos`). Exige
   rascunho criminal com local do fato e procedimento de origem, e o microsserviço Criminal respondendo. Qualquer
   erro ali faz rollback de todo o desmembramento.
4. Conferir:

```sql
SELECT c.id_processo_trf_conexo AS id_novo,
 (SELECT count(*) FROM client.tb_complemento_segmentado WHERE id_movimento_processo IN
   (SELECT id_processo_evento FROM core.tb_processo_evento WHERE id_processo = c.id_processo_trf_conexo)) AS comp_novo
FROM client.tb_processo_trf_conexao c
WHERE c.id_processo_trf = :id_origem AND c.tp_tipo_conexao = 'DM'
ORDER BY c.id_processo_trf_conexao DESC LIMIT 1;
```

Esperado com a correção: `comp_novo` igual aos complementos dos movimentos ativos da origem.

## Validação em homologação (h06 1G, 15/12/2026, somente SELECT)

Desmembramento de `0002443-31.2010.8.17.0710` (id 5827789) gerou `0104639-34.2026.8.17.2710` (id 8060179), com a
mensagem "Os atributos foram desmembrados para o processo: 0104639-34.2026.8.17.2710".

| Item | Origem (5827789) | Novo (8060179) |
|---|---|---|
| Movimentos ativos | 70 | 71 (inclui "Desmembramento de Feitos") |
| Complementos segmentados | 61 | 61 (antes da correção: 0) |
| Partes | 4 | 2 (só as selecionadas na tela) |

- Conexão `DM` criada em `tb_processo_trf_conexao` (id 1255154116). Autuação em 15/12/2026 17:12, mesmo órgão
  julgador (877) e mesma classe (176) da origem, status D.
- A mesma origem já tinha sido desmembrada antes, sem a correção, para 8058650 e 8060092 (o 8060092 ficou com 0
  complementos). O 8060179 é o terceiro desmembramento.
- Não verificados: registro do processo no microsserviço Criminal, usuário e localização que executaram o
  desmembramento, e se as 2 partes do novo são as selecionadas.

## Pendências

- Na tentativa local anterior o POST do Criminal devolveu 404 ("No message available") vindo do próprio serviço e
  o `gravar()` fez rollback. Em homologação o commit ocorreu normalmente.
- Processos já desmembrados continuam sem complementos. Corrigir exige script à parte (fora do escopo do chamado).

## Relação com outros mantis

- `mantis-0177600-desmembramento-rascunho-criminal-null`, `mantis-0178476-desmembramento-id-criminal-null` e
  `mantis-0180340-local-fato-procedimento-origem-desmembramento`: mesma tela, parte do Criminal.
