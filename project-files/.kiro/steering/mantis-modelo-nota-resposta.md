---
inclusion: manual
---
# Modelo de nota para o Mantis (estilo do desenvolvedor)

Usar quando o usuário pedir "resumo como se fosse eu escrevendo para colocar no mantis".
Referência real: `mantis-0179119-remessa-nonunique-storage-duplicado`.

## Estilo

- Primeira pessoa, direto, sem títulos em markdown nem negrito. Texto corrido em parágrafos curtos.
- Sem listas longas, sem seção "Causa/Encaminhamento" rotulada. Só rótulos pontuais como
  "Confirmação com o <nome>", "Observação" e "Querys usadas".
- Citar nomes técnicos exatos (classe.método, hash, ids de documento, exceção, código de erro).
- Dizer quem fez o quê pelo nome (ex.: "Orientei o Klinger para passar para o usuário...").
- Não falar de alteração de código nem de causa raiz de infra que não foi confirmada.
- Não incluir o que não ajuda o leitor do chamado (ruídos de log, decisões internas de código).

## Estrutura

1. Fluxo da falha: o que o 2G/serviço recebe e como a falha aparece.
2. Por que o erro exibido é diferente do erro real (quando houver mascaramento).
3. Dados de produção: ids, situação (ativo/inativo), datas, tamanho, MD5.
4. Interpretação do dado (o que é esperado e o que é o problema real).
5. "Confirmação com <nome>": o que o usuário viu.
6. Orientação passada ao usuário e se há risco residual.
7. "Observação": outros itens que podem falhar depois.
8. "Querys usadas": SQL com comentário de uma linha explicando. Filtros opcionais ficam em
   `/* ... */`.

## Regras para as queries da nota

- Informar o número do processo e, quando já conhecido, o hash/id específico do erro.
- Deixar a variação mais ampla (ex.: todos os hashes repetidos do processo) comentada.
- Somente leitura; indicar o banco consultado se for relevante (ex.: `pje_jud1g_p`).
