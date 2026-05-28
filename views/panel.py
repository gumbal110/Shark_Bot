import discord

from utils.embeds import shark_embed


class AdminPanelView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(label="Configuración", emoji="⚙️", style=discord.ButtonStyle.primary, custom_id="shark_panel_config")
    async def config(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        embed = shark_embed(
            "Panel de configuración",
            "`/config welcome-channel`\n`/config goodbye-channel`\n`/config logs-channel`\n`/config set-embed-color`\n`/permission add`",
            icon="⚙️",
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="Tickets", emoji="🎫", style=discord.ButtonStyle.success, custom_id="shark_panel_tickets")
    async def tickets(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        embed = shark_embed(
            "Panel de tickets",
            "`/ticket-config` para categoría, staff y logs.\n`/ticket-panel` para publicar el panel público.",
            icon="🎫",
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="Anuncios", emoji="📢", style=discord.ButtonStyle.secondary, custom_id="shark_panel_announcements")
    async def announcements(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        embed = shark_embed("Panel de anuncios", "`/announce` envía anuncios con embed al canal seleccionado.", icon="📢")
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="Moderación", emoji="🛡️", style=discord.ButtonStyle.danger, custom_id="shark_panel_moderation")
    async def moderation(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        embed = shark_embed(
            "Panel de moderación",
            "`/ban`, `/kick`, `/timeout`, `/untimeout`, `/warn`, `/warnings`, `/clear`.",
            icon="🛡️",
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
