import discord

from utils.embeds import shark_embed


async def send_log(
    bot: discord.Client,
    guild: discord.Guild,
    title: str,
    description: str,
    *,
    kind: str = "general",
    color: int = 0x3498DB,
) -> None:
    db = bot.db
    config = db.get_config(guild.id)
    channel_id = config["ticket_logs_channel_id"] if kind == "ticket" else config["logs_channel_id"]
    if channel_id is None:
        return

    channel = guild.get_channel(int(channel_id))
    if not isinstance(channel, discord.TextChannel):
        return

    embed = shark_embed(title, description, color=color, icon="📋")
    try:
        await channel.send(embed=embed)
    except discord.Forbidden:
        return
