import os, random, time, threading
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ChatAction
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, ChatMemberHandler
TOKEN1=os.getenv("TOKEN1"); TOKEN2=os.getenv("TOKEN2"); TOKEN3=os.getenv("TOKEN3")
ADMIN=7088023034
SUPPORT="https://t.me/+9pacVks3-1djZWE1"
CHAT_ON=False; GROUP_ID=None; MOOD="masti"
USERS=set(); GROUPS=set(); BLOCKED=set()

# Har bot ka alag pic/cap
SET={"Tikku":{"pic":None,"cap":"Hey {name}, welcome! Me Tikku hu"},"Susu":{"pic":None,"cap":"Hi {name}, welcome! Me Susu hu"},"Richu":{"pic":None,"cap":"Hello {name}, welcome! Me Richu hu"}}

START=["kal","aaj","parso","kal raat","subah","shaam ko","abhi abhi","thodi der pehle","pichle hafte","ravivar ko"]
PLACE=["bazar me","school me","raste me","ghar pe","chhat pe","dukan pe","ground me","station pe","dost ke ghar","online me"]
EVENT=["bahut bheed thi","sir ne daant diya","phone gir gaya","paise khatam ho gaye","bahut maza aaya","neend aa gayi","ladai ho gayi","bahut hasa","mood kharab ho gaya","ek nayi cheez dekhi","light chali gayi","baarish shuru ho gayi"]
END=["tu hota to acha hota","tu tha kyu nahi","ye tujhe batana hi tha","me to shocked ho gaya","aage kya hua pata hai","tu sunega to hasega","ab me kya karu","tu bata kya karu","ispe baad me baat karenge","me to soch bhi nahi pa raha"]
REPLY_PAIRS=[("bhai kal exam hai, kuch pada hai?","kuch nahi pada, tu hi bata dega"),("bhai paise dhar dega?","mere paas bhi nahi hai yaar"),("kal kaha tha tu?","ghar pe hi tha"),("chalo kal kahi chalte hai?","haa chalo, kaha chalega"),("mummy ne aaj daanta","kyu, kya kiya tune"),("aaj bahut bore ho raha hai","haa yaar same haal hai")]
MOOD_LINES={"fight":["tu pagal hai","tu zyada mat bol","teri wajah se hua ye","me kyu manu teri baat"],"love":["tu bahut acha hai yaar","tujhe miss kar raha tha","tu hi mera best friend hai"],"masti":["bhai tu bahut funny hai","hasa diya tune","ye to mast tha"]}

ALL_TOPICS=[]
for s in START:
 for p in PLACE:
  for e in EVENT:
   for en in END: ALL_TOPICS.append(f"{s} {p} {e}, {en}")
random.shuffle(ALL_TOPICS); USED_IDX=0

def main_kb(bot_username):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Add Me Babu", url=f"https://t.me/{bot_username}")],
        [InlineKeyboardButton("Owner", url="https://t.me/ownersween"), InlineKeyboardButton("Support", url=SUPPORT)],
        [InlineKeyboardButton("Friends", callback_data="friends")]
    ])

def start(u,c):
    USERS.add(u.effective_user.id)
    # Tumhe DM me batayega
    try: c.bot.send_message(ADMIN, f"Naya user ne start kiya: {u.effective_user.first_name} (@{u.effective_user.username}) ID: {u.effective_user.id}")
    except: pass
    u.message.reply_text("Hi, me Tikku Susu Richu ka dost hu. Group me add karke /chaton likho.", reply_markup=main_kb(c.bot.username))

def status(u,c):
    if u.effective_user.id!=ADMIN: return
    u.message.reply_text(f"STATUS\nUsers: {len(USERS)}\nGroups: {len(GROUPS)}\nBlocked: {len(BLOCKED)}\nChat: {'ON' if CHAT_ON else 'OFF'}\nMood: {MOOD}")

