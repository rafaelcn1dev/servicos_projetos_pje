# Servidores MCP do workspace PJe

| Pasta | O que faz | Setup | Documentação |
|---|---|---|---|
| `postgres/` | Bancos PostgreSQL do PJe (Homologação e Produção: somente leitura; T1: escrita controlada) | `postgres/setup-postgres.bat` | `postgres/README.md` |
| `mantis/` | Leitura de chamados e anexos do Mantis (somente leitura) | `mantis/setup-mantis.bat` | `mantis/README.md` |

Cada pessoa roda o setup uma vez e usa as próprias credenciais. As senhas ficam fora do `mcp.json`:
`~/.pje-db.json` (bancos) e `~/.mantis.env` (Mantis).

Steering relacionado: `.kiro/steering/mcp-banco-dados.md` e `.kiro/steering/mantis-integracao.md`.

## Arquivos legados

`pg_readonly.py` e `pg_readwrite.py`, soltos nesta pasta, são a versão antiga (senha dentro do `mcp.json`,
via `DATABASE_URI`). A versão mantida e usada pelo setup está em `postgres/`. Quem ainda aponta o `mcp.json`
para os arquivos desta pasta continua funcionando; ao rodar o `setup-postgres.bat`, as entradas passam a usar
os de `postgres/`.

Dependências fixadas (não atualizar sem testar): `mcp==1.9.4` e `pydantic==2.10.6`. O SDK `mcp` 2.x removeu a
API usada pelos servidores.
