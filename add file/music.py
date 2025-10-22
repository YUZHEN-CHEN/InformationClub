import asyncio
import discord
from discord.ext import commands
import yt_dlp
import os
from dotenv import load_dotenv

load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
FFMPEG_PATH = os.path.join(os.path.dirname(__file__), "ffmpeg.exe")

if not DISCORD_TOKEN:
    print("Error: DISCORD_TOKEN is not set in environment variables.")
    exit()
else:
    print("DISCORD_TOKEN loaded successfully.")


if not os.path.exists(FFMPEG_PATH):
    print(f"Error: FFMPEG executable not found at {FFMPEG_PATH}. Please ensure ffmpeg is installed and the path is correct.")

intents = discord.Intents.default()
intents.voice_states = True
intents.message_content = True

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
        self.url = data.get('webpage_url')

    @classmethod
    async def from_url(cls, url, *, loop=None, stream=False):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(
            None, lambda: ytdl.extract_info(url, download=not stream)
        )

        if data is None:
            raise yt_dlp.DownloadError('Could not extract info')

        if 'entries' in data:
            # take first item from a playlist
            data = data['entries'][0]

        filename = data['url'] if stream else ytdl.prepare_filename(data)

        ffmpeg_opts = {
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
            'options': '-vn'
        }

        source = discord.FFmpegPCMAudio(filename, executable=FFMPEG_PATH, **ffmpeg_opts)

        return cls(source, data=data)
    
@bot.command()
async def play(ctx, *, url):
    if not os.path.exists(FFMPEG_PATH):
        await ctx.send(f"Error: FFMPEG executable not found at {FFMPEG_PATH}. Please ensure ffmpeg is installed and the path is correct.")
        return
    # If author is not in a voice channel, try to use bot's current voice connection if available
    if not ctx.author.voice:
        # If bot is already connected in this guild, allow using that connection
        if ctx.voice_client and ctx.voice_client.is_connected():
            target_channel = ctx.voice_client.channel
            await ctx.send(f"You are not connected to a voice channel — using the bot's current channel: {target_channel.name}.")
        else:
            await ctx.send("You are not connected to a voice channel. Join a voice channel first or invite the bot into one.")
            return
    else:
        target_channel = ctx.author.voice.channel
    voice_client = ctx.voice_client

    try:
        # Ensure bot has permission to connect and speak in the target channel
        permissions = target_channel.permissions_for(ctx.guild.me)
        if not permissions.connect:
            await ctx.send("I don't have permission to connect to the voice channel.")
            return
        if not permissions.speak:
            await ctx.send("I don't have permission to speak in the voice channel.")
            return

        if voice_client is None:
            await ctx.send(f"Connecting to {target_channel.name}...")
            voice_client = await target_channel.connect(timeout=60)
        elif voice_client.channel != target_channel:
            await ctx.send(f"Moving to {target_channel.name}...")
            await voice_client.move_to(target_channel)
    
    except discord.errors.ClientException as e:
        await ctx.send(f"Error connecting to voice channel: {e}")
        return
    
    except asyncio.TimeoutError:
        await ctx.send("Connection to voice channel timed out.")
        return
    except Exception as e:
        await ctx.send(f"An unexpected error occurred: {e}")
        print(f"Unexpected error:請檢查防火牆與權限 {e}")
        print(f"Unexpected error: {e}")
        return
    
    
    
    try:
        await ctx.send(f"Loading your song...'{url}'")
        player = await YTDLSource.from_url(url, loop=bot.loop, stream=True)
        voice_client.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
        await ctx.send(f'Now playing: {player.title}')
    except yt_dlp.DownloadError as e:
        await ctx.send(f"Error downloading the video: {e}")
        if voice_client:
            await voice_client.disconnect()
    except Exception as e:
        await ctx.send(f"檢查FFmpeg'{e}'")
        print(f"Unexpected error during playback: {e}")
        if voice_client:
            await voice_client.disconnect()
    

@bot.command(name='stop',aliases=['s'])
async def stop(ctx):
    voice_client = ctx.voice_client
    if voice_client and voice_client.is_playing():
       ctx.voice_client.stop()
       await ctx.send("Playback stopped.")
    elif ctx.voice_client:
        await ctx.send("Not playing any music right now...")
    else:
        await ctx.send("I'm not connected to a voice channel.")

@bot.command(name='leave',aliases=['l','dc'])
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("Disconnected from the voice channel.")
    else:
        await ctx.send("I'm not connected to a voice channel.")

if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)

   
        
    
    
        

