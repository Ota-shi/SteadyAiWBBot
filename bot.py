import os, random, time, threading, datetime, itertools
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ChatAction
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters

# ====== RAILWAY ENV - SIRF TOKEN1, TOKEN2... ======
def get_token(n):
    return os.getenv(f"TOKEN{n}") or ""

TOKENS=[t for t in [get_token(i) for i in range(1,8)] if t]
print(f"Loaded {len(TOKENS)} bots from TOKEN1-TOKEN7...")
if not TOKENS:
    print("ERROR: Railway me TOKEN1, TOKEN2... dalna bhool gaye!")

NAMES={0:"Tikku",1:"Susu",2:"Richu",3:"Iasthu",4:"Iuuru",5:"Tulip",6:"Ivven"}

HANDLES={
    "Tikku":"@ItikkuBot",
    "Susu":"@IsusuuBot",
    "Richu":"@IrichuBot",
    "Iasthu":"@IasthuBot",
    "Iuuru":"@IuuruBot",
    "Tulip":"@ITuliipBot",
    "Ivven":"@IvvenBot",
}
ALL_HANDLES_TEXT="""Friends / All Bots 🌷
Tikku - @ItikkuBot
Susu - @IsusuuBot
Richu - @IrichuBot
Iasthu - @IasthuBot
Iuuru - @IuuruBot
Tulip - @ITuliipBot
Ivven - @IvvenBot
"""

ADMIN=7088023034
SUPPORT="https://t.me/+9pacVks3-1djZWE1"

CHAT_ON_GROUPS=set(); GHOST_GROUPS=set(); GROUPS=set(); USERS=set()
GROUP_MODE={}
SET={n:{"pic":None,"cap":f"Hi {{name}}, welcome! Me {n} hu 💌"} for n in NAMES.values()}

BOT_USERS={n:set() for n in NAMES.values()}
BOT_GROUPS={n:set() for n in NAMES.values()}
BOT_ON_GROUPS={n:set() for n in NAMES.values()}

S1=["hi","hello","hey","oye","bolo","haan bolo","are","suno","hmm","accha","are haan","uff","lol","arey","kya baat","sach me","oye hoye","haye","are wah","bolo na","kya hua","kidhar the","aa gaye","welcome","are tu"]
S2=["kese ho","kya kar rhe ho","khana hua","kaha the","kya chal rha","bore ho rhe","neend aa rhi","kya soch rhe","kahan ghum rhe","kya khaya","padhai hui","kaam hua","mood kesa","kya plan hai","kaha ja rhe","kisse baat kar rhe","kya dekh rhe","kya sun rhe","thak gaye","maza aa rha"]
S3=["batao na","bol na","tu bata","me sun rhi hu","jaldi bata","are batao","chalo batao","kuch to bolo","are kuch bolo","has kyu rhe","sach batao","jhooth mat bolo","are pagal","tu to funny hai","chal rehne de","acha chhodo","me to yahi hu","me kahi nahi ja rhi","tu hi bata de","ab tu bata","phir kya hua","aage bolo","or batao","kuch naya batao"]
SHORT_12K=[f"{a} {b}? {c} 🌷" for a in S1 for b in S2 for c in S3]
random.shuffle(SHORT_12K)
SHORT_IDX=0

A=["kal","aaj","parso","kal raat","subah","shaam ko","abhi abhi","thodi der pehle","pichle hafte","ravivar ko"]
B=["bazar me","school me","raste me","ghar pe","chhat pe","dukan pe","ground me","station pe","dost ke ghar","online me"]
C=["bahut bheed thi","sir ne daant diya","phone gir gaya","paise khatam ho gaye","bahut maza aaya","neend aa gayi","ladai ho gayi","bahut hasa","mood kharab ho gaya","ek nayi cheez dekhi","light chali gayi","baarish shuru ho gayi"]
D=["tu hota to acha hota","tu tha kyu nahi","ye tujhe batana hi tha","me to shocked ho gaya","aage kya hua pata hai","tu sunega to hasega","ab me kya karu","tu bata kya karu","ispe baad me baat karenge","me to soch bhi nahi pa raha"]
ALL=[f"{a} {b} {c}, {d}" for a in A for b in B for c in C for d in D]
random.shuffle(ALL); IDX=0

