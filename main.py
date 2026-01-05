import os
import logging
import asyncio
import socket
import discord
from datetime import datetime
from dotenv import load_dotenv
from discord.ext import commands, tasks
from mcstatus import JavaServer

logging.getLogger('asyncio').setLevel(logging.CRITICAL)
logging.getLogger('discord').setLevel(logging.CRITICAL)
load_dotenv()

SERVER_IP = os.getenv('SERVER_IP')
GUILD_ID = discord.Object(id=os.getenv('GUILD_ID'))
CHANNEL_ID = os.getenv('CHANNEL_ID')
TOKEN = os.getenv('TOKEN')

ABU_ABU = '\033[1;90m'
BIRU = '\033[1;34m'
RESET = '\033[1;0m'

class Client(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)
        self.status_msg = None

    async def setup_hook(self):
        self.update_status.start()
        waktu_format = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.tree.copy_global_to(guild=GUILD_ID)
        await self.tree.sync(guild=GUILD_ID)
        print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}async telah dilakukan{RESET}')

    @tasks.loop(seconds=20)
    async def update_status(self):
        waktu_format = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        success = False
        status = None

        for attempt in range(2):
            try:
                server = await asyncio.wait_for(JavaServer.async_lookup(SERVER_IP), timeout=5.0)
                status = await asyncio.wait_for(server.async_status(), timeout=5.0)
                success = True
            except:
                if attempt == 0:
                    await asyncio.sleep(2)
                continue

        if success and status :
            
            server = await asyncio.wait_for(JavaServer.async_lookup(SERVER_IP), timeout=5.0)
            status = await asyncio.wait_for(server.async_status(), timeout=5.0)
            channel = self.get_channel(int(CHANNEL_ID))

            print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}Server sedang Online!{RESET}')
            activity_text = f"🌄 {status.players.online}/{status.players.max} Players, KumiSmp is Online!"
            await self.change_presence(activity=discord.Game(name=activity_text))

            if channel:
                serverOnline = discord.Embed(
                    title="Status Server Minecraft 🎮",
                    color=discord.Color.blue()
                )                 
                serverOnline.add_field(name="IP Server", value=f"`{SERVER_IP}`", inline=False)
                serverOnline.add_field(name="Status", value="✅ Online", inline=True)
                serverOnline.add_field(name="Pemain", value=f"{status.players.online}/{status.players.max}", inline=True)
                serverOnline.add_field(name="Versi", value=status.version.name, inline=True)
                serverOnline.set_footer(text="Bot Status Minecraft")

                if self.status_msg is None:
                    async for message in channel.history(limit=3):
                        if message.author == self.user and len(message.embeds) > 0:
                            self.status_msg = message
                            break 

                    if self.status_msg is None:
                        self.status_msg = await channel.send(embed=serverOnline)
                    else :
                        await self.status_msg.edit(embed=serverOnline)

                else :
                    await self.status_msg.edit(embed=serverOnline)

        else :
            channel = self.get_channel(int(CHANNEL_ID))

            print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}Gagal terhubung ke `{SERVER_IP}`. Server mungkin sedang offline.{RESET}')

            await self.change_presence(
                activity=discord.Game(name="❌ KumiSmp is Offline"), 
                status=discord.Status.dnd
            )

            ServerOffline = discord.Embed(
                title="❌ Status Server Minecraft",
                description=f"Gagal terhubung ke `{SERVER_IP}`. Server mungkin sedang offline.",
                color=discord.Color.red()
            )

            if self.status_msg is None:
                async for message in channel.history(limit=3):
                    if message.author == self.user and len(message.embeds) > 0:
                        self.status_msg = message
                        break 

                if self.status_msg is None:
                    self.status_msg = await channel.send(embed=ServerOffline)
                else :
                    await self.status_msg.edit(embed=ServerOffline)

            else :
                await self.status_msg.edit(embed=ServerOffline)

    @update_status.before_loop
    async def before_update_status(self):
            await self.wait_until_ready()

    async def on_ready(self):
        waktu_format = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}Logged on as {self.user}!{RESET}')
        print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}Memantau server: {SERVER_IP}{RESET}')

client = Client()

@client.tree.command(name="hello", description="say hello", guild=GUILD_ID)
async def sayHello(interaction: discord.Interaction):
    await interaction.response.send_message(f'Hey there!')

@client.tree.command(name='status', description='see server status', guild=GUILD_ID)
async def statusServer(interaction : discord.Interaction):
    await interaction.response.defer()

    try:
        server = JavaServer.lookup(SERVER_IP)
        status = await server.async_status()

        embed = discord.Embed(
            title="Status Server Minecraft 🎮",
            color=discord.Color.blue()
        )
        embed.add_field(name="", value="", inline=False)
        embed.add_field(name="IP Server", value=f"`{SERVER_IP}`", inline=False)
        embed.add_field(name="Status", value="✅ Online", inline=True)
        embed.add_field(name="Pemain", value=f"{status.players.online}/{status.players.max}", inline=True)
        embed.add_field(name="Versi", value=status.version.name, inline=True)
        embed.add_field(name="", value="", inline=False)
        embed.set_footer(text="Bot Status Minecraft")
        
        await interaction.followup.send(embed=embed)

    except Exception as e:
        waktu_format = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f'{ABU_ABU}{waktu_format}{ABU_ABU} {BIRU}INFO{BIRU} {RESET}Gagal terhubung ke `{SERVER_IP}`. Server mungkin sedang offline. {e}{RESET}')

        embed = discord.Embed(
            title="❌ Status Server Minecraft",
            description=f"Gagal terhubung ke `{SERVER_IP}`. Server mungkin sedang offline.",
            color=discord.Color.red()
        )
        await interaction.followup.send(embed=embed)

client.run(TOKEN)