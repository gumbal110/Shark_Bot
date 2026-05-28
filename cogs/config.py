import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import success_embed
from utils.permissions import custom_check


class Config(commands.GroupCog, name="config"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="welcome-channel", description="Configura el canal de bienvenidas.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def welcome_channel(self, interaction: discord.Interaction, canal: discord.TextChannel) -> None:
        self.bot.db.set_config(interaction.guild_id, "welcome_channel_id", canal.id)
        await interaction.response.send_message(embed=success_embed(f"Canal de bienvenidas configurado en {canal.mention}."), ephemeral=True)

    @app_commands.command(name="goodbye-channel", description="Configura el canal de despedidas.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def goodbye_channel(self, interaction: discord.Interaction, canal: discord.TextChannel) -> None:
        self.bot.db.set_config(interaction.guild_id, "goodbye_channel_id", canal.id)
        await interaction.response.send_message(embed=success_embed(f"Canal de despedidas configurado en {canal.mention}."), ephemeral=True)

    @app_commands.command(name="logs-channel", description="Configura el canal de logs generales.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def logs_channel(self, interaction: discord.Interaction, canal: discord.TextChannel) -> None:
        self.bot.db.set_config(interaction.guild_id, "logs_channel_id", canal.id)
        await interaction.response.send_message(embed=success_embed(f"Canal de logs configurado en {canal.mention}."), ephemeral=True)

    @app_commands.command(name="ticket-category", description="Configura la categoría donde se crearán tickets.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def ticket_category(self, interaction: discord.Interaction, categoria: discord.CategoryChannel) -> None:
        self.bot.db.set_config(interaction.guild_id, "ticket_category_id", categoria.id)
        await interaction.response.send_message(embed=success_embed(f"Categoría de tickets configurada: `{categoria.name}`."), ephemeral=True)

    @app_commands.command(name="announce-role", description="Configura el rol autorizado para anuncios.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def announce_role(self, interaction: discord.Interaction, rol: discord.Role) -> None:
        self.bot.db.set_config(interaction.guild_id, "announce_role_id", rol.id)
        self.bot.db.add_permission(interaction.guild_id, "announce", rol.id)
        await interaction.response.send_message(embed=success_embed(f"Rol de anuncios configurado: {rol.mention}."), ephemeral=True)

    @app_commands.command(name="prefix", description="Configura el prefijo opcional para comandos de texto futuros.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def prefix(self, interaction: discord.Interaction, prefijo: str) -> None:
        self.bot.db.set_config(interaction.guild_id, "prefix", prefijo[:10])
        await interaction.response.send_message(embed=success_embed(f"Prefijo configurado como `{prefijo[:10]}`."), ephemeral=True)

    @app_commands.command(name="set-embed-color", description="Configura el color principal de embeds en hexadecimal.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def set_embed_color(self, interaction: discord.Interaction, color_hex: str) -> None:
        value = color_hex.strip().replace("#", "")
        color = int(value, 16)
        self.bot.db.set_config(interaction.guild_id, "embed_color", color)
        await interaction.response.send_message(embed=success_embed(f"Color principal configurado en `#{value.upper()}`."), ephemeral=True)

    @app_commands.command(name="welcome-message", description="Personaliza el mensaje de bienvenida.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def welcome_message(self, interaction: discord.Interaction, mensaje: str) -> None:
        self.bot.db.set_config(interaction.guild_id, "welcome_message", mensaje)
        await interaction.response.send_message(embed=success_embed("Mensaje de bienvenida actualizado."), ephemeral=True)

    @app_commands.command(name="goodbye-message", description="Personaliza el mensaje de despedida.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def goodbye_message(self, interaction: discord.Interaction, mensaje: str) -> None:
        self.bot.db.set_config(interaction.guild_id, "goodbye_message", mensaje)
        await interaction.response.send_message(embed=success_embed("Mensaje de despedida actualizado."), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Config(bot))
