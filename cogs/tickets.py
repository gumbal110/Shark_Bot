import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import shark_embed, success_embed
from utils.permissions import custom_check
from views.tickets import TicketPanelView


class Tickets(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ticket-panel", description="Publica el panel de tickets.")
    @app_commands.default_permissions(manage_channels=True)
    @custom_check()
    async def ticket_panel(self, interaction: discord.Interaction) -> None:
        config = self.bot.db.get_config(interaction.guild_id)
        embed = shark_embed(
            "Centro de soporte Shark",
            "Elige el tipo de ayuda que necesitas y se abrirá un canal privado con el equipo.\n\n"
            "🎫 Soporte general\n🛠️ Ayuda con código\n🚨 Reportes\n🤝 Staff",
            color=config["embed_color"],
            icon="🎫",
        )
        await interaction.response.send_message(embed=embed, view=TicketPanelView())

    @app_commands.command(name="ticket-config", description="Configura categoría, rol staff y canal de logs para tickets.")
    @app_commands.default_permissions(manage_guild=True)
    @custom_check()
    async def ticket_config(
        self,
        interaction: discord.Interaction,
        categoria: discord.CategoryChannel,
        rol_staff: discord.Role,
        canal_logs: discord.TextChannel,
    ) -> None:
        self.bot.db.set_config(interaction.guild_id, "ticket_category_id", categoria.id)
        self.bot.db.set_config(interaction.guild_id, "ticket_staff_role_id", rol_staff.id)
        self.bot.db.set_config(interaction.guild_id, "ticket_logs_channel_id", canal_logs.id)
        await interaction.response.send_message(
            embed=success_embed(
                f"Tickets configurados.\nCategoría: `{categoria.name}`\nStaff: {rol_staff.mention}\nLogs: {canal_logs.mention}"
            ),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Tickets(bot))
