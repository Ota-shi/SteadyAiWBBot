import os, random, time, threading, datetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ChatAction
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters

def get_token(n): return os.getenv(f"TOKEN{n}") or ""
TOKENS=[t for t in [get_token(i) for i in range(1,8)] if t]
NAMES={0:"Tikku",1:"Susu",2:"Richu",3:"Iasthu",4:"Iuuru",5:"Tulip",6:"Ivven"}
HANDLES={"Tikku":"@ItikkuBot","Susu":"@IsusuuBot","Richu":"@IrichuBot","Iasthu":"@IasthuBot","Iuuru":"@IuuruBot","Tulip":"@ITulipBot","Ivven":"@IvvenBot"}
ALL_HANDLES_TEXT="""Friends / All Bots
Tikku - @ItikkuBot
Susu - @IsusuuBot
Richu - @IrichuBot
Iasthu - @IasthuBot
Iuuru - @IuruuBot
Tulip - @ITuliipBot
Ivven - @IvvenBot
"""
ADMIN=7088023034
SUPPORT="https://t.me/+9pacVks3-1djZWE1"
CHAT_ON_GROUPS=set(); GHOST_GROUPS=set(); GROUPS=set(); USERS=set()
GROUP_MODE={}; GROUP_SPEAKER={}
SET={n:{"pic":None,"cap":f"Hi {{name}}, welcome! Me {n} hu"} for n in NAMES.values()}
BOT_USERS={n:set() for n in NAMES.values()}; BOT_GROUPS={n:set() for n in NAMES.values()}; BOT_ON_GROUPS={n:set() for n in NAMES.values()}

# ====== PERSONALITY - FINAL ======
PERSONALITY={
 # 1-2-3 - REAL, NO EMOJI, PEHLE JAISA
 "Tikku": ["are sun na","haye tu aa gaya","bolo na","miss kar rahi thi","sach me bata na","tu to best hai","kya kar raha hai","accha sun"],
 "Susu": ["lol tu pagal hai","are chup kar na","maza aa gaya","tu to comedy hai","are bas kar hasi aa rahi","oye hoye","chal party karte hai","tu funny hai yaar"],
 "Richu": ["hmm samajh gaya","accha idea hai","sahi bola tune","soch ke bata","ye to interesting hai","cool","samajhdar ho gaya tu","chal dekhte hai"],
 # 4 - GF BANANE WALA NAHI, DOST BANANE WALA - SWEET + FRIENDLY
 "Iasthu": ["tum bahut ache ho 🌷","tumse baat karke acha lagta hai","tum to cute ho yaar","tumhare saath time acha jata hai","tum gussa to nahi ho na","tumhari baat sunna acha lagta hai","tum special ho mere liye 🌷","tumhe haste dekh ke acha lagta hai"],
 # 5 - SIRF SHORT REPLY - 2-3 WORD
 "Iuuru": ["haan bolo","kya hua","accha","hmm","sahi hai","lol","are wah","kaha the","bol na","thik hai","maza aaya","chal bye","sun na","kya kar rha","bore ho rha"],
 # 6 - PYAR SE BAAT KARNE WALI - BEST FRIEND JAISI 🌷
 "Tulip": ["are mera baccha 🌷","tum thak gaye hoge na","tumhari yaad aa rahi thi","tum khana kha lena time se","tumhare bina maza nahi aata","tum kitne pyare ho 🌷","me hu na tumhare saath","tum udaas mat ho, me hu na","tumhe dekh ke dil khush ho jata hai 🌷"],
 # 7 - SIMPLE LADKI - JISE 4 AUR 5 IMPRESS KARNA CHAHTE HAI
 "Ivven": ["hmm...","mujhe sharm aa rahi hai","me simple si hu","tum log bahut ache ho","mujhe zyada bolna nahi aata","sach me?","tum aisa kyu bol rahe ho","me to bas aisi hi hu","mujhe samajh nahi aata","are tum log na"],
}

