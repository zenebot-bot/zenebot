import disnake
from disnake.ext import commands
import re
import asyncio
import os

class HatterSzalasBot(commands.Bot):
    def __init__(self):
        intents = disnake.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        super().__init__(command_prefix="!", intents=intents)

bot = HatterSzalasBot()

# ================= BEÁLLÍTÁSOK =================
CELESZKOBA_ID = 1516031323628900533  

ZENE_LINKEK = [
    "https://drive.google.com/file/d/1B7eLpwyl8FdhL7Vm_Z40H3z8m6XTuQTH/view?usp=sharing",
    "https://drive.google.com/file/d/1GCUQVR5-GP69vT4wf3zzmlau9izjC08j/view?usp=sharing",
    "https://drive.google.com/file/d/1IldGb5_6Qwj1IsBgOTJNhHwl1ywCZ9bz/view?usp=sharing",
    "https://drive.google.com/file/d/1M3bf4a8Ain1Og5sKgUkNwc0PPFc3tplY/view?usp=sharing",
    "https://drive.google.com/file/d/1RIw1942n-l7hFMZu-yvfkoezvG1aAr7O/view?usp=sharing",
    "https://drive.google.com/file/d/1TMKx5wY_g7iQehR9KMXcd1FVZbKdGIh5/view?usp=sharing",
    "https://drive.google.com/file/d/1apt5xrlIY0i_6aJreUnzoqyoyaVxULyD/view?usp=sharing",
    "https://drive.google.com/file/d/1bATBzod6ZlyZxFKItP2q0KvaNykBJmJt/view?usp=sharing",
    "https://drive.google.com/file/d/1ctgl2Q7axzUOxDExx4aPlHvF6WWaoJeA/view?usp=sharing",
    "https://drive.google.com/file/d/1nC390Sk611sBVaPAJmjA5rldLUmhNzSA/view?usp=sharing",
    "https://drive.google.com/file/d/1pzTbrg6k7sVTAdQAKW9PV38fomh42Y8r/view?usp=sharing",
    "https://drive.google.com/file/d/1rF95H2cVsVnMEiVYrOwTYMB1p2GxzLyP/view?usp=sharing",
    "https://drive.google.com/file/d/1zsR5-fkVwhCPW3223Gy2TrWXbnSjpil8/view?usp=sharing",
    "https://drive.google.com/file/d/IDE_JÖN_A_MÁSODIK_HOSSZÚ_KÓD/view?usp=sharing"
]


# ===============================================

aktualis_sor = []
lejatszas_folyamatban = False

def link_atalakito(drive_url):
    match = re.search(r'/d/([^/]+)', drive_url)
    if match:
        file_id = match.group(1)
        return f"https://docs.google.com/uc?export=download&id={file_id}"
    return drive_url

def kovetkezo_zene_lejatszasa(error):
    global aktualis_sor, lejatszas_folyamatban
    if error:
        print(f"Hiba a lejátszás során: {error}")

    vc = None
    for guild in bot.guilds:
        if guild.voice_client:
            vc = guild.voice_client
            break

    if vc and vc.is_connected():
        if len(aktualis_sor) > 0:
            kovetkezo_sima_link = aktualis_sor.pop(0)
            kovetkezo_direct_link = link_atalakito(kovetkezo_sima_link)
            
            options = "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"
            try:
                vc.play(disnake.FFmpegPCMAudio(kovetkezo_direct_link, options=options), after=kovetkezo_zene_lejatszasa)
            except Exception as e:
                print(f"Lejátszási hiba: {e}")
                kovetkezo_zene_lejatszasa(None)
        else:
            lejatszas_folyamatban = False
    else:
        lejatszas_folyamatban = False

async def csatlakozas_es_inditas(channel):
    global aktualis_sor, lejatszas_folyamatban
    vc = disnake.utils.get(bot.voice_clients, guild=channel.guild)
    if not vc:
        try:
            # self_deaf=True segít elkerülni a hálózati tiltásokat
            vc = await channel.connect(timeout=20.0, reconnect=True, self_deaf=True)
        except Exception as e:
            print(f"Csatlakozási hiba: {e}")
            return
            
    await asyncio.sleep(2)
    if vc and vc.is_connected() and not lejatszas_folyamatban and len(aktualis_sor) > 0:
        lejatszas_folyamatban = True
        elso_direct_link = link_atalakito(aktualis_sor.pop(0))
        options = "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"
        vc.play(disnake.FFmpegPCMAudio(elso_direct_link, options=options), after=kovetkezo_zene_lejatszasa)

@bot.event
async def on_ready():
    print(f"Bot sikeresen elindult! Név: {bot.user.name}")

@bot.event
async def on_voice_state_update(member: disnake.Member, before: disnake.VoiceState, after: disnake.VoiceState):
    global aktualis_sor, lejatszas_folyamatban
    if member.id == bot.user.id: return

    if before.channel and before.channel.id == CELESZKOBA_ID:
        vc = disnake.utils.get(bot.voice_clients, guild=member.guild)
        if vc and len([m for m in before.channel.members if not m.bot]) == 0:
            aktualis_sor.clear()
            lejatszas_folyamatban = False
            bot.loop.create_task(vc.disconnect(force=True))

    if after.channel and after.channel.id == CELESZKOBA_ID:
        if not before.channel or before.channel.id != CELESZKOBA_ID:
            aktualis_sor = ZENE_LINKEK.copy()
            bot.loop.create_task(csatlakozas_es_inditas(after.channel))

# Itt olvassa ki a tokent a Render.com beállításokból
bot.run(os.environ.get('DISCORD_TOKEN'))