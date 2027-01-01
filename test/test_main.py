from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from src.main import (
    colorize_my_name,
    is_hex_color_valid,
    change_role_color,
    role_already_exists,
)


@pytest.mark.asyncio
async def test_colorize_my_name_happy_path_member_has_role_sends_success_msg(mocker):
    mock_interaction = AsyncMock()
    mocker.patch("src.main.is_hex_color_valid").return_value = True
    mocker.patch("src.main.member_has_a_role").return_value = True
    mocker.patch("src.main.change_role_color", new_callable=AsyncMock)

    await colorize_my_name.callback(mock_interaction, "#00FF00")

    mock_interaction.response.send_message.assert_awaited_once_with(
        "Name colorization successful"
    )


@pytest.mark.asyncio
async def test_colorize_my_name_happy_path_member_has_no_role_sends_success_msg(mocker):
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


@pytest.mark.asyncio
async def test_change_role_color_happy_path_edit_is_called_with_correct_color():
    mock_member = MagicMock(spec=discord.Member)
    mock_guild = MagicMock(spec=discord.Guild)
    mock_role = MagicMock(spec=discord.Role)
    blue = discord.Color.from_str("#0000FF")
    mock_member.display_name = "TestUser"
    mock_role.name = "TestUser"
    mock_guild.roles = [mock_role]

    await change_role_color(mock_member, mock_guild, blue)

    mock_role.edit.assert_awaited_once_with(color=blue)


def test_role_already_exists_happy_path():
    mock_guild = MagicMock(spec=discord.Guild)
    name = "testName"
    mock_role = MagicMock(spec=discord.Role)
    mock_role.name = name
    mock_guild.roles = [MagicMock(spec=discord.Role), mock_role]  # @everyone

    assert role_already_exists(mock_guild, name)


def test_role_already_exists_does_not_already_exist():
    mock_guild = MagicMock(spec=discord.Guild)
    name = "testName"
    mock_guild.roles = [MagicMock(spec=discord.Role)]  # @everyone

    assert not role_already_exists(mock_guild, name)