# 12K - DM ke liye
S1=["hi","hello","hey","oye","bolo","haan bolo","are","suno","hmm","accha","are haan","uff","lol","arey","kya baat","sach me","oye hoye","haye","are wah","bolo na","kya hua","kidhar the","aa gaye","welcome","are tu"]
S2=["kese ho","kya kar rhe ho","khana hua","kaha the","kya chal rha","bore ho rhe","neend aa rhi","kya soch rhe","kahan ghum rhe","kya khaya","padhai hui","kaam hua","mood kesa","kya plan hai","kaha ja rhe","kisse baat kar rhe","kya dekh rhe","kya sun rhe","thak gaye","maza aa rha"]
S3=["batao na","bol na","tu bata","me sun rhi hu","jaldi bata","are batao","chalo batao","kuch to bolo","are kuch bolo","has kyu rhe","sach batao","jhooth mat bolo","are pagal","tu to funny hai","chal rehne de","acha chhodo","me to yahi hu","me kahi nahi ja rhi","tu hi bata de","ab tu bata","phir kya hua","aage bolo","or batao","kuch naya batao"]
SHORT_12K=[f"{a} {b}? {c}" for a in S1 for b in S2 for c in S3]
random.shuffle(SHORT_12K); SHORT_IDX=0
LAST_REPLY={}

def get_short_answer(bot_name):
    global SHORT_IDX
    # 5 - Iuruu hamesha short hi bolega
    if bot_name=="Iuruu":
        return random.choice(PERSONALITY["Iuruu"])
    if random.random()<0.6:
        return random.choice(PERSONALITY[bot_name])
    ans=SHORT_12K[SHORT_IDX]; SHORT_IDX+=1
    if SHORT_IDX>=len(SHORT_12K): SHORT_IDX=0; random.shuffle(SHORT_12K)
    return ans

def get_no_repeat(bot_name, chat_id, options):
    key=(bot_name, chat_id); last=LAST_REPLY.get(key)
    choices=[x for x in options if x!=last] or options
    ans=random.choice(choices); LAST_REPLY[key]=ans; return ans

A=["kal","aaj","parso","kal raat","subah","shaam ko","abhi abhi","thodi der pehle","pichle hafte","ravivar ko"]
B=["bazar me","school me","raste me","ghar pe","chhat pe","dukan pe","ground me","station pe","dost ke ghar","online me"]
C=["bahut bheed thi","sir ne daant diya","phone gir gaya","paise khatam ho gaye","bahut maza aaya","neend aa gayi","ladai ho gayi","bahut hasa","mood kharab ho gaya","ek nayi cheez dekhi","light chali gayi","baarish shuru ho gayi"]
D=["tu hota to acha hota","tu tha kyu nahi","ye tujhe batana hi tha","me to shocked ho gaya","aage kya hua pata hai","tu sunega to hasega","ab me kya karu","tu bata kya karu","ispe baad me baat karenge","me to soch bhi nahi pa raha"]
ALL=[f"{a} {b} {c}, {d}" for a in A for b in B for c in C for d in D]
random.shuffle(ALL); IDX=0
FIGHT=["oye chup kar","tu zyada mat bol","teri wajah se hua ye","bakwas mat kar"]
LOVE=["kese ho jaan","miss kar rhi thi","tum bahut cute ho"]
NORMAL=["hi","kese ho","kya kar rhe ho","khana hua","acha","hmm"]
MASTI=["lol","chal game khelte he","tu to funny he","party karte he"]
DRAMA=["Mummy ko bata dungi, tune mera charger liya!","Papa ko bata dungi tune paise churaye!","Are bas karo dono, ghar me shanti nahi he kya?","Tu to dadi ka ladla he!","Mummy! Ye log phir lad rahe he!","Chalo chhodo, khana kha lo"]
SAD_SAD=["breakup ho gaya mera","wo chhod ke chali gayi","ab me kya karu yaar, dil toot gaya"]
SAD_FUNNY=["are ro mat, usse achi mil jayegi","bhai uske liye rona band kar, chal momo khate he","are wo gayi to kya, hum he na!","breakup hua he, duniya khatam nahi hui"]
HORROR_S=["Fash chuki hu, madhat karo","koi he? bacha lo","wo yahi he..."]
HORROR_T=["suno","wo tumhare piche hai","uski aankhe red thi","tum hilna mat","bhaago bhaago","piche mat dekhna"]
PAIRS=[("bhai kal exam hai?","kuch nahi pada, tu hi bata dega"),("paise dhar dega?","mere paas bhi nahi hai"),("aaj bore ho raha hai","haa yaar same haal hai")]
MODES={"fight":FIGHT,"love":LOVE,"normal":NORMAL,"masti":MASTI,"drama":DRAMA,"sad":SAD_FUNNY}
def is_night():
    h=datetime.datetime.now().hour; return h>=0 and h<6 or h>=23
