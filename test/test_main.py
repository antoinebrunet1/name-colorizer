from typing import List
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from discord import Member, Guild, Colour
from pathspec.patterns.gitignore import spec
from pytest_mock import mocker

from src.main import (
    is_word_valid,
    word_to_letters_emojis_array,
    letter_to_letter_emoji,
    react, colorize_my_name, is_hex_color_valid, member_has_a_role, change_role_color, create_and_assign_role,
    role_already_exists,
)


def test_is_word_valid_happy_path():
    assert is_word_valid("hi")


def test_is_word_valid_repeating_letters():
    assert not is_word_valid("hhi")


def test_is_word_valid_non_alpha_letters():
    assert not is_word_valid("hi2")


def test_word_to_letters_emojis_array_happy_path():
    assert " ".join(word_to_letters_emojis_array("HI")) == "🇭 🇮"


def test_letter_to_letter_emoji_happy_path():
    assert letter_to_letter_emoji("H") == "🇭"


@pytest.mark.asyncio
async def test_react_invalid_word(mocker):
    mock_interaction = AsyncMock()
    mocker.patch("src.main.is_word_valid").return_value = False

    await react.callback(mock_interaction, "0", "hhi")

    mock_interaction.response.send_message.assert_awaited_once_with(
        "Error: No letters should repeat."
    )


@pytest.mark.asyncio
async def test_react_happy_path(mocker):
    mock_interaction = AsyncMock()
    mocker.patch("src.main.is_word_valid").return_value = True
    mock_message_to_react_to = AsyncMock()
    mock_interaction.channel.fetch_message.return_value = mock_message_to_react_to
    mocker.patch("src.main.word_to_letters_emojis_array").return_value = ["🇭"]

    await react.callback(mock_interaction, "0", "h")

    mock_message_to_react_to.add_reaction.assert_awaited_once_with("🇭")
    mock_interaction.response.send_message.assert_awaited_once_with(
        "Successfully reacted."
    )

@pytest.mark.asyncio
async def test_colorize_my_name_happy_path_member_has_role(mocker):
    mock_interaction = AsyncMock()
    mocker.patch("src.main.is_hex_color_valid").return_value = True
    mocker.patch("src.main.member_has_a_role").return_value = True
    mocker.patch("src.main.change_role_color", new_callable=AsyncMock)

    await colorize_my_name.callback(mock_interaction, "#00FF00")

    mock_interaction.response.send_message.assert_awaited_once_with(
        "Name colorization successful"
    )

@pytest.mark.asyncio
async def test_colorize_my_name_happy_path_member_has_no_role(mocker):
    mock_interaction = AsyncMock()
    mocker.patch("src.main.is_hex_color_valid").return_value = True
    mocker.patch("src.main.member_has_a_role").return_value = False
    mocker.patch("src.main.create_and_assign_role", new_callable=AsyncMock)

    await colorize_my_name.callback(mock_interaction, "#00FF00")

    mock_interaction.response.send_message.assert_awaited_once_with(
        "Name colorization successful"
    )

def test_is_hex_color_valid_happy_path_numbers_lower_upper_case():
    assert is_hex_color_valid("#00AFaf")

def test_is_hex_color_valid_no_number_sign():
    assert not is_hex_color_valid("00AFaf")

def test_is_hex_color_valid_less_than_6_digits():
    assert not is_hex_color_valid("#00AFa")

def test_is_hex_color_valid_invalid_digit():
    assert not is_hex_color_valid("#00AFag")

def test_member_has_a_role_happy_path():
    mock_member = MagicMock(spec=discord.Member)
    mock_member.roles = [
        MagicMock(spec=discord.Role),  # @everyone
        MagicMock(spec=discord.Role)
    ]

    assert member_has_a_role(mock_member)

def test_member_has_a_role_for_no_role():
    mock_member = MagicMock(spec=discord.Member)
    mock_member.roles = [
        MagicMock(spec=discord.Role)  # @everyone
    ]

    assert not member_has_a_role(mock_member)

@pytest.mark.asyncio
async def test_change_role_color_happy_path():
    mock_member = MagicMock(spec=discord.Member)
    mock_guild = MagicMock(spec=discord.Guild)
    mock_role = MagicMock(spec=discord.Role)
    blue = discord.Color.from_str("#0000FF")
    mock_member.display_name = "TestUser"
    mock_role.name = "TestUser"
    mock_guild.roles = [mock_role]

    await change_role_color(mock_member, mock_guild, blue)

    mock_role.edit.assert_awaited_once_with(color=blue)

@pytest.mark.asyncio
async def test_create_and_assign_role_role_already_exists(mocker):
    mock_interaction = AsyncMock()
    mock_guild = MagicMock(spec=discord.Guild)
    mock_member = MagicMock(spec=discord.Member)
    mock_color = MagicMock(spec=discord.Color)
    mock_member.display_name = "TestUser"
    mocker.patch("src.main.role_already_exists").return_value = True

    await create_and_assign_role(mock_interaction, mock_guild, mock_member, mock_color)

    mock_interaction.response.send_message.assert_awaited_once_with(
        "Error: The role {} already exists".format(mock_member.display_name)
    )

@pytest.mark.asyncio
async def test_create_and_assign_role_role_already_exists(mocker):
    mock_interaction = MagicMock(spec=discord.Interaction)
    mock_guild = MagicMock(spec=discord.Guild)
    mock_member = MagicMock(spec=discord.Member)
    mock_color = MagicMock(spec=discord.Color)
    mock_member.display_name = "TestUser"
    mocker.patch("src.main.role_already_exists").return_value = False

    await create_and_assign_role(mock_interaction, mock_guild, mock_member, mock_color)

    mock_member.add_roles.assert_awaited_once()

def test_role_already_exists_happy_path():
    mock_guild = MagicMock(spec=discord.Guild)
    name = "testName"
    mock_role = MagicMock(spec=discord.Role)
    mock_role.name = name
    mock_guild.roles = [
        MagicMock(spec=discord.Role),  # @everyone
        mock_role
    ]

    assert role_already_exists(mock_guild, name)

def test_role_already_exists_does_not_already_exist():
    mock_guild = MagicMock(spec=discord.Guild)
    name = "testName"
    mock_guild.roles = [
        MagicMock(spec=discord.Role)  # @everyone
    ]

    assert not role_already_exists(mock_guild, name)