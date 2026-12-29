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


def tem_permissao(interaction: discord.Interaction) -> bool:
    if interaction.user.id != 1123056193762504766:
        return False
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
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.ban(reason=motivo)
    await interaction.response.send_message(f"{membro} foi banido. Motivo: {motivo}")


@bot.tree.command(name="expulsar", description="Expulsa um membro do servidor")
async def expulsar(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não informado"):
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.kick(reason=motivo)
    await interaction.response.send_message(f"{membro} foi expulso. Motivo: {motivo}")


@bot.tree.command(name="silenciar", description="Silencia um membro temporariamente")
async def silenciar(interaction: discord.Interaction, membro: discord.Member, minutos: int = 10):
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.timeout(discord.utils.utcnow() + timedelta(minutes=minutos))
    await interaction.response.send_message(f"{membro} silenciado por {minutos} minutos.")


@bot.tree.command(name="criar_canal", description="Cria um canal de texto")
async def criar_canal(interaction: discord.Interaction, nome: str, categoria: Optional[discord.CategoryChannel] = None):
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    canal = await interaction.guild.create_text_channel(nome, category=categoria)
    await interaction.response.send_message(f"Canal {canal.mention} criado.")


@bot.tree.command(name="criar_categoria", description="Cria uma categoria")
async def criar_categoria(interaction: discord.Interaction, nome: str):
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
        return
    cat = await interaction.guild.create_category(nome)
    await interaction.response.send_message(f"Categoria {cat.name} criada.")


@bot.tree.command(name="criar_cargo", description="Cria um cargo")
async def criar_cargo(interaction: discord.Interaction, nome: str, cor: Optional[str] = None):
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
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
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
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
    if not tem_permissao(interaction):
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
    if not tem_permissao(interaction):
        await interaction.response.send_message("Sem permissão.", ephemeral=True)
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