def can_start(gid): return is_night() or gid in GHOST_GROUPS
def get_name(bot):
    n=bot.first_name or "Tikku"
    for v in NAMES.values():
        if v.lower() in n.lower(): return v
    u=(bot.username or "").lower()
    for name, handle in HANDLES.items():
        if handle.replace("@","").lower() in u: return name
    return "Tikku"
def kb(u): return InlineKeyboardMarkup([[InlineKeyboardButton("Add Me Babu", url=f"https://t.me/{u}")],[InlineKeyboardButton("Owner", url="https://t.me/ownersween"), InlineKeyboardButton("Support", url=SUPPORT)],[InlineKeyboardButton("Friends", callback_data="friends")]])
def is_admin(u,c):
    uid=u.effective_user.id
    if uid==ADMIN: return True
    if u.effective_chat.type=="private": return False
    try:
        m=c.bot.get_chat_member(u.effective_chat.id, uid); return m.status in ["creator","administrator"]
    except: return False
def admin_only(f):
    def w(u,c):
        if not is_admin(u,c):
            try: u.message.reply_text("Only Group Admin / Bot Admin use kar sakta hai!")
            except: pass
            return
        return f(u,c)
    return w
def start(u,c):
    n=get_name(c.bot); BOT_USERS[n].add(u.effective_user.id); USERS.add(u.effective_user.id)
    u.message.reply_text(f"Hi, me {n} hu\nGroup me add karke /chaton likho.\n\n"+ALL_HANDLES_TEXT, reply_markup=kb(c.bot.username))
def handles_cmd(u,c): u.message.reply_text(ALL_HANDLES_TEXT)
@admin_only
def status(u,c):
    n=get_name(c.bot); u.message.reply_text(f"STATUS - {n}\nDM:{len(BOT_USERS[n])} Groups:{len(BOT_GROUPS[n])}\nSpeaker:{GROUP_SPEAKER.get(u.effective_chat.id,'-')}\nMode:{GROUP_MODE.get(u.effective_chat.id,'normal')}")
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
        u.message.reply_text(f"{n} se Broadcast: {cnt} jagah"); return
    txt=" ".join(c.args)
    if not txt: u.message.reply_text(f"/broadcast + text"); return
    cnt=0
    for uid in list(BOT_USERS[n]):
        try: c.bot.send_message(uid, txt); cnt+=1
        except: pass
    for gid in list(BOT_ON_GROUPS[n]):
        try: c.bot.send_message(gid, txt); cnt+=1
        except: pass
    u.message.reply_text(f"{n} se Broadcast done {cnt} jagah")
