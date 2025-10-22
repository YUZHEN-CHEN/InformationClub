import asyncio
import discord
from discord.ext import commands
import yt_dlp
import os
from dotenv import load_dotenv

load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
FFMPEG_PATH = "add file/ffmpeg.exe"

if not DISCORD_TOKEN:
    print("Error: DISCORD_TOKEN is not set in environment variables.")
    exit()
else:
    print("DISCORD_TOKEN loaded successfully.")

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

yt_dlp.utils.BUG_REPORT_URL = None 
ytdl_format_options = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0'
}

ytdl = yt_dlp.YoutubeDL(ytdl_format_options)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get('title')
        self.url = data.get('url')
    
    @classmethod
    async def from_url(cls, url, *, loop=None, stream=False):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=not stream))

        if 'entries' in data:
            data = data['entries'][0]

        filename = data['url'] if stream else ytdl.prepare_filename(data)
        return cls(discord.FFmpegPCMAudio(filename, executable="ffmpeg.exe"),data=data)

    @bot.event
    async def on_ready():
      print(f'We have logged in as {bot.user.name}')

    @bot.command()     
    async def play(ctx, *, url):
        if not ctx.author.voice:
            await ctx.send("You are not connected to a voice channel.")
            return
        
        if ctx.voice_client:
            await ctx.voice_client.disconnect()

        try:
            channel = ctx.author.voice.channel
            voice_client = await channel.connect()
        except discord.errors.ClientException:
            voice_client = ctx.voice_client
        
        try:
            player = await YTDLSource.from_url(url, loop=bot.loop, stream=True)
            voice_client.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
            await ctx.send(f'Now playing: {player.title}')
        except Exception as e:
            await ctx.send(f'An error occurred: {str(e)}')
            print(f'Error: {str(e)}')

bot.run(DISCORD_TOKEN)