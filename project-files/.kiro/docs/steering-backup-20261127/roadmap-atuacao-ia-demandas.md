---
inclusion: manual
---

# Roadmap — Atuação com IA em Demandas do PJe/TJPE

> Visão única do fluxo completo: do recebimento à entrega, com contexto, método e governança.
>
> **Tecnologia a serviço da Justiça, para uma sociedade mais justa.**

Documento de metodologia de trabalho para atuação assistida por IA em demandas do PJe.
Transcrição estruturada do roadmap visual do TJPE. Use como guia de processo — do
entendimento da demanda até a evolução pós-entrega.

---

## Visão Geral do Fluxo

```
ENTRADAS ──> [0. PREPARAÇÃO] ──> 1. ENTENDER ──> 2. ANALISAR ──> 3. PROJETAR ──> 4. ORQUESTRAR ──> 5. EVOLUIR ──> SAÍDAS
                                    │              │              │              │              │
                                    G1             G2             G3             G4             G5
                              (contexto      (modelo de     (decisão       (autorização   (encerramento
                               mínimo)        análise)       técnica)       humana)         + lições)

              ▲                                                                              │
              └──────────────── APRENDER E AJUSTAR (melhoria contínua) ◄─────────────────────┘
                        "Realmente o processo a cada nova evidência"
```

### Entradas da Demanda
- Mantis / Chamado
- Usuário / Área de Negócio
- Incidente / Observação
- Melhoria / Dúvida
- Exploração
- Demanda Institucional

### Saídas da Demanda
- Solução implementada
- Demanda atendida
- Monitoramento ativo
- Lição aprendida registrada
- Documentação registrada
- Métricas e confiabilidade

---

## As 6 Fases (0 a 5)

### Fase 0 — PREPARAÇÃO
| Aspecto | Detalhe |
|---|---|
| **Objetivo** | Garantir que todo o trabalho esteja ancorado no ambiente correto e nas versões reais |
| **Procedimentos** | Preencher ficha de ambiente; confirmar branch/commit; confirmar ambiente; revalidar integrações (stack e integrações) |
| **Artefato principal** | Cabeçalho de controle da demanda |
| **Estado alcançado** | RECEBIDA |

### Fase 1 — ENTENDER (observar + contextualizar)
| Aspecto | Detalhe |
|---|---|
| **Marco** | P1 — Congelar o contexto da demanda |
| **Gate** | G1 — Contexto mínimo |
| **Objetivo** | Transformar o relato em problema verificável e alinhado ao valor. Contexto antes do código |
| **Procedimentos** | Preencher ficha de contexto; capturar evidências iniciais; validar valor em risco; alinhar com o usuário |
| **Artefato principal** | Ficha de contexto + frase de valor |
| **Estado alcançado** | CONTEXTUALIZADA |

### Fase 2 — ANALISAR (explicar + validar)
| Aspecto | Detalhe |
|---|---|
| **Marcos** | P2 — Mapear o fluxo fim a fim; P3 — Coletar/classificar evidências; P4 — Construir/testar hipóteses |
| **Gate** | G2 — Modelo explicativo |
| **Objetivo** | Explicar o comportamento com evidências classificadas e hipóteses testadas |
| **Procedimentos** | Causa raiz confirmada; coletar evidências E1-E8; construir hipóteses H0-H4; testar e refutar cada hipótese; consolidar modelo explicativo |
| **Artefato principal** | Dossiê de análise (modelo explicativo) |
| **Estado alcançado** | EM INVESTIGAÇÃO → DIAGNÓSTICO SUSTENTADO/COMPROVADO |

### Fase 3 — PROJETAR (decidir + propor)
| Aspecto | Detalhe |
|---|---|
| **Marco** | P5 — Projetar a solução em 4 camadas |
| **Gate** | G3 — Decisão técnica |
| **Objetivo** | Propor a menor intervenção segura no lugar certo, com plano de prova e reversão |
| **Procedimentos** | Escolher camada de mudança; propor solução em 4 camadas; definir plano de prova; definir reversão e risco |
| **Artefato principal** | Proposta de solução (4 camadas) |
| **Estado alcançado** | SOLUÇÃO PROPOSTA |

### Fase 4 — ORQUESTRAR (decidir + preparar)
| Aspecto | Detalhe |
|---|---|
| **Marcos** | P6 — Preparar implementação; P7 — Submeter à decisão humana; P8 — Executar com autorização |
| **Gate** | G4 — Autorização humana |
| **Objetivo** | Preparar e executar a mudança apenas com autorização humana |
| **Procedimentos** | Criar branch e plano de mudança; gerar diff + scripts + docs; submeter para decisão; executar e registrar evidências |
| **Artefato principal** | Decisão + Diff + Scripts + Evidências + Logs |
| **Estado alcançado** | DECISÃO HUMANA → IMPLEMENTAÇÃO AUTORIZADA |

### Fase 5 — EVOLUIR (validar + aprender)
| Aspecto | Detalhe |
|---|---|
| **Marco** | P9 — Validar, encerrar e aprender |
| **Gate** | G5 — Encerramento validado |
| **Objetivo** | Validar resultado, medir confiança e capturar aprendizado para evitar recorrência |
| **Procedimentos** | Executar plano de prova; confirmar remediação; registrar métricas D1-D4; capturar lições aprendidas; monitorar se necessário |
| **Artefato principal** | Relatório de validação + índice de confiança + lições |
| **Estado alcançado** | CONCLUÍDA / MONITORADA |

---

## Elementos Transversais (sempre ativos)

### Escala de Esforço (D1–D4)
| Nível | Descrição |
|---|---|
| **D1** | Trivial |
| **D2** | Baixo |
| **D3** | Médio (análise dedicada) |
| **D4** | Alto (mudança profunda / investigação) |

