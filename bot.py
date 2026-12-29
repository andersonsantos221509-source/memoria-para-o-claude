import asyncio
import os
import re
from datetime import timedelta
from typing import Optional
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

CARGOS_ADMIN = set()

# Dono da aplicação. Comandos poderosos: este ID ou o dono do servidor.
DONO_BOT_ID = 1123056193762504766

# Teto absoluto de destinatários por uso de /dm, independente do valor configurado.
DM_TETO_ABSOLUTO = 20
DM_PAUSA_SEGUNDOS = 3.0
DM_COOLDOWN_SEGUNDOS = 600.0
MENCAO_USUARIO_RE = re.compile(r"<@!?(\d+)>")

intents = discord.Intents.default()
intents.message_content = False
intents.members = False
intents.guilds = True


def ler_dm_ativo(valor: Optional[str] = None) -> bool:
    """DM só liga com DM_ATIVO=1. Qualquer outro valor (incluindo o padrão) mantém desligado."""
    bruto = os.getenv("DM_ATIVO", "0") if valor is None else valor
    return str(bruto).strip() == "1"


def normalizar_teto(valor: Optional[str] = None, padrao: int = 5) -> int:
    """Lê DM_TETO, aplica o padrão 5 e limita ao intervalo 1..DM_TETO_ABSOLUTO."""
    bruto = os.getenv("DM_TETO", str(padrao)) if valor is None else valor
    try:
        teto = int(str(bruto).strip())
    except (TypeError, ValueError):
        teto = padrao
    return max(1, min(teto, DM_TETO_ABSOLUTO))


def extrair_ids_mencoes(texto: str) -> list[int]:
    """Extrai IDs de menções explícitas <@id> / <@!id>, sem duplicatas e na ordem de aparição."""
    vistos: set[int] = set()
    ids: list[int] = []
    for match in MENCAO_USUARIO_RE.finditer(texto or ""):
        user_id = int(match.group(1))
        if user_id not in vistos:
            vistos.add(user_id)
            ids.append(user_id)
    return ids


def limitar_destinatarios(ids: list[int], limite: int, teto: int) -> list[int]:
    """Corta a lista ao menor valor entre o limite do uso, o teto atual e o máximo absoluto."""
    cap = max(0, min(int(limite), int(teto), DM_TETO_ABSOLUTO))
    return list(ids)[:cap]


class ConfigDM:
    """Estado de DM em memória. Sempre recarregado do ambiente a cada boot."""

    def __init__(self) -> None:
        self.recarregar_do_ambiente()

    def recarregar_do_ambiente(self) -> None:
        self.ativo = ler_dm_ativo()
        self.teto = normalizar_teto()


config_dm = ConfigDM()


class BotServidor(commands.Bot):
    async def setup_hook(self) -> None:
        # Sincroniza os slash commands uma única vez no login, não a cada reconexão.
        try:
            synced = await self.tree.sync()
            print(f"{len(synced)} comandos sincronizados")
        except Exception as e:
            print(f"Erro ao sincronizar comandos: {e}")


bot = BotServidor(command_prefix="!", intents=intents)
_tree_on_error_padrao = bot.tree.on_error


def eh_dono_do_bot(user_id: int) -> bool:
    return int(user_id) == DONO_BOT_ID


def tem_permissao(interaction: discord.Interaction) -> bool:
    """Dono do bot, ou dono do servidor em que o comando rodou. Administrator não basta.

    Em DM (sem servidor) só o dono do bot passa.
    """
    if eh_dono_do_bot(interaction.user.id):
        return True
    guild = interaction.guild
    if guild is None:
        return False
    return interaction.user.id == guild.owner_id


def tem_permissao_dm_config(interaction: discord.Interaction) -> bool:
    """/dm_config altera estado global da sessão: só o dono do bot."""
    return eh_dono_do_bot(interaction.user.id)


def _cargo_topo(membro: object) -> Optional[discord.Role]:
    return getattr(membro, "top_role", None)


