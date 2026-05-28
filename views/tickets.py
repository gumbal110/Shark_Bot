import io
from datetime import datetime, timezone

import discord

from utils.embeds import error_embed, shark_embed, success_embed
from utils.logging import send_log


TICKET_TYPES = {
    "general": ("🎫", "Soporte general"),
    "code": ("🛠️", "Ayuda con código"),
    "report": ("🚨", "Reportes"),
    "staff": ("🤝", "Staff"),
}


class TicketPanelView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    async def create_ticket(self, interaction: discord.Interaction, ticket_type: str) -> None:
        if interaction.guild is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message(embed=error_embed("Este botón solo funciona dentro de un servidor."), ephemeral=True)
            return

        db = interaction.client.db
        config = db.get_config(interaction.guild.id)
        staff_role = interaction.guild.get_role(config["ticket_staff_role_id"] or 0)
        category = interaction.guild.get_channel(config["ticket_category_id"] or 0)

        if staff_role is None:
            await interaction.response.send_message(embed=error_embed("Configura primero el rol staff con `/ticket-config`."), ephemeral=True)
            return

        if category is not None and not isinstance(category, discord.CategoryChannel):
            category = None

        emoji, label = TICKET_TYPES[ticket_type]
        channel_name = f"ticket-{interaction.user.name}".lower().replace(" ", "-")[:90]
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            staff_role: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            interaction.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, read_message_history=True),
        }

        channel = await interaction.guild.create_text_channel(
            name=channel_name,
            category=category,
            overwrites=overwrites,
            topic=f"Shark Core ticket | owner={interaction.user.id} | type={ticket_type}",
            reason="Nuevo ticket Shark Core",
        )
        ticket_id = db.create_ticket(interaction.guild.id, channel.id, interaction.user.id, label)

        embed = shark_embed(
            f"Ticket #{ticket_id} • {label}",
            f"{emoji} Hola {interaction.user.mention}, el equipo de soporte te atenderá pronto.\n\n"
            "Describe tu caso con el mayor contexto posible para que podamos ayudarte mejor.",
            color=config["embed_color"],
        )
        embed.add_field(name="Usuario", value=interaction.user.mention, inline=True)
        embed.add_field(name="Categoría", value=label, inline=True)

        await channel.send(content=f"{interaction.user.mention} {staff_role.mention}", embed=embed, view=TicketManageView())
        await interaction.response.send_message(embed=success_embed(f"Ticket creado: {channel.mention}"), ephemeral=True)
        await send_log(
            interaction.client,
            interaction.guild,
            "Ticket creado",
            f"{interaction.user.mention} creó {channel.mention} ({label}).",
            kind="ticket",
            color=0x1ABC9C,
        )

    @discord.ui.button(label="Soporte general", emoji="🎫", style=discord.ButtonStyle.primary, custom_id="shark_ticket_general")
    async def general(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.create_ticket(interaction, "general")

    @discord.ui.button(label="Ayuda con código", emoji="🛠️", style=discord.ButtonStyle.success, custom_id="shark_ticket_code")
    async def code(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.create_ticket(interaction, "code")

    @discord.ui.button(label="Reportes", emoji="🚨", style=discord.ButtonStyle.danger, custom_id="shark_ticket_report")
    async def report(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.create_ticket(interaction, "report")

    @discord.ui.button(label="Staff", emoji="🤝", style=discord.ButtonStyle.secondary, custom_id="shark_ticket_staff")
    async def staff(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.create_ticket(interaction, "staff")


class TicketManageView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(label="Cerrar ticket", emoji="🔒", style=discord.ButtonStyle.secondary, custom_id="shark_ticket_close")
    async def close(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        if interaction.guild is None or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message(embed=error_embed("No se pudo identificar el ticket."), ephemeral=True)
            return

        db = interaction.client.db
        ticket = db.get_ticket(interaction.channel.id)
        if ticket is None:
            await interaction.response.send_message(embed=error_embed("Este canal no está registrado como ticket."), ephemeral=True)
            return

        db.close_ticket(interaction.channel.id, interaction.user.id)
        owner = interaction.guild.get_member(int(ticket["owner_id"]))
        if owner is not None:
            await interaction.channel.set_permissions(owner, send_messages=False, view_channel=True)

        await interaction.response.send_message(embed=success_embed("Ticket cerrado. Puedes eliminarlo cuando termines de revisar el caso."))
        await send_log(
            interaction.client,
            interaction.guild,
            "Ticket cerrado",
            f"{interaction.user.mention} cerró {interaction.channel.mention}.",
            kind="ticket",
            color=0xF1C40F,
        )

    @discord.ui.button(label="Eliminar ticket", emoji="🗑️", style=discord.ButtonStyle.danger, custom_id="shark_ticket_delete")
    async def delete(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        if interaction.guild is None or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message(embed=error_embed("No se pudo identificar el ticket."), ephemeral=True)
            return

        messages = []
        async for message in interaction.channel.history(limit=200, oldest_first=True):
            author = f"{message.author} ({message.author.id})"
            content = message.content or "[embed/archivo/sin texto]"
            messages.append(f"[{message.created_at:%Y-%m-%d %H:%M}] {author}: {content}")

        transcript = "\n".join(messages) or "Sin mensajes registrados."
        file = discord.File(io.BytesIO(transcript.encode("utf-8")), filename=f"ticket-{interaction.channel.id}.txt")
        await interaction.response.send_message(embed=shark_embed("Ticket en eliminación", "Guardando logs y eliminando canal...", icon="🗑️"))

        config = interaction.client.db.get_config(interaction.guild.id)
        log_channel = interaction.guild.get_channel(config["ticket_logs_channel_id"] or 0)
        if isinstance(log_channel, discord.TextChannel):
            embed = shark_embed(
                "Ticket eliminado",
                f"Canal: `{interaction.channel.name}`\nEliminado por: {interaction.user.mention}\nFecha: <t:{int(datetime.now(timezone.utc).timestamp())}:F>",
                color=0xE74C3C,
                icon="🗑️",
            )
            await log_channel.send(embed=embed, file=file)

        await interaction.channel.delete(reason=f"Ticket eliminado por {interaction.user}")
