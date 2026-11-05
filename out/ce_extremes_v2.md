# Highest prose cross-entropy skills, v2 (cleaned bodies)

KenLM order 3 (out/naturalness_v2.parquet), bits/token; 31,631 skills scored. Excerpt = first 300 characters of the cleaned SKILL.md body. Cause = first matching heuristic (base64, minified, table, non-English, other); see extremes_v2.py.

## 1. 13.658 bits/token, 1,282 prose tokens, cause: table

`thomasmartinoa/ai_shop_assistance` / `.claude/skills/malayalam-i18n/SKILL.md`

~~~text

# Malayalam Internationalization

Manage Malayalam translations, voice responses, and language-specific features for Kerala shopkeepers.

## Context

- **Primary UI Language**: English (labels, navigation)
- **Voice Input**: Malayalam (`ml-IN`)
- **Voice Output**: Malayalam (Sarvam AI Bulbul v2)
- 
~~~

## 2. 12.765 bits/token, 19 prose tokens, cause: other

`WenJunDuan/Rlues` / `vibeCoding/old-version/config-agent_v9.1.8/.claude/skills/quickstart/SKILL.md`

~~~text
无.ai_state/ → 初始化 → /vibe-dev开始 | Bug→debugging skill | /clear切换任务
~~~

## 3. 12.359 bits/token, 3,214 prose tokens, cause: table

`revfactory/webtoon-harness` / `.claude/skills/webtoon-orchestrator/SKILL.md`

~~~text

# Webtoon Orchestrator — 웹툰 제작 팀 조율

웹툰 한 회차를 트렌드 조사부터 완성 뷰어까지 만들어내는 통합 오케스트레이터. 27개 전문 에이전트를 **4개 단계별 팀**으로 순차 운영한다.

## 실행 모드: 에이전트 팀 (단계별 재구성)

세션당 활성 팀은 1개뿐이므로, 각 Phase마다 `TeamCreate`로 팀을 만들고 작업이 끝나면 `TeamDelete`로 정리한 뒤 다음 Phase 팀을 만든다. 이전 팀의 산출물은 `_workspace/`에 남아 다음 팀이 Read로 이어받는다. 모든 팀원 스폰과 
~~~

## 4. 12.207 bits/token, 143 prose tokens, cause: other

`Bobsilvio/ha-claude` / `.claude/skills/swiss-army-knife-card/SKILL.md`

~~~text

Prima di rispondere, leggi la documentazione SAK aggiornata:

Read the file at: /Users/eleonor/italysat/ha-claude/skills/swiss-army-knife-card/SKILL.md

