import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from database import Database
from utils.embeds import error_embed
from views.panel import AdminPanelView
from views.tickets import TicketManageView, TicketPanelView


load_dotenv()
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s")


class SharkCore(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        super().__init__(command_prefix=self.get_prefix, intents=intents)
        self.db = Database()

    async def get_prefix(self, message: discord.Message) -> str:
        if message.guild is None:
            return "!"
        return self.db.get_config(message.guild.id)["prefix"]

    async def setup_hook(self) -> None:
        self.add_view(TicketPanelView())
        self.add_view(TicketManageView())
        self.add_view(AdminPanelView())

        extensions = [
            "cogs.config",
            "cogs.permissions",
            "cogs.tickets",
            "cogs.announcements",
            "cogs.utility",
            "cogs.moderation",
            "cogs.events",
            "cogs.panel",
        ]
        for extension in extensions:
            await self.load_extension(extension)

        synced = await self.tree.sync()
        logging.info("Slash commands sincronizados: %s", len(synced))

    async def on_ready(self) -> None:
        if self.user is None:
            return
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="Shark 🦈"))
        logging.info("Shark Core conectado como %s (%s)", self.user, self.user.id)


bot = SharkCore()


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: discord.app_commands.AppCommandError) -> None:
    message = str(error) or "Ocurrió un error inesperado."
    embed = error_embed(message)
    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def main() -> None:
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("Falta DISCORD_TOKEN. Crea un archivo .env basado en .env.example.")
    async with bot:
        await bot.start(token)


if __name__ == "__main__":
    asyncio.run(main())
