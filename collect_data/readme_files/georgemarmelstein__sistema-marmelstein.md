---
autor: George Marmelstein
projeto: Sistema Marmelstein
licenca: Todos os direitos reservados
ano: 2026
---

# Documentação do Sistema Marmelstein

> **Base de conhecimento curada para construção de sistemas agênticos**

Esta documentação foi consolidada a partir do curso de sistemas agênticos, contendo os 11 guias essenciais organizados em progressão lógica de aprendizado.

---

## Índice dos Documentos

### Vocabulário (Base Conceitual)

| # | Documento | Descrição |
|---|-----------|-----------|
| 01 | [Glossário de Taxonomia](01-glossario-taxonomia-agentes.md) | Definições fundamentais: Agent, MCP, Skill, Command, Tool, Harness |
| 02 | [Glossário de Termos Funcionais](02-glossario-termos-funcionais.md) | Termos específicos: Gate Function, Vibe Coding, Extended Thinking, etc. |

### Design e Organização

| # | Documento | Descrição |
|---|-----------|-----------|
| 03 | [Playbook de Arquitetura](03-playbook-desenhar-arquitetura.md) | Metodologia de 5 passos para desenhar sistemas agênticos |
| 04 | [Estrutura de Projeto](04-guia-pratico-estrutura-projeto.md) | Como organizar pastas, arquivos e gestão de contexto |

### Artefatos e Filosofia

| # | Documento | Descrição |
|---|-----------|-----------|
| 05 | [Commands, Skills e Agents](05-guia-commands-skills-agents.md) | Taxonomia de artefatos, Hooks, Task Tool, Memória |
| 06 | [Visão Geral do Sistema](06-visao-geral-sistema-agentico.md) | Filosofia: Aumentação, não Automação |
| 07 | [Modelo de Autonomia](07-modelo-assistente-protoagente-agente.md) | Escala L1-L5, métricas, paradoxo da adoção |

### Arquitetura e Padrões

| # | Documento | Descrição |
|---|-----------|-----------|
| 08 | [Arquitetura do Orquestrador](08-arquitetura-orquestrador.md) | Padrão Orchestrator-Workers + 5 padrões Anthropic |

### Implementação

| # | Documento | Descrição |
|---|-----------|-----------|
| 09 | [Prompts Agênticos](09-guia-pratico-prompts-agenticos.md) | Como escrever prompts, Extended Thinking, anti-padrões |
| 10 | [Engenharia de Workflow](10-guia-completo-engenharia-workflow.md) | Design de workflows, validação, resiliência, observabilidade |
| 11 | [Criação de Pipelines](11-guia-criacao-pipelines-agenticos.md) | Implementação de pipelines, padrões, Map-Reduce |

---

## Lógica da Progressão

```
┌─────────────────────────────────────────────────────────────────┐
│  1. VOCABULÁRIO         O que significam os termos?             │
│     (docs 01-02)                                                │
├─────────────────────────────────────────────────────────────────┤
│  2. DESIGN              Como desenhar e organizar?              │
│     (docs 03-04)                                                │
├─────────────────────────────────────────────────────────────────┤
│  3. ARTEFATOS           O que posso criar? Qual filosofia?      │
│     (docs 05-07)                                                │
├─────────────────────────────────────────────────────────────────┤
│  4. ARQUITETURA         Quais padrões usar?                     │
│     (doc 08)                                                    │
├─────────────────────────────────────────────────────────────────┤
│  5. IMPLEMENTAÇÃO       Como escrever e construir?              │
│     (docs 09-11)                                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## Conceitos-Chave

### Os 5 Padrões Anthropic

| Padrão | Quando Usar |
|--------|-------------|
| **Prompt Chaining** | Etapas fixas e sequenciais |
| **Routing** | Classificação e especialização |
| **Parallelization** | Tarefas independentes simultâneas |
| **Orchestrator-Workers** | Decomposição dinâmica |
| **Evaluator-Optimizer** | Refinamento iterativo |

### Filosofia Central

> *"Não é sobre substituir o humano. É sobre potencializar sua análise."*

**Aumentação, não Automação:**
- IA potencializa o humano (não substitui)
- Foco em qualidade decisória (não eficiência cega)
- Insumos qualificados (não resultado automático)
- Transparência (não caixa-preta)

### Princípio Filesystem-First

> *"Files Are All You Need"*

- Dados estruturados em hierarquia de diretórios
- Agentes usam operações Unix (`ls`, `grep`, `cat`)
- Contexto sob demanda (não prompt stuffing)
- Checkpoints auditáveis entre etapas

---

## Como Usar Esta Documentação

1. **Iniciantes**: Comece pelos glossários (01-02) para dominar o vocabulário
2. **Arquitetos**: Foque em design e padrões (03-04, 08)
3. **Desenvolvedores**: Implemente com os guias práticos (09-11)
4. **Referência rápida**: Use os glossários como consulta durante desenvolvimento

---

## Fontes

Esta documentação foi consolidada a partir de:
- Curso de Sistemas Agênticos (Módulos 1-2)
- Building Effective Agents (Anthropic, 2024)
- Multi-Agent Research System (Anthropic, 2025)
- Claude Code Documentation
- AI Engineer Summit 2024-2025

---

*Última atualização: Janeiro 2026*


---
*Sistema Marmelstein | George Marmelstein | Todos os direitos reservados | 2026*
