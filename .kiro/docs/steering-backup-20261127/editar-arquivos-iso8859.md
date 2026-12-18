# Editar Arquivos com Encoding ISO-8859-1

## Problema

Os arquivos `.java` e `.xhtml` do PJe usam encoding **ISO-8859-1** (não UTF-8). As ferramentas de edição (fsReplace, fsWrite) falham silenciosamente ou corrompem caracteres especiais (ç, ã, â, é, etc.) ao tentar modificar esses arquivos.

## Solução: Programa Java Temporário

Criar um `.java` temporário que lê e escreve o arquivo com `Charset.forName("ISO-8859-1")`, aplicando as substituições necessárias.

### Template

```java
import java.io.*;
import java.nio.charset.Charset;
import java.nio.file.*;

public class FixFile {
    public static void main(String[] args) throws Exception {
        Path path = Paths.get("C:\\devTJPE\\pje\\caminho\\do\\Arquivo.java");
        Charset iso = Charset.forName("ISO-8859-1");

        String content = new String(Files.readAllBytes(path), iso);

        // Localizar trecho original (usar substring unica)
        String oldText = "trecho original exato";
        String newText = "trecho novo";

        if (!content.contains(oldText)) {
            System.out.println("ERROR: oldText not found!");
            return;
        }

        content = content.replace(oldText, newText);
        Files.write(path, content.getBytes(iso));
        System.out.println("Done!");
    }
}
```

### Execução

```bat
set JAVA_HOME=C:\devTJPE\servicos\java\jdk8u232-b09
%JAVA_HOME%\bin\javac FixFile.java
%JAVA_HOME%\bin\java -cp . FixFile
del FixFile.java FixFile.class
```

## Regras Importantes

1. **Nunca usar fsReplace/fsWrite** em arquivos ISO-8859-1 com caracteres especiais — vai corromper.
2. **Sempre usar o programa Java** com `Charset.forName("ISO-8859-1")` para leitura E escrita.
3. **Usar `content.contains(oldText)`** para validar que o trecho existe antes de substituir.
4. **Limpar arquivos temporários** (.java, .class) após execução.
5. **Não usar PowerShell** — a execution policy do sistema é `AllSigned` e bloqueia scripts não assinados.
6. **Não usar parênteses em comandos cmd.exe** dentro de strings — o interpretador trata como agrupamento. Preferir o .java para manipulação de texto.
7. **Usar `findstr /n`** no cmd.exe para localizar linhas antes de editar (ex: `findstr /n "nomeMetodo" Arquivo.java`).

## Arquivos Afetados (Encoding ISO-8859-1)

- `pje-web/src/main/java/**/*.java`
- `pje-web/src/main/webapp/**/*.xhtml`
- `pje-comum/src/main/java/**/*.java`

## Verificação Pós-Edição

```bat
findstr /n "trecho esperado" Arquivo.java
```

Confirmar que o conteúdo novo está presente e na linha correta.
