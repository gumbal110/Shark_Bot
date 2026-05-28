import discord
from discord.ext import commands

from utils.embeds import shark_embed
from utils.logging import send_log


def render_template(template: str, member: discord.Member) -> str:
    return (
        template.replace("{user}", str(member))
        .replace("{mention}", member.mention)
        .replace("{server}", member.guild.name)
        .replace("{membercount}", str(member.guild.member_count))
    )


class Events(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        config = self.bot.db.get_config(member.guild.id)
        channel = member.guild.get_channel(config["welcome_channel_id"] or 0)
        message = render_template(config["welcome_message"], member)
        if isinstance(channel, discord.TextChannel):
            embed = shark_embed("Bienvenida", message, color=config["embed_color"], icon="🦈")
            embed.set_thumbnail(url=member.display_avatar.url)
            await channel.send(embed=embed)
        await send_log(self.bot, member.guild, "Nuevo miembro", f"{member.mention} entró al servidor.", color=0x2ECC71)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        config = self.bot.db.get_config(member.guild.id)
        channel = member.guild.get_channel(config["goodbye_channel_id"] or 0)
        message = render_template(config["goodbye_message"], member)
        if isinstance(channel, discord.TextChannel):
            embed = shark_embed("Despedida", message, color=config["embed_color"], icon="🌊")
            embed.set_thumbnail(url=member.display_avatar.url)
            await channel.send(embed=embed)
        await send_log(self.bot, member.guild, "Miembro salió", f"`{member}` salió del servidor.", color=0x95A5A6)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Events(bot))
