import os

import disnake
from disnake.ext import commands

import assets.functions as func
from config import TOKEN

# Enabling message content intent for the bot.
intents = disnake.Intents.default()
intents.message_content = True

bot = commands.InteractionBot(intents=intents)


@bot.event
async def on_ready():
    print(f"{bot.user} is connected.")

    # Making sqlite3 tables in case they do not already exist.
    await func.DataUpdate(
        bot,
        "CREATE TABLE IF NOT EXISTS cards(name TEXT, type TEXT, stats INTEGER, image BLOB)",
    )
    await func.DataUpdate(
        bot,
        "CREATE TABLE IF NOT EXISTS inventory(user_id INTEGER, card_name TEXT, type TEXT, stats INTEGER, image BLOB)",
    )
    await func.DataUpdate(
        bot,
        "CREATE TABLE IF NOT EXISTS drops(card_name TEXT, code TEXT, time TEXT, max_claims INTEGER, claims INTEGER)",
    )
    await func.DataUpdate(
        bot, "CREATE TABLE IF NOT EXISTS drop_claims(user_id INTEGER, code TEXT)"
    )
    await func.DataUpdate(
        bot,
        "CREATE TABLE IF NOT EXISTS monsters(channel_id INTEGER, hp INTEGER, sp INTEGER, fp INTEGER, time TEXT, image TEXT, msg_id INTEGER)",
    )
    await func.DataUpdate(
        bot, "CREATE TABLE IF NOT EXISTS attacks(channel_id INTEGER, user_id INTEGER)"
    )


# Load all cogs
for filename in os.listdir("./cogs"):
    if filename.endswith(".py"):
        bot.load_extension(f"cogs.{filename[:-3]}")

# Run the client
bot.run(TOKEN)