@admin_only
def setpic(u,c):
    fid=None
    if u.message.reply_to_message and u.message.reply_to_message.photo: fid=u.message.reply_to_message.photo[-1].file_id
    elif u.message.photo: fid=u.message.photo[-1].file_id
    if not fid: u.message.reply_text("Photo ko reply karke /setpic likho"); return
    n=get_name(c.bot); SET[n]["pic"]=fid; u.message.reply_text(f"{n} ka welcome pic set!")
@admin_only
def setcap(u,c):
    n=get_name(c.bot)
    if not c.args: u.message.reply_text(f"Likho aise:\n/setcap Welcome {{name}} {n} ki duniya me!\n\nAbhi cap:\n{SET[n]['cap']}"); return
    SET[n]["cap"]=" ".join(c.args); u.message.reply_text(f"{n} ka caption set!\n{SET[n]['cap']}")
@admin_only
def setwelcome(u,c): return setcap(u,c)
@admin_only
def chaton(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id
    GROUPS.add(gid); CHAT_ON_GROUPS.add(gid); BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    if gid not in GROUP_MODE: GROUP_MODE[gid]="normal"
    if gid not in GROUP_SPEAKER: GROUP_SPEAKER[gid]=n
    u.message.reply_text(f"Chat ON! - {n} bolegi\nSpeaker: {GROUP_SPEAKER[gid]}")
@admin_only
def chatoff(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; CHAT_ON_GROUPS.discard(gid); BOT_ON_GROUPS[n].discard(gid)
    if GROUP_SPEAKER.get(gid)==n: GROUP_SPEAKER.pop(gid,None)
    u.message.reply_text(f"Chat OFF! - {n}")
@admin_only
def ghost_on(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; GROUPS.add(gid); CHAT_ON_GROUPS.add(gid); GHOST_GROUPS.add(gid); GROUP_MODE[gid]="horror"; BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    if gid not in GROUP_SPEAKER: GROUP_SPEAKER[gid]=n
    u.message.reply_text("Ghost ON!")
@admin_only
def ghost_off(u,c): GHOST_GROUPS.discard(u.effective_chat.id); u.message.reply_text("Ghost OFF!")
@admin_only
def modes_cmd(u,c): u.message.reply_text("Modes:\n/fight /love /normal /masti /drama /sad /horror\n/ghost\n/setpic /setcap\n/handles")
def set_mode(mode):
    @admin_only
    def fn(u,c):
        GROUP_MODE[u.effective_chat.id]=mode; GROUPS.add(u.effective_chat.id); CHAT_ON_GROUPS.add(u.effective_chat.id)
        n=get_name(c.bot); BOT_GROUPS[n].add(u.effective_chat.id); BOT_ON_GROUPS[n].add(u.effective_chat.id)
        if u.effective_chat.id not in GROUP_SPEAKER: GROUP_SPEAKER[u.effective_chat.id]=n
        u.message.reply_text({"fight":"Fight ON","love":"Love ON","normal":"Normal ON","masti":"Masti ON","horror":"Horror ON","drama":"Drama ON!","sad":"Sad ON!"}[mode])
    return fn
def friends_btn(u,c):
    q=u.callback_query; q.answer(); q.edit_message_text(ALL_HANDLES_TEXT+"\nSupport: "+SUPPORT)
def welcome(u,c):
    GROUPS.add(u.message.chat_id); n=get_name(c.bot); BOT_GROUPS[n].add(u.message.chat_id)
    for m in u.message.new_chat_members:
        if m.id==c.bot.id:
            u.message.reply_text(f"Hi, me {n} hu\nMe akeli hu is group me\nKam se kam mera 1 friend to add karo, tab maza aayega!\n\n{ALL_HANDLES_TEXT}\n\nPhir /chaton likhna, me chat karungi!")
            continue
        d=SET.get(n, SET["Tikku"]); txt=d["cap"].replace("{name}", m.first_name)
        try:
            if d["pic"]: c.bot.send_photo(u.message.chat_id, d["pic"], caption=txt, reply_markup=kb(c.bot.username))
            else: c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
        except:
            try: c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
            except: pass
def real_reply(u,c):
    if u.message.from_user.is_bot: return
    n=get_name(c.bot)
    if u.effective_chat.type=="private":
        BOT_USERS[n].add(u.effective_user.id); USERS.add(u.effective_user.id)
        u.message.reply_text(get_short_answer(n)); return
    gid=u.effective_chat.id
    if gid not in CHAT_ON_GROUPS: return
    speaker=GROUP_SPEAKER.get(gid)
    if not speaker: GROUP_SPEAKER[gid]=n; speaker=n
    if n!=speaker: return
    t=(u.message.text or "").lower()
    if len(t)>1:
        ans=get_short_answer(n)
        if LAST_REPLY.get((n,gid))==ans: ans=get_no_repeat(n, gid, PERSONALITY[n])
        LAST_REPLY[(n,gid)]=ans; u.message.reply_text(ans)
def safe_send(bots, name, gid, text):
    if name in bots:
        try: bots[name].send_message(gid, text); return True
        except: pass
    for b in bots.values():
        try: b.send_message(gid, text); return True
        except: continue
    return False
def chat_loop(bots):
    global IDX
    while True:
        try:
            if CHAT_ON_GROUPS:
                allowed=[g for g in CHAT_ON_GROUPS if can_start(g)]
                if not allowed: time.sleep(2); continue
                gid=random.choice(allowed); mode=GROUP_MODE.get(gid,"normal")
                speaker=GROUP_SPEAKER.get(gid)
                if not speaker or speaker not in bots: speaker=random.choice(list(bots.keys())); GROUP_SPEAKER[gid]=speaker
                time.sleep(random.randint(1,2))
                if mode=="drama":
                    for line in random.sample(DRAMA, 2): safe_send(bots, speaker, gid, line); time.sleep(1)
                    continue
                if mode=="sad":
                    safe_send(bots, speaker, gid, random.choice(SAD_SAD)); time.sleep(1); safe_send(bots, speaker, gid, random.choice(SAD_FUNNY)); continue
                if mode=="horror":
                    safe_send(bots, speaker, gid, random.choice(HORROR_S)); time.sleep(1); safe_send(bots, speaker, gid, random.choice(HORROR_T)); continue
                # 7 Ivven ko 4 aur 5 impress karne ki try - story mode
                if speaker in ["Iasthu","Iuuru"] and random.random()<0.3:
                    # 4 aur 5, 7 se baat karenge
                    txt=f"Ivven, {random.choice(PERSONALITY[speaker])}"
                    safe_send(bots, speaker, gid, txt); time.sleep(1); continue
                if random.random()<0.5: txt=get_no_repeat(speaker, gid, PERSONALITY[speaker])
                else:
                    if IDX>=len(ALL): IDX=0; random.shuffle(ALL)
                    txt=ALL[IDX]; IDX+=1
                safe_send(bots, speaker, gid, txt); time.sleep(random.randint(1,2))
            else: time.sleep(1)
        except Exception as e: print(e); time.sleep(2)
ups=[]; bots_dict={}
for i,t in enumerate(TOKENS):
    up=Updater(t,use_context=True); dp=up.dispatcher
    dp.add_handler(CommandHandler("start",start)); dp.add_handler(CommandHandler("status",status))
    dp.add_handler(CommandHandler("handles",handles_cmd)); dp.add_handler(CommandHandler("friends",handles_cmd))
    dp.add_handler(CommandHandler("broadcast",broadcast)); dp.add_handler(CommandHandler("bcast",broadcast))
    dp.add_handler(CommandHandler("setpic",setpic)); dp.add_handler(CommandHandler("setcap",setcap)); dp.add_handler(CommandHandler("setwelcome",setwelcome))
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
print("RUNNING - 1-3 REAL NO EMOJI + 4-7 NEW PERSONALITY")
for up in ups: up.idle()
