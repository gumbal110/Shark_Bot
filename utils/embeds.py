import discord

DEFAULT_COLOR = 0x1ABC9C
ERROR_COLOR = 0xE74C3C
SUCCESS_COLOR = 0x2ECC71
INFO_COLOR = 0x3498DB


def shark_embed(
    title: str,
    description: str | None = None,
    *,
    color: int = DEFAULT_COLOR,
    icon: str = "🦈",
) -> discord.Embed:
    embed = discord.Embed(
        title=f"{icon} {title}",
        description=description,
        color=color,
    )
    embed.set_footer(text="Shark Core • Comunidad Shark")
    return embed


def success_embed(message: str) -> discord.Embed:
    return shark_embed("Acción completada", message, color=SUCCESS_COLOR, icon="✅")


def error_embed(message: str) -> discord.Embed:
    return shark_embed("No se pudo completar", message, color=ERROR_COLOR, icon="⚠️")


def info_embed(title: str, message: str) -> discord.Embed:
    return shark_embed(title, message, color=INFO_COLOR, icon="ℹ️")
