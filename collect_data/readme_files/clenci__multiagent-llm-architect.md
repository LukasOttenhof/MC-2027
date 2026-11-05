# Principal Architect de IA em Sistemas Multiagente com LLMs

Guia de estudos estruturado para dominar a construção, operação e liderança de sistemas multiagente com LLMs — do nível de engenheiro sênior ao de principal architect.

---

## O que é este guia

Um currículo completo de 19 módulos com conteúdo teórico, exercícios práticos e projetos guiados por um tutor de IA interativo rodando dentro do Claude Code.

A proposta é diferente de um curso convencional: ao invés de assistir aulas, você **estuda com o Claude como tutor**, que explica os conceitos, faz perguntas para verificar sua compreensão, guia os exercícios práticos passo a passo e só avança quando você demonstra ter entendido.

---

## Objetivo de aprendizado

Ao concluir os 19 módulos, você será capaz de:

- Projetar e implementar sistemas multiagente production-ready com LLMs
- Escolher e combinar frameworks (LangChain, LangGraph, CrewAI) de forma fundamentada
- Construir pipelines RAG avançados com avaliação contínua de qualidade
- Aplicar padrões arquiteturais de resiliência, observabilidade e integração corporativa
- Implementar governança, segurança e compliance (GDPR, LGPD, NIST AI RMF) em sistemas de IA
- Liderar decisões técnicas e comunicar arquitetura para diferentes audiências (C-level a engenheiros)

---

## Pré-requisitos

