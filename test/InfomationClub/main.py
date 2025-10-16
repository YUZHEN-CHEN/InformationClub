import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

import random
import re

load_dotenv()  # Load environment variables from .env file
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user.name}')

@bot.event
async def on_manber_join(menber):
    await menber.send(f"Welcome to the server!{menber.name}")

badword = re.compile(r"(?:\bfuck\b|\bshift\b|\bass\b|幹|靠)", re.IGNORECASE)

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content.lower()

    if badword.search(message.content):
        try:
            await message.delete()
        except Exception:
            pass
        await message.channel.send(f"{message.author.mention}, please avoid using inappropriate language.")
        return

    ch_helloword = ["你好", "您好", "嗨", "哈囉", "安安","早安","午安","晚安"]
    en_helloword = ["hello", "hi", "hey", "greetings", "sup", "yo","Good morning","Good afternoon","Good evening"]

    ch_replypool = ["你好啊！", "您好！", "哈囉！", "很高興見"]
    en_replypool = ["Hello!", "Hi there!", "Hey!", "Greetings!"]

    if any(w in content for w in ch_helloword):
        await message.channel.send(random.choice(ch_replypool))
    elif any(w in content for w in en_helloword):
        await message.channel.send(random.choice(en_replypool))
    
    await bot.process_commands(message)

@bot.command()
async def poll(ctx, *, question):
    embed = discord.Embed(title="Poll", description=question)
    poll_message = await ctx.send(embed=embed)
    await poll_message.add_reaction("👍")
    await poll_message.add_reaction("👎")

roleemoji = {
    "1️⃣":1419979651094413382,
    "2️⃣":1419980618736992256,
}

reaction_role_message_ids = set()

@bot.command()
async def roles(ctx):
    msg = await ctx.send(
        "React to this message to get a role:\n" 
        "1️⃣ for Role 1\n"
        "2️⃣ for Role 2"
    )
    reaction_role_message_ids.add(msg.id)
    for emoji in roleemoji.keys():
        await msg.add_reaction(emoji)

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id in reaction_role_message_ids:
        return
    if payload.user_id not in reaction_role_message_ids:
        return
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    try:
        member = await guild.fetch_member(payload.user_id)
    except Exception:
        return

    emoji = str(payload.emoji)
    role_id = roleemoji.get(emoji)
    if not role_id:
        return
    
    role = guild.get_role(role_id)
    if role:
        try:
            await member.add_roles(role, reason="Reaction role assigned")
            try:
                user = await bot.fetch_user(payload.user_id)
                await member.send(f"已經為{user.mention}賦予 **{role.name}**!!!")
            except Exception:
                pass
            print(f"已經為 {member} 賦予身分組 {role.name}")
        except Exception as e:
            print(f"無法為 {member} 賦予身分組 {role.name}: {e}")

@bot.event
async def on_raw_reaction_remove(payload):
    if payload.user_id == bot.user.id:
        return
    if payload.user_id not in reaction_role_message_ids:
        return
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    try:
        member = await guild.fetch_member(payload.user_id)
    except Exception:
        return

    emoji = str(payload.emoji)
    role_id = roleemoji.get(emoji)
    if not role_id:
        return
    
    role = guild.get_role(role_id)
    if role:
        try:
            await member.remove_roles(role, reason="Reaction role removed")
            try:
                user = await bot.fetch_user(payload.user_id)
                await member.send(f"已經為{user.mention}移除 **{role.name}**!!!")
            except Exception:
                pass
            print(f"已經為 {member} 移除身分組 {role.name}")
        except Exception as e:
            print(f"無法為 {member} 移除身分組 {role.name}: {e}")

bot.run(token)