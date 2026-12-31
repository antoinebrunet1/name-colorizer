"""The main module of the bot."""

import discord
from discord import Member, User, Guild, Role, Colour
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

    member = get_member(interaction.user)
    guild = get_guild(interaction)
    color = get_color(hex_color)

    if member_has_a_role(member):
        await change_role_color(member, guild, color)
    else:
        await create_and_assign_role(interaction, guild, member, color)

    await interaction.response.send_message("Name colorization successful")


def is_hex_color_valid(hex_color: str):
    return re.match("#[0-9A-Fa-f]{6}", hex_color)

def get_member(user: typing.Union[User, Member]):
    return typing.cast(Member, user)

def get_guild(interaction: discord.Interaction):
    return typing.cast(Guild, interaction.guild)

def get_color(hex_color: str):
    return discord.Color.from_str(hex_color)

def member_has_a_role(member: Member):
    number_of_roles_without_at_everyone = len(member.roles) - 1

    return number_of_roles_without_at_everyone == 1

async def change_role_color(member: Member, guild: Guild, color: Colour):
    role = get_role(guild, member.display_name)

    await role.edit(color=color)

def get_role(guild: Guild, name: str):
    return typing.cast(Role, discord.utils.get(guild.roles, name=name))

async def create_and_assign_role(interaction: discord.Interaction, guild: Guild, member: Member, color: Colour):
    role_name = member.display_name

    if role_already_exists(guild, role_name):
        await interaction.response.send_message("Error: The role {} already exists".format(role_name))

    role = await guild.create_role(name=role_name, color=color)

    await member.add_roles(role)

def role_already_exists(guild: Guild, name: str):
    return discord.utils.get(guild.roles, name=name) is not None

@client.tree.command(
    name="react",
    description="Make the bot react to a message with a word formed with letters emojis.",
    guild=GUILD_ID,
)
async def react(interaction: discord.Interaction, message_id: str, word: str):
    """
    Make the bot react to a message with a word formed with letters emojis.

    :param interaction: The Discord Interaction.
    :param message_id: The ID of the message the bot has to react to.
    :param word: The word the bot has to react with using letters emojis. No letters should repeat.
    :return: Does not return anything.
    """
    if not is_word_valid(word):
        await interaction.response.send_message("Error: No letters should repeat.")
        return

    message_to_react_to = await interaction.channel.fetch_message(message_id)

    word = word.upper()

    emojis_to_react_with = word_to_letters_emojis_array(word)

    for emoji in emojis_to_react_with:
        await message_to_react_to.add_reaction(emoji)

    await interaction.response.send_message("Successfully reacted.")


def is_word_valid(word):
    """
    Return true only if the word is valid i.e. has letters in the union of A-Z and a-z and has no repeated letters.

    :param word: The word to check.
    :return: true only if the word is valid i.e. has letters in the union of A-Z and a-z and has no repeated letters.
    """
    return word.isalpha() and len(Counter(word)) == len(word)


def word_to_letters_emojis_array(word):
    """
    Return an array of the emoji equivalents of each letter in a given uppercase word.

    :param word: The given word.
    :return: The resulting array.
    """
    return [letter_to_letter_emoji(letter) for letter in word]


def letter_to_letter_emoji(letter):
    """
    Return the emoji equivalent of a given uppercase letter.

    :param letter: The letter to convert.
    :return: The emoji equivalent of the given uppercase letter.
    """
    base = ord("A")
    offset = ord(letter) - base
    upper_case_a_emoji_unicode = 0x1F1E6

    return chr(upper_case_a_emoji_unicode + offset)


if __name__ == "__main__":  # pragma: no cover
    webserver.keep_alive()
    client.run(token)
