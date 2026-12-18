from assets import functions as func
from disnake import Member
from disnake.ext.commands import Cog, default_member_permissions, slash_command


class Trade(Cog):
    """
    🔁 Trading
    """

    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="Take away a card from a member or from everyone.")
    @default_member_permissions(administrator=True)
    async def take_card(self, ctx, name: str, member: Member = None):
        await ctx.response.defer()
        if member:  # Deletes card from a member's backpack
            await func.DataUpdate(
                self.bot,
                f"DELETE FROM inventory WHERE card_name = '{name.lower()}' and user_id = {member.id}",
            )
        else:  # Deletes card from all backpacks
            await func.DataUpdate(
                self.bot, f"DELETE FROM inventory WHERE card_name = '{name.lower()}'"
            )

        await ctx.send(
            embed=func.SuccessEmbed("Card Removed!", "Card removed successfully.")
        )

    @slash_command(description="Give a card to another member.")
    async def send_card(self, ctx, name: str, member: Member):
        await ctx.response.defer()
        card = await func.DataFetch(
            self.bot,
            "one",
            "inventory",
            f"card_name = '{name.lower()}'",
            f"and user_id = {ctx.author.id}",
        )

        if card:
            member_backpack = await func.DataFetch(
                self.bot,
                "one",
                "inventory",
                f"card_name = '{name.lower()}'",
                f"and user_id = {member.id}",
            )
            if member_backpack:
                return await ctx.send(
                    embed=func.ErrorEmbed(
                        "Error", f"{member.mention} already has **{name}**."
                    )
                )
            await func.DataUpdate(
                self.bot,
                f"UPDATE inventory SET user_id = {member.id} WHERE card_name = '{name.lower()}' and user_id = {ctx.author.id}",
            )
            await ctx.send(
                embed=func.SuccessEmbed(
                    "Trade Successful!",
                    f"You have given **{name}** to {member.mention} successfully.",
                )
            )
        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "Error", f"You do not own any card with the name **{name}**."
                )
            )

    @slash_command(description="Give a card to a member.")
    @default_member_permissions(administrator=True)
    async def gift_card(self, ctx, name: str, member: Member):
        await ctx.response.defer()
        card = await func.DataFetch(
            self.bot,
            "one",
            "cards",
            f"name = '{name.lower()}'",
        )
        if card:
            backpack = await func.DataFetch(
                self.bot,
                "one",
                "inventory",
                f"card_name = '{name.lower()}'",
                f"and user_id = {member.id}",
            )

            if not backpack:
                await func.DataUpdate(
                    self.bot,
                    f"INSERT INTO inventory(user_id, card_name, type, stats, image) VALUES($1, $2, $3, $4, $5)",
                    member.id,
                    card[0],
                    card[1],
                    card[2],
                    card[3],
                )
                await ctx.send(
                    embed=func.SuccessEmbed(
                        "Card Gifted!",
                        f"**{name}** was successfully gifted to {member.mention}.",
                    )
                )
            else:
                await ctx.send(
                    embed=func.ErrorEmbed(
                        "Error",
                        f"{member.mention} already has a card named **{name}**.",
                    )
                )
        else:
            await ctx.send(
                embed=func.ErrorEmbed("Error", f"**{name}** does not exist.")
            )


def setup(bot):
    bot.add_cog(Trade(bot))
