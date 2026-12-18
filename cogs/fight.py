import asyncio
import traceback
from datetime import datetime, timedelta
from io import BytesIO
from random import choice

from aiohttp import ClientSession
from assets import functions as func
from disnake import Color, Embed, File, TextChannel
from disnake.ext.commands import Cog, Param, default_member_permissions, slash_command
from PIL import Image


class Fight(Cog):
    """
    ⚔️ Fight
    """

    def __init__(self, bot):
        self.bot = bot
        self.bot.loop.create_task(self.ExpireFight())

    async def ExpireFight(self):
        await self.bot.wait_until_ready()
        while not self.bot.is_closed():
            data = await func.DataFetch(self.bot, "all", "monsters")
            for monster in data:
                try:
                    expire_time = datetime.strptime(monster[4], "%Y-%m-%d %H:%M:%S.%f")
                    if expire_time <= datetime.utcnow():
                        channel = self.bot.get_channel(monster[0])
                        embed = Embed(title="Monster has Won!", color=Color.red())
                        embed.set_image(url=monster[5])
                        await channel.send(embed=embed)
                        await func.DataUpdate(
                            self.bot,
                            f"DELETE FROM monsters WHERE channel_id = {monster[0]}",
                        )
                        await func.DataUpdate(
                            self.bot,
                            f"DELETE FROM attacks WHERE channel_id = {monster[0]}",
                        )
                except:
                    print(traceback.format_exc())
            await asyncio.sleep(10)

    @slash_command(description="Summon a monster in a channel.")
    @default_member_permissions(administrator=True)
    async def set_monster(
        self,
        ctx,
        channel: TextChannel,
        name: str,
        hp: int,
        sp: int,
        fp: int,
        image: str,
        time: int = Param(description="Time is calculated in mins."),
    ):
        await ctx.response.defer()

        data = await func.DataFetch(
            self.bot, "one", "monsters", f"channel_id = {channel.id}"
        )
        if data:
            return await ctx.send(
                embed=func.ErrorEmbed(
                    "Error", f"One monster is already active in {channel.mention}"
                )
            )

        if "https" not in image and "http" not in image:
            return await ctx.send(
                embed=func.ErrorEmbed(
                    "Error", "Image url must start with `http` or `https`."
                )
            )

        expire_time = datetime.utcnow() + timedelta(minutes=time)

        embed = Embed(
            title="👹 A Monster has awoken!",
            description=f"You have {time}mins to slay **{name}**!",
            color=Color.red(),
        )
        embed.set_image(url=image)
        embed.add_field(
            name="Stats",
            value=f"HP: **{hp}** \nSP: **{sp}**\nFP: **{fp}**\n\n**{name}**",
        )
        m = await channel.send(embed=embed)
        await m.pin()
        await func.DataUpdate(
            self.bot,
            "INSERT INTO monsters(channel_id, hp, sp, fp, time, image, msg_id) VALUES($1, $2, $3, $4, $5, $6, $7)",
            channel.id,
            hp,
            sp,
            fp,
            str(expire_time),
            image,
            m.id,
        )
        await ctx.send(
            embed=func.SuccessEmbed(
                "Monster created!",
                f"Monster **{name}** was summoned successfully in {channel.mention}",
            )
        )

    @slash_command()
    @default_member_permissions(administrator=True)
    async def reset_fight(self, ctx, channel: TextChannel):
        data = await func.DataFetch(
            self.bot, "one", "monsters", f"channel_id = {channel.id}"
        )
        if data:
            await func.DataUpdate(
                self.bot, f"DELETE FROM monsters WHERE channel_id = {channel.id}"
            )
            await func.DataUpdate(
                self.bot, f"DELETE FROM attacks WHERE channel_id = {channel.id}"
            )
            await ctx.send(
                embed=func.SuccessEmbed("Fight Ended!", "Monster fight has been ended.")
            )
        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "Fight not found", f"There is no active fight in {channel.mention}"
                )
            )

    async def WeakenMonster(self, card, data):
        if card[2] == "atk":
            stat_type = "hp"
            stat = data[1] - card[3]
        elif card[2] == "mag":
            stat_type = "sp"
            stat = data[2] - card[3]
        elif card[2] == "bow":
            stat_type = "fp"
            stat = data[3] - card[3]
        else:
            stat_type = "overall"
        if stat_type != "overall":
            await func.DataUpdate(
                self.bot,
                f"UPDATE monsters SET {stat_type} = {stat} WHERE channel_id = {data[0]} ",
            )
        else:
            await func.DataUpdate(
                self.bot,
                f"UPDATE monsters SET hp = {data[1] - card[3]}, sp = {data[2] - card[3]}, fp = {data[3] - card[3]} WHERE channel_id = {data[0]} ",
            )

    async def CheckMonster(self, ctx):
        data = await func.DataFetch(
            self.bot, "one", "monsters", f"channel_id = {ctx.channel.id}"
        )
        if data:
            msg = await ctx.channel.fetch_message(data[6])
            embed = Embed(
                title=msg.embeds[0].title,
                description=msg.embeds[0].description,
                color=Color.red(),
            )
            embed.set_image(url=data[5])
            if data[1] < 0:
                hp = 0
            else:
                hp = data[1]
            if data[2] < 0:
                sp = 0
            else:
                sp = data[2]
            if data[3] < 0:
                fp = 0
            else:
                fp = data[3]
            embed.add_field(
                name="Stats", value=f"HP: **{hp}** \nSP: **{sp}**\nFP: **{fp}**"
            )
            await msg.edit(embed=embed)
            if (data[1] <= 0) and (data[2] <= 0) and (data[3] <= 0):
                await func.DataUpdate(
                    self.bot,
                    f"DELETE FROM monsters WHERE channel_id = {ctx.channel.id}",
                )
                await func.DataUpdate(
                    self.bot, f"DELETE FROM attacks WHERE channel_id = {ctx.channel.id}"
                )
                embed = Embed(title="⚔️ Monster was slain!", color=Color.red())
                async with ClientSession() as session:
                    async with session.get(data[5]) as resp:
                        try:
                            img = Image.open(BytesIO(await resp.read()))
                            cross_mark = Image.open("assets/slain.png").resize(
                                (img.width, img.height)
                            )
                            img.paste(cross_mark, (0, 0), cross_mark)
                            slain = BytesIO()
                            img.save(slain, "png")
                            slain.seek(0)
                            slain = slain.read()
                            embed.set_image(
                                file=File(filename="monster.png", fp=BytesIO(slain))
                            )
                        except:
                            embed.set_image(url=data[5])

                await ctx.channel.send(embed=embed)

    async def SlayMonster(self, ctx, card=None):
        data = await func.DataFetch(
            self.bot, "one", "monsters", f"channel_id = {ctx.channel.id}"
        )
        if data:
            attack_check = await func.DataFetch(
                self.bot,
                "one",
                "attacks",
                f"user_id = {ctx.author.id}",
                f"and channel_id = {ctx.channel.id}",
            )
            if attack_check:
                return await ctx.send(
                    embed=func.ErrorEmbed("Error", "You have already attacked once.")
                )

            expire_time = datetime.strptime(data[4], "%Y-%m-%d %H:%M:%S.%f")
            if (expire_time + timedelta(seconds=10)) <= datetime.utcnow():
                return await ctx.send(
                    embed=Embed(
                        title="Time up!",
                        description="Monster has won!",
                        color=Color.red(),
                    )
                )

            if not card:
                cards = await func.DataFetch(
                    self.bot, "all", "inventory", f"user_id = {ctx.author.id}"
                )
                card = choice(cards)

            embed = Embed(
                title=f"⚔️ {ctx.author.name} has weakened the monster!",
                color=Color.red(),
            )
            embed.set_image(file=File(filename="card.png", fp=BytesIO(card[4])))
            try:
                embed.set_thumbnail(url=ctx.author.avatar.url)
            except:
                pass
            embed.add_field(
                name="Stats",
                value=f"Type: **{func.GetEmoji(card[2])}** \nStats: **{card[3]}**\n\n**{card[1]}**",
            )
            await ctx.send(embed=embed)

            await func.DataUpdate(
                self.bot,
                f"INSERT INTO attacks(user_id, channel_id) VALUES($1, $2)",
                ctx.author.id,
                ctx.channel.id,
            )

            await self.WeakenMonster(card, data)
            await self.CheckMonster(ctx)

        else:
            await ctx.send(
                embed=func.ErrorEmbed(
                    "Fight not found",
                    f"There is no active fight in {ctx.channel.mention}",
                )
            )

    @slash_command(description="Slay the monster with any one of your cards.")
    async def slay(self, ctx):
        await ctx.response.defer()
        await self.SlayMonster(ctx)

    @slash_command(description="Slay the monster with a specific card of yours.")
    async def slay_with(self, ctx, name: str):
        await ctx.response.defer()
        card = await func.DataFetch(
            self.bot,
            "one",
            "inventory",
            f"user_id = {ctx.author.id}",
            f"and card_name = '{name.lower()}'",
        )
        if not card:
            return await ctx.send(
                embed=func.ErrorEmbed("Error", f"**{name}** does not exist.")
            )
        await self.SlayMonster(ctx, card)


def setup(bot):
    bot.add_cog(Fight(bot))
