from io import BytesIO

from aiohttp import ClientSession
from assets import functions as func
from disnake import Color, Embed, File, OptionChoice
from disnake.ext.commands import Cog, Param, default_member_permissions, slash_command
from Paginator import CreatePaginator


class Deck(Cog):
    """
    📦 Deck
    """

    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="Add a card in the deck.")
    @default_member_permissions(administrator=True)
    async def add_card(
        self,
        ctx,
        name: str,
        stats: int,
        image: str,
        type=Param(
            choices=[
                OptionChoice(name="Attack", value="atk"),
                OptionChoice(name="Magic", value="mag"),
                OptionChoice(name="Bow", value="bow"),
                OptionChoice(name="All_Rounder", value="overall"),
            ]
        ),
    ):
        await ctx.response.defer()
        data = await func.DataFetch(
            self.bot, "one", "cards", f"name = '{ name.lower() }'"
        )
        if not data:  # Making sure a card with same name does not exist.

            # Opening the image url to fetch the image
            if "https" not in image and "http" not in image:
                return await ctx.send(
                    embed=func.ErrorEmbed(
                        "Error", "Image url must start with `http` or `https`."
                    )
                )
            async with ClientSession() as session:
                async with session.get(image) as resp:
                    if resp.status == 200:
                        try:
                            img = BytesIO(await resp.read())
                            img.seek(0)
                            img = img.read()
                        except:
                            return await ctx.send(
                                embed=func.ErrorEmbed(
                                    "Error",
                                    "Url provided does not point towards an image.",
                                )
                            )
                    else:
                        return await ctx.send(
                            embed=func.ErrorEmbed(
                                "Error",
                                "Could not load the image, please try a different url.",
                            )
                        )

            # Saving and sending followup message
            await func.DataUpdate(
                self.bot,
                "INSERT INTO cards(name, type, stats, image) VALUES($1, $2, $3, $4)",
                name.lower(),
                type,
                stats,
                img,
            )
            await ctx.send(
                embed=func.SuccessEmbed(
                    "Card Added!", f"**{name}** was created successfully."
                ),
                file=File(filename="card.png", fp=BytesIO(img)),
            )

        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "Error", "Another card with same name already exists."
                )
            )

    @slash_command(description="Delete a card from the deck.")
    @default_member_permissions(administrator=True)
    async def delete_card(self, ctx, name: str):
        await ctx.response.defer()
        data = await func.DataFetch(
            self.bot, "one", "cards", f"name = '{ name.lower() }'"
        )
        if data:
            await func.DataUpdate(
                self.bot, f"DELETE FROM cards WHERE name = '{name.lower()}'"
            )
            await ctx.send(
                embed=func.SuccessEmbed(
                    "Card Deleted!", f"{name} was deleted successfully."
                )
            )
        else:
            await ctx.send(
                embed=func.ErrorEmbed("Error", "No card with such name exists.")
            )

    @slash_command(description="View all cards from the deck.")
    async def view_deck(self, ctx, filter: str = None):
        await ctx.response.defer()

        if not filter:
            data = await func.DataFetch(self.bot, "all", "cards")
        else:
            data = await func.DataFetch(
                self.bot, "all", "cards", f"name like '{filter.lower()}%'"
            )

        if len(data) == 0:
            return await ctx.send(
                embed=func.ErrorEmbed("Cards not found", "Could not find any cards.")
            )

        # Creating paginator
        embed = Embed(title="Card Deck", color=Color.blurple())
        try:
            embed.set_thumbnail(url=ctx.guild.icon.url)
        except:
            pass
        embeds = [embed]
        current_embed = 0
        vals = 1
        for i, card in enumerate(data):
            if vals <= 5:
                embeds[current_embed].add_field(
                    name=f"#{i+1}",
                    value=f"Name: **{card[0]}** \nType: **{func.GetEmoji(card[1])}** \nStats: **{card[2]}**",
                    inline=False,
                )
                vals += 1
            else:
                e = Embed(color=Color.blurple())
                try:
                    e.set_thumbnail(url=ctx.guild.icon.url)
                except:
                    pass
                e.add_field(
                    name=f"#{i+1}",
                    value=f"Name: **{card[0]}** \nType: **{func.GetEmoji(card[1])}** \nStats: **{card[2]}**",
                    inline=False,
                )
                embeds.append(e)
                current_embed += 1
                vals = 1

        if len(embeds) != 1:
            await ctx.send(embed=embeds[0], view=CreatePaginator(embeds, ctx.author.id))
        else:
            await ctx.send(embed=embeds[0])

    @slash_command(description="View a card from the deck.")
    async def view_card(self, ctx, name: str):
        await ctx.response.defer()
        data = await func.DataFetch(
            self.bot, "one", "cards", f"name = '{ name.lower() }'"
        )
        if data:
            await ctx.send(file=File(filename="card.png", fp=BytesIO(data[3])))
        else:
            data = await func.DataFetch(
                self.bot, "one", "inventory", f"card_name = '{name.lower()}'"
            )
            if data:
                return await ctx.send(
                    file=File(filename="card.png", fp=BytesIO(data[4]))
                )

            await ctx.send(
                embed=func.ErrorEmbed("Card not found", f"**{name}** does not exist.")
            )


def setup(bot):
    bot.add_cog(Deck(bot))
