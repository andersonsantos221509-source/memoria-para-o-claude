# OTIMIZACOES_TOKEN.md
Máxima economia de tokens em LLMs/agentes sem perder qualidade. Pesquisa de 29/12/2026.
Evidência: **[O]** preço/doc oficial · **[A]** benchmark do autor · **[I]** teste independente · **[P]** paper. Números sem tag = não publicados.

## 0. Ordem de adoção (ROI)
1. Sem perda: cache de prefixo → batch → cache exato → projeção/paginação de tool outputs → chamadas paralelas → max_tokens/reasoning effort.
2. Compressão reversível de outputs: Kompressor, Headroom, llmtrim, context-mode.
3. Com perda / roteamento: só após quality gate (A/B no mesmo eval).
Regra: medir **custo por tarefa concluída**, não tokens brutos (AgentDiet: −40–60% input = só −21–36% custo [P]).

## 1. Prompt caching (prefix caching)
| Provedor | Leitura | Escrita | Mínimo | Como |
|---|---|---|---|---|
| [Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | 0,1x (0,05x Opus/Sonnet 5.5–5.6; 0,025x Fable/Mythos) [O] | 1,25x (5 min) · 2x (1 h) | 512 tok | `cache_control` no último bloco estável; até 4 breakpoints |
| OpenAI | 0,1x (0,05x GPT‑6.1) [O] | 1,25x (30 min) · 2,5x (12 h) a partir do GPT‑5.6 | 1.024 tok | Automático; `prompt_cache_key` |
| Gemini | 95% off Gemini 4; até 90% em 3/2.5 [O] | 1,25x a partir de 12/01/2027 no Gemini 4 | 4.096 tok (implícito) | Implícito ou cache explícito |
| xAI | grok‑4.7: US$0,50 vs 2,00/M [O] | — | — | `prompt_cache_key` |
| Self-host | [vLLM APC](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md), [SGLang](https://arxiv.org/abs/2312.07104) até 6,4x throughput [P], [LMCache](https://arxiv.org/abs/2510.09665) até 15x [P] | — | — | `enable_prefix_caching=True` |

Aplicar: estático primeiro (system, tools, docs), dinâmico no fim (data, IDs, msg nova). Ordem de tools e chaves JSON fixa. Não editar turnos anteriores. Não trocar de modelo na sessão. Validar `cache_read_input_tokens` / `cached_tokens`. Compensa a partir do 2º uso.

## 2. Batch / async
50% off Anthropic, OpenAI, Gemini; ~20% xAI [O]. Até 24 h. Na Anthropic soma com cache. Usar em evals, classificação, ETL, relatórios.

## 3. Compressão de tool outputs / JSON / logs
| Ferramenta | Economia | Qualidade | Aplicar |
|---|---|---|---|
| Projeção de campos + paginação + `response_format=concise` ([Anthropic](https://www.anthropic.com/research/writing-tools-for-agents)) | ex. −65% [O] | Sem perda se IDs mantidos | `jq`, filtros, limite de resposta |
| [context-mode](https://github.com/mksglu/context-mode) | −93 a −99,8% bytes no contexto [A] | Sem estudo de tarefa | `claude plugin install context-mode@context-mode` |
| [token-optimizer-mcp](https://github.com/ooples/token-optimizer-mcp) | 0,71x custo SWE‑bench Verified (0,63x modo aprendido) [A] | 7/7 resolvidos c/ e s/ | `/plugin marketplace add ooples/token-optimizer-mcp` → `/plugin install token-optimizer@token-optimizer` (Node 22.18+) |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | −21 a −57% input (4 cenários); 90%+ em JSON/logs repetidos [A] | GSM8K igual; TruthfulQA no ruído | `pip install headroom-ai` → `headroom wrap claude` ou proxy :8787 |
| [llmtrim](https://github.com/fkiene/llmtrim) | −31% input, −66% custo ida/volta (112 A/B) [A]; −74% output não medido ao vivo | 78,9→82,2%; GSM8K −8 p.p. no preset raciocínio | `npm i -g @llmtrim/cli@latest && llmtrim setup`; preserva cache |
| [OptScale Kompressor](https://github.com/hystax/optscale-kompressor) | −22,7% custo Codex; −20% Claude Code [A] | 81,1 vs 82,2%; 90,6 vs 89,9% | Proxy local; reversível; preserva cache |
| [RTK](https://github.com/rtk-ai/rtk) | até −90% saída de comandos [A, alegado] | Não publicada | `brew install rtk && rtk init` |
| [Tokenfold](https://github.com/snchimata/tokenfold) | −49,7% (dados sintéticos) [A] | Reversível | `npm i -g tokenfold` |
| [LogPare](https://github.com/logpare/logpare) | −60 a −90% logs [A] | Não medida; repo pequeno | Agrupar linhas repetidas, erros literais |
| [MCP Compressor](https://github.com/atlassian-labs/mcp-compressor) | Comprime definições de MCP grandes | +1 chamada p/ schema | Proxy; `--shrinkfit` |

## 4. Compressão de prompt/contexto
| Tipo | Ferramenta | Economia | Qualidade |
|---|---|---|---|
| Lexical | JSON minificado; [PromptMin](https://github.com/DelvyG/promptmin) | JSON −32,9% vs formatado; PromptMin 2,2–23,9% [A] | Minificar = sem perda |
| Model-based | [LLMLingua‑2](https://github.com/microsoft/LLMLingua) | 2–5x, latência 1,6–2,9x menor [P]; série até 20x | LongBench 39,1 vs 34,6; risco em literalidade; quebra cache se no prefixo |
| Model-based | [LongLLMLingua](https://github.com/microsoft/LLMLingua) | 1/4 dos tokens, +21,4% em RAG [P] | — |
| Model-based | [Selective Context](https://arxiv.org/abs/2310.06201) | −50% custo do contexto [P] | −0,023 BERTScore |
| Semântica | [RECOMP](https://arxiv.org/abs/2310.04408) | docs a até 6% do tamanho [P] | Perda mínima |
| Soft tokens | [Gist](https://arxiv.org/abs/2304.08467) 26x; [ICAE](https://arxiv.org/abs/2307.06945) 4x; [500xCompressor](https://arxiv.org/abs/2408.03094); [xRAG](https://arxiv.org/abs/2405.13792) [P] | — | Só modelo próprio; 500x retém 62–73% |
| Código | [Aider repomap](https://aider.chat/docs/repomap.html) (~1k tok), Repomix `--compress`, [Serena](https://github.com/oraios/serena) | — | Mapa p/ navegar, arquivo inteiro p/ editar |

LLMLingua: `pip install llmlingua`, só prosa longa (RAG, transcrições), nunca código/instruções críticas.

## 5. Formato e controle de saída
| Técnica | Economia | Qualidade | Aplicar |
|---|---|---|---|
| [Caveman](https://github.com/JuliusBrussee/caveman) | sessões −42,9%, 32/32 aprovadas [A]; JetBrains −8,5% output [I] | p=0,82 sem perda | `npx @caveman-ai/cli@latest`. Não comprimir prompt do usuário (Cavewoman, arXiv 2606.24083: aumenta custo) |
| [Reasoning effort](https://www.vals.ai/research/reasoning-effort) baixo | Opus 5.5: 80% da nota c/ 16% custo; Grok 4.7: 86% c/ 16% [I] | Cai: calibrar por tarefa | Menor nível que passa no eval |
| [Chain of Draft](https://arxiv.org/abs/2502.18600) | ≤7,6% dos tokens do CoT [P] | Igual/melhor que CoT | Rascunhos mínimos de raciocínio |
| [Token-efficient tool use](https://docs.claude.com/en/docs/agents-and-tools/tool-use/token-efficient-tool-use) | −14% output médio, até −70% [O] | — | Checar suporte do modelo |
| [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) | Evita retries | 100% aderência vs <40% (OpenAI) [O] | Schema enxuto |
| [TOON](https://github.com/toon-format/toon) | −42,6% vs JSON formatado; −14,5% vs compacto [A] | 72,2 vs 71,4%; perde em aninhado/esparso (+127%) [I] | Só listas uniformes; `npx @toon-format/cli --stats` |
| `max_tokens` + "resposta primeiro, sem preâmbulo" | — | — | Sempre |
| Predicted outputs | Só latência; desligamento 14/01/2027 [O] | — | Não usar |

## 6. Cache de respostas
- **Exato primeiro**: [LiteLLM](https://docs.litellm.ai/docs/proxy/caching), [Portkey](https://docs.portkey.ai/docs/product/ai-gateway/caching) (`cache.mode=simple`), [Helicone](https://docs.helicone.ai/features/advanced-usage/caching.md) (`Helicone-Cache-Enabled: true`), [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/features/caching/), [OpenRouter](https://openrouter.ai/announcements/response-caching) (`X-OpenRouter-Cache: true`, acerto = 0 tok), [Bifrost](https://docs.getbifrost.ai/features/semantic-caching). TTL + chave por usuário.
- **Semântico** ([GPTCache](https://github.com/zilliztech/GPTCache), RedisVL `SemanticCache`, LiteLLM): acerto real 20–45% [I]; limiar estrito = 5–27% ([OpenRouter](https://openrouter.ai/blog/tutorials/semantic-caching/)) [A]; limiar 0,75 errou. [vCache](https://arxiv.org/abs/2502.03771): limiar aprendido, até 12,5x mais acertos e 26x menos erros [P]. Só FAQ.

## 7. Roteamento
| Ferramenta | Economia | Qualidade |
|---|---|---|
| [RouteLLM](https://github.com/lm-sys/RouteLLM) | −85% MT‑Bench, −45% MMLU, −35% GSM8K [P]; agentes −31 a −44%, −72% com roteador de trajetória | 95% do GPT‑4; repo parado desde 08/2024 |
| [FrugalGPT](https://arxiv.org/abs/2305.05176) (cascata) | até −98% [P, 2023] | Iguala melhor modelo |
| [RouterArena](https://arxiv.org/abs/2510.00202) | Not Diamond −33% vs GPT‑5 [I] | −6 p.p. precisão |
| `openrouter/auto` | MMLU Pro US$393→141 | −1,4 pt; +87,6% custo no DSQA |
| [Arch-Router 1.5B](https://arxiv.org/abs/2506.16655) | — | 93% acerto de rota, 51 ms [P] |
| [kNN router](https://arxiv.org/abs/2505.12601) | — | Iguala roteadores complexos [P] |
Aplicar: barato primeiro, escalar se validação falhar; não trocar modelo no meio da sessão (cache é por modelo).

## 8. Agentes
| Técnica | Economia | Qualidade | Aplicar |
|---|---|---|---|
| [LLMCompiler](https://arxiv.org/abs/2312.04511) chamadas paralelas | 6,7x menos custo, 3,7x latência vs ReAct [P] | até +9% | Grafo de chamadas; independentes em paralelo |
| [Programmatic tool calling](https://www.anthropic.com/research/advanced-tool-use) | −37% tokens [O] | GIA 46,5→51,2% | `code_execution` + `allowed_callers` |
| [Tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md) | >85% menos definições [O] | Mantém escolha | `defer_loading: true` em tools raras |
| [Código com MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) | ex. 150k→2k [O] | — | Tools como APIs de código |
| [Edição de contexto + memória](https://claude.com/resources/articles/context-management) | −84% em 100 turnos [O] | +39% desempenho | Limpar tool results antigos; memória em arquivo |
| [AgentDiet](https://arxiv.org/abs/2509.23586) | −40–60% input; −21–36% custo [P] | Igual | Remover info inútil/expirada da trajetória |
| [BATS](https://arxiv.org/abs/2511.17006) orçamento visível | Melhor custo‑desempenho [P] | Supera baseline c/ orçamento 5 | Mostrar orçamento restante a cada passo |
| [BAGEN](https://arxiv.org/abs/2606.00198) parada antecipada | −28 a −64% em trajetórias falhas [P] | — | Parar sem progresso |
| Limites: `max_turns` ([Agents SDK](https://github.com/openai/openai-agents-python/blob/main/docs/running_agents.md)), [`task_budget`](https://platform.claude.com/docs/en/build-with-claude/task-budgets) | Corta pior caso [O] | Baixo demais quebra tarefas | Sempre definir |
| Compactação ([Claude](https://platform.claude.com/docs/en/build-with-claude/compaction), [OpenAI](https://developers.openai.com/api/docs/guides/compaction/), Claude Code `/compact`, `/clear`) | — | Retenção 3,35–3,70/5 ([Factory](https://factory.com/news/evaluating-compression)) | Preservar arquivos, decisões, erros |
| Subagentes | Devolvem 1–2k ao principal [O] | Multiagente ~15x total | Só p/ leituras volumosas; modelo barato |

## 9. Gateways e quality gates
- Gateways: [LiteLLM proxy](https://docs.litellm.ai/docs/proxy/budgets) (`max_budget`, `budget_duration`), Portkey, Helicone, OpenRouter, Bifrost, Cloudflare AI Gateway.
- Quality gates: [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) (asserções + `type: cost` no CI), [DeepEval](https://deepeval.com/docs/evaluation-unit-testing-in-ci-cd) (`deepeval test run`), [OpenAI Evals](https://github.com/openai/evals), [Braintrust](https://www.braintrust.dev/foundations/comparing-experiments). Toda otimização = baseline vs variante no mesmo set.

## 10. Tokenização
Português ≈1,53 tok/palavra vs 1,23 inglês (~24% a mais; arXiv 2605.24718). System prompts em inglês economizam. Contar com tokenizer do provedor.

## 11. Checklist para system prompts (copiar)
```
TOKEN ECONOMY DEFAULTS (never trade away task success)
1. Measure: log input, cached input, cache writes, output and reasoning tokens, and cost per completed task. Keep a change only if success rate holds on an A/B eval (quality gate).
2. Cache the prefix: stable instructions, tool schemas and reference docs first; timestamps, IDs and the new message last. Fixed tool and JSON key order. Never edit earlier turns.
3. Verify cache hits in usage fields (cache_read_input_tokens / cached_tokens).
4. Just-in-time context: read only what the step needs; never paste whole files, logs or pages when a slice, query or field projection answers it.
5. Trim tool results: project fields, paginate, dedupe, cap long outputs, keep originals retrievable (reversible compression first).
6. Small, stable tool list; defer rarely used tools.
7. Fewer tool calls: run independent calls in parallel; batch work in code instead of many round trips.
8. Budgets: set max turns/steps and a token budget; show remaining budget each step; stop or hand back when no progress.
9. Compact long sessions: drop stale/redundant tool output, summarize preserving files, decisions and errors; durable facts to memory files; bulky reads to sub-agents returning short summaries (only when worth the extra total).
10. Output: max_tokens, answer first, no preamble or restating, structured outputs for machine-read results, lowest reasoning effort that passes the eval.
11. Compact formats (TOON/compact JSON/CSV) for uniform tables only if accuracy holds.
12. Route easy work to cheaper models or cascade (cheap first, escalate on failed check); don't switch models mid-session (breaks cache); batch offline jobs.
13. Exact response cache (TTL, per-user key) first; semantic cache only for FAQ traffic with a strict/learned threshold.
14. Never compress the user's prompt into broken grammar; shorten outputs and tool results instead.
15. Count with the provider tokenizer; non-English costs more (Portuguese ~24% more than English).
```
