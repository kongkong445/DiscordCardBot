from assets import functions as func
from disnake import Color, Embed
from disnake.ext.commands import Cog, slash_command
from Paginator import CreatePaginator


class Inventory(Cog):
    """
    🎒 Inventory
    """

    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="See all your cards.")
    async def backpack(self, ctx):
        await ctx.response.defer()
        data = await func.DataFetch(
            self.bot, "all", "inventory", f"user_id = {ctx.author.id}"
        )
        if data:

            # Creating Paginator
            embed = Embed(
                title=f"🎒 {ctx.author.name}'s backpack", color=Color.blurple()
            )
            try:
                embed.set_thumbnail(url=ctx.author.avatar.url)
            except:
                pass
            embeds = [embed]
            current_embed = 0
            vals = 1
            for i, card in enumerate(data):
                if vals <= 5:
                    embeds[current_embed].add_field(
                        name=f"#{i+1}",
                        value=f"Name: **{card[1]}** \nType: **{func.GetEmoji(card[2])}** \nStats: **{card[3]}**",
                        inline=False,
                    )
                    vals += 1
                else:
                    e = Embed(color=Color.blurple())
                    try:
                        embed.set_thumbnail(url=ctx.author.avatar.url)
                    except:
                        pass
                    e.add_field(
                        name=f"#{i+1}",
                        value=f"Name: **{card[1]}** \nType: **{func.GetEmoji(card[2])}** \nStats: **{card[3]}**",
                        inline=False,
                    )
                    embeds.append(e)
                    current_embed += 1
                    vals = 1
            if len(embeds) != 1:
                await ctx.send(
                    embed=embeds[0], view=CreatePaginator(embeds, ctx.author.id)
                )
            else:
                await ctx.send(embed=embeds[0])
        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "No cards found", "You have no cards in your backpack."
                )
            )


def setup(bot):
    bot.add_cog(Inventory(bot))
