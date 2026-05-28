import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import shark_embed, success_embed
from utils.logging import send_log
from utils.permissions import custom_check


class Announcements(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="announce", description="Envía un anuncio elegante a un canal.")
    @app_commands.default_permissions(manage_messages=True)
    @custom_check()
    async def announce(
        self,
        interaction: discord.Interaction,
        canal: discord.TextChannel,
        titulo: str,
        descripcion: str,
        ping: discord.Role | None = None,
    ) -> None:
        config = self.bot.db.get_config(interaction.guild_id)
        embed = shark_embed(titulo, descripcion, color=config["embed_color"], icon="📢")
        embed.set_author(name=f"Anuncio de {interaction.guild.name}", icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
        content = ping.mention if ping else None
        await canal.send(content=content, embed=embed, allowed_mentions=discord.AllowedMentions(roles=True))
        await interaction.response.send_message(embed=success_embed(f"Anuncio enviado en {canal.mention}."), ephemeral=True)
        await send_log(
            self.bot,
            interaction.guild,
            "Anuncio enviado",
            f"{interaction.user.mention} envió un anuncio en {canal.mention}: `{titulo}`",
            color=0x3498DB,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Announcements(bot))
