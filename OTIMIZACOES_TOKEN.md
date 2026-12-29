# Otimização de tokens em LLMs, agentes e bots

**Objetivo:** reunir, em um único guia operacional, as técnicas que reduzem o consumo de tokens e o custo de LLMs e agentes de IA sem reduzir a qualidade, o desempenho, os resultados ou a receita. Cada técnica indica o que é, a economia medida, a evidência de qualidade, quando usar, como configurar e quais cuidados tomar.

**Data da pesquisa:** 29/12/2026. Preços, nomes de modelos e parâmetros de API mudam com frequência; confira a documentação oficial antes de aplicar em produção.

**Legenda de evidência**

| Tag | Significado |
|---|---|
| **[O]** | Preço, documentação ou resultado publicado pelo provedor |
| **[A]** | Benchmark ou alegação do autor do projeto ou da ferramenta |
| **[I]** | Teste independente ou de terceiros |
| **[P]** | Artigo científico ou preprint |

Quando não há número publicado, o texto diz isso. Valores marcados como **cálculo próprio** derivam de números publicados. Os percentuais de economia usam bases diferentes e não devem ser somados. As recomendações de uso sem tag são orientações práticas deste guia.

## Índice

- [1. Ordem de adoção por ROI](#1-ordem-de-adoção-por-roi)
  - [Regra principal: medir o custo por tarefa concluída](#regra-principal-medir-o-custo-por-tarefa-concluída)
- [2. Prompt caching](#2-prompt-caching)
  - [2.1 Estrutura do prompt](#21-estrutura-do-prompt)
  - [2.2 Anthropic](#22-anthropic)
  - [2.3 OpenAI](#23-openai)
  - [2.4 Google Gemini](#24-google-gemini)
  - [2.5 xAI](#25-xai)
  - [2.6 Cache de KV em infraestrutura própria](#26-cache-de-kv-em-infraestrutura-própria)
- [3. Batch e processamento assíncrono](#3-batch-e-processamento-assíncrono)
- [4. Compressão de saídas de ferramentas, JSON e logs](#4-compressão-de-saídas-de-ferramentas-json-e-logs)
  - [4.1 Projeção de campos, paginação e respostas concisas](#41-projeção-de-campos-paginação-e-respostas-concisas)
  - [4.2 Compressores reversíveis e sandboxes](#42-compressores-reversíveis-e-sandboxes)
  - [4.3 Deduplicação e agrupamento de logs](#43-deduplicação-e-agrupamento-de-logs)
- [5. Compressão de prompt e contexto](#5-compressão-de-prompt-e-contexto)
  - [5.1 Lexical](#51-lexical)
  - [5.2 Semântica: resumos e RAG](#52-semântica-resumos-e-rag)
  - [5.3 Baseada em modelo: classificação e remoção de tokens](#53-baseada-em-modelo-classificação-e-remoção-de-tokens)
  - [5.4 Soft tokens](#54-soft-tokens)
  - [5.5 Mapas de código](#55-mapas-de-código)
- [6. Tokenização e idioma](#6-tokenização-e-idioma)
- [7. Formato e controle de saída](#7-formato-e-controle-de-saída)
  - [7.1 Limites, sequências de parada e estilo direto](#71-limites-sequências-de-parada-e-estilo-direto)
  - [7.2 Respostas concisas e Caveman](#72-respostas-concisas-e-caveman)
  - [7.3 Esforço de raciocínio](#73-esforço-de-raciocínio)
  - [7.4 Chain of Draft](#74-chain-of-draft)
  - [7.5 Saídas estruturadas](#75-saídas-estruturadas)
  - [7.6 TOON e outros formatos de dados](#76-toon-e-outros-formatos-de-dados)
  - [7.7 Decodificação especulativa e predicted outputs](#77-decodificação-especulativa-e-predicted-outputs)
- [8. Cache de respostas](#8-cache-de-respostas)
  - [8.1 Cache exato](#81-cache-exato)
  - [8.2 Cache semântico](#82-cache-semântico)
- [9. Roteamento e cascatas](#9-roteamento-e-cascatas)
  - [9.1 Pesquisas e ferramentas](#91-pesquisas-e-ferramentas)
  - [9.2 Diferença de preço entre modelos](#92-diferença-de-preço-entre-modelos)
  - [9.3 Cascata com verificação](#93-cascata-com-verificação)
  - [9.4 Destilação para modelos menores](#94-destilação-para-modelos-menores)
- [10. Otimizações para agentes](#10-otimizações-para-agentes)
  - [10.1 Chamadas paralelas e em lote](#101-chamadas-paralelas-e-em-lote)
  - [10.2 Chamadas programáticas de ferramentas](#102-chamadas-programáticas-de-ferramentas)
  - [10.3 Busca de ferramentas e redução de schemas](#103-busca-de-ferramentas-e-redução-de-schemas)
  - [10.4 Orçamentos e limite de turnos](#104-orçamentos-e-limite-de-turnos)
  - [10.5 Parada antecipada](#105-parada-antecipada)
  - [10.6 Limpeza de trajetória e memória](#106-limpeza-de-trajetória-e-memória)
  - [10.7 Compactação](#107-compactação)
  - [10.8 Subagentes com contexto isolado](#108-subagentes-com-contexto-isolado)
- [11. Gateways, proxies e servidores MCP](#11-gateways-proxies-e-servidores-mcp)
  - [11.1 Orçamentos no LiteLLM](#111-orçamentos-no-litellm)
  - [11.2 MCP Compressor](#112-mcp-compressor)
  - [11.3 Reduzir o custo de MCP no Claude Code](#113-reduzir-o-custo-de-mcp-no-claude-code)
  - [11.4 Quando usar um gateway](#114-quando-usar-um-gateway)
- [12. Controle de qualidade e avaliações](#12-controle-de-qualidade-e-avaliações)
  - [12.1 Protocolo](#121-protocolo)
  - [12.2 Ferramentas](#122-ferramentas)
  - [12.3 Cuidados](#123-cuidados)
- [13. Como aplicar em agentes](#13-como-aplicar-em-agentes)
  - [Passo 1. Medir a linha de base](#passo-1-medir-a-linha-de-base)
  - [Passo 2. Limpar o prompt e as ferramentas](#passo-2-limpar-o-prompt-e-as-ferramentas)
  - [Passo 3. Organizar para cache](#passo-3-organizar-para-cache)
  - [Passo 4. Reduzir o que entra pelo contexto](#passo-4-reduzir-o-que-entra-pelo-contexto)
  - [Passo 5. Controlar o ciclo](#passo-5-controlar-o-ciclo)
  - [Passo 6. Controlar saída e modelo](#passo-6-controlar-saída-e-modelo)
  - [Passo 7. Gerenciar sessões longas](#passo-7-gerenciar-sessões-longas)
  - [Passo 8. Transferir trabalho offline](#passo-8-transferir-trabalho-offline)
  - [Passo 9. Validar e manter](#passo-9-validar-e-manter)
  - [Modelo de ciclo de agente](#modelo-de-ciclo-de-agente)
- [14. O que as IAs/bots devem manter na memória](#14-o-que-as-iasbots-devem-manter-na-memória)
- [15. Checklist para system prompts](#15-checklist-para-system-prompts)
  - [15.1 Bloco completo](#151-bloco-completo)
  - [15.2 Prompt ultracurto padrão](#152-prompt-ultracurto-padrão)
  - [15.3 Verificação antes de publicar um agente](#153-verificação-antes-de-publicar-um-agente)
- [16. Índice completo de fontes](#16-índice-completo-de-fontes)

## 1. Ordem de adoção por ROI

Comece pelo que reduz o custo sem alterar o conteúdo recebido pelo modelo. Avance para técnicas que removem informação somente depois de medir a qualidade.

| Prioridade | Etapa | Risco para a qualidade | Seção |
|---|---|---|---|
| 0 | Instrumentar todas as chamadas e medir o custo por tarefa concluída | Nenhum | 12 |
| 1 | Cache de prefixo com prompt estável | Nenhum | 2 |
| 2 | Batch ou processamento assíncrono para trabalho offline | Nenhum | 3 |
| 3 | Cache exato de respostas | Muito baixo, com TTL adequado | 8 |
| 4 | Projeção de campos, paginação e limites nas saídas de ferramentas | Baixo | 4 |
| 5 | Chamadas paralelas, busca de ferramentas e limites de etapas | Baixo | 10 |
| 6 | Controle de saída, saídas estruturadas e esforço de raciocínio | Baixo a médio | 7 |
| 7 | Compressão reversível de saídas de ferramentas | Baixo a médio | 4 |
| 8 | Compactação, roteamento e compressão de prompt com perda | Médio a alto | 5, 9, 10 |

### Regra principal: medir o custo por tarefa concluída

A métrica de decisão é o **custo total de todas as chamadas dividido pelo número de tarefas concluídas com sucesso**. Inclua novas tentativas, escaladas para modelos maiores, subagentes, recuperação de conteúdo comprimido e escritas de cache.

~~~text
custo por tarefa concluída =
  custo total (entrada sem cache + escrita de cache + leitura de cache + saída + raciocínio)
  / número de tarefas concluídas com sucesso
~~~

- O AgentDiet reduziu os tokens de entrada em 39,9–59,7%, mas o custo total caiu 21,1–35,9% [P] ([artigo](https://arxiv.org/abs/2509.23586)).
- No Caveman, o custo de 32 sessões caiu 42,9% enquanto os tokens de entrada caíram 16,3%, porque as novas saídas de ferramentas eram cobradas como escrita de cache [A] ([repo](https://github.com/JuliusBrussee/caveman)).
- No teste independente da JetBrains, uma única tarefa que ultrapassou a faixa de preço de contexto longo inverteu o custo agregado do experimento [I] ([JetBrains](https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/)).
- Um compressor que altera o prefixo e quebra o cache pode custar mais do que economiza [A] ([OptScale](https://optscale.ai/blog/context-compression-coding-agents)).

Adote uma mudança somente se ela reduzir o custo por tarefa concluída e mantiver a taxa de sucesso no mesmo conjunto de avaliação.

## 2. Prompt caching

O provedor reutiliza o estado calculado (KV cache) de um prefixo idêntico. O modelo continua gerando uma nova resposta; o cache de prompt não reutiliza respostas anteriores [O] ([OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)). É a primeira técnica a aplicar: o desconto é alto e o conteúdo enviado ao modelo não muda.

**Quando usar:** agentes de vários turnos, prompts de sistema longos, muitas ferramentas e documentos consultados repetidamente. A Manus relatou uma proporção média entre entrada e saída de cerca de 100:1 e tratou a taxa de acerto do KV cache como sua métrica mais importante [A] ([Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)).

**Quando não compensa:** prompts únicos, curtos ou que nunca se repetem. Nesses casos, uma escrita de cache mais cara aumenta o custo.

### 2.1 Estrutura do prompt

~~~text
1. Definições de ferramentas (conjunto e ordem fixos)
2. Instruções de sistema / developer (fixas)
3. Documentos de referência e exemplos (fixos)
4. Histórico da conversa (somente acrescentar)
5. Dados variáveis: data e hora, IDs, contexto recuperado para a pergunta
6. Nova mensagem do usuário
~~~

- Mova timestamps, UUIDs e IDs de sessão para a mensagem final. Um único token diferente invalida o cache dali em diante [A] ([Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)).
- Serialize JSON e listas de arquivos sempre na mesma ordem.
- No histórico, apenas acrescente conteúdo. Compacte em momentos definidos, não a cada turno.
- Evite adicionar ou remover ferramentas durante a sessão.
- Fixe o modelo e o esforço de raciocínio por sessão.
- Se várias chamadas paralelas usarem um prefixo novo, envie primeiro uma requisição para criar o cache e só depois libere as demais.

### 2.2 Anthropic

**Economia [O]:** leitura a 0,1x o preço de entrada na maioria dos modelos; 0,05x em Opus 5.5, Opus 5.6, Sonnet 5.5 e Sonnet 5.6; 0,025x em Fable 5.1, Fable 5.2, Mythos 5.1 e Mythos 5.2. Escrita a 1,25x para TTL de 5 minutos (padrão) e 2x para TTL de 1 hora. Os multiplicadores acumulam com o desconto da Batch API. Fonte: [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching).

| Modelo | Entrada (US$/MTok) | Saída (US$/MTok) | Escrita 5 min | Escrita 1 h | Leitura |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 | 8 | 40 | 10 | 16 | 0,20 |
| Claude Opus 5.6 | 4 | 20 | 5 | 8 | 0,20 |
| Claude Sonnet 5.6 | 2 | 10 | 2,50 | 4 | 0,10 |
| Claude Haiku 5.5, prompts até 100.000 tokens | 0,10 | 0,50 | 0,125 | 0,20 | 0,01 |
| Claude Haiku 5.5, prompts acima de 100.000 tokens | 0,50 | 2,50 | 0,625 | 1 | 0,05 |

**Ponto de equilíbrio (cálculo próprio):** com leitura a 0,1x, duas chamadas sem cache custam 2x; uma escrita de 5 minutos mais uma leitura custam 1,35x. Com TTL de 1 hora, duas chamadas custam 2,1x, um pouco mais que sem cache; a terceira torna o cache vantajoso (2,2x contra 3x).

**Cache automático:** `cache_control` no nível superior faz o ponto de cache avançar conforme a conversa cresce.

~~~json
{
  "model": "claude-sonnet-5-6",
  "max_tokens": 1024,
  "cache_control": { "type": "ephemeral" },
  "system": "Você é um assistente de suporte. Siga o manual abaixo...",
  "messages": [
    { "role": "user", "content": "Como cancelo meu plano?" }
  ]
}
~~~

**Ponto explícito combinado com cache automático:**

~~~json
{
  "model": "claude-sonnet-5-6",
  "max_tokens": 1024,
  "cache_control": { "type": "ephemeral" },
  "system": [
    {
      "type": "text",
      "text": "Instruções e manual estáveis...",
      "cache_control": { "type": "ephemeral", "ttl": "1h" }
    }
  ],
  "messages": [
    { "role": "user", "content": "Data: 29/12/2026. Pergunta do usuário..." }
  ]
}
~~~

**Detalhes [O]:**

- Hierarquia: `tools` → `system` → `messages`. Uma mudança invalida o próprio nível e os seguintes. Alterar definições de ferramentas invalida tudo.
- Até 4 pontos de cache por requisição; o cache automático ocupa um deles.
- Cada ponto procura entradas anteriores em até 20 posições. Se um turno adicionar 20 ou mais blocos, acrescente um ponto intermediário.
- Marque o último bloco idêntico entre as requisições. Se o ponto estiver sobre conteúdo variável, cada chamada paga uma nova escrita.
- TTLs maiores devem vir antes dos menores na mesma requisição.
- Use 1 hora quando os intervalos costumam ficar entre 5 minutos e 1 hora. Leituras renovam o cache sem custo adicional.
- Mínimos: 512 tokens nos modelos atuais (Fable 5, 5.1 e 5.2; Opus 5, 5.5 e 5.6; Sonnet 5.5 e 5.6; Haiku 5.5); 1.024 em Opus 4.8, Opus 4.1, Sonnet 5 e Sonnet 4.6; 2.048 em Opus 4.7; 4.096 em Opus 4.6, Opus 4.5 e Haiku 4.5. Abaixo do mínimo, a API processa sem cache e sem erro.
- Mudanças em `output_config.effort`, nos parâmetros de raciocínio, em `output_config.format`, em `tool_choice` e em imagens podem invalidar parte do cache ([saídas estruturadas](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)).

~~~python
u = response.usage
total = u.input_tokens + u.cache_creation_input_tokens + u.cache_read_input_tokens
hit_rate = u.cache_read_input_tokens / total if total else 0
~~~

Na Anthropic, `input_tokens` conta apenas a parte sem cache; some os três campos para obter o total [O].

### 2.3 OpenAI

**Economia [O]:** cache ativado por padrão nos modelos compatíveis, com desconto de até 95% na entrada ([Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)).

| Aspecto | GPT-5.6 e posteriores | Modelos anteriores |
|---|---|---|
| Leitura | 0,1x; 0,05x em GPT-6.3 Astra, GPT-6.2 Astra, GPT-6.2 Sol, GPT-6.1 Sol e GPT-6.1 Terra | Depende do modelo |
| Escrita | 1,25x (30 min, padrão); 2,5x (12 h, Responses API) | Sem cobrança adicional |
| Mínimo | 1.024 tokens visíveis de entrada | Varia por modelo e configuração |
| Controle de duração | `prompt_cache_options.ttl`: `"30m"` ou `"12h"` | `prompt_cache_retention`: `"24h"`; alguns aceitam `"in_memory"` |
| `prompt_cache_key` | Opcional; separa a contabilização por cliente, usuário ou workspace | Use uma chave estável para direcionar requisições ao mesmo cache |

~~~json
{
  "model": "gpt-6.1-sol",
  "prompt_cache_key": "support-agent-v1",
  "prompt_cache_options": { "mode": "implicit", "ttl": "30m" },
  "input": [
    { "role": "developer", "content": "Instruções estáveis e material de referência..." },
    { "role": "user", "content": "Pergunta atual..." }
  ]
}
~~~

**Ponto explícito com TTL próprio:**

~~~json
{
  "model": "gpt-6.2-sol",
  "prompt_cache_options": { "mode": "explicit", "ttl": "30m" },
  "input": [
    {
      "role": "developer",
      "content": [
        {
          "type": "input_text",
          "text": "Instruções compartilhadas durante o dia...",
          "prompt_cache_breakpoint": { "mode": "explicit", "ttl": "12h" }
        }
      ]
    },
    {
      "role": "user",
      "content": [
        { "type": "input_text", "text": "Pergunta atual, que não precisa ser gravada no cache..." }
      ]
    }
  ]
}
~~~

**Cuidados [O]:**

- A partir do GPT-6.2, na Responses API, o campo superior `instructions` vem depois de `input` e é cobrado como entrada sem cache. Coloque instruções reutilizáveis na primeira mensagem `developer`.
- Até 4 escritas de cache por requisição. No modo apenas explícito, o conteúdo após o último ponto é cobrado como entrada normal, sem taxa de escrita.
- Antes do GPT-5.6, a OpenAI sugere cerca de 15 requisições por minuto por `prompt_cache_key`; distribua volumes maiores entre várias chaves com mapeamento determinístico.
- Ferramentas, `parallel_tool_calls`, `text.format`, `reasoning.effort` e `text.verbosity` podem alterar o prefixo.
- Monitore `usage.input_tokens_details.cached_tokens` e `usage.input_tokens_details.cache_write_tokens`.

### 2.4 Google Gemini

**Economia [O]:** cache implícito ativado por padrão no Gemini 2.5 e posteriores. Desconto de 95% no Gemini 4 e de até 90% no Gemini 3 e 2.5. O Gemini 3.1 Pro Preview dá 90% em Standard e Priority e 80% em Flex e Batch. Fonte: [Context caching](https://ai.google.dev/gemini-api/docs/caching).

| Geração | Mínimo | Modalidade |
|---|---|---|
| Gemini 4 | 4.096 tokens | Somente implícito |
| Gemini 3 | 4.096 tokens | Implícito; explícito via `generateContent` |
| Gemini 2.5 | 2.048 tokens | Implícito; explícito via `generateContent` |

**Mudança anunciada [O]:** a partir de 12/01/2027, escritas de cache no Gemini 4 custarão 1,25x a entrada do nível de serviço, em troca de um TTL mínimo padrão de 5 minutos para o desconto de 95%. Até lá, não há cobrança adicional de escrita.

**Cache explícito em modelos anteriores:**

~~~python
from google import genai
from google.genai import types

client = genai.Client()
cache = client.caches.create(
    model="gemini-3.8-flash",
    config=types.CreateCachedContentConfig(
        system_instruction="Responda de forma concisa usando o manual.",
        contents=[uploaded_file],
        ttl="300s",
    ),
)
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Resuma a política de reembolso.",
    config=types.GenerateContentConfig(cached_content=cache.name),
)
~~~

**Cuidados [O]:**

- A retenção implícita é de até 24 horas em memória, sem garantia. No Gemini 4, prefixos removidos da memória podem ficar até 12 horas em SSD criptografado.
- Ordem de serialização: configuração do modelo e ferramentas internas → ferramentas e funções → `system_instruction` → histórico → mensagem atual.
- Mudar `thinking_level` durante a sessão invalida 100% do prefixo.
- Nas continuações com `previous_interaction_id`, reenvie `tools`, `system_instruction` e `generation_config` idênticos. Com `store=False`, acrescente cada etapa da resposta sem remover assinaturas.
- Caches explícitos podem ter cobrança de armazenamento; consulte os [preços do Gemini](https://ai.google.dev/gemini-api/docs/pricing) e a [documentação do Google Cloud](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching).
- Monitore `usage.total_cached_tokens` na Interactions API.

### 2.5 xAI

**Economia [O]:** cache automático, com preço por modelo. A partir de 200 mil tokens de prompt, os preços abaixo dobram. Fontes: [Pricing](https://x.ai/docs/developers/pricing.md) e [Prompt caching](https://x.ai/docs/developers/advanced-api-usage/prompt-caching).

| Modelo (prompt < 200 mil tokens) | Entrada (US$/MTok) | Entrada em cache | Desconto (cálculo próprio) | Saída |
|---|---:|---:|---:|---:|
| grok-4.7, grok-4.6 | 2,00 | 0,50 | 75% | 6,00 |
| grok-4.5 | 2,00 | 0,30 | 85% | 6,00 |
| grok-4.3 | 1,25 | 0,20 | 84% | 2,50 |

~~~python
response = client.chat.completions.create(
    model="grok-4.7",
    messages=messages,
    extra_body={"prompt_cache_key": "conversation-123"},
)
print(response.usage.prompt_tokens_details.cached_tokens)
~~~

Como alternativa, envie o header `x-grok-conv-id`. Use a mesma chave durante toda a conversa. Tokens em cache também contam para o limite de contexto longo.

### 2.6 Cache de KV em infraestrutura própria

| Solução | O que faz | Resultado | Como aplicar |
|---|---|---|---|
| [vLLM Automatic Prefix Caching](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md) | Reutiliza blocos completos do início do prompt | Evita recalcular o prefixo; sem percentual geral [O] | `--enable-prefix-caching`; ativo por padrão no vLLM V1 |
| [SGLang RadixAttention](https://github.com/sgl-project/sglang) | Mantém o KV cache em uma árvore de prefixos | Até 6,4x mais throughput [P] ([artigo](https://arxiv.org/abs/2312.07104)) | Servir no SGLang cargas com prefixos compartilhados |
| [LMCache](https://github.com/LMCache/LMCache) | Move e compartilha KV cache entre GPU, CPU, disco e rede | Até 15x mais throughput com vLLM [P] ([artigo](https://arxiv.org/abs/2510.09665)) | Conectar ao vLLM por `kv-transfer-config` |

~~~bash
vllm serve meta-llama/Llama-3.1-8B-Instruct --enable-prefix-caching
~~~

~~~python
from vllm import LLM

llm = LLM(model="meta-llama/Llama-3.1-8B-Instruct", enable_prefix_caching=True)
~~~

- **Quando usar:** inferência própria com muitas requisições que compartilham instruções, documentos ou histórico. LMCache ajuda quando o cache precisa ir além da memória da GPU ou ser compartilhado entre instâncias.
- **Quando não usar:** cargas sem repetição de prefixo; o cache consome memória adicional.
- **Cuidados:** no vLLM, um token diferente altera o hash daquele bloco e dos seguintes [O]. Encaminhe cada sessão sempre ao mesmo worker. Esses ganhos reduzem computação e latência próprias; não alteram a cobrança de tokens em APIs gerenciadas.
- **Links:** [vLLM CLI](https://docs.vllm.ai/en/stable/cli/serve.html), [LMCache quick start](https://docs.lmcache.ai/mp/quickstart.html).

## 3. Batch e processamento assíncrono

Processa requisições independentes fora do fluxo interativo, com o mesmo modelo e preço menor. Use para avaliações, classificação em massa, extração, enriquecimento de dados e relatórios. Não use em conversas em tempo real nem em loops de agente nos quais cada passo depende do anterior.

| Provedor | Desconto [O] | Prazo e limites | Interface |
|---|---|---|---|
| [Anthropic Message Batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | 50% | Maioria termina em 1 hora; expira em 24 horas | `/v1/messages/batches` |
| [OpenAI Batch](https://developers.openai.com/api/docs/guides/batch) | 50% | Janela de 24 horas; limite de fila separado | `/v1/batches` |
| [OpenAI Background](https://developers.openai.com/api/docs/guides/flex-processing) | 30% (2 h) ou 40% (8 h) | Em modelos compatíveis | Responses API |
| [OpenAI Flex](https://developers.openai.com/api/docs/guides/flex-processing) | Preço de Batch, acumulável com cache | Mais lento; pode retornar `flex_unavailable` | `service_tier: "flex"` |
| [Gemini Batch](https://ai.google.dev/gemini-api/docs/batch-api) | 50% | Meta de 24 horas; geralmente mais rápido | Batch API |
| [xAI Batch](https://x.ai/docs/developers/pricing.md) | 20% nos modelos listados; nenhum nos demais | Maioria em até 24 horas; não consome rate limits | Batch API |

~~~jsonl
{"custom_id":"ticket-1","method":"POST","url":"/v1/responses","body":{"model":"gpt-6-luna","input":"Classifique: quero cancelar minha assinatura","max_output_tokens":64}}
~~~

~~~python
# OpenAI: envie antes o arquivo JSONL com purpose="batch"
batch = client.batches.create(
    input_file_id="file-abc123",
    endpoint="/v1/responses",
    completion_window="24h",
)

# OpenAI Flex: somente em modelos que ainda oferecem o modo
response = client.with_options(timeout=900.0, max_retries=0).responses.create(
    model="gpt-6.1-sol",
    service_tier="flex",
    input="Classifique este documento...",
)

# Anthropic
message_batch = anthropic_client.messages.batches.create(
    requests=[
        {
            "custom_id": "ticket-1",
            "params": {
                "model": "claude-haiku-5-5",
                "max_tokens": 256,
                "messages": [{"role": "user", "content": "Classifique: quero cancelar."}],
            },
        }
    ]
)
~~~

**Cuidados [O]:**

- A Anthropic acumula os descontos de batch e de cache, mas os acertos em batch não são garantidos. Para contexto compartilhado, sugere o cache de 1 hora. `max_tokens: 0` não é aceito em batch.
- No Gemini, requisições em batch podem reutilizar `cached_content`.
- Exemplo combinado (cálculo próprio): uma leitura de cache da Anthropic a 0,1x, em um batch com 50% de desconto, custa 0,05x o preço normal de entrada.
- A OpenAI está encerrando o beta do Flex. Ele não existe no GPT-6.2 Astra e no GPT-6.2 Sol e não será adicionado a modelos futuros. Prefira Batch ou Background em projetos novos.
- Na xAI, o desconto cobre entrada, saída, cache e raciocínio em grok-4.7, grok-4.6, grok-4.5, grok-4.3 e nas variantes grok-4.20 listadas na tabela de preços. Vale apenas para texto. O processamento prioritário da xAI custa 2x.
- Associe os resultados por `custom_id` e reenvie somente as requisições que falharam ou expiraram.

## 4. Compressão de saídas de ferramentas, JSON e logs

Cada saída de ferramenta permanece no histórico e é reenviada nos turnos seguintes. Reduzir a saída antes que ela entre no contexto é preferível a editar o histórico depois, o que quebraria o cache.

### 4.1 Projeção de campos, paginação e respostas concisas

**O que é:** a própria ferramenta devolve somente os campos e registros necessários.

- **Economia [O]:** em um exemplo da Anthropic, a resposta concisa usou 72 tokens contra 206 da detalhada (−65%, cálculo próprio). O Claude Code limita respostas de ferramentas a 25.000 tokens por padrão ([Writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents)).
- **Qualidade:** filtrar campos irrelevantes preserva os valores restantes. Se um ID omitido for necessário depois, o agente terá de fazer outra chamada.
- **Use:** em praticamente toda API, busca, listagem ou consulta a banco.
- **Não use de forma agressiva:** em revisão completa de arquivos, auditorias e tarefas em que qualquer campo pode ser relevante.

~~~bash
# Retornar somente os campos necessários das 10 primeiras issues
gh issue list --limit 10 --json number,title,state \
  | jq -c '.[] | {number, title, state}'

# Salvar a saída completa e enviar ao modelo apenas erros e contagem
pytest -q > /tmp/test.log 2>&1
rg -n "FAILED|ERROR|passed|failed" /tmp/test.log | tail -n 50
~~~

~~~json
{
  "name": "search_issues",
  "description": "Busca issues. Retorna até 10 resultados; use page para continuar.",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": { "type": "string" },
      "page": { "type": "integer", "minimum": 1, "default": 1 },
      "fields": { "type": "array", "items": { "type": "string" } },
      "response_format": {
        "type": "string",
        "enum": ["concise", "detailed"],
        "default": "concise"
      }
    },
    "required": ["query"]
  }
}
~~~

O Claude Code aceita hooks que reescrevem comandos antes da execução, por exemplo para limitar testes às últimas 100 linhas [O] ([custos do Claude Code](https://code.claude.com/docs/en/costs)). Truncar apenas o final pode esconder erros iniciais; prefira guardar o arquivo completo e devolver erros, resumo e caminho.

### 4.2 Compressores reversíveis e sandboxes

| Ferramenta | Economia | Qualidade |
|---|---|---|
| [Headroom](https://github.com/headroomlabs-ai/headroom) | −21% a −57% de entrada em 4 cenários: busca de código 21%, triagem de issues 30%, exploração de código 42%, incidentes SRE 57%; mais de 90% em JSON repetido e logs [A] | N=100: GSM8K 0,870 → 0,870; TruthfulQA 0,530 → 0,560, dentro da margem de erro; SQuAD v2 97%; BFCL 97% [A] |
| [OptScale Kompressor](https://github.com/hystax/optscale-kompressor) | Codex com GPT-5.5: −22,7% de custo e −25% de entrada; Claude Code com Opus 5.5: −20% de custo [A] | Tarefas resolvidas: 81,1% vs 82,2% (Codex) e 90,6% vs 89,9% (Claude Code); autor considera a diferença não significativa |
| [token-optimizer-mcp](https://github.com/ooples/token-optimizer-mcp) | SWE-bench Verified: 0,705x o custo (intervalo 0,63–0,80); 0,634x no modo aprendido [A] | 7/7 resolvidas nos dois grupos na primeira rodada; em nove execuções, 84 resolvidas sem o plugin e 83 com ele |
| [llmtrim](https://github.com/fkiene/llmtrim) | 112 casos A/B ao vivo: −31% entrada, −74% saída, −66% custo de ida e volta [A] | Qualidade 78,9% → 82,2%; GSM8K caiu 8 pontos no preset de raciocínio |
| [context-mode](https://github.com/mksglu/context-mode) | 93–99,8% menos bytes chegando ao contexto; mediana de 99,4% em saídas de pelo menos 10 KB [A] | Não foi encontrado estudo de sucesso de tarefa |
| [RTK](https://github.com/rtk-ai/rtk) | Até 90% menos saída de comandos; o melhor pipeline comunitário reduziu o custo total em 20,2% no teste do próprio autor [A] | Sem estudo de sucesso publicado |

**Headroom.** Comprime localmente saídas de ferramentas, logs, arquivos, trechos de RAG e histórico. Guarda os originais e permite que o modelo os recupere com `headroom_retrieve`. Pouco ganho em prosa ou conteúdo já denso.

~~~bash
pip install headroom-ai

# Agentes de programação: instala o CLI completo
uv tool install --python 3.13 "headroom-ai[all]"
headroom wrap claude
headroom unwrap claude

# Proxy para qualquer linguagem
pip install "headroom-ai[proxy]"
headroom proxy --port 8787
~~~

~~~python
from headroom import compress

result = compress(messages, model="gpt-4o")
client.chat.completions.create(model="gpt-4o", messages=result.messages)
print(result.tokens_saved)
~~~

O recorte de respostas verbosas do Headroom é opcional (`HEADROOM_OUTPUT_SHAPER=1`). Use `headroom savings` para medir o próprio tráfego.

**OptScale Kompressor.** Compressor determinístico e compatível com cache. Os detalhes removidos continuam recuperáveis. O autor mediu que o Headroom economizou 8,2% com padrões e 11,6% no modo mais agressivo na mesma base [A] ([comparação da OptScale](https://optscale.ai/blog/context-compression-coding-agents)). Essa comparação foi feita por um concorrente.

~~~bash
curl -fsSL https://raw.githubusercontent.com/hystax/optscale-kompressor/main/install.sh | sh
# ou, em Debian/Ubuntu:
sudo apt install ./kompressor_*.deb
~~~

**token-optimizer-mcp.** Evita reler arquivos que não mudaram, ler arquivos inteiros para ver poucas linhas e fazer buscas sem limite. No Claude Code, instale o plugin: os hooks fazem a economia; o servidor MCP isolado não apresentou ganho (0,999x do custo) [A]. Exige Node.js 22.18+ e Claude Code 2.1.139+.

~~~text
/plugin marketplace add ooples/token-optimizer-mcp
/plugin install token-optimizer@token-optimizer
/reload-plugins
~~~

~~~bash
npx -y @ooples/token-optimizer-mcp doctor
~~~

Não confunda este projeto com o [alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer), outro plugin, focado também em configurações, memória e continuidade após compactação.

**llmtrim.** Proxy local que comprime apenas conteúdo novo e preserva o prefixo em cache. Instala uma autoridade certificadora local restrita aos hosts de LLM, altera as variáveis de proxy do shell e cria um serviço de inicialização. O GitHub Copilot não funciona com ele por causa de fixação de certificado.

~~~bash
npm install -g @llmtrim/cli@latest && llmtrim setup
llmtrim status
llmtrim wrap claude
llmtrim uninstall
~~~

As três reduções do llmtrim vêm da mesma tabela do README, marcada como A/B ao vivo [A]. O custo absoluto do teste foi pequeno (US$ 0,0365 contra US$ 0,0126), e os benchmarks acadêmicos usaram amostras de 12 a 20 casos. Mantenha o preset `auto` e teste o preset de raciocínio antes de usá-lo.

**context-mode.** Executa código em um sandbox local, indexa a saída completa em SQLite e envia ao modelo apenas o resultado pedido. Indicado para logs enormes, páginas e grandes conjuntos de dados. Exige Node.js 24.15.0 ou posterior.

~~~bash
claude plugin marketplace add mksglu/context-mode
claude plugin install context-mode@context-mode
~~~

**RTK.** Filtra a saída de mais de 100 comandos de desenvolvimento. Conta tokens de forma aproximada (`bytes / 4`). Existe outro projeto chamado `rtk`; confirme com `rtk gain`.

~~~bash
brew install rtk
rtk init -g --agent claude
rtk init -g --agent cursor
rtk gain
rtk bypass npm install express
~~~

**Quando usar compressores:** agentes com muitos logs, resultados de busca, JSON repetitivo ou comandos de terminal. **Quando não usar:** revisão integral de arquivos e conteúdo curto e denso. No controle do Caveman, uma revisão de arquivo completo custou 2,5% a mais [A]. Instale um compressor por vez e compare, porque os ganhos se sobrepõem.

### 4.3 Deduplicação e agrupamento de logs

| Ferramenta | O que faz | Economia | Qualidade | Uso |
|---|---|---|---|---|
| [LogPare](https://github.com/logpare/logpare) | Usa o algoritmo Drain para agrupar logs em modelos de linha com contagem | 60–90% em logs repetitivos [A] | Preservação do diagnóstico não medida; repositório pequeno (5 estrelas) | `npm install -g logpare` |
| [Drain3](https://github.com/logpai/Drain3) | Extrai modelos de mensagens de log em fluxo | Base usada pelo LogPare | Depende dos parâmetros | Usar na própria ferramenta de leitura de logs |
| [Tokenfold](https://github.com/snchimata/tokenfold) | Comprime localmente schemas e logs de forma reversível | 11.520 → 5.790 tokens (−49,7%) em exemplo sintético [A] | Reversível, segundo o autor | `npm install -g tokenfold` |
| [tokenjuice](https://github.com/vincentkoc/tokenjuice) | Compacta saídas de terminal | Em campanha da token-optimizer-mcp, ficou 13,6% mais barato que o Claude Code sem plugin [I] | Campanha conduzida por concorrente | `npm install -g tokenjuice` |
| [sqz](https://github.com/ojuschugh1/sqz) | Comprime saídas e substitui repetições por referências curtas | Sem medição verificada | Não verificada | `npm i -g sqz-cli` ou `pipx install sqz` |

Regra prática: agrupe linhas informativas repetidas, mantenha contagem e intervalo de tempo, e preserve erros, avisos e a primeira e a última ocorrência de cada evento. Ao amostrar logs, informe ao modelo que houve amostragem.

## 5. Compressão de prompt e contexto

| Tipo | Mecanismo | Exemplos | Perda de informação |
|---|---|---|---|
| Lexical | Remove formatação e repetições ou troca expressões por outras mais curtas | JSON minificado, PromptMin, deduplicação | Nenhuma na minificação; possível nas substituições |
| Semântica | Seleciona frases ou reescreve o conteúdo como resumo | RECOMP, RAG, compactação | Sim, controlável |
| Baseada em modelo | Um modelo menor escolhe quais tokens remover | LLMLingua, LongLLMLingua, LLMLingua-2, Selective Context | Sim |
| Soft tokens | Converte texto em vetores latentes | Gist tokens, ICAE, 500xCompressor, xRAG | Sim; exige treinamento |
| Mapas de código | Mantém a estrutura do código e remove implementações | Aider, Repomix, Serena | Sim; não serve para editar o trecho omitido |

Comprima cada documento uma única vez e grave sempre a mesma versão comprimida. Recomprimir um prefixo a cada turno invalida o cache.

### 5.1 Lexical

- **JSON minificado:** no benchmark do TOON, JSON compacto usou 2.892 tokens contra 4.308 do JSON formatado (−32,9%, cálculo próprio), com precisão de 69,0% contra 71,4%, diferença dentro dos intervalos de confiança [A] ([TOON](https://github.com/toon-format/toon)).
- **PromptMin:** o benchmark do autor mostrou 2,2% de redução só com regras gerais e 23,9% com dicionários de domínio [A] ([PromptMin](https://github.com/DelvyG/promptmin)). A ferramenta só aplica uma substituição se o tiktoken confirmar a economia. Não foi encontrado teste de qualidade.
- **Duplicatas:** remova do prompt de sistema instruções repetidas, exemplos redundantes e documentos que aparecem mais de uma vez no contexto de RAG.
- **Cuidados:** menos caracteres não significa sempre menos tokens; conte com o tokenizer. Não altere a indentação significativa de código, como Python e YAML.

~~~python
import json

def compact(obj):
    if isinstance(obj, dict):
        return {k: compact(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [compact(v) for v in obj]
    return obj

text = json.dumps(compact(data), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
~~~

Remova valores nulos somente quando `null` não tiver significado para a tarefa.

### 5.2 Semântica: resumos e RAG

**RECOMP.** Treina compressores que selecionam frases úteis ou geram um resumo de vários documentos recuperados. Pode devolver texto vazio quando os documentos são irrelevantes. Chegou a 6% do tamanho original com perda mínima de desempenho [P] ([RECOMP](https://arxiv.org/abs/2310.04408)). Exige um modelo compressor próprio.

**Recuperação sob demanda (RAG e just-in-time).** Em vez de enviar todo o material, o agente guarda identificadores, caminhos ou URLs e busca os trechos quando precisa. A Anthropic descreve esse princípio como encontrar o menor conjunto de tokens de alta relevância, já que contextos maiores prejudicam a recuperação de informações [O] ([Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)). A Manus recomenda compressão restaurável: remover o conteúdo de uma página e manter a URL [A].

Procedimento para RAG:

1. Divida documentos por estrutura natural, como seções, parágrafos ou funções.
2. Recupere um conjunto inicial de candidatos e aplique um reranker, se houver.
3. Envie apenas os primeiros resultados acima de um limiar de relevância, sem duplicatas.
4. Teste combinações de tamanho de trecho e quantidade de trechos no seu conjunto de avaliação, medindo respostas corretas e custo.
5. Inclua no resultado a origem de cada trecho para permitir leitura adicional.

Não foi encontrada nesta pesquisa uma medida única de economia para tamanho de trecho ou quantidade de resultados; ajuste esses parâmetros com dados próprios. Veja também [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) e o [guia da NVIDIA sobre chunking](https://developer.nvidia.com/blog/finding-the-best-chunking-strategy-for-accurate-ai-responses/).

### 5.3 Baseada em modelo: classificação e remoção de tokens

| Método | Mecanismo | Resultado [P] |
|---|---|---|
| [LLMLingua](https://aclanthology.org/2023.emnlp-main.825/) | Modelo pequeno remove tokens de baixa importância | Até 20x de compressão, com perda mínima segundo os autores |
| [LongLLMLingua](https://aclanthology.org/2024.acl-long.91/) | Compressão orientada pela pergunta; reorganiza documentos | Até +21,4% de desempenho em RAG usando 1/4 dos tokens |
| [LLMLingua-2](https://arxiv.org/abs/2403.12968) | Classificador de tokens destilado do GPT-4; independe da tarefa | Compressão de 2x–5x, latência ponta a ponta 1,6x–2,9x menor; 3x–6x mais rápido que métodos anteriores |
| [Selective Context](https://arxiv.org/abs/2310.06201) | Remove conteúdo com baixa autoinformação | −50% do custo do contexto, −36% de memória, −32% de tempo; queda de 0,023 em BERTScore e 0,038 em fidelidade |

No LongBench do próprio artigo do LLMLingua-2, com compressão de 5x, o LLMLingua-2 marcou 39,1 e o LLMLingua original 34,6 [P]. O artigo também informa que o LLMLingua-2 ficou atrás de métodos orientados pela pergunta, como o LongLLMLingua, nesse benchmark.

Em comparação publicada pelo llmtrim, o conjunto leanctx / LLMLingua-2 reduziu 52–81% da entrada, com qualidade 18% menor e cerca de 6 segundos de processamento [A, comparação de concorrente] ([llmtrim](https://github.com/fkiene/llmtrim)).

~~~bash
pip install llmlingua
~~~

~~~python
from llmlingua import PromptCompressor

compressor = PromptCompressor(
    model_name="microsoft/llmlingua-2-xlm-roberta-large-meetingbank",
    use_llmlingua2=True,
)
result = compressor.compress_prompt(
    prompt,
    rate=0.33,
    force_tokens=["\n", "?"],
)
compressed = result["compressed_prompt"]
~~~

- **Use:** prosa longa recuperada por RAG, transcrições e atas.
- **Não use:** código, contratos, valores numéricos, instruções críticas nem o prefixo já armazenado em cache.
- **Cuidados:** o compressor consome CPU ou GPU; conte esse custo. Comece com compressão moderada e teste a tarefa final.
- **Repositório:** [microsoft/LLMLingua](https://github.com/microsoft/LLMLingua). Não há notícias de novos recursos no README depois de 2024.

### 5.4 Soft tokens

Convertem o contexto em representações vetoriais lidas diretamente pelo modelo. Exigem acesso aos pesos e treinamento ou adaptação; não funcionam com APIs fechadas.

| Método | Compressão [P] | Qualidade [P] |
|---|---|---|
| [Gist tokens](https://arxiv.org/abs/2304.08467) ([repo](https://github.com/jayelm/gisting)) | Até 26x; até −40% FLOPs; 4,2% menos tempo total | Perda mínima, segundo os autores |
| [ICAE](https://arxiv.org/abs/2307.06945) ([repo](https://github.com/getao/icae)) | 4x, com cerca de 1% de parâmetros adicionais | Avaliado pelos autores em Llama |
| [500xCompressor](https://arxiv.org/abs/2408.03094) ([repo](https://github.com/ZongqianLi/500xCompressor)) | 6x–480x, com cerca de 0,3% de parâmetros adicionais | Reteve 62,26–72,89% da capacidade do prompt original |
| [xRAG](https://arxiv.org/abs/2405.13792) | Um token por documento; 3,53x menos FLOPs | Mais de 10% de melhora média sobre compressores anteriores; igualou o original em vários datasets |

**Não é prioridade** para aplicações que usam APIs comerciais. Avalie somente se você opera modelos próprios e tem equipe para treinamento e avaliação.

### 5.5 Mapas de código

| Ferramenta | O que faz | Resultado | Uso |
|---|---|---|---|
| [Aider repository map](https://aider.chat/docs/repomap.html) ([repo](https://github.com/Aider-AI/aider)) | Extrai símbolos com tree-sitter e ordena os mais relevantes | Orçamento padrão de cerca de 1.000 tokens, ajustado dinamicamente [A] | `aider --map-tokens 1000` |
| [Repomix](https://github.com/yamadashy/repomix) | Empacota o repositório; com `--compress`, remove implementações e mantém assinaturas | Sem percentual publicado; recurso experimental [A] | `npx repomix --compress` |
| [Serena](https://github.com/oraios/serena) | Busca e edição semântica por símbolos via MCP | Sem número publicado | Conectar como servidor MCP |
| [code-review-graph](https://github.com/tirth8205/code-review-graph) | Grafo local do código para ler somente o necessário | Sem número verificado | CLI ou MCP |

Use mapas para localizar onde trabalhar. Para editar ou revisar um trecho, leia o código completo desse trecho. O Aider não recebia alterações desde 22/05/2026 na data desta pesquisa.

## 6. Tokenização e idioma

O custo depende do tokenizer de cada modelo. Conte tokens com a ferramenta do provedor em vez de estimar por caracteres.

- Em texto paralelo de 25 línguas europeias, a média de seis modelos foi de 1,53 token por palavra em português e 1,23 em inglês. A razão entre essas duas medidas é cerca de 1,24 [P] ([Tokenizer Tax](https://arxiv.org/abs/2605.24718)). Essa métrica é por palavra; o número de palavras também varia entre traduções, então meça textos equivalentes para obter o custo real.
- Entre os tokenizers avaliados, a diferença entre o mais e o menos eficiente foi de cerca de 1,6x a 1,7x, dependendo do domínio [P].

**Práticas:**

1. Antes de escolher um modelo, conte uma amostra representativa com o tokenizer de cada candidato e multiplique pelo preço.
2. Evite escapar caracteres não ASCII em JSON: `ensure_ascii=False` mantém `ação` em vez de `a\u00e7...`.
3. Escreva instruções internas de forma densa. Instruções em inglês podem usar menos tokens; mantenha a resposta ao usuário no idioma dele e confirme em avaliação que a qualidade em português não piorou.
4. Para dados tabulares, compare CSV, TOON e JSON compacto (seção 7.5).
5. Não traduza o conteúdo do usuário apenas para economizar se isso adicionar chamadas ou mudar o sentido.

~~~bash
# Exemplo ilustrativo de uso do tokenizador local tiktoken, da OpenAI
python -c "import tiktoken; e=tiktoken.get_encoding('o200k_base'); print(len(e.encode(open('prompt.txt').read())))"
~~~

Link: [tiktoken](https://github.com/openai/tiktoken). Para outros provedores, use o endpoint de contagem correspondente.

## 7. Formato e controle de saída

Tokens de saída costumam custar mais que os de entrada. Nos modelos Claude da seção 2.2, a saída custa 5x a entrada [O]. Tokens de raciocínio também são cobrados como saída na xAI [O] ([xAI](https://x.ai/docs/developers/advanced-api-usage/prompt-caching/usage-and-pricing.md)).

### 7.1 Limites, sequências de parada e estilo direto

- Defina `max_tokens` (Anthropic) ou `max_output_tokens` (OpenAI Responses) com folga para a resposta esperada. O limite protege contra respostas descontroladas; ele não torna, por si só, uma resposta normal mais curta.
- Verifique o motivo de término. Se a resposta foi cortada pelo limite, não trate JSON ou código incompleto como válido.
- Use sequências de parada quando a saída tiver um delimitador conhecido.
- Peça a resposta primeiro, sem saudação, repetição da pergunta ou resumo final.
- Em edições de código, peça apenas o trecho alterado ou um patch.

~~~bash
anthropic_payload='{"model":"claude-haiku-5-5","max_tokens":64,"stop_sequences":["\n\n"],"messages":[{"role":"user","content":"Responda apenas com a categoria: positivo, negativo ou neutro. Texto: adorei o produto."}]}'
curl -s https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d "$anthropic_payload"
~~~

### 7.2 Respostas concisas e Caveman

**O que é:** instrução para que o modelo escreva menos. O [Caveman](https://github.com/JuliusBrussee/caveman) começou como uma skill de respostas curtas e hoje inclui compressão de entrada e outras funções.

| Evidência | Resultado |
|---|---|
| JetBrains, teste independente com tarefas de programação pareadas [I] | −8,5% de tokens de saída (592 mil → 542 mil em 82 tarefas pareadas), contra 65% anunciados; sem perda mensurável de qualidade (p = 0,82). Uma primeira rodada com 10 tarefas indicou −29,5%, valor que não se manteve. Fonte: [JetBrains](https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/) |
| Teste do próprio Caveman, 10 perguntas [A] | Sem instrução: 6.983 tokens; "Answer concisely.": 4.334; `/caveman`: 4.119; `/ultracave`: 2.693 |
| Caveman "Read less", 32 tarefas [A] | −42,9% de custo por sessão, −16,3% de entrada, 32/32 aprovadas |
| Cavewoman, Adobe Research, 8 modelos e 5 datasets [P] | Encurtar a **saída** reduziu o custo em 1,4x–2,4x. Encurtar a **entrada do usuário** aumentou o custo líquido em cerca de 1,15x e derrubou a precisão. Fonte: [arXiv 2606.24083](https://arxiv.org/abs/2606.24083) ([código](https://github.com/danielle34/cavewoman)) |

~~~bash
npx @caveman-ai/cli@latest                 # instalação completa
npx skills add JuliusBrussee/caveman -g    # somente a skill
~~~

- **Use:** conversas, explicações e mensagens intermediárias entre chamadas de ferramentas. Uma instrução curta como "Answer first; be concise." já captura boa parte do ganho.
- **Não use:** em textos de marketing, atendimento em que o tom importa, avisos de segurança ou confirmações de ações irreversíveis.
- **Cuidados:** as regras completas do Caveman adicionavam cerca de 1.160 tokens de entrada [A]. Prefira uma instrução curta e fixa dentro do prefixo em cache. Nunca transforme a pergunta do usuário em texto telegráfico.

### 7.3 Esforço de raciocínio

**O que é:** parâmetro que controla quanto o modelo raciocina antes de responder.

A Vals AI testou sete modelos em oito benchmarks em novembro de 2026 [I] ([Vals AI](https://www.vals.ai/research/reasoning-effort)):

| Modelo e ajuste mínimo | Nota mantida em relação ao ajuste máximo | Custo em relação ao ajuste máximo |
|---|---:|---:|
| Gemini 4 Argon (low vs high) | 99% | 84% |
| DeepSeek V4.1 Flash (low vs max) | 89% | 50% |
| GPT-6 Astra (low vs max) | 88% | 18% |
| Grok 4.7 (low vs xhigh) | 86% | 16% |
| GLM-5.3 (low vs max) | 81% | 53% |
| Claude Opus 5.5 (low vs max) | 80% | 16% |
| Muse Spark 1.3 (minimal vs xhigh) | 77% | 29% |

Em 22 das 56 combinações de modelo e benchmark, um ajuste menor obteve nota igual ou maior com custo menor; em 33, a nota foi significativamente menor [I]. Portanto, reduzir o esforço economiza muito, mas pode custar qualidade.

**Parâmetros:**

| Provedor | Parâmetro |
|---|---|
| Anthropic | `output_config.effort` |
| OpenAI | `reasoning.effort` na Responses API; `text.verbosity` controla o tamanho da resposta visível |
| Gemini | `thinking_level` |

~~~json
{
  "model": "gpt-6.1-sol",
  "reasoning": { "effort": "low" },
  "text": { "verbosity": "low" },
  "max_output_tokens": 1024,
  "input": "Extraia o nome do produto deste texto: ..."
}
~~~

- **Use esforço baixo:** classificação, extração, formatação, leitura simples e respostas diretas.
- **Use esforço alto:** planejamento difícil, depuração complexa, matemática e decisões com alto impacto.
- **Cuidados:** escolha o menor nível que passe na avaliação de cada tipo de tarefa. Mudar o esforço no meio da conversa pode invalidar o cache.

### 7.4 Chain of Draft

Pede ao modelo rascunhos de raciocínio muito curtos em vez de explicações longas. Usou até apenas 7,6% dos tokens da cadeia de raciocínio tradicional, com precisão igual ou superior [P] ([artigo](https://arxiv.org/abs/2502.18600), [código](https://github.com/sileix/chain-of-draft)).

~~~text
Pense passo a passo, mas escreva cada passo em no máximo cinco palavras.
Ao final, escreva a resposta na linha "Resposta:".
~~~

Use em problemas que precisam de algum raciocínio em modelos sem raciocínio interno. Em modelos de raciocínio, ajuste primeiro o esforço. Teste antes: o preset de raciocínio do llmtrim, que injeta uma instrução desse tipo, perdeu 8 pontos no GSM8K [A].

### 7.5 Saídas estruturadas

Restringem a geração a um JSON Schema. Eliminam texto ao redor do resultado e reduzem novas tentativas por erro de leitura.

- **Economia:** não há desconto direto publicado; o ganho vem de menos tentativas e menos texto extra.
- **Qualidade:** a OpenAI relatou 100% de aderência a schemas complexos com GPT-4o e Structured Outputs, contra menos de 40% do GPT-4 em seu teste anterior [O] ([OpenAI](https://openai.com/index/introducing-structured-outputs-in-the-api/)). Aderir ao schema não garante que os valores estejam corretos.
- **Use:** extração, classificação, chamadas de ferramentas e qualquer resposta consumida por código.
- **Não use:** respostas livres para pessoas, quando o schema obrigaria a gerar campos inúteis.

~~~json
{
  "model": "claude-haiku-5-5",
  "max_tokens": 256,
  "messages": [{ "role": "user", "content": "Extraia nome e e-mail: Ana, ana@example.com" }],
  "output_config": {
    "format": {
      "type": "json_schema",
      "schema": {
        "type": "object",
        "properties": {
          "name": { "type": "string" },
          "email": { "type": "string" }
        },
        "required": ["name", "email"],
        "additionalProperties": false
      }
    }
  }
}
~~~

Na Anthropic, `strict: true` em uma ferramenta garante argumentos válidos [O]. Mantenha o schema pequeno, com enums e somente os campos necessários, e não o altere durante a conversa, porque isso invalida o cache. Fontes: [Structured outputs da Anthropic](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).

**Chamadas de ferramenta eficientes:** a Anthropic informou que o modo de uso de ferramentas eficiente em tokens economiza em média 14% dos tokens de saída, chegando a 70% [O] ([Token-efficient tool use](https://docs.claude.com/en/docs/agents-and-tools/tool-use/token-efficient-tool-use)). Confira o suporte do modelo atual.

### 7.6 TOON e outros formatos de dados

**TOON** (Token-Oriented Object Notation) representa os mesmos dados de JSON sem perda. Para listas uniformes, declara os campos uma vez e escreve uma linha por registro.

~~~yaml
users[2]{id,name,role}:
  1,Ada,admin
  2,Bob,user
~~~

Benchmark oficial: 244 perguntas de recuperação em 4 modelos [A] ([TOON](https://github.com/toon-format/toon), [benchmarks](https://toonformat.dev/guide/benchmarks)):

| Formato | Tokens médios | Precisão |
|---|---:|---:|
| TOON | 2.474 | 72,2% |
| JSON compacto | 2.892 | 69,0% |
| YAML | 3.487 | 70,1% |
| JSON formatado | 4.308 | 71,4% |
| XML | 4.909 | 70,7% |

- TOON usou 42,6% menos tokens que JSON formatado e 14,5% menos que JSON compacto (último valor: cálculo próprio). As diferenças agregadas de precisão estão dentro dos intervalos de confiança.
- Em dados puramente tabulares, CSV foi menor: 1.851 tokens contra 1.994 do TOON [A].
- Em uma configuração muito aninhada, TOON usou 669 tokens e JSON compacto 562 [A].
- Um teste independente publicado pelo autor de outro artigo encontrou TOON em posições inferiores em alguns conjuntos aninhados [I] ([idir.ai](https://www.idir.ai/en/blog/i-made-a-mistake-about-toon-and-heres-the-data-that-proved-me-wrong)). Outro teste independente mostrou TOON ligeiramente maior que JSON minificado em 30 pedidos aninhados [I] ([Keelan Vella](https://keelan.vellazerafa.com/blogs/toon-vs-json-vs-csv-i-counted-the-tokens)).

~~~bash
cat data.json | npx @toon-format/cli --stats
npm install @toon-format/toon
~~~

~~~ts
import { encode } from "@toon-format/toon";

const prompt = encode(records);
~~~

**Use** para enviar ao modelo listas uniformes de objetos. **Use CSV** para tabelas totalmente planas e **JSON compacto** para estruturas aninhadas ou irregulares. Para respostas consumidas por código, prefira saída estruturada em JSON, salvo se houver validação específica para o outro formato.

### 7.7 Decodificação especulativa e predicted outputs

Essas técnicas reduzem principalmente latência. As **predicted outputs** da OpenAI aceleram respostas em que grande parte do conteúdo é conhecida, mas os modelos compatíveis serão desligados em 14/01/2027. Tokens de predição rejeitados também aparecem no uso [O] ([Predicted Outputs](https://developers.openai.com/api/docs/guides/predicted-outputs/)). Não use em projetos novos. Em infraestrutura própria, a decodificação especulativa é uma otimização de velocidade e deve ser avaliada separadamente do custo por token.

## 8. Cache de respostas

Diferente do cache de prompt, este cache guarda a **resposta completa**. Um acerto dispensa a chamada ao modelo.

| Critério | Cache exato | Cache semântico |
|---|---|---|
| Correspondência | Requisição idêntica | Pergunta com embedding semelhante |
| Risco de resposta errada | Baixo; pode haver resposta desatualizada | Relevância de falsos positivos precisa ser medida |
| Custo adicional | Hash simples | Cálculo de embedding e busca vetorial |
| Melhor uso | Testes, retries, classificação repetida, consultas idênticas | FAQs e atendimento com perguntas repetidas de formas diferentes |
| Evitar | Dados que mudam antes do TTL | Dados pessoais, preços, saldos, ações e perguntas sensíveis a negação ou números |

### 8.1 Cache exato

Nenhum dos gateways abaixo publica uma taxa geral de acerto; ela depende da repetição do seu tráfego. Cada acerto elimina a chamada ao provedor.

| Gateway | Como ativar | Detalhes [O] |
|---|---|---|
| [LiteLLM](https://docs.litellm.ai/docs/proxy/caching) | `litellm_settings.cache: True` com Redis | Também no SDK: `Cache(type="redis", ...)` |
| [Portkey](https://docs.portkey.ai/docs/product/ai-gateway/caching) | `{"cache":{"mode":"simple","max_age":3600}}` | TTL mínimo de 60 s; só respostas 200; `x-portkey-cache-namespace` separa partições |
| [Helicone](https://docs.helicone.ai/features/advanced-usage/caching.md) | Header `Helicone-Cache-Enabled: true` | TTL padrão de 7 dias; chave inclui corpo, URL e headers relevantes |
| [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/features/caching/) | Header `cf-aig-cache-ttl: 3600` ou `cache_ttl` | Somente requisições idênticas; TTL de 60 s a 1 mês |
| [OpenRouter](https://openrouter.ai/announcements/response-caching) | Header `X-OpenRouter-Cache: true` | Acerto cobra zero tokens; TTL de 1 s a 24 h, padrão 5 min; `X-OpenRouter-Cache-Clear: true` limpa a entrada |
| [Bifrost](https://docs.getbifrost.ai/features/semantic-caching) | Modo direto por hash | Pode operar só com correspondência exata ou também com semântica |

~~~python
import litellm
from litellm.caching.caching import Cache

litellm.cache = Cache(type="redis", host="localhost", port=6379, ttl=3600)
~~~

~~~yaml
# config.yaml do proxy LiteLLM
litellm_settings:
  cache: True
  cache_params:
    type: redis
    ttl: 3600

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
~~~

~~~bash
export REDIS_HOST=localhost REDIS_PORT=6379
litellm --config /path/to/config.yaml
~~~

~~~bash
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-OpenRouter-Cache: true" \
  -H "X-OpenRouter-Cache-TTL: 300" \
  -d '{"model":"openrouter/auto","messages":[{"role":"user","content":"Qual é a capital do Brasil?"}]}'
~~~

Ao implementar um cache próprio, inclua na chave o modelo, a versão do prompt, os parâmetros, o contexto recuperado e o identificador do usuário ou tenant quando houver dados privados. Invalide o cache quando a base de conhecimento mudar.

~~~python
import hashlib, json

def cache_key(tenant, model, prompt_version, messages):
    raw = json.dumps(
        {"tenant": tenant, "model": model, "v": prompt_version, "messages": messages},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    )
    return hashlib.sha256(raw.encode()).hexdigest()
~~~

### 8.2 Cache semântico

| Estudo | Resultado |
|---|---|
| [GPT Semantic Cache](https://arxiv.org/abs/2411.05276) [P] | Hit rate de 61,6% a 68,8%; até −68,8% de chamadas; mais de 97% dos hits considerados positivos |
| [Teste da OpenRouter](https://openrouter.ai/blog/tutorials/semantic-caching/) [A] | Com limiar 0,75, todos os 4 modelos de embedding devolveram respostas erradas. Com limiar estrito e zero erros, só 5 a 27 de 100 perguntas vieram do cache |
| [vCache](https://arxiv.org/abs/2502.03771) [P] | Limiar aprendido por entrada: até 12,5x mais acertos e até 26x menos erros. Um limiar estático de 0,99 ainda teve 1,7% de erro após 150 mil amostras |
| [Calibração de cache semântico](https://arxiv.org/abs/2606.19719) [P] | Métricas offline de ranking podem escolher os piores modelos para produção; avalie precisão no limiar efetivamente usado |
| [llmtest.io](https://llmtest.io/blog/llm-semantic-caching-approaches-2026) | Afirma que APIs de carga mista têm 20–45% de acertos e FAQs 60–70%; o trecho consultado não apresenta um método de medição, portanto trate como estimativa não verificada |

Perguntas como "como ativar a autenticação de dois fatores" e "como desativar a autenticação de dois fatores" são muito semelhantes, mas exigem respostas opostas.

**Ferramentas:**

| Ferramenta | Uso | Cuidados |
|---|---|---|
| [GPTCache](https://github.com/zilliztech/GPTCache) | `pip install gptcache` | O slogan de economia de 10x é alegação do autor. O projeto não adiciona mais suporte a novas APIs e recomenda usar sua interface get/set |
| [RedisVL SemanticCache](https://docs.redisvl.com/en/latest/api/cache.html) | Cache semântico sobre Redis | Calibrar `distance_threshold` e definir TTL |
| [LiteLLM](https://docs.litellm.ai/docs/caching/all_caches) | `Cache(type="redis-semantic", ..., similarity_threshold=...)` ou `qdrant-semantic` | Exige modelo de embedding; a configuração depende do backend |
| [vCache](https://github.com/vcache-project/vCache) | Cache semântico com limite de erro definido pelo usuário | Implementação de pesquisa |

~~~python
from litellm.caching.caching import Cache

# Exemplo de cache semântico no LiteLLM
cache = Cache(
    type="redis-semantic",
    host="localhost",
    port=6379,
    similarity_threshold=0.95,
    ttl=3600,
    redis_semantic_cache_embedding_model="text-embedding-ada-002",
)
~~~

**Implantação recomendada:** execute primeiro em modo sombra, registrando quais respostas seriam servidas pelo cache sem devolvê-las ao usuário. Meça acertos corretos e falsos positivos com perguntas difíceis, incluindo negações, datas e números. Depois ative apenas para categorias de FAQ.

## 9. Roteamento e cascatas

**Roteamento** escolhe o modelo antes da chamada. **Cascata** chama primeiro um modelo barato e escala para um mais forte quando a resposta falha em uma verificação. Roteie no início da tarefa e mantenha o modelo durante a sessão, porque trocar de modelo exige reconstruir o cache.

### 9.1 Pesquisas e ferramentas

| Solução | Economia | Qualidade | Como aplicar |
|---|---|---|---|
| [RouteLLM](https://github.com/lm-sys/RouteLLM) ([artigo](https://arxiv.org/abs/2406.18665)) | Mais de 85% no MT Bench, 45% no MMLU e 35% no GSM8K em relação a usar só GPT-4 [P] ([LMSYS](https://lmsys.org/blog/2024-07-01-routellm/)) | 95% do desempenho do GPT-4; roteadores treinados só com Arena tiveram desempenho ruim no MMLU | `pip install "routellm[serve,eval]"`; calibrar o limiar. Sem alterações desde 10/08/2024 |
| [FrugalGPT](https://arxiv.org/abs/2305.05176) | Até −98% de custo em cascata [P, 2023] | Igualou o melhor modelo individual; alternativa: +4% de precisão sobre GPT-4 com o mesmo custo | Modelo barato → verificador → modelo forte |
| [Not Diamond](https://www.notdiamond.ai/blog/not-diamond-code-intelligent-model-routing-for-coding-agents) | Not Diamond Code: −39% no Poly-SWE-Bench e −61% no LongCodeQA [A]; até −66% incluindo modelos abertos [A] | Próximo do Opus 4.8 em esforço máximo, segundo o fornecedor. No RouterArena, custou US$ 9,34 por mil consultas contra US$ 14,02 do GPT-5, com 68,0% contra 74,0% de precisão [I] | Integrar ao gateway ou agente e comparar com baseline fixo |
| [Martian](https://withmartian.com/post/introducing-martian---better-ai-tools-through-better-understanding) | Alegação de 2023: até −97% em algumas tarefas com desempenho do GPT-4 [A] | Sem confirmação independente encontrada | Usar o [RouterBench](https://github.com/withmartian/routerbench) para avaliação |
| [OpenRouter Auto](https://openrouter.ai/blog/announcements/introducing-the-new-auto-router/) | MMLU Pro: US$ 140,93 contra US$ 393,34 do roteador antigo (−64,2%); DSQA: +87,6% [A] | MMLU Pro: 85,2% contra 86,6%; DSQA: 62,9% contra 43,2% | `"model": "openrouter/auto"` com `cost_tier` (`low`, `medium`, `high`, `xhigh`, `max`) e `session_id` fixo |
| [Arch-Router 1.5B](https://huggingface.co/katanemo/Arch-Router-1.5B) ([artigo](https://arxiv.org/abs/2506.16655)) | Sem percentual de custo publicado | 93,17% de acerto na escolha da rota; latência de 51 ms [P] | Definir rotas por domínio e ação |
| [LiteLLM Auto Router](https://docs.litellm.ai/blog/autorouter-v2) | Depende da configuração | Registra o motivo de cada decisão | `auto_router/complexity_router`, com níveis SIMPLE, MEDIUM, COMPLEX e REASONING |
| [Roteador kNN](https://arxiv.org/abs/2505.12601) | Depende dos dados | kNN bem ajustado iguala ou supera roteadores aprendidos [P] | Criar baseline com exemplos próprios rotulados |
| [AgentRouter](https://arxiv.org/abs/2609.22951) | −72% em relação a usar só modelo de fronteira; RouteLLM e FrugalGPT por etapa reduziram 31% e 44% [P] | Reteve 97,3% da qualidade do modelo de fronteira [P] | Referência para rotear por etapa em fluxos de agentes |

**Benchmarks independentes.** O [RouterBench](https://arxiv.org/abs/2403.12031) reúne mais de 405 mil resultados de inferência; em RAG, todos os roteadores superaram a estratégia sem roteamento [P] ([Martian](https://withmartian.com/post/introducing-routerbench)). O [RouterArena](https://arxiv.org/abs/2510.00202) concluiu que todos os roteadores avaliados ficaram abaixo do oráculo, principalmente por não reconhecerem quando um modelo menor seria suficiente [P].

### 9.2 Diferença de preço entre modelos

Na tabela da Anthropic da seção 2.2, o Claude Haiku 5.5 custa US$ 0,10 por milhão de tokens de entrada e US$ 0,50 de saída, contra US$ 4 e US$ 20 do Claude Opus 5.6, desde que o prompt do Haiku tenha até 100.000 tokens [O]. A diferença de preço não garante qualidade equivalente; teste cada categoria de tarefa.

### 9.3 Cascata com verificação

~~~python
def solve(task, validate):
    cheap = call_model("claude-haiku-5-5", task)
    if validate(cheap):
        return cheap
    return call_model("claude-opus-5-6", task)
~~~

Os nomes acima são ilustrativos; use os modelos escolhidos na sua avaliação.

- **Use cascata** quando houver uma verificação confiável e barata: JSON Schema, testes unitários, execução de código ou regras de negócio.
- **Use roteamento** quando a tarefa for longa e uma primeira tentativa errada custar caro.
- **Não use roteamento** quando a perda de qualidade tiver alto custo comercial e não houver como detectá-la.
- **Cálculo:** a cascata paga as duas chamadas quando escala. Só economiza se a maior parte das tarefas for resolvida pelo modelo barato.
- Não confie apenas na confiança declarada pelo próprio modelo; prefira verificações externas.

### 9.4 Destilação para modelos menores

Para uma tarefa estável e de alto volume, é possível coletar exemplos aprovados de um modelo forte e ajustar um modelo menor. Esta pesquisa não coletou um benchmark específico de destilação para APIs comerciais. Considere a destilação somente depois de ter um conjunto de avaliação, porque ela exige dados, treinamento e manutenção a cada mudança de tarefa.

## 10. Otimizações para agentes

### 10.1 Chamadas paralelas e em lote

**LLMCompiler** planeja um grafo de funções e executa em paralelo as chamadas independentes. Obteve até 3,7x menos latência, até 6,7x menos custo e até cerca de 9% mais precisão em relação ao ReAct [P] ([artigo](https://arxiv.org/abs/2312.04511)). Menos idas e voltas também significam menos reenvios do histórico.

- Execute no mesmo turno todas as buscas, leituras e consultas independentes.
- Mantenha sequenciais apenas as ações que dependem do resultado anterior ou que podem entrar em conflito.
- Se uma ferramenta for chamada muitas vezes para itens semelhantes, crie uma versão que aceite uma lista.
- Reutilize resultados já obtidos; não repita uma chamada idêntica se os dados não mudaram.
- Mantenha `parallel_tool_calls` fixo durante a sessão na OpenAI, pois alterá-lo pode afetar o cache [O].

### 10.2 Chamadas programáticas de ferramentas

Com **programmatic tool calling**, o modelo escreve código que chama várias ferramentas, filtra os resultados intermediários e devolve ao contexto somente o necessário.

- **Economia [O]:** média de 43.588 → 27.297 tokens (−37%) em tarefas complexas de pesquisa ([Anthropic](https://www.anthropic.com/research/advanced-tool-use)).
- **Qualidade [O]:** recuperação interna de conhecimento de 25,6% → 28,5%; benchmark GIA de 46,5% → 51,2%.
- **Use:** grandes resultados intermediários, agregações e fluxos com muitas chamadas.
- **Não use:** uma ou duas chamadas simples; a etapa de execução de código adiciona sobrecarga.

~~~json
{
  "tools": [
    { "type": "code_execution_20250825", "name": "code_execution" },
    {
      "name": "get_expenses",
      "description": "Retorna as despesas de um período.",
      "input_schema": {
        "type": "object",
        "properties": { "period": { "type": "string" } },
        "required": ["period"]
      },
      "allowed_callers": ["code_execution_20250825"]
    }
  ]
}
~~~

Confira a versão atual do tipo de ferramenta na [documentação de programmatic tool calling](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling).

O mesmo princípio vale para **execução de código com MCP**: expor servidores como módulos de código reduz o envio de definições. No exemplo da Anthropic, o consumo caiu de 150.000 para 2.000 tokens [O] ([Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)). Execute esse código em ambiente isolado.

### 10.3 Busca de ferramentas e redução de schemas

**O que é:** o modelo recebe inicialmente poucas ferramentas e carrega as demais quando precisa.

- **Economia [O]:** uma configuração com GitHub, Slack, Sentry, Grafana e Splunk pode consumir cerca de 55 mil tokens em definições; a busca reduz isso tipicamente em mais de 85%, carregando 3 a 5 ferramentas ([Tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md)).
- **Qualidade [O]:** a escolha da ferramenta piora acima de 30 a 50 ferramentas disponíveis.
- **Não use:** quando há poucas ferramentas e todas são usadas com frequência.

~~~json
{
  "tools": [
    { "type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25" },
    {
      "name": "get_weather",
      "description": "Consulta a previsão do tempo de uma cidade.",
      "input_schema": {
        "type": "object",
        "properties": { "city": { "type": "string" } },
        "required": ["city"]
      },
      "defer_loading": true
    }
  ]
}
~~~

Pelo menos uma ferramenta deve permanecer não adiada, normalmente a própria ferramenta de busca [O].

Para enxugar schemas: desconecte servidores MCP que o agente não usa, una ferramentas redundantes, remova parâmetros que o modelo nunca deve preencher e escreva descrições com uma frase sobre o que a ferramenta faz e quando usá-la. Prefixos de nomes, como `browser_` e `shell_`, ajudam a organizar as ferramentas [A] ([Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)).

### 10.4 Orçamentos e limite de turnos

| Mecanismo | Tipo | Configuração |
|---|---|---|
| [OpenAI Agents SDK](https://github.com/openai/openai-agents-python/blob/main/docs/running_agents.md) | Limite rígido; padrão de 10 turnos; gera `MaxTurnsExceeded` | `await Runner.run(agent, task, max_turns=10)` |
| [LiteLLM](https://docs.litellm.ai/docs/proxy/budgets) | Orçamento financeiro por sessão de agente | `max_budget_per_session` |
| [Anthropic task budgets](https://platform.claude.com/docs/en/build-with-claude/task-budgets) | Orçamento orientativo para todo o ciclo; mínimo de 20.000 tokens | `output_config.task_budget`, beta `task-budgets-2026-03-13` |
| [BATS / Budget Tracker](https://arxiv.org/abs/2511.17006) | Informa continuamente o orçamento restante | [Código do Google Research](https://github.com/google-research/budget-aware-agent) |

~~~json
{
  "output_config": {
    "task_budget": { "type": "tokens", "total": 64000 }
  }
}
~~~

Envie essa configuração às chamadas beta da Anthropic com o header `anthropic-beta: task-budgets-2026-03-13`.

O estudo BATS mostrou que apenas aumentar o número permitido de chamadas não melhora indefinidamente os agentes, porque eles não percebem o próprio orçamento. Com orçamento de 5 chamadas, o BATS já superou a melhor precisão do baseline. Com 100 chamadas, obteve 24,6% no BrowseComp, 46,0% no BrowseComp-ZH e 27,0% no HLE-Search usando Gemini 2.5 Pro [P].

Ao atingir o limite, devolva ao usuário o que foi concluído, o que falta e o motivo da parada, em vez de descartar o trabalho.

### 10.5 Parada antecipada

No [BAGEN](https://arxiv.org/abs/2606.00198), interromper trajetórias que falhariam economizou 28–64% dos tokens dessas trajetórias [P]. O artigo também mostra que estimar com precisão o orçamento restante ainda é difícil.

Implementação prática:

1. Encerre quando os critérios de conclusão forem atendidos e verificados.
2. Detecte chamadas repetidas com os mesmos argumentos e o mesmo resultado.
3. Após duas tentativas sem progresso, mude de estratégia ou pergunte ao usuário.
4. Não faça buscas adicionais apenas para confirmar uma informação já suficiente.

### 10.6 Limpeza de trajetória e memória

- **Edição de contexto da Anthropic:** em uma avaliação de busca na web com 100 turnos, reduziu o consumo de tokens em 84%. Em avaliação interna de busca agêntica, a edição de contexto melhorou o desempenho em 29%, e combinada com a ferramenta de memória, em 39% [O] ([anúncio](https://claude.com/resources/articles/context-management), [documentação](https://platform.claude.com/docs/en/build-with-claude/context-editing)).
- **AgentDiet:** remove automaticamente informação inútil, redundante ou expirada durante a execução. Reduziu a entrada em 39,9–59,7% e o custo total em 21,1–35,9%, mantendo o desempenho [P] ([artigo](https://arxiv.org/abs/2509.23586)).

~~~json
{
  "context_management": {
    "edits": [
      { "type": "clear_tool_uses_20250919" }
    ]
  }
}
~~~

A estratégia `clear_tool_uses_20250919` começa por padrão com 100.000 tokens de entrada [O]. Envie o header beta `anthropic-beta: context-management-2025-06-27` [O].

Qualquer limpeza altera o histórico e invalida o cache a partir do ponto alterado. Faça limpezas em lotes, quando houver bastante conteúdo a remover, e compare o custo total antes e depois [O] ([OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching)).

**Arquivos de memória:** grave decisões duráveis, preferências e estado do trabalho em arquivos curtos. Carregue no início apenas o necessário e busque o restante sob demanda. Revise esses arquivos periodicamente para remover conteúdo obsoleto. O [claude-mem](https://github.com/thedotmack/claude-mem) automatiza memória entre sessões (`npx claude-mem install`); avalie quanto contexto ele injeta em cada sessão.

### 10.7 Compactação

Substitui o histórico antigo por uma representação menor.

| Plataforma | Como usar |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/costs) | Compactação automática; `/compact Preserve arquivos alterados, decisões e erros`; `/clear` ao mudar para uma tarefa sem relação |
| [Anthropic API](https://platform.claude.com/docs/en/build-with-claude/compaction) | Compactação sob demanda (beta `compact-2026-09-04`, parâmetro `compaction`) ou por limite de tokens |
| [OpenAI Responses](https://developers.openai.com/api/docs/guides/compaction/) | `context_management` com `compact_threshold`, ou chamada manual a `/responses/compact` |

~~~python
# OpenAI: compactação automática no servidor
response = client.responses.create(
    model="gpt-6.1-sol",
    input=conversation,
    context_management=[{"type": "compaction", "compact_threshold": 200000}],
)
~~~

O limite de 200.000 acima é o do exemplo da OpenAI; escolha um valor adequado à sua aplicação. Não remova partes da janela devolvida pelo endpoint de compactação da OpenAI [O].

**Qualidade:** a Factory comparou três métodos em sessões longas reais, com perguntas sobre decisões, arquivos e continuidade. Em escala de 0 a 5, seu resumo estruturado e incremental marcou 3,70, a Anthropic 3,44 e a OpenAI 3,35 [A] ([Factory](https://factory.com/news/evaluating-compression)). O teste foi feito pela própria Factory em dezembro de 2025.

Modelo de resumo estruturado:

~~~markdown
## Objetivo e restrições do usuário
## Decisões tomadas
## Arquivos alterados e caminhos relevantes
## Erros encontrados e soluções
## Fatos, números e links que devem ser preservados
## Tarefas concluídas
## Próximos passos
~~~

Compacte quando o contexto estiver grande o suficiente para que a economia futura supere o custo do resumo e da regravação do cache. Uma janela deslizante simples, que descarta as mensagens mais antigas, é mais barata, mas pode perder instruções iniciais; prefira resumo estruturado.

### 10.8 Subagentes com contexto isolado

Um subagente explora um volume grande de dados em seu próprio contexto e devolve apenas um resumo, muitas vezes de 1.000 a 2.000 tokens [O] ([Anthropic](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)).

- **Ganho:** protege o contexto do agente principal e permite paralelismo.
- **Custo:** o subagente faz suas próprias chamadas. A Anthropic observou que agentes usam cerca de 4x mais tokens que conversas, e sistemas multiagentes cerca de 15x mais [O] ([Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)).
- **Qualidade:** no mesmo estudo, um sistema multiagente com Opus 4 como líder e Sonnet 4 como subagentes superou um único Opus 4 em 90,2% em uma avaliação interna de pesquisa [O].
- **Use** para pesquisa ampla, leitura de muitos arquivos e análise de logs.
- **Não use** para tarefas pequenas ou que exigem o mesmo contexto compartilhado.

~~~markdown
---
name: log-reader
description: Analisa logs grandes e devolve somente erros, causas e trechos relevantes.
model: haiku
---
Analise os logs indicados. Devolva no máximo 10 itens, com arquivo, linha e causa provável.
~~~

A documentação recomenda um modelo menor para subagentes simples [O] ([Claude Code costs](https://code.claude.com/docs/en/costs)). Dê ao subagente um objetivo claro, um limite de etapas e um formato curto de resposta.

## 11. Gateways, proxies e servidores MCP

**O que são:** um gateway centraliza as chamadas aos modelos e aplica cache, roteamento, orçamentos e registro de custos a todos os agentes. Um proxy de compressão transforma o conteúdo antes de enviá-lo ao modelo. Um servidor ou proxy MCP controla quais ferramentas e resultados chegam ao agente.

| Opção | Função principal | Economia e qualidade | Como configurar |
|---|---|---|---|
| [LiteLLM](https://github.com/BerriAI/litellm) | Gateway auto-hospedado com cache, roteamento e limites de gasto | Sem percentual geral; cada acerto de cache evita uma chamada | Cache por `litellm_settings.cache` (seção 8); orçamento por chave via `/key/generate` |
| [Portkey Gateway](https://github.com/Portkey-AI/gateway) | Gateway com cache simples e semântico, fallback e análise de uso | Sem taxa geral de acerto publicada | `npx @portkey-ai/gateway`; sobe em `http://localhost:8787/v1` |
| [Helicone](https://docs.helicone.ai/features/advanced-usage/caching.md) | Observabilidade e cache exato por header | Cada acerto evita a chamada; TTL padrão de 7 dias [O] | `Helicone-Cache-Enabled: true` |
| [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/features/caching/) | Cache de requisições idênticas | Cada acerto elimina a chamada ao provedor [O] | `cf-aig-cache-ttl` |
| [OpenRouter](https://openrouter.ai/announcements/response-caching) | Acesso a vários modelos, cache de respostas e roteamento automático | Acerto de cache cobra zero tokens [O]; roteamento pode economizar ou aumentar o custo (seção 9) | `X-OpenRouter-Cache: true`; `openrouter/auto` |
| [Bifrost](https://docs.getbifrost.ai/features/semantic-caching) | Cache direto ou semântico | Depende do tráfego; o modo semântico exige calibrar o limiar | Preferir o modo direto fora de FAQs |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Proxy de compressão reversível | Seção 4.2 | `headroom wrap claude` ou proxy local |
| [OptScale Kompressor](https://github.com/hystax/optscale-kompressor) | Proxy de compressão para agentes de programação | Seção 4.2 | Proxy local; preservar o cache |
| [Atlassian MCP Compressor](https://github.com/atlassian-labs/mcp-compressor) | Expõe poucas ferramentas e carrega schemas sob demanda | Sem percentual numérico no README; adiciona uma chamada para obter o schema [A] | SDK ou proxy CLI; `--shrinkfit` |
| [Serena](https://github.com/oraios/serena) | MCP para buscar e editar código por símbolo | Sem número publicado [A] | Seção 5.5 |
| [JSON MCP Server](https://github.com/berrydev-ai/json-mcp-server) | Consulta arquivos JSON com `jq`, sem carregar o arquivo inteiro | Sem número publicado | Requer `jq`; ferramenta `query_json` |
| [context-mode](https://github.com/mksglu/context-mode) | Processa saídas grandes em um ambiente isolado | Seção 4.2 | Plugin do Claude Code |

### 11.1 Orçamentos no LiteLLM

O LiteLLM permite limitar gastos do proxy inteiro, de equipes, usuários, chaves virtuais e sessões de agentes. Para uma sessão de agente, use `max_budget_per_session` em `litellm_params` [O] ([documentação de orçamentos](https://docs.litellm.ai/docs/proxy/budgets)). O limite não reduz o custo de uma tarefa normal; ele impede gastos descontrolados.

~~~bash
# Cria uma chave que pode gastar US$ 100 por mês
curl -X POST "$LITELLM_BASE_URL/key/generate" \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{"max_budget": 100, "budget_duration": "1mo"}'

# Verifica se o cache do proxy está funcionando
curl "$LITELLM_BASE_URL/cache/ping" \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY"
~~~

~~~bash
# Gasto efetivo da chave (info.spend) e data de renovação do orçamento
curl "$LITELLM_BASE_URL/key/info" \
  -H "Authorization: Bearer <nova-chave>"
~~~

**Cuidados [O]:** chamadas simultâneas podem ultrapassar parcialmente o teto; a reserva de orçamento reduz esse risco, mas não o elimina em todos os casos.

### 11.2 MCP Compressor

O agente vê inicialmente `get_tool_schema` e `invoke_tool`. Ele pede o schema completo somente da ferramenta escolhida. Com `--shrinkfit`, as respostas são limitadas a 20.000 caracteres; `--shrinkfit=10000` define outro limite. A resposta truncada inclui instruções para recuperar o conteúdo, e o original fica disponível para quem precisar [A] ([documentação](https://atlassian-labs.github.io/mcp-compressor/)).

~~~python
from mcp_compressor import CompressorClient

with CompressorClient(
    servers={"alpha": {"command": "python", "args": ["server.py"]}},
    compression_level="medium",
) as proxy:
    print([tool.name for tool in proxy.tools])
    print(proxy.invoke("echo", {"message": "hello"}))
~~~

Siga a [instalação oficial](https://atlassian-labs.github.io/mcp-compressor/getting-started/installation/). O backend precisa aceitar a inicialização legada do MCP [A].

### 11.3 Reduzir o custo de MCP no Claude Code

- No Claude Code, as definições de ferramentas MCP são adiadas por padrão: só os nomes e as instruções dos servidores entram no contexto até o uso de uma ferramenta [O] ([Manage costs](https://code.claude.com/docs/en/costs)).
- Use `/context` para ver o que ocupa o contexto e `/usage` para acompanhar o consumo [O].
- Prefira ferramentas de linha de comando, como `gh` e `git`, quando forem suficientes, pois não adicionam uma listagem por ferramenta [O].
- Desative servidores que o projeto não usa.

### 11.4 Quando usar um gateway

- **Use** quando vários agentes ou serviços compartilham provedores e precisam das mesmas regras de cache, orçamento e auditoria.
- **Não use** quando uma única aplicação pequena já controla essas funções diretamente.
- **Cuidados:** cada intermediário pode armazenar prompts e respostas; verifique retenção, privacidade e disponibilidade. Evite encadear vários compressores. Se o gateway alterar a ordem ou o conteúdo do prefixo, o cache do provedor deixa de funcionar.
- Portkey e o proxy do Headroom usam a porta 8787 nos exemplos locais desta pesquisa; ajuste a porta se executar os dois na mesma máquina.

## 12. Controle de qualidade e avaliações

Uma otimização só é válida se reduzir o custo por tarefa concluída sem piorar o resultado. Ferramentas de avaliação não economizam por si só.

### 12.1 Protocolo

1. **Defina a métrica:** registre modelo, tokens de entrada sem cache, leitura e escrita de cache, tokens de saída e de raciocínio, custo, latência, número de chamadas e sucesso de cada tarefa.
2. **Monte um conjunto fixo** com tarefas reais: casos comuns, casos difíceis, perguntas em português, dados com números e negações e tarefas que antes falharam.
3. **Defina antes o critério de aprovação:** taxa mínima de sucesso, custo máximo e erros que nunca são aceitáveis.
4. **Rode baseline e variante nos mesmos casos**, alterando uma técnica por vez. Repita as execuções para separar o efeito da variação normal do modelo.
5. **Separe custo com cache frio e cache quente**, para não atribuir a uma técnica um ganho causado pela ordem dos testes.
6. **Calcule o custo total**, incluindo falhas, novas tentativas, modelos compressores e recuperação de dados.
7. **Combine as otimizações aprovadas** e teste o conjunto, porque os ganhos não se somam linearmente.
8. **Libere gradualmente** para uma parte do tráfego, compare com o grupo de controle e reverta se a taxa de sucesso ou a conversão cair.
9. **Repita os testes** ao trocar de modelo, preço, prompt ou ferramenta.

~~~python
def cost_per_success(runs):
    successes = sum(1 for r in runs if r["success"])
    if successes == 0:
        return float("inf")
    return sum(r["cost"] for r in runs) / successes

def compare(baseline, variant):
    b = cost_per_success(baseline)
    v = cost_per_success(variant)
    return {
        "baseline": b,
        "variant": v,
        "baseline_success": sum(r["success"] for r in baseline) / len(baseline),
        "variant_success": sum(r["success"] for r in variant) / len(variant),
    }
~~~

### 12.2 Ferramentas

| Ferramenta | Uso | Observações |
|---|---|---|
| [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) | Testes declarativos de qualidade, custo, latência e uso de ferramentas no CI | `cost` aprova quando o custo é menor ou igual ao limite; `latency` mede em milissegundos [O] |
| [DeepEval](https://deepeval.com/docs/evaluation-unit-testing-in-ci-cd) | Testes em Python com `assert_test()` e `deepeval test run` | `TaskCompletionMetric()` avalia a conclusão da tarefa [O] |
| [OpenAI Evals](https://github.com/openai/evals) | Framework e registro de avaliações | Útil para registrar casos reais |
| [Braintrust](https://www.braintrust.dev/foundations/comparing-experiments) | Compara experimentos por qualidade, tokens e custo | Avaliações em batch custam 50% menos [O] ([Braintrust](https://www.braintrust.dev/blog/workflow-evals)) |

**Promptfoo:**

~~~yaml
# promptfooconfig.yaml
description: Baseline versus prompt otimizado
prompts:
  - file://prompts/baseline.txt
  - file://prompts/otimizado.txt
providers:
  - anthropic:messages:claude-haiku-5-5
defaultTest:
  assert:
    - type: javascript
      value: output.length <= 1200
    - type: cost
      threshold: 0.01
    - type: latency
      threshold: 10000
tests:
  - vars:
      pergunta: "Quero cancelar minha assinatura. Classifique a intenção."
    assert:
      - type: icontains
        value: cancelamento
  - vars:
      pergunta: "Não quero cancelar; só quero a segunda via da fatura."
    assert:
      - type: llm-rubric
        value: "Classifica como solicitação de fatura e não como cancelamento."
~~~

~~~bash
npx promptfoo@latest eval -c promptfooconfig.yaml --no-cache -o resultados.json
npx promptfoo@latest view
~~~

Ajuste provedor, modelo e limites à sua aplicação. Use os mesmos testes para baseline e variante.

**DeepEval:**

~~~python
# test_llm_app.py
import pytest
from deepeval import assert_test
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import TaskCompletionMetric
from deepeval.tracing import observe, update_current_trace

dataset = EvaluationDataset(goldens=[Golden(input="What is pi rounded to 2 decimal places?")])

@observe()
def my_ai_agent(query: str) -> str:
    answer = "Pi rounded to 2 decimal places is 3.14."  # substitua pela chamada real ao agente
    update_current_trace(input=query, output=answer)
    return answer

@pytest.mark.parametrize("golden", dataset.goldens)
def test_llm_app(golden: Golden):
    my_ai_agent(golden.input)
    assert_test(golden=golden, metrics=[TaskCompletionMetric()])
~~~

~~~bash
deepeval test run test_llm_app.py
~~~

### 12.3 Cuidados

- Prefira verificações determinísticas: testes de código, comparação com gabarito e validação de JSON Schema.
- Quando usar um LLM como avaliador, confira uma amostra manualmente. Use esse avaliador somente nos casos que as verificações determinísticas não resolvem.
- Avalie em português se os usuários escrevem em português; os resultados de tokenização e compreensão mudam entre idiomas.
- Observe regressões por categoria. Uma média estável pode esconder perda em uma categoria importante.
- Inclua indicadores de negócio quando a mudança afetar usuários finais, como resolução no primeiro contato e conversão.
- Uma resposta truncada por `max_tokens` deve contar como falha ou exigir continuação; não a considere economia.

## 13. Como aplicar em agentes

Receita para um agente novo ou existente, na ordem recomendada.

### Passo 1. Medir a linha de base

1. Registre em cada chamada: identificador da tarefa, modelo, entrada, cache lido, cache escrito, saída, raciocínio, custo e latência.
2. Execute o conjunto de avaliação da seção 12 e salve o custo por tarefa concluída e a taxa de sucesso.
3. No Claude Code, use `/context` e `/usage` [O] ([documentação](https://code.claude.com/docs/en/costs)).
4. Identifique onde está o maior gasto. Em agentes, geralmente são instruções e ferramentas reenviadas, histórico acumulado, saídas de ferramentas ou raciocínio.

### Passo 2. Limpar o prompt e as ferramentas

1. Remova instruções duplicadas ou obsoletas.
2. Mantenha somente as ferramentas usadas com frequência; adie as demais com busca de ferramentas ou MCP Compressor.
3. Corte descrições longas, mantendo o que a ferramenta faz, quando usá-la e quais parâmetros aceita.
4. Carregue instruções especializadas somente quando a tarefa exigir.

### Passo 3. Organizar para cache

1. Coloque ferramentas, system prompt e documentos fixos no início.
2. Envie data, hora, identificadores e contexto da pergunta na última mensagem.
3. Fixe a ordem das ferramentas e das chaves JSON.
4. Ative o cache conforme o provedor e confirme o acerto na segunda chamada.

~~~json
{
  "model": "claude-sonnet-5-6",
  "max_tokens": 1024,
  "system": [
    {
      "type": "text",
      "text": "<instruções fixas do agente, acima do mínimo para cache>",
      "cache_control": { "type": "ephemeral" }
    }
  ],
  "messages": [
    { "role": "user", "content": "Data: 29/12/2026. Resuma o chamado 123." }
  ]
}
~~~

Se o modelo usado for outro, aplique os parâmetros da seção 2. Uma tarefa com várias subtarefas paralelas deve enviar a primeira chamada sozinha para criar o cache.

### Passo 4. Reduzir o que entra pelo contexto

1. Dê ao agente busca, leitura por trecho e filtros.
2. Faça as ferramentas devolverem apenas campos necessários, com paginação e limite.
3. Salve saídas grandes em arquivo e envie ao modelo um resumo e o caminho para recuperar o original.
4. Ative um compressor reversível se ainda houver muito conteúdo repetido.

### Passo 5. Controlar o ciclo

1. Defina `max_turns`, limite de tokens e orçamento financeiro.
2. Informe ao agente o orçamento restante, acrescentando essa informação ao final do contexto.
3. Execute chamadas independentes em paralelo.
4. Guarde resultados de ferramentas em um cache local da tarefa para evitar repetição.
5. Pare se o mesmo erro ou a mesma ação se repetir.

### Passo 6. Controlar saída e modelo

1. Use o prompt da seção 15.
2. Defina `max_tokens` ou o equivalente com margem suficiente para não truncar respostas válidas.
3. Exija saídas estruturadas quando outro programa for ler o resultado.
4. Escolha o menor esforço de raciocínio que passa na avaliação.
5. Direcione tarefas simples para modelos menores no início da sessão; use cadeia de fallback ou cascata com verificação.

### Passo 7. Gerenciar sessões longas

1. Limpe saídas antigas ou compacte somente quando o contexto atingir um limite definido.
2. Preserve objetivo, restrições, decisões, arquivos, erros e próximos passos.
3. Grave fatos permanentes em arquivos de memória curtos.
4. Use subagentes apenas para volumes grandes e peça respostas curtas.

### Passo 8. Transferir trabalho offline

Envie classificação em massa, relatórios, indexação e avaliações para batch. Ative cache exato de respostas para consultas repetidas.

### Passo 9. Validar e manter

1. Execute a avaliação e compare com a linha de base.
2. Libere gradualmente.
3. Revise periodicamente os registros de custo, a taxa de acerto de cache e as falhas.
4. Sempre que criar um novo agente, incorpore as regras da seção 15 como padrão.

### Modelo de ciclo de agente

Exemplo conceitual; adapte as funções ao seu provedor.

~~~python
import json

def run_agent(task, llm, tools, max_turns=10, token_budget=50000):
    history = [{"role": "user", "content": task}]   # somente acrescentar
    memo = {}
    used = 0
    repeats = 0

    for turn in range(max_turns):
        response = llm(history)                     # anexa o orçamento restante ao fim
        used += response.total_tokens

        if not response.tool_calls:
            return response.text

        for call in response.tool_calls:
            key = call.name + json.dumps(call.args, sort_keys=True)
            if call.read_only and key in memo:
                repeats += 1
                result = "Resultado idêntico ao já obtido nesta tarefa; consulte a chamada anterior."
            else:
                result = trim_and_save(tools[call.name](**call.args))
                if call.read_only:
                    memo[key] = result
            history.append({"role": "tool", "tool_call_id": call.id, "content": result})

        if repeats >= 2:
            return "Sem progresso: chamadas repetidas. Histórico disponível para revisão."
        if used >= token_budget:
            return "Orçamento de tokens atingido antes da conclusão."

    return "Limite de turnos atingido antes da conclusão."
~~~

## 14. O que as IAs/bots devem manter na memória

Guarde estas regras como fatos permanentes. Elas são curtas para ocupar pouco contexto em cada sessão.

- Economia de tokens nunca pode comprometer a conclusão correta da tarefa.
- A métrica que decide uma otimização é o custo total por tarefa concluída com sucesso, incluindo falhas e novas tentativas.
- Uma mudança só permanece ativa se mantiver a qualidade em uma avaliação comparativa com a versão anterior.
- O primeiro conteúdo do prompt deve ser estável; dados variáveis ficam no final.
- Ferramentas e chaves JSON devem manter sempre a mesma ordem.
- O histórico de uma conversa deve receber apenas acréscimos, exceto em compactações planejadas.
- Trocar de modelo ou alterar o início do prompt no meio da sessão invalida o cache.
- Deve-se ler somente o trecho de arquivo, log ou página necessário para a etapa atual.
- Resultados de ferramentas devem ser filtrados, paginados e deduplicados, mantendo o original recuperável.
- Compressão reversível tem preferência sobre compressão com perda.
- Chamadas independentes devem ser feitas em paralelo; chamadas idênticas não devem ser repetidas.
- Trabalho concluído deve ser reutilizado, não refeito.
- Servidores e ferramentas pouco usados devem ser adiados ou desativados.
- Todo agente deve ter limite de etapas e de tokens e parar quando não houver progresso.
- A resposta começa pela informação principal e não contém preâmbulo, repetição da pergunta ou encerramento desnecessário.
- O usuário recebe a resposta no próprio idioma; sua pergunta não deve ser reescrita em gramática quebrada para economizar tokens.
- Dados lidos por outros programas devem usar saída estruturada; TOON e CSV servem principalmente para listas uniformes.
- O esforço de raciocínio deve ser o menor que resolva corretamente aquele tipo de tarefa.
- Tarefas simples podem ir para modelos mais baratos; tarefas offline podem usar batch.
- Cache exato de respostas tem preferência; cache semântico é adequado apenas para perguntas frequentes de baixo risco.
- Históricos longos devem ser resumidos preservando objetivos, restrições, decisões, arquivos, erros e próximos passos.
- Subagentes devem receber apenas trabalhos volumosos e devolver resumos curtos.
- Números de economia divulgados por fabricantes devem ser confirmados com dados próprios.
- Todo novo agente criado deve receber estas regras de economia por padrão.
- A memória deve conter somente fatos duráveis, sem duplicatas; informações temporárias pertencem à tarefa atual.

## 15. Checklist para system prompts

Coloque o bloco completo logo após a definição do papel do agente, dentro do prefixo fixo. Use a versão ultracurta quando o limite de contexto do próprio prompt for muito restrito. Não use as duas versões ao mesmo tempo.

### 15.1 Bloco completo

~~~text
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
~~~

### 15.2 Prompt ultracurto padrão

~~~text
Token economy (never at the cost of task success):
- Answer first. No preamble, recap, apology, filler or closing. Fewest words that fully answer; lists/tables only when denser.
- Match user's language; reply length ≤ need.
- Read/fetch only what the step needs; slice files/logs; never paste whole docs.
- Trim tool output: key fields only, dedupe, cap; parallelize independent calls; no repeat calls.
- Max steps 10; stop or ask when no progress.
- Reuse prior results; never redo finished work.
- Stable prompt prefix; dynamic data last; don't edit past turns.
- Lowest reasoning effort that works; structured output for machine-read data.
- Summarize long context, keeping decisions, files, errors.
~~~

### 15.3 Verificação antes de publicar um agente

- [ ] O papel do agente e suas instruções estão escritos sem repetições.
- [ ] O bloco de economia está no prefixo fixo.
- [ ] Somente as ferramentas necessárias estão disponíveis.
- [ ] Cache de prompt está ativado e os acertos foram verificados.
- [ ] Limites de saída, turnos e orçamento estão definidos.
- [ ] Esforço de raciocínio foi escolhido por avaliação.
- [ ] As regras foram testadas em tarefas reais, inclusive em português.

## 16. Índice completo de fontes

As fontes aparecem uma única vez, agrupadas pela seção em que são citadas pela primeira vez. São 136 fontes e 3 endereços usados nos exemplos de código.

### 16.1 Ordem de adoção por ROI (seção 1)

- [AgentDiet — artigo](https://arxiv.org/abs/2509.23586) — `arxiv.org/abs/2509.23586`
- [Caveman — repositório](https://github.com/JuliusBrussee/caveman) — `github.com/JuliusBrussee/caveman`
- [JetBrains](https://blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/) — `blog.jetbrains.com/ai/2026/07/speak-to-ai-agents-like-cavemen-tosave-tokens/`
- [OptScale](https://optscale.ai/blog/context-compression-coding-agents) — `optscale.ai/blog/context-compression-coding-agents`

### 16.2 Prompt caching (seção 2)

- [OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching) — `developers.openai.com/api/docs/guides/prompt-caching`
- [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) — `manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus`
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — `platform.claude.com/docs/en/build-with-claude/prompt-caching`
- [Saídas estruturadas](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) — `platform.claude.com/docs/en/build-with-claude/structured-outputs`
- [Context caching](https://ai.google.dev/gemini-api/docs/caching) — `ai.google.dev/gemini-api/docs/caching`
- [Preços do Gemini](https://ai.google.dev/gemini-api/docs/pricing) — `ai.google.dev/gemini-api/docs/pricing`
- [Documentação do Google Cloud](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching) — `docs.cloud.google.com/gemini/platform/models/capabilities/context-caching`
- [Pricing](https://x.ai/docs/developers/pricing.md) — `x.ai/docs/developers/pricing.md`
- [Prompt caching](https://x.ai/docs/developers/advanced-api-usage/prompt-caching) — `x.ai/docs/developers/advanced-api-usage/prompt-caching`
- [VLLM Automatic Prefix Caching](https://github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md) — `github.com/vllm-project/vllm/blob/main/docs/features/automatic_prefix_caching.md`
- [SGLang RadixAttention](https://github.com/sgl-project/sglang) — `github.com/sgl-project/sglang`
- [SGLang RadixAttention — artigo](https://arxiv.org/abs/2312.07104) — `arxiv.org/abs/2312.07104`
- [LMCache](https://github.com/LMCache/LMCache) — `github.com/LMCache/LMCache`
- [LMCache — artigo](https://arxiv.org/abs/2510.09665) — `arxiv.org/abs/2510.09665`
- [VLLM CLI](https://docs.vllm.ai/en/stable/cli/serve.html) — `docs.vllm.ai/en/stable/cli/serve.html`
- [LMCache quick start](https://docs.lmcache.ai/mp/quickstart.html) — `docs.lmcache.ai/mp/quickstart.html`

### 16.3 Batch e processamento assíncrono (seção 3)

- [Anthropic Message Batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing) — `platform.claude.com/docs/en/build-with-claude/batch-processing`
- [OpenAI Batch](https://developers.openai.com/api/docs/guides/batch) — `developers.openai.com/api/docs/guides/batch`
- [OpenAI Background](https://developers.openai.com/api/docs/guides/flex-processing) — `developers.openai.com/api/docs/guides/flex-processing`
- [Gemini Batch](https://ai.google.dev/gemini-api/docs/batch-api) — `ai.google.dev/gemini-api/docs/batch-api`

### 16.4 Compressão de saídas de ferramentas, JSON e logs (seção 4)

- [Writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents) — `www.anthropic.com/research/writing-tools-for-agents`
- [Custos do Claude Code](https://code.claude.com/docs/en/costs) — `code.claude.com/docs/en/costs`
- [Headroom](https://github.com/headroomlabs-ai/headroom) — `github.com/headroomlabs-ai/headroom`
- [OptScale Kompressor](https://github.com/hystax/optscale-kompressor) — `github.com/hystax/optscale-kompressor`
- [Token-optimizer-mcp](https://github.com/ooples/token-optimizer-mcp) — `github.com/ooples/token-optimizer-mcp`
- [Llmtrim](https://github.com/fkiene/llmtrim) — `github.com/fkiene/llmtrim`
- [Context-mode](https://github.com/mksglu/context-mode) — `github.com/mksglu/context-mode`
- [RTK](https://github.com/rtk-ai/rtk) — `github.com/rtk-ai/rtk`
- [Alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer) — `github.com/alexgreensh/token-optimizer`
- [LogPare](https://github.com/logpare/logpare) — `github.com/logpare/logpare`
- [Drain3](https://github.com/logpai/Drain3) — `github.com/logpai/Drain3`
- [Tokenfold](https://github.com/snchimata/tokenfold) — `github.com/snchimata/tokenfold`
- [Tokenjuice](https://github.com/vincentkoc/tokenjuice) — `github.com/vincentkoc/tokenjuice`
- [Sqz](https://github.com/ojuschugh1/sqz) — `github.com/ojuschugh1/sqz`

### 16.5 Compressão de prompt e contexto (seção 5)

- [TOON](https://github.com/toon-format/toon) — `github.com/toon-format/toon`
- [PromptMin](https://github.com/DelvyG/promptmin) — `github.com/DelvyG/promptmin`
- [RECOMP](https://arxiv.org/abs/2310.04408) — `arxiv.org/abs/2310.04408`
- [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — `www.anthropic.com/research/effective-context-engineering-for-ai-agents`
- [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) — `aclanthology.org/2024.tacl-1.9/`
- [Guia da NVIDIA sobre chunking](https://developer.nvidia.com/blog/finding-the-best-chunking-strategy-for-accurate-ai-responses/) — `developer.nvidia.com/blog/finding-the-best-chunking-strategy-for-accurate-ai-responses/`
- [LLMLingua](https://aclanthology.org/2023.emnlp-main.825/) — `aclanthology.org/2023.emnlp-main.825/`
- [LongLLMLingua](https://aclanthology.org/2024.acl-long.91/) — `aclanthology.org/2024.acl-long.91/`
- [LLMLingua-2](https://arxiv.org/abs/2403.12968) — `arxiv.org/abs/2403.12968`
- [Selective Context](https://arxiv.org/abs/2310.06201) — `arxiv.org/abs/2310.06201`
- [Microsoft/LLMLingua](https://github.com/microsoft/LLMLingua) — `github.com/microsoft/LLMLingua`
- [Gist tokens](https://arxiv.org/abs/2304.08467) — `arxiv.org/abs/2304.08467`
- [Gist tokens — repositório](https://github.com/jayelm/gisting) — `github.com/jayelm/gisting`
- [ICAE](https://arxiv.org/abs/2307.06945) — `arxiv.org/abs/2307.06945`
- [ICAE — repositório](https://github.com/getao/icae) — `github.com/getao/icae`
- [500xCompressor](https://arxiv.org/abs/2408.03094) — `arxiv.org/abs/2408.03094`
- [500xCompressor — repositório](https://github.com/ZongqianLi/500xCompressor) — `github.com/ZongqianLi/500xCompressor`
- [XRAG](https://arxiv.org/abs/2405.13792) — `arxiv.org/abs/2405.13792`
- [Aider repository map](https://aider.chat/docs/repomap.html) — `aider.chat/docs/repomap.html`
- [Aider — repositório](https://github.com/Aider-AI/aider) — `github.com/Aider-AI/aider`
- [Repomix](https://github.com/yamadashy/repomix) — `github.com/yamadashy/repomix`
- [Serena](https://github.com/oraios/serena) — `github.com/oraios/serena`
- [Code-review-graph](https://github.com/tirth8205/code-review-graph) — `github.com/tirth8205/code-review-graph`

### 16.6 Tokenização e idioma (seção 6)

- [Tokenizer Tax](https://arxiv.org/abs/2605.24718) — `arxiv.org/abs/2605.24718`
- [Tiktoken](https://github.com/openai/tiktoken) — `github.com/openai/tiktoken`

### 16.7 Formato e controle de saída (seção 7)

- [XAI](https://x.ai/docs/developers/advanced-api-usage/prompt-caching/usage-and-pricing.md) — `x.ai/docs/developers/advanced-api-usage/prompt-caching/usage-and-pricing.md`
- [ArXiv 2606.24083](https://arxiv.org/abs/2606.24083) — `arxiv.org/abs/2606.24083`
- [Cavewoman — repositório](https://github.com/danielle34/cavewoman) — `github.com/danielle34/cavewoman`
- [Vals AI](https://www.vals.ai/research/reasoning-effort) — `www.vals.ai/research/reasoning-effort`
- [Chain of Draft — artigo](https://arxiv.org/abs/2502.18600) — `arxiv.org/abs/2502.18600`
- [Chain of Draft — repositório](https://github.com/sileix/chain-of-draft) — `github.com/sileix/chain-of-draft`
- [OpenAI](https://openai.com/index/introducing-structured-outputs-in-the-api/) — `openai.com/index/introducing-structured-outputs-in-the-api/`
- [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) — `developers.openai.com/api/docs/guides/structured-outputs`
- [Token-efficient tool use](https://docs.claude.com/en/docs/agents-and-tools/tool-use/token-efficient-tool-use) — `docs.claude.com/en/docs/agents-and-tools/tool-use/token-efficient-tool-use`
- [Benchmarks](https://toonformat.dev/guide/benchmarks) — `toonformat.dev/guide/benchmarks`
- [Idir.ai](https://www.idir.ai/en/blog/i-made-a-mistake-about-toon-and-heres-the-data-that-proved-me-wrong) — `www.idir.ai/en/blog/i-made-a-mistake-about-toon-and-heres-the-data-that-proved-me-wrong`
- [Keelan Vella](https://keelan.vellazerafa.com/blogs/toon-vs-json-vs-csv-i-counted-the-tokens) — `keelan.vellazerafa.com/blogs/toon-vs-json-vs-csv-i-counted-the-tokens`
- [Predicted Outputs](https://developers.openai.com/api/docs/guides/predicted-outputs/) — `developers.openai.com/api/docs/guides/predicted-outputs/`

### 16.8 Cache de respostas (seção 8)

- [LiteLLM](https://docs.litellm.ai/docs/proxy/caching) — `docs.litellm.ai/docs/proxy/caching`
- [Portkey](https://docs.portkey.ai/docs/product/ai-gateway/caching) — `docs.portkey.ai/docs/product/ai-gateway/caching`
- [Helicone](https://docs.helicone.ai/features/advanced-usage/caching.md) — `docs.helicone.ai/features/advanced-usage/caching.md`
- [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/features/caching/) — `developers.cloudflare.com/ai-gateway/features/caching/`
- [OpenRouter](https://openrouter.ai/announcements/response-caching) — `openrouter.ai/announcements/response-caching`
- [Bifrost](https://docs.getbifrost.ai/features/semantic-caching) — `docs.getbifrost.ai/features/semantic-caching`
- [GPT Semantic Cache](https://arxiv.org/abs/2411.05276) — `arxiv.org/abs/2411.05276`
- [Teste da OpenRouter](https://openrouter.ai/blog/tutorials/semantic-caching/) — `openrouter.ai/blog/tutorials/semantic-caching/`
- [VCache](https://arxiv.org/abs/2502.03771) — `arxiv.org/abs/2502.03771`
- [Calibração de cache semântico](https://arxiv.org/abs/2606.19719) — `arxiv.org/abs/2606.19719`
- [Llmtest.io](https://llmtest.io/blog/llm-semantic-caching-approaches-2026) — `llmtest.io/blog/llm-semantic-caching-approaches-2026`
- [GPTCache](https://github.com/zilliztech/GPTCache) — `github.com/zilliztech/GPTCache`
- [RedisVL SemanticCache](https://docs.redisvl.com/en/latest/api/cache.html) — `docs.redisvl.com/en/latest/api/cache.html`
- [LiteLLM](https://docs.litellm.ai/docs/caching/all_caches) — `docs.litellm.ai/docs/caching/all_caches`
- [VCache](https://github.com/vcache-project/vCache) — `github.com/vcache-project/vCache`

### 16.9 Roteamento e cascatas (seção 9)

- [RouteLLM](https://github.com/lm-sys/RouteLLM) — `github.com/lm-sys/RouteLLM`
- [RouteLLM — artigo](https://arxiv.org/abs/2406.18665) — `arxiv.org/abs/2406.18665`
- [LMSYS](https://lmsys.org/blog/2024-07-01-routellm/) — `lmsys.org/blog/2024-07-01-routellm/`
- [FrugalGPT](https://arxiv.org/abs/2305.05176) — `arxiv.org/abs/2305.05176`
- [Not Diamond](https://www.notdiamond.ai/blog/not-diamond-code-intelligent-model-routing-for-coding-agents) — `www.notdiamond.ai/blog/not-diamond-code-intelligent-model-routing-for-coding-agents`
- [Martian](https://withmartian.com/post/introducing-martian---better-ai-tools-through-better-understanding) — `withmartian.com/post/introducing-martian---better-ai-tools-through-better-understanding`
- [RouterBench](https://github.com/withmartian/routerbench) — `github.com/withmartian/routerbench`
- [OpenRouter Auto](https://openrouter.ai/blog/announcements/introducing-the-new-auto-router/) — `openrouter.ai/blog/announcements/introducing-the-new-auto-router/`
- [Arch-Router 1.5B](https://huggingface.co/katanemo/Arch-Router-1.5B) — `huggingface.co/katanemo/Arch-Router-1.5B`
- [Arch-Router — artigo](https://arxiv.org/abs/2506.16655) — `arxiv.org/abs/2506.16655`
- [LiteLLM Auto Router](https://docs.litellm.ai/blog/autorouter-v2) — `docs.litellm.ai/blog/autorouter-v2`
- [Roteador kNN](https://arxiv.org/abs/2505.12601) — `arxiv.org/abs/2505.12601`
- [AgentRouter](https://arxiv.org/abs/2609.22951) — `arxiv.org/abs/2609.22951`
- [RouterBench](https://arxiv.org/abs/2403.12031) — `arxiv.org/abs/2403.12031`
- [Martian](https://withmartian.com/post/introducing-routerbench) — `withmartian.com/post/introducing-routerbench`
- [RouterArena](https://arxiv.org/abs/2510.00202) — `arxiv.org/abs/2510.00202`

### 16.10 Otimizações para agentes (seção 10)

- [LLMCompiler — artigo](https://arxiv.org/abs/2312.04511) — `arxiv.org/abs/2312.04511`
- [Anthropic](https://www.anthropic.com/research/advanced-tool-use) — `www.anthropic.com/research/advanced-tool-use`
- [Documentação de programmatic tool calling](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling) — `platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling`
- [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) — `www.anthropic.com/engineering/code-execution-with-mcp`
- [Tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md) — `platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool.md`
- [OpenAI Agents SDK](https://github.com/openai/openai-agents-python/blob/main/docs/running_agents.md) — `github.com/openai/openai-agents-python/blob/main/docs/running_agents.md`
- [LiteLLM](https://docs.litellm.ai/docs/proxy/budgets) — `docs.litellm.ai/docs/proxy/budgets`
- [Anthropic task budgets](https://platform.claude.com/docs/en/build-with-claude/task-budgets) — `platform.claude.com/docs/en/build-with-claude/task-budgets`
- [BATS / Budget Tracker](https://arxiv.org/abs/2511.17006) — `arxiv.org/abs/2511.17006`
- [Código do Google Research](https://github.com/google-research/budget-aware-agent) — `github.com/google-research/budget-aware-agent`
- [BAGEN](https://arxiv.org/abs/2606.00198) — `arxiv.org/abs/2606.00198`
- [Anthropic — anúncio de gerenciamento de contexto](https://claude.com/resources/articles/context-management) — `claude.com/resources/articles/context-management`
- [Anthropic — edição de contexto](https://platform.claude.com/docs/en/build-with-claude/context-editing) — `platform.claude.com/docs/en/build-with-claude/context-editing`
- [Claude-mem](https://github.com/thedotmack/claude-mem) — `github.com/thedotmack/claude-mem`
- [Anthropic API](https://platform.claude.com/docs/en/build-with-claude/compaction) — `platform.claude.com/docs/en/build-with-claude/compaction`
- [OpenAI Responses](https://developers.openai.com/api/docs/guides/compaction/) — `developers.openai.com/api/docs/guides/compaction/`
- [Factory](https://factory.com/news/evaluating-compression) — `factory.com/news/evaluating-compression`
- [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) — `www.anthropic.com/engineering/multi-agent-research-system`

### 16.11 Gateways, proxies e servidores MCP (seção 11)

- [LiteLLM](https://github.com/BerriAI/litellm) — `github.com/BerriAI/litellm`
- [Portkey Gateway](https://github.com/Portkey-AI/gateway) — `github.com/Portkey-AI/gateway`
- [Atlassian MCP Compressor](https://github.com/atlassian-labs/mcp-compressor) — `github.com/atlassian-labs/mcp-compressor`
- [JSON MCP Server](https://github.com/berrydev-ai/json-mcp-server) — `github.com/berrydev-ai/json-mcp-server`
- [MCP Compressor — documentação](https://atlassian-labs.github.io/mcp-compressor/) — `atlassian-labs.github.io/mcp-compressor/`
- [MCP Compressor — instalação](https://atlassian-labs.github.io/mcp-compressor/getting-started/installation/) — `atlassian-labs.github.io/mcp-compressor/getting-started/installation/`

### 16.12 Controle de qualidade e avaliações (seção 12)

- [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) — `www.promptfoo.dev/docs/configuration/expected-outputs/`
- [DeepEval](https://deepeval.com/docs/evaluation-unit-testing-in-ci-cd) — `deepeval.com/docs/evaluation-unit-testing-in-ci-cd`
- [OpenAI Evals](https://github.com/openai/evals) — `github.com/openai/evals`
- [Braintrust](https://www.braintrust.dev/foundations/comparing-experiments) — `www.braintrust.dev/foundations/comparing-experiments`
- [Braintrust](https://www.braintrust.dev/blog/workflow-evals) — `www.braintrust.dev/blog/workflow-evals`

### 16.13 Endpoints e arquivos usados nos exemplos

- [Anthropic Messages API](https://api.anthropic.com/v1/messages)
- [OpenRouter Chat Completions API](https://openrouter.ai/api/v1/chat/completions)
- [Script de instalação do OptScale Kompressor](https://raw.githubusercontent.com/hystax/optscale-kompressor/main/install.sh)