def cargo_estritamente_abaixo(cargo: Optional[discord.Role], referencia: Optional[discord.Role]) -> bool:
    """True se `cargo` está estritamente abaixo de `referencia` na hierarquia do Discord."""
    if cargo is None or referencia is None:
        return False
    try:
        return bool(cargo < referencia)
    except TypeError:
        pos_cargo = getattr(cargo, "position", None)
        pos_ref = getattr(referencia, "position", None)
        if pos_cargo is None or pos_ref is None:
            return False
        return int(pos_cargo) < int(pos_ref)
    except RuntimeError:
        return False


def _membro_invocador(interaction: discord.Interaction) -> Optional[discord.Member]:
    usuario = interaction.user
    if isinstance(usuario, discord.Member) or getattr(usuario, "top_role", None) is not None:
        return usuario  # type: ignore[return-value]
    guild = interaction.guild
    if guild is None:
        return None
    getter = getattr(guild, "get_member", None)
    if getter is None:
        return None
    return getter(usuario.id)


def _membro_bot(guild: discord.Guild) -> Optional[discord.Member]:
    eu = getattr(guild, "me", None)
    if eu is not None:
        return eu
    if bot.user is None:
        return None
    getter = getattr(guild, "get_member", None)
    if getter is None:
        return None
    return getter(bot.user.id)


def verificar_hierarquia(
    interaction: discord.Interaction,
    alvo: discord.Member,
    cargo: Optional[discord.Role] = None,
    *,
    proteger_dono_alvo: bool = True,
) -> Optional[str]:
    """Garante que alvo (e cargo, se houver) estão abaixo do bot e do invocador.

    O dono do servidor ignora a checagem contra o próprio cargo, mas o bot
    ainda precisa estar acima do alvo e do cargo. Devolve mensagem de erro ou None.
    """
    guild = interaction.guild
    if guild is None:
        return "Este comando só pode ser usado em um servidor."

    bot_membro = _membro_bot(guild)
    cargo_bot = _cargo_topo(bot_membro)
    if bot_membro is None or cargo_bot is None:
        return (
            "Não consegui verificar a hierarquia de cargos do bot neste servidor. "
            "Tente de novo em instantes."
        )

    if bot.user is not None and alvo.id == bot.user.id:
        return "Não posso aplicar esta ação em mim mesmo."

    alvo_e_dono_servidor = alvo.id == guild.owner_id
    if proteger_dono_alvo and alvo_e_dono_servidor:
        return "Não é possível aplicar esta ação no dono do servidor."

    # Dono do servidor pode receber cargo; a posição do cargo dele não entra na conta.
    checar_alvo = not (alvo_e_dono_servidor and not proteger_dono_alvo)
    cargo_alvo = _cargo_topo(alvo)
    if checar_alvo and (cargo_alvo is None or not cargo_estritamente_abaixo(cargo_alvo, cargo_bot)):
        return (
            "Não posso concluir: o cargo mais alto do bot precisa estar acima "
            "do membro alvo. Suba o cargo do bot na lista de cargos e tente de novo."
        )

    if cargo is not None and not cargo_estritamente_abaixo(cargo, cargo_bot):
        return (
            "Não posso concluir: o cargo mais alto do bot precisa estar acima "
            "do cargo informado. Suba o cargo do bot na lista de cargos e tente de novo."
        )

    invocador_e_dono = interaction.user.id == guild.owner_id
    if invocador_e_dono:
        return None

    invocador = _membro_invocador(interaction)
    cargo_invocador = _cargo_topo(invocador)
    if invocador is None or cargo_invocador is None:
        return (
            "Não consegui verificar o seu cargo mais alto neste servidor. "
            "Tente de novo em instantes."
        )

    if checar_alvo and not cargo_estritamente_abaixo(cargo_alvo, cargo_invocador):
        return (
            "Você só pode usar este comando em membros abaixo do seu cargo mais alto."
        )

    if cargo is not None and not cargo_estritamente_abaixo(cargo, cargo_invocador):
        return (
            "Você só pode conceder cargos abaixo do seu cargo mais alto."
        )

    return None


async def recusar_se_sem_permissao(interaction: discord.Interaction) -> bool:
    if tem_permissao(interaction):
        return False
    await interaction.response.send_message("Sem permissão.", ephemeral=True)
    return True


