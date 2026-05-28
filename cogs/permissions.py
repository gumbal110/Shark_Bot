import discord
from discord import app_commands
from discord.ext import commands

from utils.embeds import info_embed, success_embed
from utils.permissions import GENERAL_ADMIN_PERMISSION


class Permission(commands.GroupCog, name="permission"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @staticmethod
    def normalize_command_name(comando: str | None) -> str:
        if comando is None:
            return GENERAL_ADMIN_PERMISSION
        normalized = comando.strip().lower()
        if normalized in {"admin", "administrator", "general admin", "general_admin", "general-admin"}:
            return GENERAL_ADMIN_PERMISSION
        return normalized

    @app_commands.command(name="add", description="Permite que un rol use un comando.")
    @app_commands.describe(comando="(Opcional) Comando específico o deja vacío para permisos generales de administración")
    @app_commands.default_permissions(administrator=True)
    async def add(self, interaction: discord.Interaction, rol: discord.Role, comando: str | None = None) -> None:
        command_name = self.normalize_command_name(comando)
        self.bot.db.add_permission(interaction.guild_id, command_name, rol.id)
        if command_name == GENERAL_ADMIN_PERMISSION:
            await interaction.response.send_message(embed=success_embed(f"{rol.mention} ahora tiene permisos generales de administración."), ephemeral=True)
            return
        await interaction.response.send_message(embed=success_embed(f"{rol.mention} puede usar `/{command_name}`."), ephemeral=True)

    @app_commands.command(name="remove", description="Quita el permiso personalizado de un rol.")
    @app_commands.describe(comando="(Opcional) Comando específico o deja vacío para permisos generales de administración")
    @app_commands.default_permissions(administrator=True)
    async def remove(self, interaction: discord.Interaction, rol: discord.Role, comando: str | None = None) -> None:
        command_name = self.normalize_command_name(comando)
        self.bot.db.remove_permission(interaction.guild_id, command_name, rol.id)
        if command_name == GENERAL_ADMIN_PERMISSION:
            await interaction.response.send_message(embed=success_embed(f"{rol.mention} ya no tiene permisos generales de administración."), ephemeral=True)
            return
        await interaction.response.send_message(embed=success_embed(f"{rol.mention} ya no tiene permiso personalizado para `/{command_name}`."), ephemeral=True)

    @app_commands.command(name="list", description="Lista los permisos personalizados.")
    @app_commands.default_permissions(administrator=True)
    async def list(self, interaction: discord.Interaction) -> None:
        rows = self.bot.db.list_permissions(interaction.guild_id)
        if not rows:
            await interaction.response.send_message(embed=info_embed("Permisos", "No hay permisos personalizados configurados."), ephemeral=True)
            return
        lines = []
        for row in rows:
            command_name = row["command_name"]
            if command_name == GENERAL_ADMIN_PERMISSION:
                lines.append(f"Permisos generales de administración → <@&{row['role_id']}>")
            else:
                lines.append(f"`/{command_name}` → <@&{row['role_id']}>")
        await interaction.response.send_message(embed=info_embed("Permisos personalizados", "\n".join(lines)), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Permission(bot))