def broadcast(u,c):
    if u.effective_user.id!=ADMIN: return
    if not u.message.reply_to_message: u.message.reply_text("Kisi msg ko reply karke /broadcast likho"); return
    msg=u.message.reply_to_message
    count=0
    for uid in list(USERS):
        for bot in [c.bot]: # 3 bot se bhejna ho to loop yaha
            try: bot.forward_message(uid, msg.chat_id, msg.message_id); count+=1
            except: pass
    u.message.reply_text(f"Broadcast done: {count} users ko gaya")

def setpic(u,c):
    if u.effective_user.id!=ADMIN: return
    if not u.message.reply_to_message or not u.message.reply_to_message.photo: u.message.reply_text("Photo ko reply karke /setpic likho"); return
    # Jis bot ko likha usi ka pic change hoga
    name=c.bot.first_name
    if name not in SET: name="Tikku"
    SET[name]["pic"]=u.message.reply_to_message.photo[-1].file_id
    u.message.reply_text(f"{name} ka welcome pic set ho gaya")

def setcap(u,c):
    if u.effective_user.id!=ADMIN: return
    if not c.args: u.message.reply_text("Likho: /setcap Welcome {name}"); return
    name=c.bot.first_name
    if name not in SET: name="Tikku"
    SET[name]["cap"]=" ".join(c.args)
    u.message.reply_text(f"{name} ka cap set: {SET[name]['cap']}")

def set_mood(u,c):
    global MOOD
    if not c.args: return
    MOOD=c.args[0].lower()
    u.message.reply_text(f"Mood set: {MOOD} - /fight /love /masti")

def friends_btn(u,c):
    q=u.callback_query; q.answer()
    q.edit_message_text("Friends:\n@ItikkuBot - Tikku\n@IsusuuBot - Susu\n@IrichuBot - Richu\nSupport: "+SUPPORT)
def welcome(u,c):
    GROUPS.add(u.message.chat_id)
    try: c.bot.send_message(ADMIN, f"Bot ko group me add kiya: {u.message.chat.title} by {u.effective_user.first_name}")
    except: pass
    for m in u.message.new_chat_members:
        if m.id==c.bot.id: continue
        name=c.bot.first_name
        if name not in SET: name="Tikku"
        cap=SET[name]["cap"].replace("{name}", m.first_name)
        if SET[name]["pic"]: c.bot.send_photo(u.message.chat_id, SET[name]["pic"], caption=cap, reply_markup=main_kb(c.bot.username))
        else: u.message.reply_text(cap, reply_markup=main_kb(c.bot.username))

def chat_loop(bots):
    global CHAT_ON, USED_IDX
    last=""
    while True:
        if CHAT_ON and GROUP_ID:
            try:
                # Typing dikhayega - asli lagega
                bots[list(bots.keys())[0]].send_chat_action(GROUP_ID, ChatAction.TYPING)
                time.sleep(2)
            except: pass
            if random.random()<0.4:
                q,a=random.choice(REPLY_PAIRS)
                n1=random.choice(list(bots.keys())); n2=random.choice([n for n in bots.keys() if n!=n1])
                try: bots[n1].send_message(GROUP_ID, q); time.sleep(4); bots[n2].send_message(GROUP_ID, a)
                except: pass
            elif MOOD in MOOD_LINES and random.random()<0.2:
                name=random.choice(list(bots.keys()))
                try: bots[name].send_message(GROUP_ID, random.choice(MOOD_LINES[MOOD]))
                except: pass
            else:
                name=random.choice([n for n in bots.keys() if n!=last]); last=name
                if USED_IDX>=len(ALL_TOPICS): USED_IDX=0; random.shuffle(ALL_TOPICS)
                topic=ALL_TOPICS[USED_IDX]; USED_IDX+=1
                try: bots[name].send_message(GROUP_ID, topic)
                except: pass
            time.sleep(random.randint(12, 25))
        else: time.sleep(2)

def chaton(u,c):
    global CHAT_ON, GROUP_ID
    try:
        m = c.bot.get_chat_member(u.message.chat_id, u.effective_user.id)
        if m.status not in ["creator", "administrator"]:
            u.message.reply_text("Sirf group Admin /chaton kar sakta hai")
            return
    except: pass
    GROUP_ID=u.message.chat_id; GROUPS.add(GROUP_ID); CHAT_ON=True
    u.message.reply_text("Fake Chat ON")
