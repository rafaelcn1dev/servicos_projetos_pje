---
inclusion: manual
---
# Mantis 0180580 - Erro ao assinar decisão/despacho/sentença: "Falha na movimentação do processo"

## Problema

Ao assinar uma minuta ("Minutar sentença [PAJP]", processo `0010569-13.2024.8.17.8201`, ambiente
T02-1G), o magistrado recebe: "Falha na movimentação do processo, favor entrar em contato com a
central de atendimento ao usuário!". Log anexado: `t02-1g-132-j72r9-t02-1g.log` (17/11/2026 14:46).

## Causa

Falha de login na PCP (Plataforma de Comunicações Processuais) durante a movimentação. A assinatura
em si não falha.

1. O fluxo jBPM executa `ComunicacaoProcessualAction.enviarExpedientesLancarMovimentos` (linha ~1312).
2. Ele chama `enviarExpedientesDJE` (linha ~714), que chama `publicadorDJE.publicar(...)`. Neste
   ambiente o publicador é `br.jus.cnj.pcp.conector.PublicadorPCP` (lib externa, fora do repositório).
3. `PCPClient.loginPCP` recebe HTTP 403 `{"message":"Credenciais invalidas"}`. O conector tenta duas
   vezes e lança `PontoExtensaoException: Não foi possível realizar o login na Plataforma de
   Comunicações Processuais. (2a. tentativa)`.
4. O `catch (Exception e)` de `enviarExpedientesDJE` registra "Erro ao publicar expediente no DJE" e
   relança (`throw e`). O jBPM faz rollback e a tela mostra a mensagem genérica.

O mesmo erro aparece novamente, também com duas tentativas, em outro disparo do mesmo fluxo.

## O que verificar

- Credencial do conector PCP do ambiente (usuário/senha vencidos, trocados ou de outro ambiente).
  O login enviado é um CPF. Origem da credencial: configuração do ambiente, não está no código do PJe.
- Se `publicadorDJE == null`, `enviarExpedientesDJE` retorna 0 e a movimentação segue sem erro.

## Pontos de atenção

- O conector grava a senha da PCP em texto puro no stdout (`[PUBLICADOR-PCP] JSON ENVIADO -> ...`).
  Ela ficou exposta no log anexado ao Mantis. Trocar a senha e pedir a remoção desse log ao
  responsável pelo conector.
- Como o erro de publicação é relançado, qualquer indisponibilidade ou credencial inválida da PCP
  impede a movimentação do processo. Mudar isso altera regra de negócio e precisa de decisão.

## Diagnóstico em logs semelhantes

```
grep -n "PUBLICADOR-PCP\|Erro ao publicar expediente no DJE\|Credenciais invalidas" arquivo.log
```

Não colar nem repetir o conteúdo das linhas `JSON ENVIADO`, pois elas contêm a senha.
