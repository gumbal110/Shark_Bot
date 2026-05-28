import platform

import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import shark_embed


class Utility(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ping", description="Muestra la latencia del bot.")
    async def ping(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(embed=shark_embed("Pong", f"Latencia: `{round(self.bot.latency * 1000)}ms`", icon="🏓"))

    @app_commands.command(name="serverinfo", description="Muestra información del servidor.")
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        guild = interaction.guild
        embed = shark_embed("Información del servidor", color=self.bot.db.get_config(guild.id)["embed_color"], icon="🏢")
        embed.add_field(name="Nombre", value=guild.name, inline=True)
        embed.add_field(name="Miembros", value=str(guild.member_count), inline=True)
        embed.add_field(name="Roles", value=str(len(guild.roles)), inline=True)
        embed.add_field(name="Canales", value=str(len(guild.channels)), inline=True)
        embed.add_field(name="Creado", value=f"<t:{int(guild.created_at.timestamp())}:F>", inline=False)
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="Muestra información de un usuario.")
    async def userinfo(self, interaction: discord.Interaction, usuario: discord.Member | None = None) -> None:
        member = usuario or interaction.user
        embed = shark_embed("Información de usuario", color=self.bot.db.get_config(interaction.guild_id)["embed_color"], icon="👤")
        embed.add_field(name="Usuario", value=f"{member.mention}\n`{member}`", inline=True)
        embed.add_field(name="ID", value=str(member.id), inline=True)
        embed.add_field(name="Entró", value=f"<t:{int(member.joined_at.timestamp())}:R>" if member.joined_at else "Desconocido", inline=True)
        embed.add_field(name="Cuenta creada", value=f"<t:{int(member.created_at.timestamp())}:R>", inline=True)
        embed.set_thumbnail(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="avatar", description="Muestra el avatar de un usuario.")
    async def avatar(self, interaction: discord.Interaction, usuario: discord.Member | None = None) -> None:
        member = usuario or interaction.user
        embed = shark_embed("Avatar", f"[Abrir imagen]({member.display_avatar.url})", icon="🖼️")
        embed.set_image(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="help", description="Muestra la ayuda de Shark Core.")
    async def help(self, interaction: discord.Interaction) -> None:
        embed = shark_embed(
            "Comandos de Shark Core",
            "🦈 `/config` configuración general\n"
            "🎫 `/ticket-panel` y `/ticket-config` tickets\n"
            "📢 `/announce` anuncios\n"
            "🛡️ `/ban`, `/kick`, `/timeout`, `/warn`, `/clear` moderación\n"
            "⚙️ `/permission add/remove/list` permisos personalizados\n"
            "ℹ️ `/ping`, `/serverinfo`, `/userinfo`, `/avatar`, `/botinfo` utilidad",
            icon="📘",
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="botinfo", description="Muestra información del bot.")
    async def botinfo(self, interaction: discord.Interaction) -> None:
        embed = shark_embed("Shark Core", "Bot profesional para comunidades de programación.", icon="🦈")
        embed.add_field(name="Python", value=platform.python_version(), inline=True)
        embed.add_field(name="discord.py", value=discord.__version__, inline=True)
        embed.add_field(name="Servidores", value=str(len(self.bot.guilds)), inline=True)
        if self.bot.user:
            embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Utility(bot))
