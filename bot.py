import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

CARGOS_ADMIN = set()

 intents = discord.Intents.default()
 intents.message_content = True
 intents.members = True
 intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)


def tem_permissao(interaction: discord.Interaction) -> bool:
    if interaction.user.guild_permissions.administrator:
        return True
    return any(role.id in CARGOS_ADMIN for role in interaction.user.roles)


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} comandos sincronizados")
    except Exception as e:
        print(f"Erro ao sincronizar comandos: {e}")


@bot.tree.command(name="banir", description="Bane um membro do servidor")
@app_commands.describe(membro="Membro a ser banido", motivo="Motivo do banimento")
async def banir(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não informado"):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.ban(reason=motivo)
    await interactionRESPONSE.send_message(f"{membro} foi banido. Motivo: {motivo}")


@bot.tree.command(name="expulsar", description="Expulsa um membro do servidor")
async def expulsar(interaction: discord.Interaction, membro: discord.Member, motivo: str = "Não informado"):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.kick(reason=motivo)
    await interactionRESPONSE.send_message(f"{membro} foi expulso. Motivo: {motivo}")


@bot.tree.command(name="silenciar", description="Silencia um membro temporariamente")
async def silenciar(interaction: discord.Interaction, membro: discord.Member, minutos: int = 10):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.timeout(discord.utils.utcnow() + discord.timedelta(minutes=minutos))
    await interactionRESPONSE.send_message(f"{membro} silenciado por {minutos} minutos.")


@bot.tree.command(name="criar_canal", description="Cria um canal de texto")
async def criar_canal(interaction: discord.Interaction, nome: str, categoria: discord.CategoryChannel = None):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    canal = await interaction.guild.create_text_channel(nome, category=categoria)
    await interactionRESPONSE.send_message(f"Canal {canal.mention} criado.")


@bot.tree.command(name="criar_categoria", description="Cria uma categoria")
async def criar_categoria(interaction: discord.Interaction, nome: str):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    cat = await interaction.guild.create_category(nome)
    await interactionRESPONSE.send_message(f"Categoria {cat.name} criada.")


@bot.tree.command(name="criar_cargo", description="Cria um cargo")
async def criar_cargo(interaction: discord.Interaction, nome: str, cor: str = None):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    cor_discord = discord.Color.default()
    if cor:
        try:
            cor_discord = discord.Color.from_str(cor)
        except ValueError:
            pass
    cargo = await interaction.guild.create_role(name=nome, color=cor_discord)
    await interactionRESPONSE.send_message(f"Cargo {cargo.mention} criado.")


@bot.tree.command(name="dar_cargo", description="Concede um cargo a um membro")
async def dar_cargo(interaction: discord.Interaction, membro: discord.Member, cargo: discord.Role):
    if not tem_permissao(interaction):
        await interactionRESPONSE.send_message("Sem permissão.", ephemeral=True)
        return
    await membro.add_roles(cargo)
    await interactionRESPONSE.send_message(f"Cargo {cargo.mention} dado a {membro}.")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if bot.user in message.mentions:
        resposta = f"Oi, {message.author.mention}! Sou o bot do servidor. Posso ajudar com moderação, canais, cargos e dúvidas. Use / para ver os comandos."
        await message.channel.send(resposta)
    await bot.process_commands(message)


bot.run(TOKEN)