FIGHT=["oye chup kar","tu zyada mat bol","teri wajah se hua ye","bakwas mat kar"]
LOVE=["kese ho jaan? 🌷","miss kar rhi thi","tum bahut cute ho"]
NORMAL=["hi","kese ho","kya kar rhe ho","khana hua?","acha","hmm"]
MASTI=["lol 😂","chal game khelte he","tu to funny he","party karte he"]
DRAMA=["Mummy ko bata dungi, tune mera charger liya!","Papa ko bata dungi tune paise churaye!","Are bas karo dono, ghar me shanti nahi he kya?","Tu to dadi ka ladla he!","Mummy! Ye log phir lad rahe he!","Chalo chhodo, khana kha lo 🌷"]
SAD_SAD=["breakup ho gaya mera 🥲","wo chhod ke chali gayi","ab me kya karu yaar, dil toot gaya"]
SAD_FUNNY=["are ro mat, usse achi mil jayegi 🌷","bhai uske liye rona band kar, chal momo khate he 😂","are wo gayi to kya, hum he na!","breakup hua he, duniya khatam nahi hui 😂"]
HORROR_S=["Fash chuki hu, madhat karo 🥲","koi he? bacha lo","wo yahi he..."]
HORROR_T=["suno","wo tumhare piche hai","uski aankhe red thi","tum hilna mat","bhaago bhaago","piche mat dekhna"]
PAIRS=[("bhai kal exam hai?","kuch nahi pada, tu hi bata dega"),("paise dhar dega?","mere paas bhi nahi hai"),("aaj bore ho raha hai","haa yaar same haal hai")]
MODES={"fight":FIGHT,"love":LOVE,"normal":NORMAL,"masti":MASTI,"drama":DRAMA,"sad":SAD_FUNNY}

def is_night():
    h=datetime.datetime.now().hour
    return h>=0 and h<6 or h>=23
def can_start(gid): return is_night() or gid in GHOST_GROUPS

def get_name(bot):
    n=bot.first_name or "Tikku"
    for v in NAMES.values():
        if v.lower() in n.lower(): return v
    u=(bot.username or "").lower()
    for name, handle in HANDLES.items():
        if handle.replace("@","").lower() in u: return name
    return "Tikku"

def kb(u):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Add Me Babu", url=f"https://t.me/{u}")],
        [InlineKeyboardButton("Owner", url="https://t.me/ownersween"), InlineKeyboardButton("Support", url=SUPPORT)],
        [InlineKeyboardButton("Friends", callback_data="friends")]
    ])

def is_admin(u,c):
    uid=u.effective_user.id
    if uid==ADMIN: return True
    if u.effective_chat.type=="private": return False
    try:
        member=c.bot.get_chat_member(u.effective_chat.id, uid)
        return member.status in ["creator","administrator"]
    except: return False

def admin_only(f):
    def w(u,c):
        if not is_admin(u,c):
            try: u.message.reply_text("Only Group Admin / Bot Admin use kar sakta hai! 🥲")
            except: pass
            return
        return f(u,c)
    return w

def start(u,c):
    n=get_name(c.bot)
    BOT_USERS[n].add(u.effective_user.id)
    USERS.add(u.effective_user.id)
    u.message.reply_text(f"Hi, me {n} hu 🌷\nGroup me add karke /chaton likho.\n\n"+ALL_HANDLES_TEXT, reply_markup=kb(c.bot.username))

def handles_cmd(u,c):
    u.message.reply_text(ALL_HANDLES_TEXT)

@admin_only
def status(u,c):
    n=get_name(c.bot)
    u.message.reply_text(f"STATUS - {n}\nMere DM Users:{len(BOT_USERS[n])} Mere Groups:{len(BOT_GROUPS[n])} Mere ON:{len(BOT_ON_GROUPS[n])}\nTotal Users:{len(USERS)} Total Groups:{len(GROUPS)}\nMode:{GROUP_MODE.get(u.effective_chat.id,'normal')}")

@admin_only
def broadcast(u,c):
    n=get_name(c.bot)
    if u.message.reply_to_message:
        m=u.message.reply_to_message; cnt=0
        for uid in list(BOT_USERS[n]):
            try: c.bot.forward_message(uid,m.chat_id,m.message_id); cnt+=1
            except: pass
        for gid in list(BOT_ON_GROUPS[n]):
            try: c.bot.forward_message(gid,m.chat_id,m.message_id); cnt+=1
            except: pass
        u.message.reply_text(f"{n} se Broadcast: {cnt} jagah bheja ✅\nSirf {n} ke users/groups me gaya!")
        return
    txt=" ".join(c.args)
    if not txt: u.message.reply_text(f"/broadcast + text\nYe sirf {n} ke groups/DM me jayega!"); return
    cnt=0
    for uid in list(BOT_USERS[n]):
        try: c.bot.send_message(uid, txt); cnt+=1
        except: pass
    for gid in list(BOT_ON_GROUPS[n]):
        try: c.bot.send_message(gid, txt); cnt+=1
        except: pass
    u.message.reply_text(f"{n} se Broadcast done ✅\n{cnt} jagah bheja - sirf {n} ke users/groups!")