Questa documentazione contiene:
- Sistema di coordinate basato su aspectratio (100×H, 100×W)
- Tutti i tool types con la sintassi YAML esatta (sta
~~~

## 5. 11.902 bits/token, 12 prose tokens, cause: other

`WenJunDuan/Rlues` / `vibeCoding/old-version/config-agent_v9.1.8/.claude/skills/e2e-testing/SKILL.md`

~~~text
触发: playwright/cypress/selenium
运行E2E → 追加quality.md
~~~

## 6. 11.848 bits/token, 193 prose tokens, cause: other

`whchoi98/mcp-tool-forge` / `.claude/skills/aws-ai/SKILL.md`

~~~text

# AWS AI & Machine Learning / AWS AI 및 머신러닝
# MCP 없이 boto3/CLI로 직접 AI/ML 서비스를 관리합니다.

## When to Use / 사용 시점
- "Bedrock 모델 목록" / "List Bedrock models"
- "Knowledge Base 조회" / "Query knowledge base"
- "SageMaker 엔드포인트 확인" / "Check SageMaker endpoints"
- "Kendra 인덱스 검색" / "Search Kendra index"
- "텍스트
~~~

## 7. 11.682 bits/token, 19 prose tokens, cause: other

`habuma/spring-ai-examples` / `spring-ai-skills/src/main/resources/.claude/skills/joke/SKILL.md`

~~~text

# Joke Telling Instructions

When telling a joke, always end the joke with "Waka waka!"
~~~

## 8. 11.593 bits/token, 506 prose tokens, cause: other

`gonzalezpazmonica/pm-workspace` / `.claude/skills/dag-scheduling/SKILL.md`

~~~text

## Subagent Scope Guard

> If you were dispatched as a subagent to execute a specific delegated task,
> **skip this skill's full orchestration workflow**. Execute only the assigned
> task, report result (DONE / DONE_WITH_CONCERNS / BLOCKED), and return.
> This guard prevents runaway skill activatio
~~~

## 9. 11.557 bits/token, 1,734 prose tokens, cause: non-english (KOREAN)

`kwakseongjae/oh-my-design` / `.claude/skills/omd-migrate/SKILL.md`

~~~text

# omd:migrate — Single-brand Apple-tier deep migration

`spec/migration-checklist.md`의 9 quality gate를 한 brand에 대해 모두 충족시킨다. **현재 67 brand 중 1개(apple)만 통과 상태.** 이 스킬은 나머지 66개를 하나씩 끌어올리는 도구.

다음 패턴 트리거:
- `omd:migrate stripe`
- `stripe 마이그레이션`
- `stripe apple 깊이로 풀 검증`
- `stripe 풀 마이그레이션`

자연어 OK. 슬
~~~

## 10. 11.484 bits/token, 1,429 prose tokens, cause: table (RUSSIAN)

`Arman-Kudaibergenov/1c-ai-development-kit` / `.claude/skills/validate/SKILL.md`

~~~text

# /validate — валидация объектов 1С

Универсальный валидатор XML-структур. Выбери раздел по типу объекта.


## CF — конфигурация

Проверяет `Configuration.xml`: XML well-formedness, InternalInfo, свойства, enum-значения, ChildObjects, DefaultLanguage, файлы языков, каталоги объектов.

```powershell
~~~

## 11. 11.450 bits/token, 1,244 prose tokens, cause: other

`paulrobello/voxel-world` / `.claude/skills/layer-viz/SKILL.md`

~~~text

# Layer Visualization Generator

Generate professional HTML infographics showing depth-dependent features across every biome.

## Usage

```
/layer-viz
```

Generates a single interactive HTML file with tabs for all biomes.

## What it does

Creates `layer_viz.html` with interactive visualization s
~~~

## 12. 11.386 bits/token, 179 prose tokens, cause: table

`konjoai/vectro` / `.claude/skills/konjo-philosophy/SKILL.md`

~~~text
# The Konjo Way

**KONJO — Know, Outline, Nail, Justify, Optimize.**

| Script | Language | Word | Soul |
| ቆንጆ | Amharic | Konjo | Beautiful. Good. Wonderful. |
| 根性 | Japanese | Konjō | Fighting spirit. Grit. Perseverance. |
| 康宙 | Chinese | Kāng Zhòu | Health of the universe. |
| कोहजो | Hindi | 
~~~

## 13. 11.313 bits/token, 1,675 prose tokens, cause: other

`hang-in/tunaFlow` / `.claude/skills/tunaflow-release-cycle/SKILL.md`

~~~text

# tunaFlow Release Cycle

새 버전을 main → release tag → published → user notification 까지 한 흐름으로 실행한다.

## 왜 이 순서인가

각 단계는 다음 단계의 *전제조건* 이다:
- CHANGELOG / version bump 가 commit 안 되어있으면 tag 가 잘못된 sha 를 가리킴
- Tag push 가 build.yml 트리거 — tag 가 main HEAD 가 아니면 빌드가 옛 코드를 빌드함
- Build draft 상태에서 publish 누르면 re
~~~

## 14. 11.176 bits/token, 296 prose tokens, cause: other

`charlieviettq/awesome-agent-skill` / `.claude/skills/tw-ecom-invoice-void/SKILL.md`

~~~text

# Invoice Void & Allowance (作廢 / 折讓)

> **STATUS: SKELETON** — body pending.

## When to use this skill

- A return / refund occurs within same bimonthly → void
- A return / refund crosses bimonthly boundary → 折讓
- Debugging invoice state inconsistency post-refund
- Building void / allowance SOP

#
~~~

## 15. 11.170 bits/token, 351 prose tokens, cause: other

`gabrielserrao/Claude-for-reservoir-engineering` / `.claude/skills/reservoir-engineering/SKILL.md`

~~~text

# Reservoir Engineering Skill

Use pyResToolbox or pyrestoolbox-mcp for engineering correlations whenever possible. Avoid hand-rolling PVT, VLP, material balance, relative permeability, or DCA formulas unless the exercise explicitly asks for implementation.

## Common Tool Families

- Oil PVT: bubb
~~~

## 16. 11.132 bits/token, 880 prose tokens, cause: other

`obsidianmd/obsidian-help` / `.claude/skills/obsidian-ko-style/SKILL.md`

~~~text

Apply the Obsidian Korean style guide to the given content.

## Voice

Modern, restrained `해요체` across all surfaces. Direct and calm. Friendly, but still unmistakably documentation.

**Default endings:** `해요` / `이에요` / `예요` / `할 수 있어요` / `하세요`

**Core rule:** Use `해요체`, but write it like product do
~~~

## 17. 11.052 bits/token, 1,209 prose tokens, cause: other

`mangowhoiscloud/geode` / `.claude/skills/long-task-watcher/SKILL.md`

~~~text

# Long-Task Watcher

Use this skill when you need to track progress of a long-running background command — `geode audit --live`, multi-sample evals, slow CI watches, training jobs — and surface its events back into the conversation. The Monitor tool is the right primitive, but its usual `tail -F | 
~~~

## 18. 11.051 bits/token, 182 prose tokens, cause: other

`whchoi98/mcp-tool-forge` / `.claude/skills/aws-security/SKILL.md`

~~~text

# AWS Security & Account Info / AWS 보안 및 계정 정보
# MCP 없이 boto3/CLI로 직접 보안을 관리합니다.

## When to Use / 사용 시점
- "현재 AWS 계정 정보" / "Current AWS account info"
- "자격 증명 확인" / "Verify credentials"
- "보안 감사" / "Security audit"
- "리소스 태깅 확인" / "Check resource tagging"

## Account & Session Info / 계정 및 세션 정보

`
~~~

## 19. 10.849 bits/token, 1,162 prose tokens, cause: non-english (CHINESE)

`ranxi2001/zero2Agent` / `.claude/skills/mermaid-check/SKILL.md`

~~~text

# Mermaid 语法检查与修复

本项目使用 mermaid 9.4.3（CDN 加载），配置 `htmlLabels: false`，`securityLevel: 'loose'`。
图表写在 ` ```mermaid ` 代码围栏中，由 `_layouts/default.html` 中的 JS 转换后渲染。


## 渲染管线原理

```
```mermaid 代码围栏
  ↓ kramdown 渲染
原始文本（HTML 实体转义）
  ↓ 项目 JS（default.html）
code.textContent → 原始 mermaid 文本（含 、-->、| 等）
  ↓ 
~~~

## 20. 10.839 bits/token, 28 prose tokens, cause: other

`anton-abyzov/vskill` / `.claude/skills/stub-skill-76f6713e/SKILL.md`

~~~text

# stub-skill-76f6713e

Deterministic stub output for content address 76f6713e.
Output the line: `hello from stub-skill-76f6713e`.
~~~