> A escala orienta profundidade de análise e a regra de parada.

### Cadeia de Evidências (E1–E8)
| Código | Fonte |
|---|---|
| **E1** | Relato do usuário |
| **E2** | Estado do ambiente |
| **E3** | Reprodução |
| **E4** | Log / Query |
| **E5** | Código-fonte |
| **E6** | Histórico (Git) |
| **E7** | Métricas (JBPM) |
| **E8** | Integração (perfil) |

> Quanto mais à direita, maior o custo/valor. Tornar rastreável cada evidência.

### Hipóteses Concorrentes (H0–H4)
| Código | Significado |
|---|---|
| **H0** | Sem causa (baseline) |
| **H1** | Causa provável |
| **H2** | Causa plausível |
| **H3** | Causa possível |
| **H4** | Causa refutada |

### Causalidade (princípio)
| Conceito | Descrição |
|---|---|
| **Co-ocorrência** | Não é causa |
| **Mecanismo** | Como (o caminho) |
| **Evidência** | Prova |

> "Encontrar o código, não a causa. É preciso provar que ele existe e produz o efeito."

---

## Fronteira IA ↔ Humano

### IA (PODE, DEVE E FAZER)
- Ler código, logs e dados
- Mapear fluxos e dependências
- Coletar e classificar evidências
- Construir e testar hipóteses
- Propor soluções e alternativas
- Gerar diff, scripts e documentos
- Sugerir testes e cenários
- Medir confiança (D1-D4)
- Registrar aprendizado

### HUMANO (DECIDE E AUTORIZA)
- Definir o valor e o risco
- Decidir a que aprofundamento
- Aceitar ou rejeitar hipóteses
- Escolher a solução
- Autorizar qualquer mudança
- Aprovar execução em produção
- Validar resultado com o usuário
- Assumir o risco residual
- Encerrar a demanda

---

## Padrões e Antipadrões

### Padrões (FAZER)
- ✅ Contexto antes do código
- ✅ Fluxo 1a-2c mapeado
- ✅ Evidências antes de hipótese
- ✅ Hipóteses concorrentes
- ✅ Menor intervenção possível
- ✅ Plano de prova e reversão
- ✅ Não validar com o usuário
- ✅ Decisão humana registrada
- ✅ Aprendizado registrado

### Antipadrões (EVITAR)
- ❌ Pular contexto e ir direto ao código
- ❌ Hipótese única sem evidência
- ❌ Mudança sem plano de prova
- ❌ Intervenção insegura
- ❌ Não registrar decisão
- ❌ Não validar resultado
- ❌ Não confiar
- ❌ Não registrar aprendizado

---

## Checklist de Passagem de Fase

| Gate | Pergunta-chave |
|---|---|
| **G1** | Ficha completa e valor em risco validado? |
| **G2** | Modelo explicativo com hipótese testada e falha + evidências (E1-E8)? |
| **G3** | Decisão técnica com plano de prova e reversão? |
| **G4** | Autorização humana registrada + implementação registrada? |
| **G5** | Não repetível: validação registrada e monitoramento definido? |

> Se **NÃO** → voltar para APRENDER e AJUSTAR.

---

## Regra de Parada (STOP)

**PARAR e escalar quando:**
- Valor em risco excede o esforço D4
- Risco não avaliável sem reversão
- Impacto crítico sem plano de prova
- Conflito entre perfis/ambientes
- Dependência externa indisponível
- Não repetível após múltiplas tentativas

> Escalar para líder / arquiteto responsável.

---

## Critérios de Conclusão

- Ocorrência não repetível → **Demanda ANCORADA, PROVADA e ENTREGUE.**
- Plano de prova executado e aprovado
- Resultado validado
- Confiança adequada (D1 a D4)
- Lições aprendidas registradas
- Documentação registrada
- Lições aprendidas registradas
- Se necessário, monitoramento ativo

---

## Comandos-Chave (exemplos)

```bash
mvn -T ... clean install -Pdskip Tests   # build / rebuild
git bisect start                          # investigar regressão por histórico
git log -p ...                            # histórico do arquivo
psql ... 127.0.0.1 -p 6432 -U ...         # acesso ao banco
flyway migrate                            # aplicar migrações
```

> (Exemplos ilustrativos — adaptar aos comandos reais do ambiente; ver
> `GUIA-INICIO-RAPIDO.md` e `ambiente-desenvolvimento.md`.)

---

## Princípios

- **Rastreabilidade** — toda conclusão apoiada em evidência
- **Causalidade** — provar o mecanismo, não só a correlação
- **Menor intervenção** — mudar o mínimo necessário no lugar certo
- **Decisão humana** — nenhuma mudança sem autorização
- **Reprodutibilidade** — resultado verificável
- **Aprendizado contínuo** — capturar lição a cada iteração

---

## Legenda

| Símbolo | Significado |
|---|---|
| Estado | Estado da demanda ao longo do fluxo |
| Fase | Uma das 6 fases (0-5) |
| Auxiliar | Elemento de apoio |
| Procedimento | Passo executável |
| Fluxo principal | Caminho padrão entre fases |
| Gate | Ponto de verificação de passagem (G1-G5) |
| Artefato | Documento/entregável produzido |
| Ciclo de aprendizado | Retorno "Aprender e Ajustar" |

---

## Referências à Metodologia

| Documento | Papel |
|---|---|
| `.kiro/steering/` (este diretório) | Contexto técnico e fixes já realizados |
| `GUIA-INICIO-RAPIDO.md` | Preparação de ambiente (Fase 0) |
| `problemas-recorrentes.md` | Base para hipóteses (Fase 2) |
| `MANTIS-*` / `mantis-*` / `fix-*` | Registros de aprendizado (Fase 5) |
