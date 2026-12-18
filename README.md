# Discord Card Bot

A Discord bot for running a handmade collectible-card community. Server admins manage a shared card deck and start timed or claim-limited card drops; members redeem drop codes to collect cards, build a backpack, and trade with each other. Card artwork is supplied by the server's designers—the bot does not impose a card template.

## Features

- Add cards with a name, type, integer stats value, and image URL. The bot downloads and stores the image with the card.
- Browse the deck, optionally filtering by the beginning of a card name, or view a card's artwork.
- Run code-based drops with an optional expiry time and maximum number of claims. Each person can redeem a code once, receives a random card they do not already own, and cannot collect duplicate card names.
- View your backpack, send cards to other members, and let admins gift or remove cards.
- Run cooperative monster fights in a channel, where members use their cards to reduce the monster's stats.

Cards remain in the deck after a drop. A drop makes cards available to claim; it does not consume or remove them.

## Requirements

- Python
- A Discord bot application and token
- The bot invited to your server with permissions to use application commands, send messages, and attach images. Monster fights also need permission to pin messages.

## Setup

1. Clone this repository and install its dependencies:

   ```sh
   python -m pip install -r requirements.txt
   ```

2. Set your bot token in `config.py`:

   ```python
   TOKEN = "YOUR_DISCORD_BOT_TOKEN"
   ```

   Keep your real token private and do not commit it.

3. Enable the **Message Content Intent** for the application in the Discord Developer Portal. The bot enables this intent in `main.py`.
4. Start the bot:

   ```sh
   python main.py
   ```

SQLite tables are initialized in `assets/data.sqlite` when the bot connects. Keep this file backed up if you need to preserve the deck and users' cards.

## Commands

Commands are Discord slash commands. The bot's `/help` command also shows the available commands in Discord.

| Command | Who can use it | Purpose |
| --- | --- | --- |
| `/add_card` | Admin | Add a card to the deck with its name, stats, image URL, and type (`atk`, `mag`, `bow`, or `overall`). Card names must be unique. |
| `/delete_card` | Admin | Delete a card from the deck. |
| `/view_deck` | Everyone | List the deck; optionally provide a name prefix to filter it. |
| `/view_card` | Everyone | Show a card's artwork by name. |
| `/drop_card` | Admin | Start a drop using a code, optional duration in minutes, and optional maximum claims. A duration or maximum of `0` means no limit for that setting. Reusing an active code prompts for confirmation and resets its claims. |
| `/claim_card` | Everyone | Redeem a drop code once and receive a randomly selected card not already in your backpack. |
| `/backpack` | Everyone | View your cards. |
| `/send_card` | Everyone | Transfer one of your cards to another member who does not already own it. |
| `/gift_card` | Admin | Give a card from the deck to a member who does not already own it. |
| `/take_card` | Admin | Remove a named card from one member, or from all backpacks when no member is specified. |
| `/set_monster` | Admin | Summon a monster in a channel with stats, artwork, and a fight duration in minutes. |
| `/slay` | Everyone | Attack the active monster using a random card from your backpack. |
| `/slay_with` | Everyone | Attack using a named card from your backpack. |
| `/reset_fight` | Admin | End the active monster fight in a channel. |
| `/help` | Everyone | Browse the command help menu. |

Monster card types reduce the corresponding monster stat: `atk` reduces HP, `mag` reduces SP, `bow` reduces FP, and `overall` reduces all three. Each member can attack once per fight.
