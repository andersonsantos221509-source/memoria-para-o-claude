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

Por segurança, o bot só responde a comandos administrativos quando executados pelo usuário com ID `1123056193762504766`. Qualquer outro usuário receberá a mensagem `"Sem permissão."`.

### Convite mínimo

Convide o bot **sem intents privilegiados** (desligue Message Content Intent e Server Members Intent no Developer Portal). Os comandos slash e a resposta quando o bot é mencionado funcionam sem esses intents: `message.mentions` continua disponível.

O bot é privado: só o dono da aplicação pode adicioná-lo a um servidor.

Use o inteiro de permissões `1099780066326` e os escopos `bot` e `applications.commands`. O link completo está em [INVITE.md](INVITE.md):

```
https://discord.com/oauth2/authorize?client_id=1587496938633175073&permissions=1099780066326&scope=bot%20applications.commands
```

Esse conjunto cobre Ver Canais, Enviar Mensagens, Expulsar, Banir, Gerenciar Canais, Gerenciar Cargos e Castigar — sem Administrador.

## Comandos slash

### Administrativos (restritos ao usuário ID `1123056193762504766`)
- `/banir <membro> [motivo]` — Bane um membro do servidor.
- `/expulsar <membro> [motivo]` — Expulsa um membro do servidor.
- `/silenciar <membro> [minutos]` — Silencia (timeout) um membro temporariamente (padrão: 10 minutos).
- `/criar_canal <nome> [categoria]` — Cria um canal de texto, opcionalmente dentro de uma categoria.
- `/criar_categoria <nome>` — Cria uma nova categoria no servidor.
- `/criar_cargo <nome> [cor]` — Cria um cargo, com cor opcional em formato hexadecimal (ex.: `#ff0000`).
- `/dar_cargo <membro> <cargo>` — Concede um cargo a um membro.
- `/dm_config <ativo> <teto>` — Liga ou desliga o envio de DMs nesta sessão e define o teto por uso (`1` a `20`). A resposta é efêmera. No próximo boot o bot volta ao `.env` (`DM_ATIVO=0` por padrão).
- `/dm <destinatarios> <mensagem> [limite]` — Envia uma DM apenas para usuários **mencionados explicitamente** em `destinatarios` (não varre membros do servidor). Remove duplicatas, ignora bots, respeita `min(limite, teto)` e espera cerca de 3 segundos entre envios. `limite` vai de `1` a `20` (padrão `1`). Só funciona com DM ativado. Há cooldown de 1 uso a cada 10 minutos. A resposta é efêmera no formato `X/Y enviadas`.

### Informativos
- `/status` — Exibe informações do servidor (nome, número de membros e quantidade de canais).
