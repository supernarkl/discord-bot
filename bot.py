import discord
from discord.ext import commands
from github import Github, InputFileContent, Auth
import json

BOT_TOKEN         = "MTUyMDEzNjc5NzMwMzM0NTMzMg.G7zlh4.AHnSOskEC5wWPMRPU15ksrTuurwymzJ50qDV9U"
GITHUB_TOKEN      = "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"
GIST_ID           = "dcf89f18ca78bf6b942d5b825c490274"
BLACKLIST_GIST_ID = "6660c18cd6aae4bba107691b929259e3"
ALLOWED_USERS     = [1506246280815317086, 1376606433692352682]
PREFIX            = "?"
LOG_CHANNEL_ID    = None

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

def is_allowed(ctx):
    return ctx.author.id in ALLOWED_USERS

def get_github():
    return Github(auth=Auth.Token(GITHUB_TOKEN))

def get_blacklist():
    try:
        gist = get_github().get_gist(BLACKLIST_GIST_ID)
        return json.loads(gist.files["blacklist.json"].content)
    except:
        return []

def save_blacklist(bl):
    gist = get_github().get_gist(BLACKLIST_GIST_ID)
    gist.edit(files={"blacklist.json": InputFileContent(json.dumps(bl))})

@bot.command()
async def keysetup(ctx):
    if not is_allowed(ctx):
        return
    try:
        gist = get_github().get_gist(GIST_ID)
        key  = gist.files["key.txt"].content.strip()
        await ctx.send(
            f"\U0001f4f1 :  ``{key}``\n"
            f"\U0001f5a5\ufe0f   :   ```{key}```\n"
            f"-# click to copy\n"
            f"-# NOTE : make sure you dont add any spaces to the key nor capitals copy it like it is."
        )
    except Exception as e:
        await ctx.send(f"\u274c Failed to fetch key: {e}")

@bot.command()
async def changekey(ctx, newkey: str = None):
    if not is_allowed(ctx):
        return
    if not newkey:
        return await ctx.reply("\u274c Usage: `?changekey <newkey>`")
    try:
        gist = get_github().get_gist(GIST_ID)
        gist.edit(files={"key.txt": InputFileContent(newkey)})
        key = newkey.strip()
        await ctx.send(
            f"\u2705 Key updated!\n\n"
            f"\U0001f4f1 :  ``{key}``\n"
            f"\U0001f5a5\ufe0f   :   ```{key}```\n"
            f"-# click to copy\n"
            f"-# NOTE : make sure you dont add any spaces to the key nor capitals copy it like it is."
        )
    except Exception as e:
        await ctx.send(f"\u274c Failed to update key: {e}")

@bot.command()
async def blacklist(ctx, username: str = None):
    if not is_allowed(ctx):
        return
    if not username:
        return await ctx.reply("\u274c Usage: `?blacklist <roblox username>`")
    try:
        bl = get_blacklist()
        if username.lower() in [u.lower() for u in bl]:
            return await ctx.send(f"\u26a0\ufe0f `{username}` is already blacklisted.")
        bl.append(username.lower())
        save_blacklist(bl)
        await ctx.send(f"\U0001f6ab `{username}` has been blacklisted from RezoHub.")
    except Exception as e:
        await ctx.send(f"\u274c Failed to blacklist: {e}")

@bot.command()
async def unblacklist(ctx, username: str = None):
    if not is_allowed(ctx):
        return
    if not username:
        return await ctx.reply("\u274c Usage: `?unblacklist <roblox username>`")
    try:
        bl = get_blacklist()
        if username.lower() not in [u.lower() for u in bl]:
            return await ctx.send(f"\u26a0\ufe0f `{username}` is not blacklisted.")
        bl = [u for u in bl if u.lower() != username.lower()]
        save_blacklist(bl)
        await ctx.send(f"\u2705 `{username}` has been removed from the blacklist.")
    except Exception as e:
        await ctx.send(f"\u274c Failed to unblacklist: {e}")

@bot.command()
async def blacklistcheck(ctx):
    if not is_allowed(ctx):
        return
    try:
        bl = get_blacklist()
        if not bl:
            return await ctx.send("\U0001f4cb Blacklist is empty.")
        await ctx.send("\U0001f4cb Blacklisted users:\n" + "\n".join(f"\u2022 `{u}`" for u in bl))
    except Exception as e:
        await ctx.send(f"\u274c Failed to fetch blacklist: {e}")

@bot.command()
async def logsetup(ctx):
    if not is_allowed(ctx):
        return
    global LOG_CHANNEL_ID
    LOG_CHANNEL_ID = ctx.channel.id
    await ctx.send(f"\u2705 Log channel set to {ctx.channel.mention}")

@bot.event
async def on_message(message):
    await bot.process_commands(message)
    if not message.content.startswith("REZOLOG:"):
        return
    if LOG_CHANNEL_ID is None:
        return
    try:
        data = json.loads(message.content[8:])
        channel = bot.get_channel(LOG_CHANNEL_ID)
        if channel:
            embed = discord.Embed(title="\U0001f4cb RezoHub Script Executed", color=0xFFAA00)
            embed.add_field(name="\U0001f464 Username", value=f"`{data.get('username', 'Unknown')}`", inline=True)
            embed.add_field(name="\U0001f194 User ID", value=f"`{data.get('userid', 'Unknown')}`", inline=True)
            embed.add_field(name="\U0001f4f1 Device", value=f"`{data.get('device', 'Unknown')}`", inline=True)
            embed.add_field(name="\u2699\ufe0f Executor", value=f"`{data.get('executor', 'Unknown')}`", inline=True)
            embed.add_field(name="\U0001f517 Profile", value=f"[Click Here](https://www.roblox.com/users/{data.get('userid', '')}/profile)", inline=True)
            embed.set_footer(text="RezoHub Logs")
            await channel.send(embed=embed)
    except:
        pass

bot.run(BOT_TOKEN)