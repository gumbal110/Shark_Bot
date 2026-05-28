import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import shark_embed
from utils.permissions import custom_check
from views.panel import AdminPanelView


class Panel(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="panel", description="Muestra el panel administrativo de Shark Core.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def panel(self, interaction: discord.Interaction) -> None:
        config = self.bot.db.get_config(interaction.guild_id)
        embed = shark_embed(
            "Panel administrativo",
            "Gestiona configuración, tickets, anuncios y moderación desde este centro de control.",
            color=config["embed_color"],
            icon="⚙️",
        )
        await interaction.response.send_message(embed=embed, view=AdminPanelView(), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Panel(bot))
