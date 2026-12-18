from datetime import datetime, timedelta
from io import BytesIO
from random import choice

from assets import functions as func
from disnake import File
from disnake.ext.commands import Cog, Param, default_member_permissions, slash_command


class Drops(Cog):
    """
    🎫 Drops
    """

    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="Drop a card from the deck.")
    @default_member_permissions(administrator=True)
    async def drop_card(
        self,
        ctx,
        code: str,
        time: int = Param(description="Time will be calculated in mins.", default=0),
        max_claims: int = 0,
    ):
        await ctx.response.defer()
        data = await func.DataFetch(self.bot, "one", "drops", f"code = '{code}'")
        if data:
            view = func.ConfirmationButtons(ctx.author.id)
            await ctx.send(
                "This code is already being used, would you like to renew it with current settings? (Note: People will be able to reclaim the code)",
                view=view,
            )
            await view.wait()
            if view.value:
                await func.DataUpdate(
                    self.bot, f"DELETE FROM drops WHERE code = '{code}'"
                )
                await func.DataUpdate(
                    self.bot, f"DELETE FROM drop_claims WHERE code = '{code}'"
                )
            else:
                return
        if max_claims < 0 or time < 0:
            return await ctx.send(
                embed=func.ErrorEmbed(
                    "Error",
                    "Max claims and time need to be greater than or equal to 0.",
                )
            )

        if time:
            time = datetime.utcnow() + timedelta(minutes=time)
        else:
            time = "None"

        await func.DataUpdate(
            self.bot,
            f"INSERT INTO drops(code, time, max_claims, claims) VALUES($1, $2, $3, $4)",
            code,
            str(time),
            max_claims,
            0,
        )
        await ctx.send(
            embed=func.SuccessEmbed(
                "Event started!", "Card drop event has been started!"
            )
        )

    @slash_command(description="Redeem the dropped code.")
    async def claim_card(self, ctx, code: str):
        await ctx.response.defer()
        data = await func.DataFetch(self.bot, "one", "drops", f"code = '{ code }'")
        if data:
            # Checking time, max claims and past claims
            if data[3]:
                if data[3] == data[4]:
                    return await ctx.send(
                        embed=func.ErrorEmbed(
                            "Max Claims Reached!",
                            "Unfortunately this code has reached its maximum redeems. ",
                        )
                    )

            if data[2] != "None":
                expire_time = datetime.strptime(data[2], "%Y-%m-%d %H:%M:%S.%f")
                if expire_time < datetime.utcnow():
                    return await ctx.send(
                        embed=func.ErrorEmbed(
                            "Code Expired!", "The code you entered has expired."
                        )
                    )

            claims = await func.DataFetch(
                self.bot,
                "one",
                "drop_claims",
                f"user_id = {ctx.author.id}",
                f"and code = '{code}'",
            )
            if claims:
                return await ctx.send(
                    embed=func.ErrorEmbed(
                        "Code already redeemed",
                        "You have already redeemed the code once.",
                    )
                )

            # Fetching the cards in deck
            cards = await func.DataFetch(self.bot, "all", "cards")
            if len(cards):
                backpack = await func.DataFetch(
                    self.bot, "all", "inventory", f"user_id = {ctx.author.id}"
                )
                for (
                    i
                ) in (
                    backpack
                ):  # Removing the cards from list of giveable cards which are already in author's backpack
                    if i[1] in [x[0] for x in cards]:
                        for card in reversed(cards):
                            if card[0] == i[1]:
                                cards.remove(card)
                if (
                    not cards
                ):  # Send an error if all cards in deck are already owned by the author
                    return await ctx.send(
                        embed=func.ErrorEmbed(
                            "Cards already claimed",
                            "You already have the cards which are present in the deck.",
                        )
                    )
                card = choice(cards)

                # Editing database and sending followup
                await func.DataUpdate(
                    self.bot,
                    "INSERT INTO inventory(user_id, card_name, type, stats, image) VALUES($1, $2, $3, $4, $5)",
                    ctx.author.id,
                    card[0],
                    card[1],
                    card[2],
                    card[3],
                )
                await func.DataUpdate(
                    self.bot,
                    "INSERT INTO drop_claims(user_id, code) VALUES($1, $2)",
                    ctx.author.id,
                    code,
                )
                await func.DataUpdate(
                    self.bot,
                    f"UPDATE drops SET claims = {data[4]+1} WHERE code = '{code}'",
                )
                await ctx.send(
                    "You've successfully redeemed this card!",
                    file=File(filename="card.png", fp=BytesIO(card[3])),
                )
            else:
                await ctx.send(
                    embed=func.ErrorEmbed(
                        "Error",
                        "There are no cards to be claimed, please contact staff.",
                    )
                )
        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "Invalid Code", "Code you provided does not exist."
                )
            )


def setup(bot):
    bot.add_cog(Drops(bot))
