"""The main module of the bot."""

import discord
from discord import Member, Guild, Role, Colour
from dotenv import load_dotenv
import os
from discord.ext import commands

import typing

import src.webserver
import re

load_dotenv()

env = os.getenv("ENV", default="dev")

if __name__ == "__main__":  # pragma: no cover
    token = os.getenv("BOT_TOKEN")
    if env == "dev":
        server_id = os.getenv("SERVER_ID")
elif env == "dev":
    server_id = "0"


class Client(commands.Bot):
    """The Client class of the bot."""

    async def on_ready(self):  # pragma: no cover
        """Is run when the bot starts."""
        print(f"Logged on as {self.user}!")

        try:
            if env == "dev":
                guild = discord.Object(id=server_id)
                synced = await self.tree.sync(guild=guild)
            else:
                synced = await self.tree.sync()

            print(f"Synced {len(synced)} command(s)")

        except Exception as e:
            print(f"Error syncing commands: {e}")


intents = discord.Intents.default()
intents.message_content = True
client = Client(command_prefix="!", intents=intents)


if env == "dev":
    GUILD_ID = discord.Object(id=server_id)
else:
    GUILD_ID = None


@client.tree.command(
    name="colorize-my-name",
    description="Get your name colorized by giving a hex color",
    guild=GUILD_ID,
)
async def colorize_my_name(interaction: discord.Interaction, hex_color: str):
    """
    Get your name colorized by giving a hex color.

    :param interaction: The Discord Interaction.
    :param hex_color: The hex color code (Format: #000000 (capitalization not important)).
    :return: Does not return anything.
    """
    if not is_hex_color_valid(hex_color):
        await interaction.response.send_message(
            "Error: Use this format: #000000 (capitalization not important)"
        )
        return

    member = typing.cast(Member, interaction.user)
    guild = typing.cast(Guild, interaction.guild)
    color = discord.Color.from_str(hex_color)

    await change_role_color(member, guild, color)
    await interaction.response.send_message("Name colorization successful")


def is_hex_color_valid(hex_color: str):
    """
    Return true only if hex_color is in this format: #000000 (capitalization not important).

    :param hex_color: The hex color code
    :return: True only if hex_color is in this format: #000000 (capitalization not important).
    """
    return re.match("#[0-9A-Fa-f]{6}", hex_color)


async def change_role_color(member: Member, guild: Guild, color: Colour):
    """
    Change the color of a role.

    :param member: The member.
    :param guild: The guild.
    :param color: The color
    :return: Does not return anything.
    """
    name = member.display_name

    if member.display_name == "Antoine":
        name = "Admin"

    role = typing.cast(Role, discord.utils.get(guild.roles, name=name))

    if role is None:
        role = await guild.create_role(name=name, color=color)
        await member.add_roles(role)
    else:
        await role.edit(color=color)


def role_already_exists(guild: Guild, name: str):
    """
    Return true only if the role already exists.

    :param guild: The guild.
    :param name: The name of the role.
    :return: True only if the role already exists.
    """
    return discord.utils.get(guild.roles, name=name) is not None


if __name__ == "__main__":  # pragma: no cover
    src.webserver.keep_alive()
    client.run(token)
