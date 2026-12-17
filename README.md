# Character.ai Discord Bot v0.0.1

*Character AI Bot is a **Discord bot** that lets you roleplay with [Character AI](https://character.ai/)  characters, solo or together with a group.*


## Requirements

***Python >=3.8***

***PyCharacterAI 2.2.50***

***discord.py***

 

## How to start

You need Discord bot token and Character AI token

<blockquote>How to get CharacterAI token
<ol>
<li>Open the Character AI website in your browser</li>
<li>Open any bot</li>
<li>Open the developer tools F12 and go to the Network tab.</li>
<li>Look for the neo.character.ai</li>
<li>Open the body and copy the Authorization token.</li></ol> 
</blockquote>

![](HowToGetC.AItoken.png)


```bash
source venv/bin/activate
export CAI_TOKEN="YourCharacterAITokenHere(Remove 'Token' word at the start)"
export DISCORD_BOT_TOKEN="YourDiscordBotTokenHere"
python3 main.py
```


## How to use

<p>Enter:</p>
<ol>
<li>"c.ai>start" to begin</li>
<li>"Name: (YourCharacterName)" to set your character name</li>
<li>"c.ai>join>@(Username)" to add friend or friends (Optional)</li>
<li>"c.ai>setlink>(chatlink)" to set character</li>
<li>"c.ai>go" to begin chat</li>
</ol>
<p>In Roleplay:</p>

Enter `ans>(Text)` to reply to character ai

## Commands

c.ai>start - Start bot <br>
c.ai>stop  - End game<br>
c.ai>join>@PlayerName - Add user to game<br>
c.ai>setlink>https:/YourCharacterLinkHere/ - Set character link<br>
c.ai>go> - Start game with link<br>
c.ai>ver - Show bot version<br>
ans>(Text) - Reply to character ai (Only in Roleplay)<br>
c.ai>del - delete player from roleplay (only not in roleplay)<br>             
***This project is not an official Character.AI product.***
