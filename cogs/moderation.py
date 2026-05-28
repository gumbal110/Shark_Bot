from datetime import timedelta

import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import info_embed, success_embed
from utils.logging import send_log
from utils.permissions import custom_check


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ban", description="Banea a un usuario.")
    @app_commands.default_permissions(ban_members=True)
    @custom_check()
    async def ban(self, interaction: discord.Interaction, usuario: discord.Member, razon: str = "Sin razón especificada") -> None:
        await usuario.ban(reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(embed=success_embed(f"{usuario.mention} fue baneado. Razón: `{razon}`"))
        await send_log(self.bot, interaction.guild, "Usuario baneado", f"{usuario} fue baneado por {interaction.user.mention}.\nRazón: {razon}", color=0xE74C3C)

    @app_commands.command(name="kick", description="Expulsa a un usuario.")
    @app_commands.default_permissions(kick_members=True)
    @custom_check()
    async def kick(self, interaction: discord.Interaction, usuario: discord.Member, razon: str = "Sin razón especificada") -> None:
        await usuario.kick(reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(embed=success_embed(f"{usuario.mention} fue expulsado. Razón: `{razon}`"))
        await send_log(self.bot, interaction.guild, "Usuario expulsado", f"{usuario} fue expulsado por {interaction.user.mention}.\nRazón: {razon}", color=0xF39C12)

    @app_commands.command(name="timeout", description="Silencia temporalmente a un usuario.")
    @app_commands.default_permissions(moderate_members=True)
    @custom_check()
    async def timeout(self, interaction: discord.Interaction, usuario: discord.Member, minutos: app_commands.Range[int, 1, 40320], razon: str = "Sin razón especificada") -> None:
        await usuario.timeout(timedelta(minutes=minutos), reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(embed=success_embed(f"{usuario.mention} recibió timeout por `{minutos}` minutos."))
        await send_log(self.bot, interaction.guild, "Timeout aplicado", f"{usuario.mention} por {minutos} minutos.\nRazón: {razon}", color=0xF1C40F)

    @app_commands.command(name="untimeout", description="Quita el timeout de un usuario.")
    @app_commands.default_permissions(moderate_members=True)
    @custom_check()
    async def untimeout(self, interaction: discord.Interaction, usuario: discord.Member, razon: str = "Sin razón especificada") -> None:
        await usuario.timeout(None, reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(embed=success_embed(f"Timeout retirado a {usuario.mention}."))
        await send_log(self.bot, interaction.guild, "Timeout retirado", f"{interaction.user.mention} retiró el timeout a {usuario.mention}.\nRazón: {razon}", color=0x2ECC71)

    @app_commands.command(name="warn", description="Advierte a un usuario.")
    @app_commands.describe(rol="Rol a asignar al usuario con esta advertencia")
    @app_commands.default_permissions(moderate_members=True)
    @custom_check()
    async def warn(self, interaction: discord.Interaction, usuario: discord.Member, razon: str, rol: discord.Role | None = None) -> None:
        warn_id = self.bot.db.add_warning(interaction.guild_id, usuario.id, interaction.user.id, razon, rol.id if rol is not None else None)
        if rol is not None:
            try:
                await usuario.add_roles(rol, reason=f"Advertencia #{warn_id} aplicada por {interaction.user}")
            except (discord.Forbidden, discord.HTTPException):
                pass
        try:
            await usuario.send(embed=info_embed("Advertencia registrada", f"Se te ha registrado una advertencia `#{warn_id}` en `{interaction.guild.name}`.\nRazón: `{razon}`.\nModerador: {interaction.user.mention}"))
        except (discord.Forbidden, discord.HTTPException):
            pass
        await interaction.response.send_message(embed=success_embed(f"Advertencia `#{warn_id}` registrada para {usuario.mention}."))
        await send_log(self.bot, interaction.guild, "Advertencia registrada", f"{usuario.mention} recibió warn `#{warn_id}` de {interaction.user.mention}.\nRazón: {razon}", color=0xF39C12)

    @app_commands.command(name="unwarn", description="Quita una advertencia de un usuario.")
    @app_commands.describe(rol="Rol a remover del usuario al retirar esta advertencia (si no se indica, se usa el rol guardado)")
    @app_commands.default_permissions(moderate_members=True)
    @custom_check()
    async def unwarn(self, interaction: discord.Interaction, usuario: discord.Member, warn_id: int, rol: discord.Role | None = None) -> None:
        warning = self.bot.db.get_warning(interaction.guild_id, warn_id)
        if warning is None:
            await interaction.response.send_message(embed=info_embed("Advertencia no encontrada", f"No existe la advertencia `#{warn_id}` en este servidor."), ephemeral=True)
            return
        if int(warning["user_id"]) != usuario.id:
            await interaction.response.send_message(embed=info_embed("Advertencia no coincide", f"La advertencia `#{warn_id}` pertenece a otro usuario."), ephemeral=True)
            return
        removed = self.bot.db.remove_warning(interaction.guild_id, warn_id)
        if not removed:
            await interaction.response.send_message(embed=info_embed("Advertencia no encontrada", f"No se pudo eliminar la advertencia `#{warn_id}`."), ephemeral=True)
            return

        remaining_warnings = self.bot.db.get_warnings(interaction.guild_id, usuario.id)
        remaining_role_ids = {
            int(row["role_id"])
            for row in remaining_warnings
            if row["role_id"] is not None
        }

        role_to_remove = rol
        if role_to_remove is None and warning["role_id"] is not None:
            role_to_remove = interaction.guild.get_role(int(warning["role_id"]))

        if role_to_remove is not None and int(role_to_remove.id) not in remaining_role_ids:
            try:
                await usuario.remove_roles(role_to_remove, reason=f"Retiro de advertencia #{warn_id} por {interaction.user}")
            except (discord.Forbidden, discord.HTTPException):
                pass

        try:
            await usuario.send(embed=info_embed("Advertencia retirada", f"Se retiró tu advertencia `#{warn_id}` en `{interaction.guild.name}`.\nModerador: {interaction.user.mention}"))
        except (discord.Forbidden, discord.HTTPException):
            pass

        await interaction.response.send_message(embed=success_embed(f"Se eliminó la advertencia `#{warn_id}` de {usuario.mention}."))
        await send_log(self.bot, interaction.guild, "Advertencia retirada", f"{usuario.mention} perdió la advertencia `#{warn_id}` por acción de {interaction.user.mention}.", color=0x2ECC71)

    @app_commands.command(name="warnings", description="Muestra advertencias de un usuario.")
    @app_commands.default_permissions(moderate_members=True)
    @custom_check()
    async def warnings(self, interaction: discord.Interaction, usuario: discord.Member) -> None:
        warnings = self.bot.db.get_warnings(interaction.guild_id, usuario.id)
        if not warnings:
            await interaction.response.send_message(embed=info_embed("Advertencias", f"{usuario.mention} no tiene advertencias."), ephemeral=True)
            return
        lines = [f"`#{row['id']}` <t:{discord.utils.parse_time(row['created_at']).timestamp():.0f}:R> • {row['reason']}" for row in warnings[:10]]
        await interaction.response.send_message(embed=info_embed(f"Advertencias de {usuario}", "\n".join(lines)), ephemeral=True)

    @app_commands.command(name="clear", description="Elimina mensajes de un canal.")
    @app_commands.default_permissions(manage_messages=True)
    @custom_check()
    async def clear(self, interaction: discord.Interaction, cantidad: app_commands.Range[int, 1, 100]) -> None:
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=cantidad)
        await interaction.followup.send(embed=success_embed(f"Se eliminaron `{len(deleted)}` mensajes."), ephemeral=True)
        await send_log(self.bot, interaction.guild, "Mensajes eliminados", f"{interaction.user.mention} eliminó {len(deleted)} mensajes en {interaction.channel.mention}.", color=0x95A5A6)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Moderation(bot))
