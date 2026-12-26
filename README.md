# Bot do Discord

Bot de moderação e gerenciamento para servidores do Discord desenvolvido com `discord.py`.

## Instalação

Instale as dependências necessárias com:

```bash
pip install discord.py python-dotenv
```

## Configuração e execução

1. Crie um arquivo `.env` na raiz do projeto com o token do seu bot:

```env
DISCORD_TOKEN=seu_token_aqui
```

2. Execute o bot com:

```bash
python bot.py
```

## Permissões

Por segurança, o bot só responde a comandos administrativos quando executados pelo usuário com ID `1123056193762504766`. Qualquer outro usuário receberá a mensagem `"Sem permissão."`.

## Comandos slash

### Administrativos (restritos ao usuário ID `1123056193762504766`)
- `/banir <membro> [motivo]` — Bane um membro do servidor.
- `/expulsar <membro> [motivo]` — Expulsa um membro do servidor.
- `/silenciar <membro> [minutos]` — Silencia (timeout) um membro temporariamente (padrão: 10 minutos).
- `/criar_canal <nome> [categoria]` — Cria um canal de texto, opcionalmente dentro de uma categoria.
- `/criar_categoria <nome>` — Cria uma nova categoria no servidor.
- `/criar_cargo <nome> [cor]` — Cria um cargo, com cor opcional em formato hexadecimal (ex.: `#ff0000`).
- `/dar_cargo <membro> <cargo>` — Concede um cargo a um membro.

### Informativos
- `/status` — Exibe informações do servidor (nome, número de membros e quantidade de canais).
