
#---------------------index-nil github MIT license---------------------#
#-----------------------------Version 0.0.1----------------------------#



import discord
from PyCharacterAI import get_client, exceptions
from os import environ
import re
import traceback
from asyncio import sleep

DISCORD_BOT_TOKEN = environ["DISCORD_BOT_TOKEN"]

if DISCORD_BOT_TOKEN == None:
    print("'DISCORD_BOT_TOKEN' not found in env!")
    quit(-1)

CAI_TOKEN = environ["CAI_TOKEN"]

if CAI_TOKEN == None:
    print("'CAI_TOKEN' not found in env!")
    quit(-2)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

VERSION = "0.0.1"

#Variables declaration


Started_Chat = False
Current_Char_Players = []
Answered_Players = []
Players_Names = []

Wait_Link = False


RolePlay_Started = False
Wait_player = None

Current_ID = None

input_message = ""

def split_text(text, limit):
        chunks = []
        while len(text) > limit:
            cut = text.rfind("\n", 0, limit)
            if cut <= 0:
                cut = text.rfind(" ", 0, limit)
            if cut <= 0:
                cut = limit
            chunks.append(text[:cut])
            text = text[cut:].lstrip()
        if text:
            chunks.append(text)
        return chunks

class Bot(discord.Client):




    async def send_long_message(self, channel, pings, text, max_length=2000):
        header = f"{pings}\n" if pings else ""
        chunks = split_text(text, max_length - len(header))
        allowed = discord.AllowedMentions(
            everyone=False,
            roles=False,
            users=list(Current_Char_Players),
        )
        for i, chunk in enumerate(chunks):
            await channel.send(
                header + chunk if i == 0 else chunk,
                allowed_mentions=allowed,
            )

    def __init__(self):
        super().__init__(intents=intents)
        self.cai = None
        self.chat_id = None
 
    async def setup_hook(self):

        self.cai = await get_client(token=CAI_TOKEN)

 
    async def on_ready(self):
        print(f"Bot started as {self.user}")
 
    async def on_message(self, message: discord.Message):
        
        if message.author.id == self.user.id:
            return


        global Started_Chat
        global Current_Char_Players
        global Wait_Link
        global Current_ID
        global Answered_Players

        global RolePlay_Started
        global Wait_player
        global input_message

        is_host = Started_Chat and message.author == Current_Char_Players[0]

        if message.content.lower().strip() == "c.ai>stop" and any(message.author == n for n in Current_Char_Players):
            RolePlay_Started = False
            Started_Chat = False
            Current_Char_Players.clear()
            Wait_Link = False
            Answered_Players.clear()
            Players_Names.clear()
            Wait_player = None
            input_message=""
            Current_ID = None
            self.chat_id = None

            await message.channel.send("Chat Ended")
            return

        
        if  message.content.lower().strip() == "c.ai>ver":
            await message.channel.send(f"CharacterAI bot | **Version: *{VERSION}*** | By index-nil (github)")

        if  message.content.lower().strip() == "c.ai>help":
            await message.channel.send("[⎼⎼⎼⎼⎼⎼⎼⎼⎼| CharacterAI bot |⎼⎼⎼⎼⎼⎼⎼⎼⎼]\n"
                                       "[Commands]\n"
                                       "c.ai>start - Start bot\n"
                                       "c.ai>stop  - End game\n"
                                       "c.ai>join>@PlayerName - Add user to game\n"
                                       "c.ai>setlink>https:/YourCharacterLinkHere/ - Set character link\n"
                                       "c.ai>go> - Start game with link\n"
                                       "c.ai>ver - Show bot version\n"
                                       "c.ai>del - delete player from roleplay (only not in roleplay)"
                                       "ans>(Text) - Reply to character ai (Only in Roleplay)"
                                       )
        
        if RolePlay_Started != True:
            if message.content.lower().strip() == "c.ai>go":
                if not is_host:
                    return
                if Current_ID is None:
                    await message.channel.send("Set the link first: c.ai>setlink>/YourCharacterLinkHere/")
                    return
                if Wait_player is not None:
                    await message.channel.send(f"{Wait_player.mention} still has to enter a name")
                    return
                try:
                    chat, greeting = await self.cai.chat.create_chat(Current_ID)
                except Exception as e:
                    print(e)
                    await message.channel.send("c.ai error, check the link and send c.ai>go again")
                    return
                self.chat_id = chat.chat_id
                RolePlay_Started = True
                await message.channel.send(greeting.get_primary_candidate().text[:2000])
                return
                
            if Wait_player != None and message.author == Wait_player and message.content.startswith("Name:"):
                Players_Names.append(message.content.removeprefix("Name:").strip())
                await message.channel.send(f"{Wait_player.mention} is {Players_Names[-1]}")
                Wait_player = None
                return 


                


            if message.content.lower().strip().startswith("c.ai>setlink>"):
                if not is_host: return

                if Wait_Link == False:
                    await message.channel.send("ID already set!")
                    return
                
                link = message.content.strip().removeprefix("c.ai>setlink>").strip()
                match = re.match(r"https?://(?:www\.)?character\.ai/chat/([\w-]+)", link)

                if not match:
                    await message.channel.send("Only character.ai/chat links are allowed.")
                    return
                Current_ID = match.group(1)
                Wait_Link = False

                await message.channel.send("ID set!")
                return

            if message.content.lower().strip().startswith("c.ai>join>"):

                if not is_host:
                    await message.channel.send("Only the host can add players.")
                    return

                if Wait_player is not None:
                    await message.channel.send(f"{Wait_player.mention} still has to enter a name")
                    return

                
                member = next((m for m in message.mentions if m.id != self.user.id), None)
                shown = member.display_name if member else ""

                
                if member is None:
                    shown = message.content.strip()[len("c.ai>join>"):].strip().lstrip("@")
                    member = message.guild.get_member_named(shown) if message.guild else None

                if member is None:
                    await message.channel.send(f"{shown or 'User'} does not exist")
                    return

                if member.id == self.user.id:
                    await message.channel.send("I can't be a player")
                    return

                if member in Current_Char_Players:
                    await message.channel.send(f"{member.display_name} already joined")
                    return

                Current_Char_Players.append(member)

                if member.bot:
                    
                    Players_Names.append(member.display_name)
                    await message.channel.send(f"{member.display_name} added (bot)")
                    return

                Wait_player = member
                await message.channel.send(f"{member.display_name} added!")
                await message.channel.send(f"{member.mention} Enter your character name in format 'Name: (Your_Character_Name)'")
                return
            
            if message.content.lower().strip().startswith("c.ai>del>"):

                if not is_host:
                    await message.channel.send("Only the host can delete players.")
                    return



                member = next((m for m in message.mentions if m.id != self.user.id), None)
                shown = member.display_name if member else ""

                if member is None:
                    shown = message.content.strip()[len("c.ai>del>"):].strip().lstrip("@")
                    member = message.guild.get_member_named(shown) if message.guild else None

                if member is None:
                    await message.channel.send(f"{shown or 'User'} does not exist")
                    return

                if member not in Current_Char_Players:
                    await message.channel.send(f"{member.display_name} not in players list.")
                    return

                if member == Current_Char_Players[0]:
                    await message.channel.send("The host can't be deleted. Use c.ai>stop to end the game.")
                    return

                
                idx = Current_Char_Players.index(member)
                Current_Char_Players.pop(idx)

                if Wait_player == member:
                    Wait_player = None
                else:
                    Players_Names.pop(idx)

                if member in Answered_Players:
                    Answered_Players.remove(member)


                await message.channel.send(f"{member.display_name} deleted!")
                return


        if message.content.lower().strip() == "c.ai>start":

            if Started_Chat == True:
                await message.channel.send("The chat has already started.")
                return

            Started_Chat = True

                    

            Current_Char_Players.append(message.author)
            await message.channel.send(f"{message.author} Enter your character name in format 'Name: (Your_Character_Name)'")

            Wait_player = message.author
            Wait_Link = True
            

            await message.channel.send("To add player enter: c.ai>join>@(UserName)")
            return

        


        
        if message.content.startswith("ans>") and RolePlay_Started and message.author in Current_Char_Players:
            if message.author in Answered_Players:
                print(f"{message.author} already answered.")
                return
            Answered_Players.append(message.author)
            name = Players_Names[Current_Char_Players.index(message.author)]
            input_message += f"({name}: {message.content.removeprefix('ans>').strip()})"

            waiting = ", ".join(m.display_name for m in Current_Char_Players if m not in Answered_Players)

            if len(Answered_Players) != len(Current_Char_Players):
                await message.channel.send(f"{message.author.mention} is answered! Waiting: {waiting} .")
                return

            if set(Answered_Players) == set(Current_Char_Players):
                print(f"Input text: {input_message}")
                async with message.channel.typing():
                    for attempt in range(3):
                        try:
                            answer = await self.cai.chat.send_message(Current_ID, self.chat_id, input_message)
                            break
                        except exceptions.WebsocketError:
                            print(f"WebSocket closed, attempt {attempt + 1}/3")
                            if attempt == 1:
                                # если простой повтор не помог, создаём клиент заново
                                try:
                                    self.cai = await get_client(token=CAI_TOKEN)
                                except Exception:
                                    traceback.print_exc()
                            await sleep(1)
                        except Exception as e:
                            print(f"ERROR TYPE: {type(e).__name__}, repr: {e!r}")
                            traceback.print_exc()
                            break

                if answer is None:
                    input_message = ""
                    Answered_Players.clear()
                    await message.channel.send("c.ai error, send your ans> again")
                    return

                text = answer.get_primary_candidate().text
                pings = " ".join(m.mention for m in Current_Char_Players)
                await self.send_long_message(message.channel, pings, text)
                input_message = ""
                Answered_Players.clear()

                






Bot().run(DISCORD_BOT_TOKEN)
