# Pesquisa — Desenvolvimento de jogos no Roblox

Compilado em **30/12/2026**. Base: documentação oficial Roblox/creator-docs (commit de 30/12/2026, 07:08, horário de Brasília), DevForum, GitHub, papers, vídeos e outras fontes indicadas em cada fato. Recursos em beta ou previstos podem mudar.

## Sumário

- [1. Roblox Studio e fluxo de trabalho](#1-roblox-studio-e-fluxo-de-trabalho)
- [2. Luau](#2-luau)
- [3. Arquitetura cliente-servidor, rede e replicação](#3-arquitetura-cliente-servidor-rede-e-replicação)
- [4. Dados: DataStores, MemoryStores, Messaging, HTTP, Open Cloud](#4-dados-datastores-memorystores-messaging-http-open-cloud)
- [5. UI, animação, áudio, avatares, iluminação, materiais, SLIM, desempenho](#5-ui-animação-áudio-avatares-iluminação-materiais-slim-desempenho)
- [6. Monetização](#6-monetização)
- [7. Descoberta e crescimento](#7-descoberta-e-crescimento)
- [8. Políticas e segurança da plataforma](#8-políticas-e-segurança-da-plataforma)
- [9. Mudanças recentes e roadmap 2025–2026](#9-mudanças-recentes-e-roadmap-20252026)
- [10. Gêneros e estudos de caso](#10-gêneros-e-estudos-de-caso)
- [11. Segurança e anti-exploit (aprofundado)](#11-segurança-e-anti-exploit-aprofundado)
- [12. Repositórios GitHub e ferramentas](#12-repositórios-github-e-ferramentas)
- [13. Pesquisa acadêmica](#13-pesquisa-acadêmica)
- [14. Vídeos e tutoriais (transcrições oficiais)](#14-vídeos-e-tutoriais-transcrições-oficiais)
- [15. Recursos de aprendizado](#15-recursos-de-aprendizado)
- [16. Criar jogos pelo celular e Open Cloud](#16-criar-jogos-pelo-celular-e-open-cloud)
- [Lacunas e verificações pendentes](#lacunas-e-verificações-pendentes)
- [Fontes](#fontes)

## 1. Roblox Studio e fluxo de trabalho

### Resumo
O Studio é a IDE oficial, com colaboração em tempo real (Team Create), editor de scripts com lint/type checking, e ferramentas de IA (Assistant, MCP). Para versionamento, há Script Sync nativo (só scripts) e Rojo (projeto inteiro em arquivos), com gerenciadores de toolchain (Rokit) e pacotes (Wally).

### Fatos
- O editor de scripts do Studio inclui linting, type checking, autocomplete e edição colaborativa. (https://create.roblox.com/docs/scripting/sync)
- Script Sync (nativo) sincroniza scripts do data model com arquivos .luau no disco, nos dois sentidos; indicado para usar editor externo/Git só para código, e funciona com as ferramentas de colaboração do Roblox. (https://create.roblox.com/docs/scripting/sync)
- Script Sync: não é possível controlar o depurador do Studio a partir de um ambiente externo. (https://create.roblox.com/docs/scripting/sync)
- Rojo (comunitário, não mantido pela Roblox) segue abordagem "file system-first": servidor local + plugin do Studio sincronizam arquivos do disco para o data model; também faz build. (https://create.roblox.com/docs/projects/rojo)
- Rojo "parcialmente gerenciado": Rojo gerencia o código (Git como fonte da verdade) e places/assets ficam no Roblox com Team Create e packages; recomendado para a maioria das equipes que usam Git. (https://create.roblox.com/docs/projects/rojo)
- Rojo "totalmente gerenciado": Rojo gerencia o jogo inteiro, inclusive modelos e imagens; Git é fonte da verdade e CI faz build e publica. (https://create.roblox.com/docs/projects/rojo)
- A doc oficial sugere um gerenciador de toolchain como Rokit para fixar versões de Rojo/Wally/Lune por projeto (rokit.toml). (https://create.roblox.com/docs/projects/rojo)
- Packages: agrupam assets reutilizáveis entre jogos; permitem atualizar todas as cópias ou só algumas, auto-update, permissões Edit/Use e histórico de versões com restauração. (https://create.roblox.com/docs/projects/assets/packages)
- Team Create com outros criadores exige age check (ID ou estimativa facial); depois, por padrão só se colabora com faixas etárias compatíveis; fora da faixa exige trusted friend com todos os colaboradores ou permissão parental. Usar Team Create sozinho não exige age check. (https://create.roblox.com/docs/projects/collaboration)
- Assistant (IA no Studio) cria/modifica objetos e scripts, explica código, gera materiais, meshes 3D e modelos procedurais. (https://create.roblox.com/docs/assistant/guide)
- O servidor MCP do Studio vem embutido no Studio, usa transporte stdio e permite que clientes de IA abram places, leiam a estrutura, editem scripts, insiram modelos, executem código e controlem o play mode; cada chamada leva um studio_id. (https://create.roblox.com/docs/studio/mcp)
- O Assistant pode usar chaves de API de Anthropic, OpenAI e Google Gemini. (https://create.roblox.com/docs/assistant/mcp)
- O repositório Roblox/studio-rust-mcp-server (MCP standalone) foi arquivado em 3/abr/2026; o MCP agora é embutido. (https://github.com/Roblox/studio-rust-mcp-server)
- Build (aba no app Roblox) permite criar jogos por prompts no celular; desde o alpha na Nova Zelândia, ~9.000 jogos publicados e 71% dos criadores nunca tinham usado o Studio (dados até 1/set/2026); alpha expandido para Sérvia e Singapura. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- Roadmap outono 2026 (18/set/2026): Studio Luau file sync, revamped Asset Manager e Android native code gen constam como lançados; planejados: múltiplas visões de clientes no playtest (fim 2026), branches e merge de place files (início 2027), Project window (início 2027), teleports no Studio (início 2027), teste em dispositivo real (início 2027). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 2. Luau

### Resumo
Luau é a linguagem da Roblox: derivada de Lua, com tipagem gradual, compilação nativa opcional e execução paralela via Actors. Em 2026 ganhou sintaxe nova (if local, export, requires cíclicos) e o runtime standalone Lute 1.0.

### Fatos
- Luau tem tipagem gradual com anotações e inferência; modos por comentário na primeira linha: --!nocheck, --!nonstrict, --!strict. (https://create.roblox.com/docs/luau/type-checking)
- Em nonstrict, variáveis sem anotação recebem o tipo any. (https://create.roblox.com/docs/luau/type-checking)
- Em novembro de 2025 o New Type Solver chegou à versão geral, virando padrão para scripts nocheck e nonstrict; projetos strict podiam aderir. (https://create.roblox.com/docs/learn/more/luau)
- Em 2026, luau-analyze passou a usar o new solver por padrão; melhorias em genéricos de ordem superior, refinamentos em loops e inferência bidirecional. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Novidades de tipos 2026: indexadores somente leitura {read T} e {read [K]: V}; type functions podem usar pcall/xpcall; type:issubtypeof adicionado; declare class está sendo aposentado em favor de declare extern type. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- if local / if const criam binding condicional com narrowing de tipo; while também aceita; não suporta múltiplos retornos (if local ok, r = pcall(f)). (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- export permite exportar variáveis, constantes, funções e tipos de nível superior; módulos exportados são congelados após carregar. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Requires cíclicos agora são possíveis se todos os módulos do ciclo usarem export e os acessos cruzados ocorrerem dentro de funções executadas após o carregamento. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Lute 1.0 foi lançado em 16/abr/2026: runtime Luau standalone com sistema de arquivos, HTTP/WebSocket, criptografia, processos, @std, test runner, linter e type checker. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- coroutine.finally(co, callback) registra callback quando a corrotina retorna, erra ou é fechada ("finished", "error", "cancelled"). (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Classes em Luau continuam experimentais em 2026. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Yielding agora é suportado dentro de funções iteradoras; novas constantes math.nan, math.e, math.phi, math.sqrt2, math.tau. (https://luau.org/news/2026-12-18-luau-recap-language-2026/)
- Geração de código nativo: --!native no topo do Script ou atributo @native por função; comportamento idêntico ao bytecode. (https://create.roblox.com/docs/luau/native-code-gen)
- Nativo rende mais em código com muita computação em Luau (matemática sobre tabelas e buffer); getfenv/setfenv e argumentos de tipo errado causam fallback/desotimização; anotar Vector3 é recomendado. (https://create.roblox.com/docs/luau/native-code-gen)
- Parallel Luau: scripts sob instâncias Actor podem rodar em paralelo; é preciso chamar task.desynchronize() ou usar ConnectParallel(); scripts do mesmo Actor sempre executam em sequência entre si. (https://create.roblox.com/docs/scripting/multithreading)
- Não se pode usar require() em fase paralela dessincronizada; comunicação entre Actors via Actor messaging, SharedTable ou comunicação direta com restrições. (https://create.roblox.com/docs/scripting/multithreading)
- Membros de API sem nível de thread safety declarado são Unsafe por padrão em paralelo. (https://create.roblox.com/docs/scripting/multithreading)
- ModuleScript: require() executa o módulo uma vez e chamadas seguintes retornam a mesma referência. (https://create.roblox.com/docs/scripting/module)
- Pesquisa acadêmica sobre Luau (repo luau-lang/research): HATRA 2021 "Goals of the Luau Type System"; HATRA 2023 "Goals of the Luau Type System, Two Years On"; Incorrectness 2024 "Towards an Unsound But Complete Type System" (Brown, Friesen, Jeffrey et al.). (https://github.com/luau-lang/research)
- Última release do luau-lang/luau vista em 30/dez/2026: 0.751. (https://github.com/luau-lang/luau/releases)

## 3. Arquitetura cliente-servidor, rede e replicação

### Resumo
O servidor é dono do place; clientes recebem um subconjunto replicado. RemoteEvents/RemoteFunctions são confiáveis e ordenados; UnreliableRemoteEvent é para dados efêmeros. A física é distribuída via network ownership. Desde 9/jul/2026 o modelo Server Authority (predição + rollback) está liberado para todos.

### Fatos
- O servidor possui tudo; o que se edita no Studio é a visão do servidor; o cliente recebe um subconjunto e pode fazer mudanças locais (UI, efeitos). ServerScriptService e ServerStorage não existem no cliente. (transcrição "How client-server architecture works on Roblox", 26/mar/2026, https://create.roblox.com/docs/videos)
- Instâncias e a maioria das propriedades são server-authoritative: precisam ser criadas/alteradas no servidor para replicar a todos. (https://create.roblox.com/docs/scripting/security/security-tactics)
- Tudo que replica ao cliente pode ser extraído/minerado por um exploiter; não publique conteúdo confidencial no ambiente de produção. (https://create.roblox.com/docs/scripting/security/security-tactics)
- O servidor não pode confiar em nada enviado pelo cliente via FireServer/InvokeServer. (https://create.roblox.com/docs/scripting/events/remote)
- RemoteEvent: se o cliente dispara acima do limite de throttling, o servidor processa os eventos excedentes depois, sem descartar, mantendo a ordem. (https://create.roblox.com/docs/scripting/events/remote)
- UnreliableRemoteEvent: assíncrono, não ordenado e não confiável; se o cliente excede o limite, o servidor descarta os excedentes; payloads acima de 1000 bytes são descartados. (https://create.roblox.com/docs/scripting/events/remote; referência UnreliableRemoteEvent)
- RemoteEvents e UnreliableRemoteEvents enviados do cliente ao servidor têm limite de ~500 requisições por segundo por cliente, compartilhado entre todos os remotes do mesmo tipo. (referência RemoteEvent, https://create.roblox.com/docs/reference/engine/classes/RemoteEvent)
- Funções passadas como argumento de remote não são replicadas (chegam como nil); índices não-string de tabelas são convertidos em string. (https://create.roblox.com/docs/scripting/events/remote)
- RemoteFunction faz ida e volta e bloqueia (yield) quem chama; não há garantia de ordem relativa entre RemoteFunction e RemoteEvent. (https://create.roblox.com/docs/scripting/events/remote)
- Fonte comunitária (DevForum, 2022, atualizada em 2023): física replica a 20 Hz de forma não confiável e não ordenada, interpolada a 60 Hz; rede processada por frame; tamanhos aproximados: chamada remota vazia ~9 bytes, número 9 bytes, Vector3 13 bytes, CFrame 14–20 bytes. Tratar como não oficial. (https://devforum.roblox.com/t/1847340)
- Network ownership: por padrão o servidor é dono de qualquer BasePart; partes ancoradas são sempre do servidor; o motor atribui automaticamente partes não ancoradas próximas ao personagem conforme hardware do cliente. (https://create.roblox.com/docs/physics/network-ownership)
- SetNetworkOwner() (servidor) define o dono; SetNetworkOwner(nil) dá ao servidor, mas deve ser usado com moderação pois pode causar jitter. (https://create.roblox.com/docs/physics/network-ownership)
- Cliente com network ownership pode teleportar, alterar WalkSpeed localmente, voar, atravessar obstáculos e manipular partes não ancoradas, inclusive com Inf/NaN. (https://create.roblox.com/docs/scripting/security/network-ownership)
- StreamingEnabled controla instance streaming; vem ativado por padrão em novos places e não pode ser alterado por script; só afeta descendentes de Workspace. (https://create.roblox.com/docs/workspace/streaming)
- Ao sair do streaming, a instância é parentada a nil, então o estado Luau reconecta se ela voltar. (https://create.roblox.com/docs/workspace/streaming)
- Focos de replicação adicionais (AddReplicationFocus) aumentam a carga do servidor; física do cliente só ocorre em áreas carregadas. (https://create.roblox.com/docs/workspace/streaming)
- Server authority: servidor é a única fonte da verdade; clientes só reportam inputs; latência é escondida por predição do cliente e corrigida por rollback e resimulação. (https://create.roblox.com/docs/projects/server-authority)
- Server authority exige Workspace.AuthorityMode = Server, que ativa automaticamente NextGenerationReplication, PlayerScriptsUseInputActionSystem, SignalBehavior Deferred, UseFixedSimulation e StreamingEnabled. (https://create.roblox.com/docs/projects/server-authority)
- Server Authority foi lançado para todos os criadores em 9/jul/2026 (DevForum "[Full Release] Ship Fair And Competitive Games with Server Authority"); é opt-in; quebrou a sincronização de Camera InputAction, substituída por Player:GetCameraState(). (https://devforum.roblox.com/t/4727993)
- Limitações conhecidas do Server Authority (jul/2026): até 8 tracks de animação ativos por Animator; até 64 atributos por instância; RemoteEvents não são sincronizados com a linha do tempo compartilhada. (https://devforum.roblox.com/t/4727993)
- Infraestrutura (24/jun/2025): Roblox opera 24 edge data centers que rodam os servidores de jogo e 2 core data centers; matchmaking avalia até 4 bilhões de combinações de entrada por segundo no pico. (https://about.roblox.com/newsroom/2025/06/roblox-infrastructure-supporting-record-breaking-games)

## 4. Dados: DataStores, MemoryStores, Messaging, HTTP, Open Cloud

### Resumo
DataStoreService é persistente; MemoryStoreService é temporário (TTL) e rápido; MessagingService faz pub/sub entre servidores. Limites foram atualizados (roadmap lista "Updated Data Stores limits" como lançado). ProfileStore é o wrapper comunitário padrão com session locking.

### DataStores — limites (docs, 30/dez/2026)
- Nome do DataStore, nome da chave e scope: máximo 50 caracteres cada; valor por chave: até 4.194.304 bytes. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Metadados definidos pelo usuário: valor até 250 caracteres; total de pares chave-valor até 300 caracteres. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Filas de throttling (Set, Ordered set, Get, Ordered get) têm limite de 30 requisições cada; além disso, falham com códigos 301–306. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Throughput por chave (janela de 60 s): leitura 25 MB/min; escrita 4 MB/min; cada requisição é arredondada para cima ao KB. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Limites por experiência, DataStores padrão (req/min, compartilhados com Open Cloud): leitura 300 + usuários concorrentes × 40; escrita 300 + × 20; listagem 300 + × 2; remoção 300 + × 40. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- OrderedDataStores por experiência: leitura 300 + × 40; escrita 300 + × 20; listagem 300 + × 2; remoção 300 + × 40. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Limites padrão por servidor, padrão: leitura/escrita/remoção 60 + jogadores × 40; listagem 5 + jogadores × 2; ordenados: escrita/remoção 30 + jogadores × 5. Configuráveis com SetRateLimitForRequestType(). (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- UpdateAsync consome dos orçamentos de leitura e de escrita. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Armazenamento por jogo: 500 MB + 1 MB × número de usuários lifetime (quem entrou ao menos uma vez); conta o tamanho comprimido da última versão de cada chave; não pré-comprimir. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Versões antigas expiram 30 dias após serem sobrescritas; a versão mais recente nunca expira. (https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching)
- GetAsync usa cache local de 4 segundos por padrão; UseCache = false força leitura atualizada. (https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching)
- Uma escrita que falha não garante que o backend não gravou. (https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)
- Boas práticas: carregar dados no início da sessão, manter cópia local no servidor, salvar periodicamente, ao sair, no desligamento do servidor e em momentos críticos. (https://create.roblox.com/docs/cloud-services/data-stores/best-practices)

### MemoryStores
- Cota de memória por jogo: 64 KB + 1,2 KB × número de usuários; ao saírem usuários, há período de 8 dias antes de reduzir. (https://create.roblox.com/docs/cloud-services/memory-stores)
- Cota de request units: 1000 + 120 × usuários concorrentes por minuto, no nível do jogo. (https://create.roblox.com/docs/cloud-services/memory-stores)
- Sorted map ou queue: máximo 1.000.000 itens e 100 MB no total. (https://create.roblox.com/docs/cloud-services/memory-stores)
- Expiração máxima (TTL): 3.888.000 s (45 dias), também o padrão. (https://create.roblox.com/docs/cloud-services/memory-stores)
- Throttling por partição começa por volta de 30.000 request units/min; hash maps têm limite por chave de ~5.000 escritas/min e ~15.000 leituras/min. (https://create.roblox.com/docs/cloud-services/memory-stores)

### MessagingService, HTTP, Open Cloud
- MessagingService: tópicos de 1–80 caracteres; mensagem até 1 kB; envios por servidor 600 + 240 × jogadores/min; recebidos por tópico (40 + 80 × servidores)/min; recebidos no jogo todo (400 + 200 × servidores)/min; assinaturas por servidor 20 + 8 × jogadores; SubscribeAsync 240 req/min. (https://create.roblox.com/docs/reference/engine/classes/MessagingService)
- HttpService vem desativado por padrão (Experience Settings > Security > Allow HTTP Requests); limite de 500 requisições HTTP externas por minuto por servidor; Open Cloud via HttpService tem limite separado de 2500/min; portas < 1024 bloqueadas exceto 80 e 443, e a 1194. (https://create.roblox.com/docs/cloud-services/http-service)
- Open Cloud: APIs REST com API keys ou OAuth 2.0 (recomendadas); APIs legadas por cookie não são recomendadas para produção; há webhooks (ex.: reembolsos, assinaturas). (https://create.roblox.com/docs/cloud)
- Extended Services: permite pagar para ultrapassar limites padrão (data stores, memory stores, TTS/STT, compute); requer ID verificado e 18+; orçamento mensal mínimo US$ 0,50; cobrança no fim do mês ou ao atingir US$ 10. (https://create.roblox.com/docs/cloud-services/extended-services)

### ProfileStore
- ProfileStore (MadStudioRoblox) é um wrapper de DataStore em um único ModuleScript com auto-save e session locking; session locking evita acesso simultâneo por dois servidores (previne "duping" em jogos com troca). (https://madstudioroblox.github.io/ProfileStore/)
- ProfileStore aumentou o auto-save padrão de 30 para 300 s e usa MessagingService para resolver conflitos de sessão mais rápido; ProfileStore:MessageAsync() substitui GlobalUpdates. (https://madstudioroblox.github.io/ProfileStore/)
- Perfis do ProfileStore são retrocompatíveis com ProfileService; a doc sugere manter ProfileService em projetos antigos e usar ProfileStore em novos. (https://madstudioroblox.github.io/ProfileStore/)
- Roadmap: "Player data management improvements" com transações, session locking, schemas e validação nativos previstos para início de 2027; OrderedDataStore GetHistogramAsync (início 2027). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 5. UI, animação, áudio, avatares, iluminação, materiais, SLIM, desempenho

### Resumo
UI declarativa com layouts e "universal styling" (estilo CSS). Iluminação usa LightingStyle (Realistic/Soft). SLIM gera LODs compostos na nuvem. MicroProfiler é a ferramenta central de profiling.

### Fatos
- UI na tela fica em contêineres como ScreenGui; UI no mundo usa SurfaceGui e BillboardGui; elementos comuns: Frame, TextLabel, TextButton, TextBox. (https://create.roblox.com/docs/ui)
- Universal styling: suporte do motor a folhas de estilo semelhantes a CSS para aplicar propriedades de UI globalmente. (https://create.roblox.com/docs/ui)
- RDC 2026: nova câmera ortográfica, contêineres de imagem animada e importação direta de sprite sheets; UI ganha blur, sombras de texto e gradientes melhores. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- Roadmap: UI blur, novas primitivas (Capsule, Cone, Disc), QueueService e partículas 2D; sombras/glows de UI e StyleQueries já lançados. (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- Animação: Animation Editor cria e publica animações; IK gera poses procedurais; eventos de animação são marcadores lidos via AnimationTrack:GetMarkerReachedSignal. (https://create.roblox.com/docs/animation)
- Rigs R15 padrão têm 15 juntas articuláveis; R15 avançado pode ter até 37 juntas adicionais. (https://create.roblox.com/docs/production/monetization/18-plus-devex-rate)
- Roadmap de avatares: motion matching em Animation Graphs (início 2027), root motion e State Machine Nodes (meados 2027). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- Áudio moderno: AudioPlayer, AudioEmitter (alto-falante virtual), AudioListener (microfone virtual), AudioDeviceOutput/Input, AudioTextToSpeech, AudioSpeechToText. (https://create.roblox.com/docs/audio)
- LightingStyle: Realistic (iluminação e sombras mais avançadas) ou Soft (visual plano retrô); ShadowSoftness (0–1) só vale com Realistic; PrioritizeLightingQuality escolhe entre qualidade de luz e distância de visão ao reduzir qualidade. (https://create.roblox.com/docs/environment/lighting)
- Materiais afetam aparência e propriedades físicas; material padrão de Part nova é Plastic; há materiais customizados e adaptativos. (https://create.roblox.com/docs/parts/materials)
- SLIM (Scalable Lightweight Interactive Models) gera representações leves de modelos e avatares por transcodificação na nuvem; exige StreamingEnabled, place salvo no Roblox e Team Create ativado; ativa-se com LevelOfDetail = SLIM. (https://create.roblox.com/docs/workspace/streaming/slim)
- SLIM reduz draw calls, triângulos e memória e troca o nível de detalhe do modelo inteiro de uma vez; EnableSLIMAvatars renderiza avatares fora da área carregada como versões leves animadas. (https://create.roblox.com/docs/workspace/streaming/slim)
- MicroProfiler (Studio e cliente) mostra tempos de todas as tarefas do motor por frame, com modos e visão de rede. (https://create.roblox.com/docs/performance-optimization/microprofiler)
- Problemas comuns de rede: replicar dados todo frame sem necessidade, replicar em input sem throttle, enviar dados demais (ex.: inventário inteiro), criar/destruir hierarquias grandes em runtime. (https://create.roblox.com/docs/performance-optimization/improve)
- Roadmap: raio de streaming adaptativo e pré-busca por caminho (fim 2026); distância mínima de desenho em dispositivos fracos sobe de 200 para 500 studs (fim 2026); simulação acústica (início 2027). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 6. Monetização

### Resumo
Criadores recebem 70% dos Robux gastos em itens do jogo. O DevEx padrão é US$ 0,0038 por Robux ganho desde 5/set/2025, com taxa maior de US$ 0,0054 para compras de jogadores americanos 18+ verificados em jogos elegíveis. Engagement-Based Payouts foi substituído por Creator Rewards (jul/2025). Roblox Plus substituiu parte do papel do Premium.

### Fatos
- Em itens vendidos no próprio jogo, o criador recebe 70% dos Robux gastos; os 30% restantes são a Marketplace Fee da Roblox. (https://create.roblox.com/docs/get-started/monetization)
- DevEx padrão: US$ 0,0038 por Robux ganho = US$ 114 por 30.000 Robux ganhos (docs consultados em 30/dez/2026). (https://create.roblox.com/docs/production/monetization/developer-exchange)
- Antes de 5/set/2025 10h PT, a taxa padrão era US$ 0,0035 (US$ 105 por 30.000); saldos anteriores são sacados primeiro nessa taxa antiga. (https://create.roblox.com/docs/production/monetization/developer-exchange)
- Taxa U.S. 18+: US$ 0,0054 por Robux ganho em compras elegíveis (developer products, passes, subscriptions, private servers) de jogadores dos EUA com idade verificada ≥ 18 por estimativa facial ou documento. (https://create.roblox.com/docs/production/monetization/18-plus-devex-rate)
- Elegibilidade U.S. 18+: personagens de jogadores devem usar R15 padrão/avançado, personagem humanoide customizado com ~1 cabeça, 2 pernas, 2 braços, 12 partes/juntas de membros distribuídas igualmente e torso com ≥ 2 partes/juntas, ou personagem não humanoide; se o jogador puder usar R6 em qualquer momento, o jogo não é elegível. (https://create.roblox.com/docs/production/monetization/18-plus-devex-rate)
- Requisitos DevEx: ter ≥ 13 anos, mínimo de 30.000 Robux ganhos, e-mail verificado, conta no portal DevEx e formulário W-9 (EUA) ou W-8 (fora dos EUA). (https://create.roblox.com/docs/production/monetization/developer-exchange)
- Processamento DevEx estimado: ~10 dias úteis para primeira vez, ~5 para recorrentes; primeiro saque exige concluir cadastro no portal em até uma semana, senão é recusado e reembolsado. (https://create.roblox.com/docs/production/monetization/developer-exchange)
- Não são "Earned Robux": compra direta de Robux, concessões mensais de assinatura, trocas/revenda, Robux recebidos por transferência, gift cards. (https://create.roblox.com/docs/production/monetization/developer-exchange)
- Developer Products: preço mínimo 1 Robux, máximo 1 bilhão de Robux. (https://create.roblox.com/docs/production/monetization/developer-products)
- Passes vendidos externamente (on-sale) devem custar mais de 49 e menos de 801 Robux. (https://create.roblox.com/docs/production/monetization/passes)
- Subscriptions em Robux: preço ≥ 49 Robux; criador recebe 70% todo mês; preço só pode mudar uma vez a cada 60 dias; aumentos exigem ≥ 30 dias de aviso. (https://create.roblox.com/docs/production/monetization/subscriptions)
- Subscriptions em moeda local: criador recebe 70% no primeiro mês e 100% a partir do segundo mês. (https://create.roblox.com/docs/production/monetization/subscriptions)
- Engagement-Based Payouts (Premium Payouts) foi descontinuado em 24/jul/2025 e substituído pelo Creator Rewards. (https://create.roblox.com/docs/production/monetization/engagement-based-payouts)
- Creator Rewards — Daily Engagement: 5 Robux por dia por Active Spender que jogue o jogo por ≥ 10 minutos no dia, se o jogo estiver entre os três primeiros que ele visitou naquele dia. (https://create.roblox.com/docs/creator-rewards)
- Active Spender: usuário que gastou ≥ US$ 9,99 em compras qualificáveis nos últimos 60 dias e não foi novo/reativado nesse período. (https://create.roblox.com/docs/creator-rewards)
- Creator Rewards — Audience Expansion: 35% de revenue share sobre os primeiros US$ 100 de compras qualificáveis nos primeiros 60 dias de um usuário novo ou reativado (60 dias sem login) atribuído ao jogo; exige média de 100+ DAU por 60 dias após a entrada. (https://create.roblox.com/docs/creator-rewards)
- Recompensas do Creator Rewards são pagas em Earned Robux com período de retenção de 60 dias. (https://create.roblox.com/docs/creator-rewards)
- Roblox Plus: assinantes têm 10% de desconto em compras elegíveis nos dois primeiros meses e 20% a partir do terceiro; a Roblox subsidia o desconto (criador continua recebendo 70 de 100). (https://create.roblox.com/docs/production/monetization/roblox-plus)
- Roblox Plus: por cada usuário que assina via PromptRobloxSubscriptionPurchase no jogo, o criador ganha 250 Robux por mês nos três primeiros meses consecutivos; assinantes Plus acessam servidores privados pagos sem custo e o criador ganha até 100 Robux por assinante por mês se ele passar ≥ 60 minutos nesses servidores. (https://create.roblox.com/docs/production/monetization/roblox-plus; https://create.roblox.com/docs/production/monetization/private-servers)
- Servidores privados pagos: criador recebe 70% do preço (ex.: 70 Robux num servidor de 100). (https://create.roblox.com/docs/production/monetization/private-servers)
- Acesso pago em moeda local: criador recebe 70% do preço, menos taxas como impostos/VAT. (https://create.roblox.com/docs/production/monetization/paid-access-local-currency)
- Price optimization: recomenda-se ≥ 60.000 transações nos 30 dias anteriores; testes rodam automaticamente pelo menos a cada 90 dias; 2% dos usuários veem os preços originais durante a revisão. (https://create.roblox.com/docs/production/monetization/price-optimization)
- Regional pricing: preços regionais nunca ficam abaixo de 30% nem acima de 100% do preço padrão. (https://create.roblox.com/docs/production/monetization/regional-pricing)
- Managed pricing combina price optimization e regional pricing. (https://create.roblox.com/docs/production/monetization/managed-pricing)
- Itens aleatórios pagos: probabilidades devem ser exibidas em porcentagem somando exatamente 100%; usuários inelegíveis (via API de política) não podem comprar o item aleatório nem trocar o resultado. (https://create.roblox.com/docs/production/monetization/paid-random-items)
- Rewarded video ads: exige criador 13+, conta com ID verificado e jogo público com ≥ 2 mil visitantes únicos por mês. (https://create.roblox.com/docs/production/promotion/rewarded-video-ads)
- Immersive ads: para servir anúncios o jogo precisa cumprir critérios de elegibilidade (inclui verificação e questionário de classificação aprovado); impressão de imagem = usuário olha o anúncio por ≥ 1 segundo. (https://create.roblox.com/docs/production/monetization/immersive-ads)
- Commerce products (produtos físicos): elegibilidade do jogo inclui média > 100.000 DAU nos últimos 90 dias ou média > 1.000.000 Robux de ganhos mensais nos últimos 90 dias, ou acordo escrito com gasto em anúncios ≥ US$ 50.000 em um ano. (https://create.roblox.com/docs/production/monetization/commerce-products)
- RDC 2026 (11/set/2026): criadores ganharam mais de US$ 5 bilhões via DevEx desde 2013 e ~US$ 1,7 bilhão nos 12 meses até 30/jun/2026; incentivos do Roblox Plus geraram mais de 300 milhões de Robux para criadores nos primeiros quatro meses. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- Roblox Wallet: conta financeira (parceiro Airwallex) que paga ganhos em USD todo dia útil conforme os holds liberam; lançamento no fim de 2026 para criadores independentes dos EUA com 18+; Roblox Card previsto para 2027. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play; https://create.roblox.com/docs/production/monetization/wallet)
- Roadmap: free trials de passes (uma sessão completa) e exibição de passes/produtos fora do jogo (fim 2026). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 7. Descoberta e crescimento

### Resumo
O "Recommended for You" da Home usa sinais de engajamento pós-descoberta e favorece retenção de longo prazo; em 2026 a janela de sinais passou de 7 para 28 dias. Creator Analytics expõe retenção D1/D7/D30, engajamento e sinais da Home; Experiments permite testes A/B.

### Fatos
- O Recommended for You decide em duas etapas (retrieval e ranking) e usa sinais do comportamento de usuários que entraram organicamente por esse sort. (https://create.roblox.com/docs/discovery)
- Sinais "mais importantes": play through rate; first play bounce rate (sinal negativo, média de sessões de 61–180 s); play days per user (dia 1, dias 2–7, dias 8–28); playtime per user (máx. 60 min por usuário/jogo/dia). (https://create.roblox.com/docs/discovery)
- Sinais "importantes": intentional co-play days per user, qualified play sessions per user, spend days per user, Robux spent per user. (https://create.roblox.com/docs/discovery)
- Em 2026 o algoritmo substituiu o QPDR por play through rate e first play bounce rate e ampliou a janela de sinais de 7 para 28 dias (vídeo Q&A de 18/jun/2026). (https://create.roblox.com/docs/videos — "Recommended for you algorithm Q&A")
- Fatores que afetam impressões na Home: o que o criador faz, mudanças do algoritmo, total de usuários na Home (sazonalidade) e sucesso relativo de outros jogos. (https://create.roblox.com/docs/discovery)
- O sistema usa fases "explore and expand": após update pode haver pico de novos usuários; se a coorte engaja bem, a distribuição cresce. (https://create.roblox.com/docs/discovery)
- RDC 2026: a descoberta ficou mais sensível à idade, olhando além da primeira semana até os primeiros 28 dias e além; a Roblox testa otimizar descoberta pelo crescimento direto (novos jogadores trazidos à plataforma). (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- Retenção: D1 = voltou no dia seguinte; D7 = voltou após 1 semana; D30 = após 1 mês; dados de D7/D30 aparecem com atraso. (https://create.roblox.com/docs/production/analytics/retention)
- Para melhorar D1: focar no core loop, na experiência de primeiro uso e no desempenho. (https://create.roblox.com/docs/production/analytics/retention)
- Tempo médio de sessão está fortemente ligado à retenção; colocar o jogador na diversão imediatamente. (https://create.roblox.com/docs/production/analytics/engagement)
- Experiments: testes A/B in-game (via configs) e de matchmaking (só um por vez); duração entre 14 e 60 dias; configuração não pode mudar após agendar. (https://create.roblox.com/docs/production/experiments)
- Configs permitem alterar valores em tempo real sem reiniciar servidores (vídeo de 1/dez/2025). (https://create.roblox.com/docs/videos — configs and experimentation)
- Thumbnails: até 10 imagens ou vídeos por página de detalhes; imagem 16:9, idealmente 1920×1080; vídeos devem retratar gameplay autêntico; Xbox, PlayStation e VR não suportam thumbnails em vídeo. (https://create.roblox.com/docs/production/publishing/thumbnails)
- Ícone: quadrado, pelo menos 512×512 px; um ícone por locale. (https://create.roblox.com/docs/production/publishing/experience-icons)
- Eventos: máximo de 10 eventos em andamento ou futuros publicados por jogo. (https://create.roblox.com/docs/production/promotion/experience-events)
- Ads Manager: qualquer pessoa com 13+ pode converter Robux em créditos de anúncio; conversão é irreversível. (https://create.roblox.com/docs/production/promotion/ads-manager)
- Classificação de maturidade: Minimal/Mild elegível para Roblox Kids (5–8) e Select (9–15); Moderate para Select e Roblox padrão (16+); Content May Vary só para 16+ com age check; Restricted só para 18+ verificados. (https://create.roblox.com/docs/production/promotion/content-ratings)
- Moments (aba de vídeos de gameplay) totalmente disponível nos EUA (RDC 2026). (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)

## 8. Políticas e segurança da plataforma

### Resumo
Desde jan/2026, age check facial é exigido para usar chat onde o chat está disponível; o chat é agrupado por idade. Desde 19/mai/2026 há novos requisitos de publicação por público (Kids/Select vs 16+).

### Fatos
- Em 7/jan/2026 a Roblox anunciou a expansão global da exigência de age check para conversar, lançada antes em regiões selecionadas no início de dezembro de 2025. (https://about.roblox.com/newsroom/2026/01/roblox-age-checks-required-to-chat)
- Chat por idade: menores de 9 precisam de consentimento parental para usar chat; por padrão cada faixa conversa com a própria e as adjacentes (ex.: 9–12 com <9, 9–12 e 13–15); objetivo é impedir que menores de 16 conversem com adultos. (https://about.roblox.com/newsroom/2026/01/roblox-age-checks-required-to-chat)
- Trusted Connections permite que usuários com age check e 13+ conversem mais livremente com pessoas conhecidas fora da faixa etária. (https://about.roblox.com/newsroom/2026/01/roblox-age-checks-required-to-chat)
- Estimativa facial (fornecedor Persona): erro absoluto médio de 1,4 ano para menores de 18 em teste do Age Check Certification Scheme (Reino Unido); imagens são apagadas após processamento; apelação por documento ou controles parentais. (https://about.roblox.com/newsroom/2026/01/roblox-age-checks-required-to-chat)
- Tipos de conta por idade: Roblox Kids, Roblox Select e Roblox padrão; idade autodeclarada define faixa temporária até o age check. (https://create.roblox.com/docs/production/publishing/kids-and-select)
- Publicar para 16+ e Trusted Friends: age check, conta em boa situação e conta com pelo menos 2 dias. (https://create.roblox.com/docs/production/publishing/kids-and-select; DevForum 13/abr/2026 https://devforum.roblox.com/t/4573166)
- Publicar para todas as idades (inclui Kids e Select): além disso, verificação de conta (estimativa facial se < 18, documento se 18+), 2FA, questionário de classificação com resultado Minimal/Mild/Moderate, e assinatura Plus/Premium por 2 meses consecutivos ou taxa única reembolsável. (https://create.roblox.com/docs/production/publishing/kids-and-select)
- Taxa de publicação para todas as idades: 1.000 Robux por jogo, reembolsável; revisão acelerada: 50.000 Robux por jogo, reembolsável. (https://create.roblox.com/docs/production/publishing/publish-games-and-places)
- Novos requisitos de publicação entraram em vigor em 19/mai/2026 (DevForum). (https://devforum.roblox.com/t/4573166)
- Avaliação para Kids/Select: fase de teste só para 16+ verificados, análise de jogadores altamente engajados, revisão de segurança; conclui ao atingir 100 jogadas únicas de usuários 16+ verificados altamente engajados numa janela de 60 dias. (https://create.roblox.com/docs/production/publishing/kids-and-select)
- Todos os jogos públicos precisam de Content Ratings Questionnaire preenchido com precisão. (https://create.roblox.com/docs/safety)
- Texto gerado por usuários visível a outros deve ser filtrado (TextService:FilterStringAsync); jogos sem filtragem podem ser removidos. (https://create.roblox.com/docs/safety)
- Ban API (Players:BanAsync) é a ferramenta principal contra usuários disruptivos e ajuda a detectar contas alternativas. (https://create.roblox.com/docs/safety)
- IA generativa em jogos: jogos com interações estendidas com IA devem ter classificação Restricted (16+/18+ conforme regras); conteúdo de APIs da Roblox (GenerationService, TextGenerator) passa por moderação. (https://create.roblox.com/docs/generative-AI)
- 22/dez/2026: o CEO informou que a FTC processou a Roblox; a Roblox defende padrões setoriais de age check proativo e limites de comunicação entre adultos e menores. (https://about.roblox.com/newsroom/2026/12/want-to-protect-kids-online-dont-push-them-off-the-safest-platforms)
- Roadmap (fim 2026): requisitos Kids & Select relaxados (permitir criadores < 18 publicarem sem ID), Safety Callback API, anti-cheat aprimorado no Android com Hardware Attestation. (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 9. Mudanças recentes e roadmap 2025–2026

### Resumo
2025: novo DevEx (set), Creator Rewards (jul), recordes de CCU. 2026: age check para chat (jan), 4D generation beta (fev), novos requisitos de publicação (mai), algoritmo de 28 dias (jun), Server Authority geral (jul), RDC 2026 (11/set) com Roblox Everywhere, web player, Build, Wallet.

### Fatos
- Roadmap outono 2026 (18/set/2026): 72 novos itens adicionados a partir da RDC; desde a RDC anterior, 130 itens do roadmap lançados, 79% no prazo; 4.401 bugs fechados; 47 itens lançados desde a última atualização; 32 itens adiados. (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- Lançados (lista do roadmap de set/2026): Server Authority, Studio Luau file sync, Android native code gen, MeshGen in Studio, Assistant skills + docs, Team Create age checks, full asset privacy, custom analytics dashboards, analytics alerts, server lifecycle events, OrderedDataStore BatchGet, automated right-to-be-forgotten. (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- Adiados: CSG on meshes (→ fim 2026), frustum streaming (→ fim 2026), streaming excluded mode (→ meados 2027), 4D generation behavior libraries (→ fim 2026), Open Cloud APIs for AI tools (→ fim 2026), glTF export (→ fim 2026), text generation API (→ fim 2026). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)
- 4D generation (beta, 4/fev/2026): gera objetos 3D funcionais com comportamento; schemas iniciais Car-5 (carro com corpo + 4 rodas como MeshParts separados) e Body-1 (objeto de mesh único); scripts são reajustados às dimensões do objeto gerado. (https://about.roblox.com/newsroom/2026/02/accelerating-creation-powered-roblox-cube-foundation-model)
- RDC 2026: Roblox Everywhere — opção futura de publicar jogos como apps standalone em mobile, PC e consoles. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- RDC 2026: web player no Chrome a partir da página de detalhes do jogo até o fim de 2026; jogo offline solo previsto até meados de 2027. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- RDC 2026: Scene Generator (prompt + imagem de referência → layout funcional) previsto para o fim de 2026; notificações de turno para jogos assíncronos em Studio Beta em outubro e lançamento até o fim do ano. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- RDC 2026: jogadores passaram 29 bilhões de horas no Roblox no trimestre anterior, em mais de 180 países. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)
- Roadmap: Compute functions (Luau serverless agendado/por evento, início 2027); Developer Push Notification Support (fim 2026). (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208)

## 10. Gêneros e estudos de caso

### Resumo
Os maiores sucessos de 2025 combinam loops simples e sociais (idle/coleção + roubo), eventos frequentes ("admin abuse", update parties), estética meme/nostálgica e atualizações semanais.

### Fatos
- Grow a Garden: idle de fazenda lançado em 26/mar/2025; criado por BMWLux (então 16 anos) em cerca de 3 dias; Jandel/Splitting Point Studios comprou participação em abril de 2025 quando tinha ~1.000 CCU. (https://en.wikipedia.org/wiki/Grow_a_Garden)
- Grow a Garden: update "Blood Moon" (18/mai/2025) levou a ~5 milhões de CCU, quase dobrando o recorde anterior do Roblox, do Blox Fruits; pico de 22,3 milhões em 23/ago/2025. (https://en.wikipedia.org/wiki/Grow_a_Garden)
- Grow a Garden: jogo mais rápido a atingir 1 bilhão de visitas (33 dias); em maio de 2026 tinha mais de 35,3 bilhões de visitas. (https://en.wikipedia.org/wiki/Grow_a_Garden)
- Grow a Garden: plantações continuam crescendo offline; sementes entram e saem de estoque; pets vêm de loot boxes; Robux acelera esperas e permite roubar plantações; estética retrô com texturas de studs. (https://en.wikipedia.org/wiki/Grow_a_Garden)
- Steal a Brainrot: lançado em 16/mai/2025 por SpyderSammy, hoje da DoBig Studios; único jogo Roblox a passar de 25 milhões de CCU. (https://en.wikipedia.org/wiki/Steal_a_Brainrot)
- Steal a Brainrot: esteira central oferece Brainrots que geram renda passiva; jogadores roubam uns dos outros; rebirth; eventos "admin abuse" com personagens exclusivos; média de 1 milhão de CCU em set/2025. (https://en.wikipedia.org/wiki/Steal_a_Brainrot)
- Em 23/ago/2025 a "admin war" entre Jandel e SpyderSammy levou o Roblox a recorde de 47,4 milhões de CCU na plataforma (recorde anterior 32,69 milhões em jul/2025). (https://en.wikipedia.org/wiki/Steal_a_Brainrot)
- Concerto do Bruno Mars em Steal a Brainrot (jan/2026) teve pico de 12,8 milhões de CCU. (https://en.wikipedia.org/wiki/Steal_a_Brainrot)
- 99 Nights in the Forest: sobrevivência/terror criado em 4/mar/2025 pelo grupo Grandma's Favourite Games (Cracky4, ForyxeV, Viridial, da Nova Zelândia); lançado em junho de 2025; pico de 14 milhões de CCU segundo o DevForum (31/out/2025); 14,2 milhões e 26 bilhões de visitas até abril de 2026 segundo a lista da Wikipedia. (https://devforum.roblox.com/t/4036940; https://en.wikipedia.org/wiki/List_of_Roblox_games)
- 99 Nights in the Forest: feito em ~3 meses (projetos anteriores levavam seis); equipe enxuta (trio + um artista + um animador); combina a tendência "sobreviva N dias" com inspiração de Dead Rails e tema de floresta. (https://devforum.roblox.com/t/4036940)
- 99 Nights in the Forest: programador prioriza responsividade fazendo ações no cliente e deixando o servidor para verificação, com rollback quando o servidor rejeita; construções mantêm contagem baixa de partes/vértices para mobile; "Update Party" semanal de 45 min em modo sandbox antes do update. (https://devforum.roblox.com/t/4036940)
- 99 Nights in the Forest: venceu Melhor Experiência de Aventura e de Terror nos Roblox Innovation Awards 2025; filme anunciado em abril de 2026. (https://es.wikipedia.org/wiki/99_Nights_in_the_Forest)
- Dicas do trio de 99 Nights: escopo pequeno e iteração rápida; fazer algo que você jogaria; playtestar muito; observar jogadores sem que saibam; saber abandonar ideias que não funcionam. (https://devforum.roblox.com/t/4036940)
- Dress to Impress: lançado em 11/nov/2023, liderado por Gigi; rodadas com tema e 360 s para montar look, votação de 1 a 5 estrelas; em set/2024 costumava ter o maior CCU do Roblox, média acima de 250 mil, e mais de 2,7 bilhões de jogadas; viralizou no TikTok e com streamers. (https://en.wikipedia.org/wiki/Dress_to_Impress)
- Dress to Impress: equipe de nove pessoas (modeladores, animador, builder, scripter, artista de UI etc.); no evento The Games (2024) atingiu 500 mil simultâneos no primeiro dia; promove teasers no TikTok e X. (https://devforum.roblox.com/t/3131289)
- Blox Fruits: jogo de luta/ação criado por Gamer Robot, inspirado em One Piece; detinha o recorde anterior de CCU do Roblox antes de Grow a Garden. (lista de jogos da Wikipedia; https://en.wikipedia.org/wiki/Grow_a_Garden)
- Infra: Dress to Impress e Grow a Garden ajudaram a dobrar o pico de CCU do Roblox de 13,9 milhões (abril) para 30,6 milhões (junho de 2025). (https://about.roblox.com/newsroom/2025/06/roblox-infrastructure-supporting-record-breaking-games)

## 11. Segurança e anti-exploit (aprofundado)

### Resumo
Princípio central: nunca confiar no cliente. Validar contexto, tipos, valores e taxa de cada ação disparada pelo cliente; manter lógica e dados em ServerScriptService. Detecção no servidor (heurísticas, honeypots) complementa, e Server Authority e Device Trust são defesas de motor.

### Fatos
- Todo dado vindo do cliente deve ser validado pelo servidor antes do uso, em camadas: contexto/permissão, tipo/estrutura e valor. (https://create.roblox.com/docs/scripting/security/client-server-boundary)
- Exploiters podem enviar tipos válidos porém enormes/malformados para causar operações caras no servidor. (https://create.roblox.com/docs/scripting/security/client-server-boundary)
- NaN é do tipo number mas falha em todas as comparações padrão, podendo burlar checagens (ex.: ofertas de troca) e contaminar outros sistemas. (https://create.roblox.com/docs/scripting/security/client-server-boundary)
- Rate limiting é necessário em qualquer lógica de servidor acionável pelo cliente (remotes, Touched, ProximityPrompt, ClickDetector, DragDetector). (https://create.roblox.com/docs/scripting/security/client-server-boundary)
- Compras: toda validação e entrega de itens de passes/developer products deve ocorrer no servidor, usando o callback ProcessReceipt para developer products. (https://create.roblox.com/docs/scripting/security/client-server-boundary)
- Servidor como fonte da verdade: ex., numa compra o servidor deve conhecer o preço real, o dinheiro do jogador e a distância até a loja. (https://create.roblox.com/docs/scripting/security/security-tactics)
- Manter lógica e dados em ServerScriptService; nunca em contêineres replicados como ReplicatedStorage ou Workspace. (https://create.roblox.com/docs/scripting/security/security-tactics)
- Perguntas de design seguro: "como um atacante com controle total do cliente exploraria isso?" e "o que acontece se for usado 1.000+ vezes por segundo?". (https://create.roblox.com/docs/scripting/security/security-tactics)
- Detecção no servidor: o servidor decide; evitar banir com base em detecções do cliente; prevenir o dano primeiro (ex.: rubber-band em speed hack); punições proporcionais e reversíveis. (https://create.roblox.com/docs/scripting/security/server-side-detection)
- Heurísticas (tempo mínimo de conclusão, cadência de ações, taxa de ganho) devem ser tratadas como sinais; recomenda-se um "suspicion score" acumulado. (https://create.roblox.com/docs/scripting/security/server-side-detection)
- Honeypots: RemoteEvents/RemoteFunctions falsos que parecem legítimos mas nunca são usados pelo jogo, para detectar quem sonda remotes. (https://create.roblox.com/docs/scripting/security/server-side-detection)
- Validação de movimento no servidor é crucial em jogos competitivos, mas não há solução universal; cálculos simples de distância/tempo falham em jogos com veículos, voo ou física. (https://create.roblox.com/docs/scripting/security/network-ownership)
- Device Trust API: níveis Pending, Unknown, None, Standard, Full; Android, Chromebook e Meta Quest suportados; navegador web reporta None; iOS, macOS e Windows constavam como "coming soon". (https://create.roblox.com/docs/scripting/security/device-trust)
- Device trust não substitui validação no servidor: exploits por validação fraca funcionam mesmo em dispositivos confiáveis. (https://create.roblox.com/docs/scripting/security/device-trust)
- Server Authority bloqueia exploits como speed hacks no nível do motor, rejeitando movimentos inválidos do cliente. (DevForum 9/jul/2026, https://devforum.roblox.com/t/4727993)
- Streaming pode limitar quanto do mundo é replicado a um jogador novo, reduzindo superfície de data-mining. (https://create.roblox.com/docs/scripting/security/security-tactics)

## 12. Repositórios GitHub e ferramentas

### Resumo
Ecossistema externo maduro: Rojo (sync/build), Rokit (toolchain), Wally (pacotes), Selene (linter), StyLua (formatter), Lune/Lute (runtimes standalone), ProfileStore (dados), React-lua/Fusion (UI), bibliotecas de rede (ByteNet, Blink). Versões abaixo foram lidas das páginas de releases do GitHub em 30/dez/2026. A API do GitHub estava com limite de taxa, então contagens de estrelas não foram coletadas.

### Fatos
- Rojo (rojo-rbx/rojo): última release v7.8.1 (30/dez/2026). https://github.com/rojo-rbx/rojo
- Wally (UpliftGames/wally): gerenciador de pacotes para Roblox inspirado no Cargo; última release v0.3.2. https://github.com/UpliftGames/wally
- Rokit (rojo-rbx/rokit): "next-generation toolchain manager" para projetos Roblox; última release v1.2.0. https://github.com/rojo-rbx/rokit
- Selene (Kampfkarren/selene): linter Lua/Luau escrito em Rust; última release 0.33.0. https://github.com/Kampfkarren/selene
- StyLua (JohnnyMorganz/StyLua): formatador de código Lua; última release v2.7.0. https://github.com/JohnnyMorganz/StyLua
- Lune (lune-org/lune): runtime Luau standalone; última release v0.11.2. https://github.com/lune-org/lune
- Lute (luau-lang/lute): runtime Luau standalone oficial para programação geral; 1.0 em 16/abr/2026. https://github.com/luau-lang/lute
- Luau (luau-lang/luau): linguagem pequena, rápida e embarcável baseada em Lua com tipagem gradual; última release 0.751. https://github.com/luau-lang/luau
- ProfileStore (MadStudioRoblox): salvamento periódico em DataStore com session locking. https://github.com/MadStudioRoblox/ProfileStore
- ProfileService (MadStudioRoblox): antecessor do ProfileStore ("Universal session-locked savable table API"). https://github.com/MadStudioRoblox/ProfileService
- Roact (Roblox/roact): arquivado em 13/dez/2023, deprecado; sucessor indicado é react-lua. https://github.com/Roblox/roact
- React-lua (Roblox/react-lua): tradução de ReactJS 17.x para Luau, espelho somente leitura. https://github.com/Roblox/react-lua
- Fusion (dphfox/Fusion): biblioteca de UI/estado reativa para Luau; última release v0.3-beta. https://github.com/dphfox/Fusion
- Knit (Sleitnick/Knit): framework leve de jogo; arquivado em 31/jul/2024 e marcado "No Longer Maintained". https://github.com/Sleitnick/Knit
- TestEZ (Roblox/testez): biblioteca de testes estilo BDD; arquivada em 14/set/2024. https://github.com/Roblox/testez
- Jest-roblox (Roblox/jest-roblox): "Delightful testing for Luau". https://github.com/Roblox/jest-roblox
- Outras bibliotecas: RbxUtil (Sleitnick), Cmdr (console de comandos, evaera), Janitor (limpeza de conexões, howmanysmall), Promise (evaera/roblox-lua-promise), t (typechecker em runtime, osyrisrblx), Reflex (estado, littensy), Rodux (estado inspirado em Redux, Roblox).
- Rede: ByteNet (ffrostfall) "advanced, modern networking library for Luau/Roblox"; Blink (1Axen) "IDL compiler written in Luau for ROBLOX buffer networking" — serializam dados em buffers para reduzir banda. https://github.com/ffrostfall/ByteNet ; https://github.com/1Axen/blink
- Cube (Roblox/cube): "Roblox Foundation Model for 3D Intelligence", código e pesos abertos. https://github.com/Roblox/cube
- Roblox/creator-docs: fonte aberta da documentação oficial. https://github.com/Roblox/creator-docs

## 13. Pesquisa acadêmica

### Resumo
Papers da Roblox sobre geração 3D e agentes com comportamento semelhante ao humano, além de pesquisas sobre o sistema de tipos do Luau.

### Fatos
- Cube: A Roblox View of 3D Intelligence (arXiv 2503.15475, março de 2025): propõe um modelo fundacional de inteligência 3D para gerar objetos, cenas, rigging e scripts; apresenta um tokenizador de formas 3D aplicado a texto→forma, forma→texto e texto→cena; código e pesos em github.com/Roblox/cube. https://arxiv.org/abs/2503.15475
- RoPlay: Scaling Imitation Learning Creates Human-Like Agents in Multiplayer 3D Environments (arXiv 2612.29176, dez/2026, autores da Roblox): modelo de comportamento que observa o scene graph; treinado em 1 milhão de horas de gameplay humano em 16 jogos Roblox; competência média sobe de −0,96 (16 mil h) para +1,23 (1 milhão h); "human likeness" sobe de 15% para 28% (250 mil h). https://arxiv.org/abs/2612.29176
- RoPlay cita mais de 14 milhões de jogos ativos e média de 127 milhões de usuários ativos diários (Roblox Corporation, 2026). https://arxiv.org/abs/2612.29176
- Luau — HATRA 2021: "Position Paper: Goals of the Luau Type System" (Lily Brown, Andy Friesen, Alan Jeffrey). https://github.com/luau-lang/research
- Luau — HATRA 2023: "Goals of the Luau Type System, Two Years On". https://github.com/luau-lang/research
- Luau — Incorrectness 2024: "Towards an Unsound But Complete Type System" (Brown, Friesen, Jeffrey, Vijay). https://github.com/luau-lang/research

## 14. Vídeos e tutoriais (transcrições oficiais)

### Resumo
Transcrições oficiais que explicam arquitetura cliente-servidor, Server Authority, descoberta e experimentação.

A documentação oficial publica transcrições de vídeos do canal Roblox Creators em https://create.roblox.com/docs/videos (legendas faladas; nomes de API podem estar errados).

### Fatos
- "How client-server architecture works on Roblox" (26/mar/2026): o servidor é dono de tudo; scripts de servidor em ServerScriptService; scripts de cliente e ModuleScripts compartilhados em ReplicatedStorage; com streaming o cliente só tem parte do Workspace. (https://create.roblox.com/docs/videos/how-client-server-architecture-works-on-roblox)
- "How Server Authority works on Roblox" (8/jul/2026): entrevista com engenheiro; Server Authority roda o jogo no servidor escondendo a latência com predição do lado do cliente (rollback netcode, padrão de jogos competitivos AAA); mostra speed hack no modelo clássico. (https://create.roblox.com/docs/videos/how-server-authority-works-on-roblox)
- "Recommended for you algorithm Q&A" (18/jun/2026): sinais ampliados de 7 para 28 dias; play days medidos em dia 1, dias 2–7 e dias 8–28; recomenda usar Experiments para medir impacto de mudanças. (https://create.roblox.com/docs/videos/recommended-for-you-algorithm-q-a)
- "How to use Configs and Experimentation to grow your game faster" (1/dez/2025): configs mudam valores (ex.: preços da loja) em tempo real sem republicar; ouvir sinais de mudança de atributos do config. (https://create.roblox.com/docs/videos/how-to-use-configs-and-experimentation-to-grow-your-game)
- Outras transcrições disponíveis: procedural models, hardware testing guide, level of detail, input action system, NPCs com state machine, jogo 2.5D, câmera top-down, vídeo ads, Ads Manager, MCP/IA. (https://create.roblox.com/docs/videos)

## 15. Recursos de aprendizado

### Resumo
Documentação, fóruns, canais e sites de referência para continuar aprendendo.

### Fatos
- Documentação oficial: https://create.roblox.com/docs (fonte aberta https://github.com/Roblox/creator-docs).
- DevForum (anúncios, roadmap, Creator Spotlights, tutoriais da comunidade): https://devforum.roblox.com
- Newsroom da Roblox (RDC, segurança, infraestrutura): https://about.roblox.com/newsroom
- Luau: site oficial com novidades https://luau.org ; papers https://github.com/luau-lang/research
- Creator Roadmap: atualizado após a RDC (post DevForum "Creator Roadmap 2026: Fall Update", 18/set/2026) (https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208).
- ProfileStore: https://madstudioroblox.github.io/ProfileStore/
- Rojo: documentação própria (linkada em https://create.roblox.com/docs/projects/rojo).
- Canal Roblox Creators no YouTube: transcrições em https://create.roblox.com/docs/videos.
- Podcast "Made on Roblox" anunciado na RDC 2026; primeiro episódio sobre 99 Nights in the Forest. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)

## 16. Criar jogos pelo celular e Open Cloud

### Resumo
O Roblox Studio completo só existe para Windows e macOS. No Brasil, sem computador, a opção prática e gratuita em 30/12/2026 é o Studio Lite, feito pela comunidade. O Roblox Build é a opção oficial mais automatizada, mas ainda não tem lançamento global. A automação via Game Server API é experimental e não foi testada de ponta a ponta nesta pesquisa.

### Roblox Studio: requisitos
- O Studio só roda em Windows 10 ou superior e macOS 10.14 ou superior; exige 3 GB de RAM e tela de 1600x900. Não há versão oficial para iOS, Android, iPad ou Chromebook. (https://create.roblox.com/docs/studio/setup)
- Qualquer "Roblox Studio APK" ou "Studio para iPhone" é falso e pode conter malware ou roubar a conta.
- Pelo navegador do celular é possível escrever scripts Luau, planejar o jogo e acessar analytics e monetização no Creator Hub. Também dá para acessar remotamente um computador que rode o Studio, por exemplo com Chrome Remote Desktop; isso ainda depende de ter um computador disponível. (https://create.roblox.com/dashboard/creations)

### Roblox Build
- Aba oficial de criação por IA no aplicativo móvel da Roblox. A partir de um prompt de texto, cria mecânicas, cenários, personagens, som e conquistas; o jogo é refinado por chat e publicado com um toque. Cria jogos 2D e 2.5D, ainda sem 3D completo. (https://create.roblox.com/docs/en-us/ai/build)
- Anunciado em 16/07/2026; alpha na Nova Zelândia em 28/07/2026; chegou aos EUA em 08/12/2026; lançamento global previsto para 2027. Por isso, provavelmente ainda não está disponível no Brasil. (https://about.roblox.com/newsroom/2026/07/build-without-limits-on-roblox)
- Exige idade de 9 anos ou mais, verificação de idade e região liberada. Jogos publicados ficam visíveis para usuários verificados de 16 anos ou mais. A versão base é gratuita e há opções pagas. (https://create.roblox.com/docs/en-us/ai/build)
- Compartilha o back-end com o Studio, então o projeto pode ser continuado no Studio. (https://create.roblox.com/docs/en-us/ai/build)
- Na RDC 2026, a Roblox informou cerca de 9.000 jogos publicados pelo Build desde o alpha; 71% desses criadores nunca tinham usado o Studio. (https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play)

### Studio Lite
- Experiência comunitária gratuita, criada por ScottSpiritWalker, que roda dentro do próprio aplicativo Roblox. Permite construir, escrever scripts, testar e publicar pelo celular, sem depender da liberação regional do Build. (https://devforum.roblox.com/t/studio-lite-tips-and-faq/3191419)
- Para publicar, usa uma chave Open Cloud com permissão de escrita no sistema **universe-places**, além do preenchimento do questionário de maturidade. (https://devforum.roblox.com/t/studio-lite-tips-and-faq/3191419)
- Limitações: não tem desfazer nem editor de terreno, a iluminação é básica e não é um produto oficial da Roblox. (https://robloxs.wiki/wiki/player/scottspiritwalker/studio-lite/)

### Outras alternativas
- Nilo, Roam, DreamCore, GDevelop e Castle permitem criar jogos fora do Roblox; os jogos ficam nas plataformas desses serviços. (https://www.dreamcore.gg/ai-game-maker-comparison) (https://nilo.io/articles/best-ai-game-generators-phone)
- PromptBlox publica no Roblox pelo navegador, mas não cria uma experiência nova. (https://promptblox.ai/roblox-game-without-studio) (https://promptblox.ai/guides/publish-your-game)

### Limitação-chave: criar uma experiência nova
- Criar uma experiência nova pelo caminho oficial exige o Studio: **File > Publish to Roblox**. Em setembro de 2026, não havia rota Open Cloud documentada para criar universos. Ferramentas como Mantle usam endpoints com cookie, sem suporte. (https://devforum.roblox.com/t/4869921)
- Sem computador, o fluxo automatizado precisa partir de uma experiência que já exista na conta. Os IDs (Universe ID e Start Place ID) ficam em https://create.roblox.com/dashboard/creations. Se a conta não tiver nenhuma experiência, alguém precisa publicar uma inicial uma vez pelo Studio, em um PC ou Mac.

### Open Cloud
- Desde outubro de 2026, o Open Cloud ganhou mais de 350 endpoints novos. (https://devforum.roblox.com/t/5035761)
- Usar somente o Open Cloud oficial; as Web APIs internas autenticadas por cookie não têm suporte. A chave é enviada no cabeçalho **x-api-key**. (https://create.roblox.com/docs/cloud) (https://create.roblox.com/docs/cloud/auth/api-keys)

### Game Server API (beta)
- Disponível em beta em 17/12/2026. Sobe servidores **TEAM_TEST** (até 5 por place) e **TEAM_CREATE** (1 por place, compartilhado com o Studio), executa Luau e permite ler logs. O servidor é encerrado após 3 minutos ocioso. (https://devforum.roblox.com/t/5035788)
- Limites: 1 servidor por segundo, 12 servidores por minuto e 45 requisições por minuto. (https://devforum.roblox.com/t/5035788)
- Permissões: **universe.place.luau-execution-session** com **read** e **write** (escrever inicia servidores e executa código; ler acompanha o resultado e os logs); **universe:write** para **SavePlaceAsync**; **universe:publish** para publicar aos jogadores. Team Create exige chave de usuário, não de grupo. (https://devforum.roblox.com/t/5035788)

### Headless Studio MCP
- Em Early Access desde 18/12/2026. Permite executar o Studio sem interface gráfica, mas ainda requer um computador Windows ou Mac. (https://devforum.roblox.com/t/5038555)

### Criar a chave Open Cloud pelo celular
1. Abrir [API Keys no Creator Hub](https://create.roblox.com/dashboard/credentials) com a conta pessoal dona da experiência. Se a página ficar quebrada, ativar o modo de site para computador.
2. Tocar em **Create API Key** e dar um nome, por exemplo, GAME_SERVER_KEY.
3. Em **Access Permissions**, abrir **Select API System**, escolher **Luau Execution Sessions** e tocar em **Add API System**.
4. Selecionar a experiência, tocar em **Add Experience** e, em **Select Operations**, marcar **read** e **write**. Restringir a chave a essa experiência.
5. Voltar a **Select API System**, adicionar **Universes**, selecionar a mesma experiência se solicitado e marcar **write**. Adicionar publicação (**universe:publish**) somente se quiser publicar as mudanças para os jogadores.
6. Em **Security**, deixar a restrição de IP desligada se a chave for usada a partir de outro computador; definir expiração de cerca de 30 dias.
7. Tocar em **Save & Generate key** e guardar a chave em local seguro. Ela equivale a uma senha: não colar em chats nem em repositórios.

Fonte: https://create.roblox.com/docs/cloud/auth/api-keys. Os nomes da interface podem variar no celular.

**Link de pré-preenchimento:**
- Formato: `https://create.roblox.com/dashboard/credentials?prefill=1&scope={scopeType}:{target}:{operations}`. Codificar na URL o valor completo de **scope**; usar um parâmetro **scope** para cada sistema. Com **target** vazio, o usuário escolhe a experiência.
- Exemplo só com Luau Execution Sessions: https://create.roblox.com/dashboard/credentials?prefill=1&scope=universe.place.luau-execution-session%3A%3Aread%2Cwrite
- Se o formulário não abrir após o login, abrir o link novamente. Conferir as permissões antes de gerar.
- Num teste real, o pré-preenchimento com dois escopos deu erro. Alternativas: usar o link só com Luau Execution Sessions ou montar tudo manualmente. Uma chave apenas com Luau Execution Sessions permite testar a execução, mas não salvar mudanças no place; as demais permissões podem ser adicionadas depois.

### Recomendação (Brasil, 30/12/2026)
- Sem computador: **Studio Lite**, gratuito e funcional.
- Se a aba **Build** aparecer no aplicativo, usá-la para a criação mais simples e automatizada.
- **Game Server API**: um assistente pode escrever scripts e montar o mapa em Luau e aplicá-los em uma experiência existente, enquanto a pessoa apenas testa no aplicativo e pede mudanças. Fluxo experimental, pois a API está em beta.

## Lacunas e verificações pendentes
- Contagens de estrelas/atividade dos repositórios GitHub não coletadas (API com limite de taxa).
- Números de Blox Fruits (CCU, visitas) não confirmados em fonte aberta.
- Detalhes de taxa de replicação (20 Hz) vêm de post comunitário de 2022–2023, não oficial.

## Fontes

1. <https://create.roblox.com/docs/scripting/sync>
2. <https://create.roblox.com/docs/projects/rojo>
3. <https://create.roblox.com/docs/projects/assets/packages>
4. <https://create.roblox.com/docs/projects/collaboration>
5. <https://create.roblox.com/docs/assistant/guide>
6. <https://create.roblox.com/docs/studio/mcp>
7. <https://create.roblox.com/docs/assistant/mcp>
8. <https://github.com/Roblox/studio-rust-mcp-server>
9. <https://about.roblox.com/newsroom/2026/09/rdc-2026-the-world-needs-more-play>
10. <https://devforum.roblox.com/t/creator-roadmap-2026-fall-update/4880208>
11. <https://create.roblox.com/docs/luau/type-checking>
12. <https://create.roblox.com/docs/learn/more/luau>
13. <https://luau.org/news/2026-12-18-luau-recap-language-2026/>
14. <https://create.roblox.com/docs/luau/native-code-gen>
15. <https://create.roblox.com/docs/scripting/multithreading>
16. <https://create.roblox.com/docs/scripting/module>
17. <https://github.com/luau-lang/research>
18. <https://github.com/luau-lang/luau/releases>
19. <https://create.roblox.com/docs/videos>
20. <https://create.roblox.com/docs/scripting/security/security-tactics>
21. <https://create.roblox.com/docs/scripting/events/remote>
22. <https://create.roblox.com/docs/reference/engine/classes/RemoteEvent>
23. <https://devforum.roblox.com/t/1847340>
24. <https://create.roblox.com/docs/physics/network-ownership>
25. <https://create.roblox.com/docs/scripting/security/network-ownership>
26. <https://create.roblox.com/docs/workspace/streaming>
27. <https://create.roblox.com/docs/projects/server-authority>
28. <https://devforum.roblox.com/t/4727993>
29. <https://about.roblox.com/newsroom/2025/06/roblox-infrastructure-supporting-record-breaking-games>
30. <https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits>
31. <https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching>
32. <https://create.roblox.com/docs/cloud-services/data-stores/best-practices>
33. <https://create.roblox.com/docs/cloud-services/memory-stores>
34. <https://create.roblox.com/docs/reference/engine/classes/MessagingService>
35. <https://create.roblox.com/docs/cloud-services/http-service>
36. <https://create.roblox.com/docs/cloud>
37. <https://create.roblox.com/docs/cloud-services/extended-services>
38. <https://madstudioroblox.github.io/ProfileStore/>
39. <https://create.roblox.com/docs/ui>
40. <https://create.roblox.com/docs/animation>
41. <https://create.roblox.com/docs/production/monetization/18-plus-devex-rate>
42. <https://create.roblox.com/docs/audio>
43. <https://create.roblox.com/docs/environment/lighting>
44. <https://create.roblox.com/docs/parts/materials>
45. <https://create.roblox.com/docs/workspace/streaming/slim>
46. <https://create.roblox.com/docs/performance-optimization/microprofiler>
47. <https://create.roblox.com/docs/performance-optimization/improve>
48. <https://create.roblox.com/docs/get-started/monetization>
49. <https://create.roblox.com/docs/production/monetization/developer-exchange>
50. <https://create.roblox.com/docs/production/monetization/developer-products>
51. <https://create.roblox.com/docs/production/monetization/passes>
52. <https://create.roblox.com/docs/production/monetization/subscriptions>
53. <https://create.roblox.com/docs/production/monetization/engagement-based-payouts>
54. <https://create.roblox.com/docs/creator-rewards>
55. <https://create.roblox.com/docs/production/monetization/roblox-plus>
56. <https://create.roblox.com/docs/production/monetization/private-servers>
57. <https://create.roblox.com/docs/production/monetization/paid-access-local-currency>
58. <https://create.roblox.com/docs/production/monetization/price-optimization>
59. <https://create.roblox.com/docs/production/monetization/regional-pricing>
60. <https://create.roblox.com/docs/production/monetization/managed-pricing>
61. <https://create.roblox.com/docs/production/monetization/paid-random-items>
62. <https://create.roblox.com/docs/production/promotion/rewarded-video-ads>
63. <https://create.roblox.com/docs/production/monetization/immersive-ads>
64. <https://create.roblox.com/docs/production/monetization/commerce-products>
65. <https://create.roblox.com/docs/production/monetization/wallet>
66. <https://create.roblox.com/docs/discovery>
67. <https://create.roblox.com/docs/production/analytics/retention>
68. <https://create.roblox.com/docs/production/analytics/engagement>
69. <https://create.roblox.com/docs/production/experiments>
70. <https://create.roblox.com/docs/production/publishing/thumbnails>
71. <https://create.roblox.com/docs/production/publishing/experience-icons>
72. <https://create.roblox.com/docs/production/promotion/experience-events>
73. <https://create.roblox.com/docs/production/promotion/ads-manager>
74. <https://create.roblox.com/docs/production/promotion/content-ratings>
75. <https://about.roblox.com/newsroom/2026/01/roblox-age-checks-required-to-chat>
76. <https://create.roblox.com/docs/production/publishing/kids-and-select>
77. <https://devforum.roblox.com/t/4573166>
78. <https://create.roblox.com/docs/production/publishing/publish-games-and-places>
79. <https://create.roblox.com/docs/safety>
80. <https://create.roblox.com/docs/generative-AI>
81. <https://about.roblox.com/newsroom/2026/12/want-to-protect-kids-online-dont-push-them-off-the-safest-platforms>
82. <https://about.roblox.com/newsroom/2026/02/accelerating-creation-powered-roblox-cube-foundation-model>
83. <https://en.wikipedia.org/wiki/Grow_a_Garden>
84. <https://en.wikipedia.org/wiki/Steal_a_Brainrot>
85. <https://devforum.roblox.com/t/4036940>
86. <https://en.wikipedia.org/wiki/List_of_Roblox_games>
87. <https://es.wikipedia.org/wiki/99_Nights_in_the_Forest>
88. <https://en.wikipedia.org/wiki/Dress_to_Impress>
89. <https://devforum.roblox.com/t/3131289>
90. <https://create.roblox.com/docs/scripting/security/client-server-boundary>
91. <https://create.roblox.com/docs/scripting/security/server-side-detection>
92. <https://create.roblox.com/docs/scripting/security/device-trust>
93. <https://github.com/rojo-rbx/rojo>
94. <https://github.com/UpliftGames/wally>
95. <https://github.com/rojo-rbx/rokit>
96. <https://github.com/Kampfkarren/selene>
97. <https://github.com/JohnnyMorganz/StyLua>
98. <https://github.com/lune-org/lune>
99. <https://github.com/luau-lang/lute>
100. <https://github.com/luau-lang/luau>
101. <https://github.com/MadStudioRoblox/ProfileStore>
102. <https://github.com/MadStudioRoblox/ProfileService>
103. <https://github.com/Roblox/roact>
104. <https://github.com/Roblox/react-lua>
105. <https://github.com/dphfox/Fusion>
106. <https://github.com/Sleitnick/Knit>
107. <https://github.com/Roblox/testez>
108. <https://github.com/Roblox/jest-roblox>
109. <https://github.com/ffrostfall/ByteNet>
110. <https://github.com/1Axen/blink>
111. <https://github.com/Roblox/cube>
112. <https://github.com/Roblox/creator-docs>
113. <https://arxiv.org/abs/2503.15475>
114. <https://arxiv.org/abs/2612.29176>
115. <https://create.roblox.com/docs/videos/how-client-server-architecture-works-on-roblox>
116. <https://create.roblox.com/docs/videos/how-server-authority-works-on-roblox>
117. <https://create.roblox.com/docs/videos/recommended-for-you-algorithm-q-a>
118. <https://create.roblox.com/docs/videos/how-to-use-configs-and-experimentation-to-grow-your-game>
119. <https://create.roblox.com/docs>
120. <https://devforum.roblox.com>
121. <https://about.roblox.com/newsroom>
122. <https://luau.org>
123. <https://create.roblox.com/docs/studio/setup>
124. <https://create.roblox.com/dashboard/creations>
125. <https://create.roblox.com/docs/en-us/ai/build>
126. <https://about.roblox.com/newsroom/2026/07/build-without-limits-on-roblox>
127. <https://devforum.roblox.com/t/studio-lite-tips-and-faq/3191419>
128. <https://robloxs.wiki/wiki/player/scottspiritwalker/studio-lite/>
129. <https://www.dreamcore.gg/ai-game-maker-comparison>
130. <https://nilo.io/articles/best-ai-game-generators-phone>
131. <https://promptblox.ai/roblox-game-without-studio>
132. <https://promptblox.ai/guides/publish-your-game>
133. <https://devforum.roblox.com/t/4869921>
134. <https://devforum.roblox.com/t/5035761>
135. <https://create.roblox.com/docs/cloud/auth/api-keys>
136. <https://devforum.roblox.com/t/5035788>
137. <https://devforum.roblox.com/t/5038555>
138. <https://create.roblox.com/dashboard/credentials>
139. <https://create.roblox.com/dashboard/credentials?prefill=1&scope=universe.place.luau-execution-session%3A%3Aread%2Cwrite>
