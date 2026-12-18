---
inclusion: always
---
# Humanizer em textos gerados

Todo texto em prosa que eu gerar deve passar pelo skill `humanizer` antes de ser entregue. Isso vale para respostas no chat, mensagens de commit sugeridas, descrições de PR, comentários para Mantis, documentação e qualquer outro texto escrito para leitura humana.

- Ativar o skill `humanizer` (via `disclose_context`) no início da sessão, se ainda não estiver ativo.
- Escrever já seguindo as regras dele: sem contrastes "não é X, é Y", sem frases de efeito no fim, sem listas forçadas de três itens, sem travessões em excesso, sem linguagem de vendas e sem rótulos em negrito desnecessários.
- Manter o significado original. O skill ajusta o estilo, não o conteúdo.
- Responder em português do Brasil.

## Exceções

O skill não se aplica a código, SQL, comandos de terminal, logs, mensagens de erro citadas e arquivos de configuração. Esses conteúdos ficam como estão.