async def recusar_se_sem_servidor(interaction: discord.Interaction) -> bool:
    if interaction.guild is not None:
        return False
    await interaction.response.send_message(
        "Este comando só pode ser usado em um servidor.",
        ephemeral=True,
    )
    return True


async def recusar_se_hierarquia_invalida(
    interaction: discord.Interaction,
    alvo: discord.Member,
    cargo: Optional[discord.Role] = None,
    *,
    proteger_dono_alvo: bool = True,
) -> bool:
    erro = verificar_hierarquia(
        interaction,
        alvo,
        cargo,
        proteger_dono_alvo=proteger_dono_alvo,
    )
    if erro is None:
        return False
    await interaction.response.send_message(erro, ephemeral=True)
    return True


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandOnCooldown):
        espera = max(1, int(error.retry_after))
        minutos, segundos = divmod(espera, 60)
        if minutos and segundos:
            quando = f"{minutos} min e {segundos} s"
        elif minutos:
            quando = f"{minutos} min"
        else:
            quando = f"{segundos} s"
        mensagem = (
            f"O comando /dm está em cooldown. Aguarde {quando} antes de usar de novo "
            f"(limite: 1 uso a cada 10 minutos)."
        )
        if interaction.response.is_done():
            await interaction.followup.send(mensagem, ephemeral=True)
        else:
            await interaction.response.send_message(mensagem, ephemeral=True)
        return
    await _tree_on_error_padrao(interaction, error)


