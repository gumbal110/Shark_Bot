import discord
from discord import app_commands


GENERAL_ADMIN_PERMISSION = "admin"
GENERAL_ADMIN_COMMANDS = {
    "announce",
    "ban",
    "clear",
    "config",
    "kick",
    "panel",
    "permission",
    "ticket-config",
    "ticket-panel",
    "timeout",
    "untimeout",
    "warn",
    "warnings",
}


def base_command_name(interaction: discord.Interaction) -> str:
    command = interaction.command
    if command is None:
        return ""
    return command.qualified_name.split(" ")[0].lower()


async def has_custom_permission(interaction: discord.Interaction) -> bool:
    if interaction.guild is None or not isinstance(interaction.user, discord.Member):
        return False

    if interaction.user.guild_permissions.administrator:
        return True

    db = interaction.client.db
    command_name = base_command_name(interaction)
    role_ids = db.command_roles(interaction.guild.id, command_name)
    if not role_ids and command_name in GENERAL_ADMIN_COMMANDS:
        role_ids = db.command_roles(interaction.guild.id, GENERAL_ADMIN_PERMISSION)
    if not role_ids:
        return True

    user_role_ids = {role.id for role in interaction.user.roles}
    return any(role_id in user_role_ids for role_id in role_ids)


def custom_check():
    async def predicate(interaction: discord.Interaction) -> bool:
        if await has_custom_permission(interaction):
            return True
        raise app_commands.CheckFailure("No tienes permiso para usar este comando.")

    return app_commands.check(predicate)
