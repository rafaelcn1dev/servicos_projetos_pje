# Regras de Git - PJe

## Idioma

**Todas as respostas devem ser em português do Brasil.** Independente do idioma da pergunta do usuário, responder sempre em português do Brasil.

## Encoding ISO-8859-1 (arquivos .java e .xhtml)

Os arquivos `.java` e `.xhtml` do PJe usam encoding **ISO-8859-1** (Latin-1), não UTF-8.

- **NUNCA** editar esses arquivos com as ferramentas de edição de texto padrão
  (str_replace / fs_write / fs_append). Elas tratam o arquivo como UTF-8 e corrompem
  **todos os acentos existentes** (ex.: `não` vira `n�o`, byte `0xE3` vira `EF BF BD`),
  mesmo em linhas que não foram tocadas. Isso polui o `git diff` com alterações espúrias.
- Editar sempre via **programa Java auxiliar** que lê e escreve com
  `Charset.forName("ISO-8859-1")`, compilado com `C:\devTJPE\servicos\java\jdk8u232-b09`.
- Após cada escrita, **verificar a corrupção**: contar ocorrências dos bytes
  `EF BF BD` no arquivo. Se houver qualquer ocorrência, a edição corrompeu — reverter
  com `git checkout HEAD -- arquivo` e refazer.
- Ao localizar trechos no programa Java, usar `content.contains(...)` para validar antes
  de substituir, e considerar o line ending real do arquivo (CRLF vs LF).
- **Atenção com `git checkout HEAD -- arquivo`:** ele sobrescreve index E working tree.
  Se o arquivo tiver alterações não commitadas (staged ou não), elas são perdidas. Antes
  de reverter, confirmar que o conteúdo pode ser recuperado (do HEAD ou reconstruído).
- Após concluir, sempre limpar os arquivos temporários criados (`.java` e `.class`).

## Escopo das Alterações

- Ao fazer um ajuste, alterar **somente o estritamente necessário** para a implementação
  pedida. Não reformatar, reordenar, "limpar" ou mexer em linhas, imports, espaçamento ou
  encoding que não fazem parte da mudança solicitada.
- O `git diff` deve conter apenas as linhas realmente relacionadas ao que foi pedido.

## Commit e Push

**NUNCA fazer commit ou push automaticamente.** O desenvolvedor faz commit e push manualmente.

- Não executar `git commit` (nem com `-m`, `--amend`, ou qualquer variante) a menos que o usuário peça explicitamente e de forma inequívoca ("faça o commit", "commite isso").
- Não executar `git push` em nenhuma hipótese, mesmo que solicitado a fazer commit — push é sempre manual pelo desenvolvedor, salvo pedido explícito e específico para push.
- Operações como `git add`, `git cherry-pick`, `git merge`, `git rebase` podem deixar mudanças staged/no working tree, mas o commit final é responsabilidade do usuário.
- Se uma operação (cherry-pick, merge, revert) precisar de um commit para ser concluída (ex: resolução de conflito), preferir `git reset --soft HEAD~1` ao final para desfazer o commit automático e manter as mudanças staged, avisando o usuário do que foi feito.
- Se não houver como evitar um commit automático durante uma operação (ex: `git cherry-pick --continue`), desfazer o commit com `git reset --soft` imediatamente depois, preservando o índice.
