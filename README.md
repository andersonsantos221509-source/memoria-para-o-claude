# Limbo Sentinela

Bot de moderação e gerenciamento para servidores do Discord desenvolvido com `discord.py`. Application ID: `1587496938633175073`.

## Instalação

Instale as dependências necessárias com:

```bash
pip install discord.py python-dotenv
```

## Configuração e execução

1. Copie o arquivo de exemplo e preencha o token do bot (nunca commite o `.env`):

```bash
cp .env.example .env
```

```env
DISCORD_TOKEN=
DM_ATIVO=0
DM_TETO=5
```

- `DISCORD_TOKEN`: token do bot no Discord Developer Portal.
- `DM_ATIVO`: `0` (padrão) deixa o envio de DMs desligado em todo boot. Use `1` só se quiser iniciar com DM ligado.
- `DM_TETO`: teto de destinatários por uso de `/dm` (padrão `5`, máximo absoluto `20`).

2. Execute o bot com:

```bash
python bot.py
```

## Permissões

Os comandos poderosos (`/banir`, `/expulsar`, `/silenciar`, `/criar_canal`, `/criar_categoria`, `/criar_cargo`, `/dar_cargo` e `/dm`) só rodam para:

- o dono do bot, usuário com ID `1123056193762504766`; **ou**
- o dono do servidor em que o comando foi usado (`interaction.guild.owner_id`).

Ter a permissão **Administrador** no Discord **não** libera esses comandos. Qualquer outra pessoa recebe `"Sem permissão."` (mensagem efêmera).

Em mensagem direta (sem servidor), só o dono do bot pode usar esses comandos.

`/dm_config` continua exclusivo do dono do bot, porque altera uma configuração global da sessão.

`/status` permanece disponível para qualquer membro.

### Hierarquia de cargos

Antes de `/banir`, `/expulsar`, `/silenciar` e `/dar_cargo`, o bot confere a hierarquia:

- o membro alvo (e o cargo, em `/dar_cargo`) precisa estar **abaixo** do cargo mais alto do bot;
- se quem invocou **não** for o dono do servidor, o alvo e o cargo também precisam estar abaixo do cargo mais alto de quem usou o comando;
- o dono do servidor ignora a checagem contra o próprio cargo, mas o bot ainda precisa estar acima do alvo e do cargo;
- não é possível banir, expulsar ou silenciar o dono do servidor, nem aplicar essas ações no próprio bot.

Se a hierarquia falhar, o bot responde com um erro efêmero e não executa a ação.

## Testes

```bash
python -m unittest test_dm_seguro.py test_permissoes.py -v
```

### Convite mínimo

Convide o bot **sem intents privilegiados** (desligue Message Content Intent e Server Members Intent no Developer Portal). Os comandos slash e a resposta quando o bot é mencionado funcionam sem esses intents: `message.mentions` continua disponível.

O bot é privado: só o dono da aplicação pode adicioná-lo a um servidor.

Use o inteiro de permissões `1099780066326` e os escopos `bot` e `applications.commands`. O link completo está em [INVITE.md](INVITE.md):

```
https://discord.com/oauth2/authorize?client_id=1587496938633175073&permissions=1099780066326&scope=bot%20applications.commands
```

Esse conjunto cobre Ver Canais, Enviar Mensagens, Expulsar, Banir, Gerenciar Canais, Gerenciar Cargos e Castigar — sem Administrador.

## Comandos slash

### Administrativos (dono do bot ou dono do servidor)
- `/banir <membro> [motivo]` — Bane um membro do servidor. Recusa se a hierarquia de cargos não permitir.
- `/expulsar <membro> [motivo]` — Expulsa um membro do servidor. Recusa se a hierarquia de cargos não permitir.
- `/silenciar <membro> [minutos]` — Silencia (timeout) um membro temporariamente (padrão: 10 minutos). Recusa se a hierarquia de cargos não permitir.
- `/criar_canal <nome> [categoria]` — Cria um canal de texto, opcionalmente dentro de uma categoria.
- `/criar_categoria <nome>` — Cria uma nova categoria no servidor.
- `/criar_cargo <nome> [cor]` — Cria um cargo, com cor opcional em formato hexadecimal (ex.: `#ff0000`).
- `/dar_cargo <membro> <cargo>` — Concede um cargo a um membro. O cargo e o alvo precisam respeitar a hierarquia.
- `/dm <destinatarios> <mensagem> [limite]` — Envia uma DM apenas para usuários **mencionados explicitamente** em `destinatarios` (não varre membros do servidor). Remove duplicatas, ignora bots, respeita `min(limite, teto)` e espera cerca de 3 segundos entre envios. `limite` vai de `1` a `20` (padrão `1`). Só funciona com DM ativado. Há cooldown de 1 uso a cada 10 minutos. A resposta é efêmera no formato `X/Y enviadas`.

### Configuração global (somente o dono do bot, ID `1123056193762504766`)
- `/dm_config <ativo> <teto>` — Liga ou desliga o envio de DMs nesta sessão e define o teto por uso (`1` a `20`). A resposta é efêmera. No próximo boot o bot volta ao `.env` (`DM_ATIVO=0` por padrão). O dono do servidor **não** pode alterar essa configuração.

### Informativos
- `/status` — Exibe informações do servidor (nome, número de membros e quantidade de canais).