def chatoff(u,c):
    global CHAT_ON
    try:
        m = c.bot.get_chat_member(u.message.chat_id, u.effective_user.id)
        if m.status not in ["creator", "administrator"]:
            u.message.reply_text("Sirf group Admin /chatoff kar sakta hai")
            return
    except: pass
    CHAT_ON=False; u.message.reply_text("Fake Chat OFF")

def modes_cmd(u,c):
    u.message.reply_text("Modes:\n/fight - Ladai mode\n/love - Pyar mode\n/masti - Masti mode\n/modes - Ye list")
def set_fight(u,c):
    global MOOD; MOOD="fight"; u.message.reply_text("Mood set: fight 😡")
def set_love(u,c):
    global MOOD; MOOD="love"; u.message.reply_text("Mood set: love ❤️")
def set_masti(u,c):
    global MOOD; MOOD="masti"; u.message.reply_text("Mood set: masti 😂")

def real_reply(u,c):
    if not CHAT_ON: return
    if u.message.from_user.is_bot: return
    # Agar koi asli banda group me bole to bot usko jawab dega
    t=u.message.text.lower()
    if "hi" in t or "hello" in t or "kaisa" in t:
        try: c.bot.send_chat_action(u.message.chat_id, ChatAction.TYPING); time.sleep(2)
        except: pass
        u.message.reply_text(random.choice(["haa bol bhai, kya haal hai?", "are tu aa gaya, kaha tha?", "bol bol, kya chal raha hai?"]))
if True:
    up1 = Updater(TOKEN1, use_context=True)
    up2 = Updater(TOKEN2, use_context=True)
    up3 = Updater(TOKEN3, use_context=True)
    bots = {"Tikku": up1.bot, "Susu": up2.bot, "Richu": up3.bot}
up1.dispatcher.add_handler(CommandHandler("modes", modes_cmd))
up2.dispatcher.add_handler(CommandHandler("modes", modes_cmd))
up3.dispatcher.add_handler(CommandHandler("modes", modes_cmd))
up1.dispatcher.add_handler(CommandHandler("fight", set_fight))
up2.dispatcher.add_handler(CommandHandler("fight", set_fight))
up3.dispatcher.add_handler(CommandHandler("fight", set_fight))
up1.dispatcher.add_handler(CommandHandler("love", set_love))
up2.dispatcher.add_handler(CommandHandler("love", set_love))
up3.dispatcher.add_handler(CommandHandler("love", set_love))
up1.dispatcher.add_handler(CommandHandler("masti", set_masti))
up2.dispatcher.add_handler(CommandHandler("masti", set_masti))
up3.dispatcher.add_handler(CommandHandler("masti", set_masti))
up1.dispatcher.add_handler(CommandHandler("chaton", chaton))
up2.dispatcher.add_handler(CommandHandler("chaton", chaton))
up3.dispatcher.add_handler(CommandHandler("chaton", chaton))
up1.dispatcher.add_handler(CommandHandler("chatoff", chatoff))
up2.dispatcher.add_handler(CommandHandler("chatoff", chatoff))
up3.dispatcher.add_handler(CommandHandler("chatoff", chatoff))
up1.dispatcher.add_handler(CommandHandler("status", status))
up2.dispatcher.add_handler(CommandHandler("status", status))
up3.dispatcher.add_handler(CommandHandler("status", status))
up1.dispatcher.add_handler(CommandHandler("setpic", setpic))
up2.dispatcher.add_handler(CommandHandler("setpic", setpic))
up3.dispatcher.add_handler(CommandHandler("setpic", setpic))
up1.dispatcher.add_handler(CommandHandler("setcap", setcap))
up2.dispatcher.add_handler(CommandHandler("setcap", setcap))
up3.dispatcher.add_handler(CommandHandler("setcap", setcap))
threading.Thread(target=chat_loop, args=(bots,), daemon=True).start()
up1.start_polling()
up2.start_polling()
up3.start_polling()
print("FULL BOT RUNNING")
up1.idle()
