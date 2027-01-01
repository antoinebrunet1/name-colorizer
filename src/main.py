"""The main module of the bot."""

import discord
from discord import Member, Guild, Role, Colour
from dotenv import load_dotenv
import os
from discord.ext import commands
from collections import Counter

import typing

import webserver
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

        if env == "dev":
            try:
                guild = discord.Object(id=server_id)
                synced = await self.tree.sync(guild=guild)
                print(f"Synced {len(synced)} commands to guild {guild.id}")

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
    if not is_hex_color_valid(hex_color):
        await interaction.response.send_message("Error: Use this format: #000000 (capitalization not important)")
        return

    member = typing.cast(Member, interaction.user)
    guild = typing.cast(Guild, interaction.guild)
    color = discord.Color.from_str(hex_color)

    if member_has_a_role(member):
        await change_role_color(member, guild, color)
    else:
        await create_and_assign_role(interaction, guild, member, color)

    await interaction.response.send_message("Name colorization successful")

def is_hex_color_valid(hex_color: str):
    return re.match("#[0-9A-Fa-f]{6}", hex_color)

def member_has_a_role(member: Member):
    number_of_roles_without_at_everyone = len(member.roles) - 1

    return number_of_roles_without_at_everyone == 1

async def change_role_color(member: Member, guild: Guild, color: Colour):
    role = typing.cast(Role, discord.utils.get(guild.roles, name=member.display_name))

    await role.edit(color=color)

async def create_and_assign_role(interaction: discord.Interaction, guild: Guild, member: Member, color: Colour):
    role_name = member.display_name

    if role_already_exists(guild, role_name):
        await interaction.response.send_message("Error: The role {} already exists".format(role_name))

    role = await guild.create_role(name=role_name, color=color)

    await member.add_roles(role)

def role_already_exists(guild: Guild, name: str):
    return discord.utils.get(guild.roles, name=name) is not None

if __name__ == "__main__":  # pragma: no cover
    webserver.keep_alive()
    client.run(token)