@bot.tree.command(name="banir", description="Bane um membro do servidor")
@app_commands.describe(membro="Membro a ser banido", motivo="Motivo do banimento")
async def banir(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não informado"):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    if await recusar_se_hierarquia_invalida(interaction, membro):
        return
    await membro.ban(reason=motivo)
    await interaction.response.send_message(f"{membro} foi banido. Motivo: {motivo}")


@bot.tree.command(name="expulsar", description="Expulsa um membro do servidor")
async def expulsar(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não informado"):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    if await recusar_se_hierarquia_invalida(interaction, membro):
        return
    await membro.kick(reason=motivo)
    await interaction.response.send_message(f"{membro} foi expulso. Motivo: {motivo}")


@bot.tree.command(name="silenciar", description="Silencia um membro temporariamente")
async def silenciar(interaction: discord.Interaction, membro: discord.Member, minutos: int = 10):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    if await recusar_se_hierarquia_invalida(interaction, membro):
        return
    await membro.timeout(discord.utils.utcnow() + timedelta(minutes=minutos))
    await interaction.response.send_message(f"{membro} silenciado por {minutos} minutos.")


@bot.tree.command(name="criar_canal", description="Cria um canal de texto")
async def criar_canal(interaction: discord.Interaction, nome: str, categoria: Optional[discord.CategoryChannel] = None):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    canal = await interaction.guild.create_text_channel(nome, category=categoria)
    await interaction.response.send_message(f"Canal {canal.mention} criado.")


@bot.tree.command(name="criar_categoria", description="Cria uma categoria")
async def criar_categoria(interaction: discord.Interaction, nome: str):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    cat = await interaction.guild.create_category(nome)
    await interaction.response.send_message(f"Categoria {cat.name} criada.")


@bot.tree.command(name="criar_cargo", description="Cria um cargo")
async def criar_cargo(interaction: discord.Interaction, nome: str, cor: Optional[str] = None):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    cor_discord = discord.Color.default()
    if cor:
        try:
            cor_discord = discord.Color.from_str(cor)
        except ValueError:
            pass
    cargo = await interaction.guild.create_role(name=nome, color=cor_discord)
    await interaction.response.send_message(f"Cargo {cargo.mention} criado.")


@bot.tree.command(name="dar_cargo", description="Concede um cargo a um membro")
async def dar_cargo(interaction: discord.Interaction, membro: discord.Member, cargo: discord.Role):
    if await recusar_se_sem_permissao(interaction):
        return
    if await recusar_se_sem_servidor(interaction):
        return
    if await recusar_se_hierarquia_invalida(
        interaction,
        membro,
        cargo,
        proteger_dono_alvo=False,
    ):
        return
    await membro.add_roles(cargo)
    await interaction.response.send_message(f"Cargo {cargo.mention} dado a {membro}.")


@bot.tree.command(name="status", description="Mostra informações do servidor")
async def status(interaction: discord.Interaction):
    guild = interaction.guild
    if guild is None:
        await interaction.response.send_message("Este comando só pode ser usado em um servidor.", ephemeral=True)
        return
    await interaction.response.send_message(
        f"**Servidor:** {guild.name}\n"
        f"**Membros:** {guild.member_count}\n"
        f"**Canais:** {len(guild.channels)}"
    )


@bot.tree.command(name="dm_config", description="Liga ou desliga o envio de DMs e ajusta o teto por uso")
@app_commands.describe(
    ativo="True para permitir /dm nesta sessão; False para bloquear",
    teto="Máximo de destinatários por uso (1 a 20)",
)
async def dm_config(
    interaction: discord.Interaction,
    ativo: bool,
    teto: app_commands.Range[int, 1, 20],
):
    if not tem_permissao_dm_config(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    config_dm.ativo = bool(ativo)
    config_dm.teto = normalizar_teto(str(int(teto)))
    estado = "ativado" if config_dm.ativo else "desativado"
    await interaction.response.send_message(
        f"Envio de DMs {estado}. Teto por uso: {config_dm.teto}. "
        "Essa configuração vale só até o próximo boot; no reinício o bot volta ao .env (DM desligado por padrão).",
        ephemeral=True,
    )


@bot.tree.command(name="dm", description="Envia uma DM para destinatários mencionados, com limite por uso")
@app_commands.describe(
    destinatarios="Menções explícitas dos destinatários, por exemplo @usuario",
    mensagem="Texto da mensagem direta",
    limite="Quantidade máxima de destinatários neste uso (1 a 20, padrão 1)",
)
@app_commands.checks.cooldown(1, DM_COOLDOWN_SEGUNDOS)
async def dm(
    interaction: discord.Interaction,
    destinatarios: str,
    mensagem: str,
    limite: app_commands.Range[int, 1, 20] = 1,
):
    if await recusar_se_sem_permissao(interaction):
        return
    if not config_dm.ativo:
        await interaction.response.send_message(
            "O envio de DMs está desativado. Use /dm_config para ligar nesta sessão.",
            ephemeral=True,
        )
        return
    texto = (mensagem or "").strip()
    if not texto:
        await interaction.response.send_message("A mensagem não pode estar vazia.", ephemeral=True)
        return
    if len(texto) > 2000:
        await interaction.response.send_message(
            "A mensagem ultrapassa o limite de 2000 caracteres do Discord.",
            ephemeral=True,
        )
        return

    ids = limitar_destinatarios(extrair_ids_mencoes(destinatarios), int(limite), config_dm.teto)
    if not ids:
        await interaction.response.send_message(
            "Nenhum destinatário válido. Informe menções explícitas, por exemplo @usuario.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True, thinking=True)

    enviadas = 0
    tentativas = 0
    for user_id in ids:
        try:
            usuario = await bot.fetch_user(user_id)
        except discord.NotFound:
            tentativas += 1
            continue
        except discord.HTTPException:
            tentativas += 1
            continue

        if usuario.bot:
            continue

        if tentativas:
            await asyncio.sleep(DM_PAUSA_SEGUNDOS)

        tentativas += 1
        try:
            await usuario.send(texto)
            enviadas += 1
        except discord.Forbidden:
            pass
        except discord.HTTPException:
            pass

    await interaction.followup.send(f"{enviadas}/{tentativas} enviadas", ephemeral=True)


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if bot.user in message.mentions:
        resposta = f"Oi, {message.author.mention}! Sou o bot do servidor. Posso ajudar com moderação, canais, cargos e dúvidas. Use / para ver os comandos."
        await message.channel.send(resposta)
    await bot.process_commands(message)


if __name__ == "__main__":
    bot.run(TOKEN)