@admin_only
def setpic(u,c):
    fid=None
    if u.message.reply_to_message and u.message.reply_to_message.photo: fid=u.message.reply_to_message.photo[-1].file_id
    elif u.message.photo: fid=u.message.photo[-1].file_id
    if not fid: u.message.reply_text("Photo ko reply karke /setpic likho 🥲"); return
    n=get_name(c.bot); SET[n]["pic"]=fid
    u.message.reply_text(f"{n} ka welcome pic set! 🌷")

@admin_only
def setcap(u,c):
    n=get_name(c.bot)
    if not c.args:
        u.message.reply_text(f"Likho aise:\n/setcap Welcome {{name}} 💌 {n} ki duniya me!\n\nAbhi cap:\n{SET[n]['cap']}")
        return
    new_cap=" ".join(c.args)
    SET[n]["cap"]=new_cap
    u.message.reply_text(f"{n} ka welcome caption set ho gaya! 🌷\n\nNaya cap:\n{new_cap}")

@admin_only
def setwelcome(u,c): return setcap(u,c)

@admin_only
def chaton(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    GROUPS.add(gid); CHAT_ON_GROUPS.add(gid)
    BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    if gid not in GROUP_MODE: GROUP_MODE[gid]="normal"
    u.message.reply_text(f"Chat ON! 🌷 - {n} se")
@admin_only
def chatoff(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id
    CHAT_ON_GROUPS.discard(gid); BOT_ON_GROUPS[n].discard(gid)
    u.message.reply_text(f"Chat OFF! 🥲 - {n} se")
@admin_only
def ghost_on(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id
    GROUPS.add(gid); CHAT_ON_GROUPS.add(gid); GHOST_GROUPS.add(gid); GROUP_MODE[gid]="horror"
    BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    u.message.reply_text("Ghost ON! 👻 Ab 12 se pehle bhi chalega!")
@admin_only
def ghost_off(u,c): GHOST_GROUPS.discard(u.effective_chat.id); u.message.reply_text("Ghost OFF! Ab sirf raat 12 ke baad chalega!")
@admin_only
def modes_cmd(u,c): u.message.reply_text("Modes:\n/fight /love /normal /masti /drama /sad /horror\n/ghost - 12 se pehle ON 👻\n/setpic - Welcome Photo\n/setcap - Welcome Caption\n/handles - Sab bots")

def set_mode(mode):
    @admin_only
    def fn(u,c):
        GROUP_MODE[u.effective_chat.id]=mode; GROUPS.add(u.effective_chat.id); CHAT_ON_GROUPS.add(u.effective_chat.id)
        n=get_name(c.bot); BOT_GROUPS[n].add(u.effective_chat.id); BOT_ON_GROUPS[n].add(u.effective_chat.id)
        u.message.reply_text({"fight":"Fight ON 😤","love":"Love ON 🌷","normal":"Normal ON","masti":"Masti ON 😂","horror":"Horror ON 👻","drama":"Drama ON! Family ladai!","sad":"Sad ON! Breakup + Funny samjhana 🌷"}[mode])
    return fn

def friends_btn(u,c):
    q=u.callback_query; q.answer(); q.edit_message_text(ALL_HANDLES_TEXT + "\nSupport: "+SUPPORT)

def welcome(u,c):
    GROUPS.add(u.message.chat_id)
    n=get_name(c.bot); BOT_GROUPS[n].add(u.message.chat_id)
    d=SET.get(n, SET["Tikku"])
    for m in u.message.new_chat_members:
        if m.id==c.bot.id: continue
        txt=d["cap"].replace("{name}", m.first_name)
        try:
            if d["pic"]: c.bot.send_photo(u.message.chat_id, d["pic"], caption=txt, reply_markup=kb(c.bot.username))
            else: c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
        except:
            try: c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
            except: pass

def get_short_answer():
    global SHORT_IDX
    ans=SHORT_12K[SHORT_IDX]
    SHORT_IDX+=1
    if SHORT_IDX>=len(SHORT_12K):
        SHORT_IDX=0; random.shuffle(SHORT_12K)
    return ans

def real_reply(u,c):
    if u.message.from_user.is_bot: return
    if u.effective_chat.type=="private":
        n=get_name(c.bot)
        BOT_USERS[n].add(u.effective_user.id)
        USERS.add(u.effective_user.id)
        u.message.reply_text(get_short_answer())
        return
    if u.effective_chat.id not in CHAT_ON_GROUPS: return
    t=(u.message.text or "").lower()
    if any(x in t for x in ["hi","hello","kaisa","kese"]):
        u.message.reply_text(random.choice(["haa bol bhai?","are tu aa gaya!","bol bol"]))

def safe_send(bots, name, gid, text):
    if name in bots:
        try: bots[name].send_message(gid, text); return True
        except: pass
    for b in bots.values():
        try: b.send_message(gid, text); return True
        except: continue
    return False

def chat_loop(bots):
    global IDX; last=""
    while True:
        try:
            if CHAT_ON_GROUPS:
                allowed=[g for g in CHAT_ON_GROUPS if can_start(g)]
                if not allowed: time.sleep(5); continue
                gid=random.choice(allowed); mode=GROUP_MODE.get(gid,"normal")
                try: list(bots.values())[0].send_chat_action(gid, ChatAction.TYPING); time.sleep(1)
                except: pass
                if mode=="drama":
                    for line in random.sample(DRAMA, 2):
                        safe_send(bots, random.choice(list(bots.keys())), gid, line); time.sleep(2)
                    continue
                if mode=="sad":
                    keys=list(bots.keys())
                    if not keys: time.sleep(5); continue
                    sad_one=random.choice(keys); others=[x for x in keys if x!=sad_one]
                    safe_send(bots, sad_one, gid, random.choice(SAD_SAD)); time.sleep(3)
                    for n in random.sample(others, min(3,len(others))):
                        safe_send(bots, n, gid, random.choice(SAD_FUNNY)); time.sleep(2)
                    continue
                if mode=="horror":
                    safe_send(bots, "Susu", gid, random.choice(HORROR_S)); time.sleep(3)
                    safe_send(bots, "Tikku", gid, random.choice(HORROR_T))
                    continue
                if random.random()<0.3:
                    q,a=random.choice(PAIRS); keys=list(bots.keys())
                    if len(keys)>=2:
                        n1=random.choice(keys); n2=random.choice([x for x in keys if x!=n1])
                        safe_send(bots, n1, gid, q); time.sleep(3); safe_send(bots, n2, gid, a)
                elif random.random()<0.6:
                    n=random.choice(list(bots.keys()))
                    safe_send(bots, n, gid, random.choice(MODES.get(mode,NORMAL)))
                else:
                    keys=[x for x in bots.keys() if x!=last] or list(bots.keys())
                    n=random.choice(keys); last=n
                    if IDX>=len(ALL): IDX=0; random.shuffle(ALL)
                    safe_send(bots, n, gid, ALL[IDX]); IDX+=1
                time.sleep(random.randint(3,6))
            else: time.sleep(2)
        except Exception as e: print(e); time.sleep(5)

ups=[]; bots_dict={}
for i,t in enumerate(TOKENS):
    up=Updater(t,use_context=True); dp=up.dispatcher
    dp.add_handler(CommandHandler("start",start)); dp.add_handler(CommandHandler("status",status))
    dp.add_handler(CommandHandler("handles",handles_cmd)); dp.add_handler(CommandHandler("friends",handles_cmd))
    dp.add_handler(CommandHandler("broadcast",broadcast)); dp.add_handler(CommandHandler("bcast",broadcast))
    dp.add_handler(CommandHandler("setpic",setpic))
    dp.add_handler(CommandHandler("setcap",setcap))
    dp.add_handler(CommandHandler("setwelcome",setwelcome))
    dp.add_handler(CommandHandler("chaton",chaton)); dp.add_handler(CommandHandler("chatoff",chatoff))
    dp.add_handler(CommandHandler("modes",modes_cmd))
    dp.add_handler(CommandHandler("fight",set_mode("fight"))); dp.add_handler(CommandHandler("love",set_mode("love")))
    dp.add_handler(CommandHandler("normal",set_mode("normal"))); dp.add_handler(CommandHandler("masti",set_mode("masti")))
    dp.add_handler(CommandHandler("horror",set_mode("horror"))); dp.add_handler(CommandHandler("drama",set_mode("drama"))); dp.add_handler(CommandHandler("sad",set_mode("sad")))
    dp.add_handler(CommandHandler("ghost",ghost_on)); dp.add_handler(CommandHandler("ghostoff",ghost_off))
    dp.add_handler(CallbackQueryHandler(friends_btn, pattern="friends"))
    dp.add_handler(MessageHandler(Filters.status_update.new_chat_members, welcome))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, real_reply))
    ups.append(up); bots_dict[NAMES.get(i,f"Bot{i}")]=up.bot

threading.Thread(target=chat_loop, args=(bots_dict,), daemon=True).start()
for up in ups: up.start_polling(drop_pending_updates=True)
print("RUNNING - TOKEN1-TOKEN7")
for up in ups: up.idle()
