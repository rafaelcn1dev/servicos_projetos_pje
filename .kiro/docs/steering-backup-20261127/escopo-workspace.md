# Escopo do Workspace

## Diretório único de trabalho

O único diretório válido para qualquer ação é o workspace aberto: `c:\dev\pje`.

- Todas as leituras, buscas, edições, criação de arquivos e comandos devem ocorrer dentro de `c:\dev\pje`.
- **NUNCA** atuar em `c:\devTJPE\pje` nem em qualquer outro caminho fora de `c:\dev\pje`.
- `c:\devTJPE\pje` é um clone/cópia diferente do projeto e **não** deve ser lido, modificado, nem usado como referência.

## Regra para caminhos

- Se um arquivo for referenciado por um caminho que comece com `c:\devTJPE\pje\...`, traduza mentalmente para o equivalente em `c:\dev\pje\...` e atue apenas neste último.
- Exemplo: `c:\devTJPE\pje\pje-web\src\...` → atuar em `c:\dev\pje\pje-web\src\...`.
- Prefira caminhos relativos ao workspace sempre que possível; quando usar caminho absoluto, ele deve começar com `c:\dev\pje`.

## Quando houver ambiguidade

- Se o usuário abrir ou referenciar um arquivo de `c:\devTJPE\pje`, avise que o escopo é `c:\dev\pje` e aplique a mudança no caminho equivalente dentro de `c:\dev\pje`.