- Familiaridade com uma linguagem de programação (os exercícios podem ser configurados para a linguagem com a qual você tem maior familiaridade — TypeScript, Python ou outra)
- Noções de APIs REST e conceitos básicos de banco de dados
- Conta em pelo menos um provider de LLM (OpenAI, Anthropic ou similar) para os exercícios práticos
- [Claude Code](https://claude.ai/code) instalado e configurado

---

## Estrutura do guia

```
.
├── modulos/              # Conteúdo dos 19 módulos
├── exercicios/           # Código dos exercícios práticos (criado durante o estudo)
├── projetos/             # Código dos projetos práticos (criado durante o estudo)
├── notas/                # Suas anotações por módulo (criadas durante o estudo)
├── curriculum.md         # Roadmap completo com status de cada subtópico
├── concepts.md           # Glossário de conceitos-chave
├── frameworks.md         # Referência de frameworks e ferramentas
├── patterns.md           # Catálogo de padrões arquiteturais com diagramas
└── resources.md          # Papers, livros, documentações e artigos por módulo
```

---

## Os 19 Módulos

| # | Módulo | Foco principal |
|---|--------|----------------|
| 1 | Fundamentos de Agentes e LLMs | Os 4 pilares de agency, orquestrador + especialistas, limitações de LLMs |
| 2 | Arquitetura de Agentes Individuais | Perception, Decision, Memory, Reflection layers |
| 3 | Orquestração e Coordenação Multiagente | Pipelines, DAGs, Event-Driven, Saga, Hierárquico |
| 4 | LLM & Agent Frameworks | LangChain.js, LangGraph, CrewAI — quando usar cada um |
| 5 | CrewAI e Swarm: Frameworks Declarativos | Process.sequential/hierarchical, handoffs, comparativo LangGraph vs CrewAI vs Swarm |
| 6 | Langflow: Design Visual e Monitoramento de Agentes | Canvas, flows RAG e multi-agent, LangSmith, exportação para código |
| 7 | RAG Avançado para Sistemas Multiagente | Multi-query, reranking, hybrid search, avaliação de qualidade |
| 8 | Protocolos de Integração (MCP, A2A) e Ferramentas | Model Context Protocol, Agent-to-Agent, Tool Registry |
| 9 | Sistemas Multiagente para Atendimento Omnichannel | Channel adapters, intent routing, human handoff, multi-turno |
| 10 | Seleção, Avaliação e Operação de LLMs | Circuit breaker, fallback chain, caching, cost optimization |
| 11 | Gestão de Dados, Memória e Telemetria | Polyglot persistence, STM/LTM/Episodic, structured observability |
| 12 | Observabilidade, Monitoramento e Otimização Contínua | Metrics/Logs/Traces, SLI/SLO/Error Budget, anomaly detection |
| 13 | Governança, Segurança e Gestão de Riscos | TRiSM, risk scoring, GDPR/LGPD, Model Cards, Incident Response |
| 14 | Integração com Sistemas Legado e Corporativos | Anti-Corruption Layer, Event Sourcing, Strangler Fig, CQRS |
| 15 | Testes, Qualidade e Validação | Testing Pyramid para IA, Quality Evals, LLM-as-Judge, Regression |
| 16 | Arquitetura de Referência e Design Patterns | Circuit Breaker, Bulkhead, PEC Pattern, C4 Model, ADR |
| 17 | Cloud Deployment de Sistemas Multiagente | Lambda, ECS, Bedrock, GCP, Azure, Secrets Management, cost control |
| 18 | Comunicação Arquitetural e Liderança Técnica | Communication Pyramid, RFC, Design Review, influência sem autoridade |
| 19 | Projeto Integrador Final | AI-Powered Customer Support Platform — 5 fases, 80+ entregáveis |

---

## Como estudar: o tutor interativo

O guia usa uma **skill do Claude Code** chamada `/estudar`. Ela transforma o Claude em um tutor especializado que:

1. Apresenta o conteúdo de cada seção de forma didática (sem copiar o texto verbatim)
2. Faz perguntas para verificar sua compreensão antes de avançar
3. Guia os exercícios práticos passo a passo, criando arquivos e explicando cada etapa
4. Dá feedback nas suas respostas: confirma o correto, corrige o errado, complementa o incompleto
5. Atualiza automaticamente o `curriculum.md` marcando os tópicos concluídos
6. Conecta conceitos entre módulos, reforçando o aprendizado cumulativo

### Como começar

```bash
# Clone o repositório
git clone https://github.com/clenci/multiagent-llm-architect
cd estudos

# Abra no Claude Code
claude
```

Se for seu **primeiro acesso**, execute a skill de onboarding para configurar suas preferências (linguagem, estilo de estudo, etc.) e preparar o ambiente:

```
/novo-aluno
```

Depois disso, para iniciar o estudo de um módulo:

```
/estudar 1
```

O tutor vai apresentar o conteúdo, fazer perguntas e guiar os exercícios.

### Skills disponíveis

| Skill | O que faz |
|-------|-----------|
| `/novo-aluno` | Onboarding inicial — configura preferências e prepara o ambiente |
| `/estudar 1` | Inicia (ou retoma) o estudo do Módulo 1 com tutor interativo |
| `/progresso` | Dashboard visual do progresso em todos os 19 módulos |
| `/revisar circuit breaker` | Consulta rápida de um conceito, padrão ou framework nos arquivos de memória |
| `/recapitular 3` | Revisão rápida de um módulo já estudado com perguntas de retenção |

### Comandos disponíveis dentro do `/estudar`

| Comando | O que faz |
|---------|-----------|
| `próxima seção` | Avança sem perguntas de avaliação |
| `mais detalhes` | Aprofunda o tópico atual |
| `exemplo` | Pede um exemplo adicional |
| `iniciar exercício` | Começa o exercício prático atual |
| `pular exercício` | Passa para o próximo exercício |
| `onde parei` | Resume o progresso na sessão atual |

### Fluxo de uma sessão típica

```
/estudar 3

[Tutor apresenta Módulo 3: Orquestração Multiagente]
[Explica conceitos da seção 1: Por que multiagente?]
[Pergunta: "Quais são as 3 principais motivações para multiagente?"]

> Você responde...

[Tutor avalia sua resposta, corrige se necessário, avança]
[Seção 2: Orquestração centralizada vs. descentralizada]
...
[Exercício 1: Implementar Orquestrador com Planner LLM]
[Tutor cria a estrutura de arquivos, explica o que implementar]

> Você implementa...

[Tutor revisa o código, dá feedback, sugere melhorias]
...
[Avaliação final do módulo]
[curriculum.md atualizado com subtópicos concluídos ✓]
```

---

## Acompanhando sua evolução

### curriculum.md

O arquivo principal de progresso. Cada subtópico usa a notação:

```
- [ ] pendente
- [~] em andamento
- [x] concluído
```

O tutor marca automaticamente os itens como `[x]` após você demonstrar compreensão. Você pode consultar a qualquer momento para ver o que falta.

### Arquivos de memória

O guia mantém 4 arquivos de referência que crescem conforme você avança:

| Arquivo | Conteúdo |
|---------|----------|
| `concepts.md` | Glossário com definições e exemplos de todos os conceitos estudados |
| `frameworks.md` | Referência rápida de cada framework: o que é, quando usar, como instalar |
| `patterns.md` | Catálogo de padrões arquiteturais com diagramas ASCII e princípios de uso |
| `resources.md` | Papers, livros, artigos e documentações organizados por módulo |

### notas/

O tutor cria `notas/modulo-XX.md` **no início de cada sessão** e o atualiza **incrementalmente** ao longo do estudo — a cada seção coberta, a cada exercício concluído, a cada Q&A respondido. Se a sessão for interrompida a qualquer momento, o que foi estudado já está registrado. O arquivo contém:
- Conceitos mais importantes de cada seção (referência rápida)
- Dúvidas que surgiram e suas respostas
- Respostas da autoavaliação revisadas
- Resultados e aprendizados dos exercícios
- Insights e conexões com outros módulos

---

## Configuração do ambiente

### 1. Instale o Claude Code

```bash
npm install -g @anthropic-ai/claude-code
```

### 2. Clone e abra o guia

```bash
git clone <url-do-repo>
cd estudos
claude
```

### 3. Configure o acesso ao LLM

Há duas formas de configurar o Claude Code: via **API direta da Anthropic** (Opção A) ou via **LLM Proxy corporativo** compatível (Opção B). Escolha a que se aplica ao seu contexto.

---

#### Opção A — API direta da Anthropic

A forma padrão. Crie uma conta em [console.anthropic.com](https://console.anthropic.com), gere uma API key e exporte:

```bash
export ANTHROPIC_API_KEY=sua-chave-aqui
```

Modelo recomendado para o guia: `claude-sonnet-4-6` (equilíbrio de qualidade e custo).

---

#### Opção B — LLM Proxy Corporativo

Se você tem acesso a um proxy LLM corporativo compatível com a API da Anthropic
(ex: LiteLLM, AWS Bedrock via proxy, etc.), configure as variáveis de ambiente:

```bash
export ANTHROPIC_BASE_URL="$LLM_PROXY_URL"
export ANTHROPIC_AUTH_TOKEN="$JWT_TOKEN"
export ANTHROPIC_MODEL="claude-sonnet-4-6"
```

O `JWT_TOKEN` deve estar disponível na sessão com um token válido para o proxy.
Os exemplos de código usam o SDK Anthropic normalmente — o proxy é transparente via `ANTHROPIC_BASE_URL`.


---

## Ritmo sugerido

O guia foi projetado para ser flexível, mas como referência:

| Fase | Módulos | Foco |
|------|---------|------|
| Fundamentos | 1–3 | Conceitos core, arquitetura básica, multiagente |
| Frameworks | 4–6 | LangChain, LangGraph, CrewAI, Swarm, Langflow |
| Capacidades Core | 7–9 | RAG avançado, protocolos MCP/A2A, omnichannel |
| Operação | 10–12 | LLMs em produção, dados, observabilidade |
| Maturidade | 13–16 | Governança, integração legado, testes, arquitetura |
| Liderança e Deploy | 17–19 | Cloud deployment, comunicação, projeto final |

Cada módulo tem estimativa de tempo no seu arquivo de conteúdo. Módulos com muitos exercícios (como M6, M8, M9) são mais longos.

---

## Estrutura de um módulo

Cada arquivo em `modulos/` segue esta estrutura:

```
1. Visão Geral — objetivo, pré-requisitos, tempo estimado
2. Conteúdo — teoria organizada em seções com conceitos, diagramas e código
3. Exercícios Práticos — 3-7 exercícios com código completo na linguagem configurada
4. Projeto Prático — projeto de maior escopo com fases e arquitetura
5. Checklist Final — lista de verificação do que deve estar dominado
6. Autoavaliação — perguntas para medir o nível de compreensão
7. Referências — papers, livros e documentações relevantes
```

---

## Projeto final (Módulo 19)

O Módulo 19 é o projeto integrador: uma **AI-Powered Customer Support Platform** que consolida tudo o que foi aprendido em 5 fases:

| Fase | Entregáveis |
|------|-------------|
| 1 — Discovery | Arquitetura C4, ADRs, plano de projeto |
| 2 — Design | Contratos de API, schemas, modelo de dados |
| 3 — Development | Implementação dos 5+ agentes especializados |
| 4 — Beta | Testes, qualidade, observabilidade, ajustes |
| 5 — Rollout | Deploy gradual, monitoramento, documentação final |

O projeto usa todos os padrões do guia: RAG, Saga, Circuit Breaker, PEC, SLI/SLO, TRiSM, C4 Model, ADRs e mais.

---

## Créditos

Criado e mantido por **Cezar Lenci**

---

## Licença

Este guia de estudos é disponibilizado para uso pessoal e educacional.
