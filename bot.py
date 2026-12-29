import os, random, time, threading
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters

def get_token(n):
    return os.getenv("TOKEN"+str(n)) or ""
TOKENS=[t for t in [get_token(i) for i in range(1,8)] if t]
NAMES={0:"Tikku",1:"Susu",2:"Richu",3:"Iasthu",4:"Iuuru",5:"Tulip",6:"Ivven"}
HANDLES={"Tikku":"@ItikkuBot","Susu":"@IsusuuBot","Richu":"@IrichuBot","Iasthu":"@IasthuBot","Iuuru":"@IuuruBot","Tulip":"@ITulipBot","Ivven":"@IvvenBot"}
ALL_HANDLES_TEXT="Friends / All Bots\nTikku - @ItikkuBot\nSusu - @IsusuuBot\nRichu - @IrichuBot\nIasthu - @IasthuBot\nIuuru - @IuuruBot\nTulip - @ITulipBot\nIvven - @IvvenBot\n"
ADMIN=7088023034
SUPPORT="https://t.me/+9pacVks3-1djZWE1"
CHAT_ON_GROUPS=set(); GHOST_GROUPS=set(); GROUPS=set(); USERS=set()
GROUP_MODE={}
SET={}
for _n in NAMES.values():
    SET[_n]={"pic":None,"cap":"Hi {name}, welcome! Me "+_n+" hu"}
BOT_USERS={n:set() for n in NAMES.values()}
BOT_GROUPS={n:set() for n in NAMES.values()}
BOT_ON_GROUPS={n:set() for n in NAMES.values()}
BOT_LIST=[NAMES[i] for i in range(len(TOKENS))] or ["Tikku"]

GROUP_BOTS={}; GROUP_TURN={}; TURN_LOCK=threading.Lock()
def get_group_bots(gid):
    present=GROUP_BOTS.get(gid,set())
    if not present: return BOT_LIST
    ordered=[b for b in BOT_LIST if b in present]
    return ordered or BOT_LIST
def get_next_bot(gid):
    with TURN_LOCK:
        bots_in_group=get_group_bots(gid)
        idx=GROUP_TURN.get(gid,0)
        bot=bots_in_group[idx % len(bots_in_group)]
        GROUP_TURN[gid]=idx+1
        return bot, idx
def mark_bot_in_group(gid, bot_name):
    if gid not in GROUP_BOTS: GROUP_BOTS[gid]=set()
    GROUP_BOTS[gid].add(bot_name)

PERSONALITY={
 "Tikku": ["are sun na","haye tu aa gaya","bolo na","miss kar raha tha","sach me bata na","tu to best hai","kya kar raha hai","accha sun","me so gaya tha kal","me jhooth nahi bol raha"],
 "Susu": ["lol tu pagal hai","are chup kar na","maza aa gaya","tu to comedy hai","are bas kar hasi aa rahi","oye hoye","chal party karte hai","tu funny hai yaar"],
 "Richu": ["hmm samajh gaya","accha idea hai","sahi bola tune","soch ke bata","ye to interesting hai","cool","samajhdar ho gaya tu","chal dekhte hai"],
 "Iasthu": ["tum bahut achi ho","tumse baat karke acha lagta hai","tum to cute ho yaar","tumhare saath time acha jata hai","tum gussa to nahi ho na","tumhari baat sunna acha lagta hai","tum special ho mere liye","me bhi thak gaya tha","me sach bol raha hu","me to 12 baje soya tha"],
 "Iuuru": ["haan bolo","kya hua","accha","hmm","sahi hai","lol","are wah","kaha the","bol na","thik hai","maza aaya","chal bye","sun na","kya kar rha","bore ho rha"],
 "Tulip": ["are mera baccha","tum thak gaye hoge na","tumhari yaad aa rahi thi","tum khana kha lena time se","tumhare bina maza nahi aata","tum kitne pyare ho","me hu na tumhare saath","tum udaas mat ho, me hu na"],
 "Ivven": ["hmm...","mujhe sharm aa rahi hai","me simple si hu","tum log bahut ache ho","mujhe zyada bolna nahi aata","sach me?","tum aisa kyu bol rahe ho","me to bas aisi hi hu"],
}

FUNNY_START=["Kal mummy ne","Kal papa ne","Kal didi ne","Kal sir ne","Kal dost ne","Kal billi ne","Kal kutte ne","Kal padosi ne","Kal mere bhai ne","Kal meri behan ne"]
FUNNY_MID1=["mujhe jhadu se mara","mujhe chappal se mara","mujhe daant diya","mera phone chheen liya","mera charger chura liya","mera khana kha liya","mujhe ullu bana diya","meri chappal chhupa di","mujhe murga bana diya","mera homework phaad diya"]
FUNNY_MID2=["kyuki me game khel raha tha","kyuki me so gaya tha","kyuki me khana nahi khaya","kyuki me late utha","kyuki me has raha tha","kyuki me phone me ghusa tha","kyuki me nach raha tha","kyuki me gaana gaa raha tha","kyuki me masti kar raha tha","kyuki me padhai nahi kar raha tha"]
FUNNY_MID3=["aur me bhag gaya","aur me chhup gaya","aur me hasne laga","aur me roone laga","aur me dar gaya","aur me sofa ke peeche chhup gaya","aur me bahana bana diya","aur me mummy ko mana liya","aur me bhai ko fasa diya","aur me chup chap sun liya"]
FUNNY_END=["tu sunega to hasega","ab tu hi bata me kya karu","isliye me online nahi aaya","isliye me kal gayab tha","tu hota to tu bhi hasta"]
FUNNY_50K=[]
for s in FUNNY_START:
    for m1 in FUNNY_MID1:
        for m2 in FUNNY_MID2:
            for m3 in FUNNY_MID3:
                for e in FUNNY_END:
                    FUNNY_50K.append(s+" "+m1+", "+m2+", "+m3+", "+e)
random.shuffle(FUNNY_50K)
FUNNY_IDX=0
def get_next_funny():
    global FUNNY_IDX
    line=FUNNY_50K[FUNNY_IDX]
    FUNNY_IDX+=1
    if FUNNY_IDX>=len(FUNNY_50K):
        FUNNY_IDX=0
        random.shuffle(FUNNY_50K)
    return line

FUNNY_REPLY={
 "Tikku": ["pagal hai tu","are me bhi aisa hi karta hu","me to has has ke pagal ho gaya","sach me?","tu to comedy hai yaar"],
 "Susu": ["are bas kar hasi aa rahi","tu to full comedy hai","mummy ko bata dungi","are pagal"],
 "Richu": ["tu hamesha aisa hi karta hai","hmm, ye to hona hi tha","sahi hua tere saath","tu sudhrega nahi"],
 "Iasthu": ["me bhi kal aisa hi hua tha","ha yaar, mere saath bhi hua","me bhi bhag gaya tha"],
 "Iuuru": ["lol","sahi hai","are wah","maza aaya"],
 "Tulip": ["are bechara","tumhe daant pad gayi?","tum kitne cute ho","ab aisa mat karna"],
 "Ivven": ["mujhe to hasi aa rahi hai","sach me?","tum log bahut funny ho","hmm..."],
}

SONE_WALI_BAAT=["Hi","Ha bolo","Oi tum kaal online kiu nehi aye","Aree uska kuchu puchu wala problem he","Are asi baat nehi he me kaal so gaya tha","Accha accha","Me kese manlu","Are sach me bol raha hu, me kaal so gaya tha","Kitne baje soya tha?","9 baje hi so gaya tha, bahut neend aa rahi thi","9 baje? Itni jaldi? Me to 12 baje soya tha","Tum thak gaye hoge na","Hmm... mujhe bhi neend aa rahi hai","Dekha! Isliye to bola, me jhooth nahi bol raha","Accha accha maan liya, ab gussa mat ho"]

S1=["hi","hello","hey","oye","bolo","haan bolo","are","suno","hmm","accha","are haan","uff","lol","arey","kya baat","sach me","oye hoye","haye","are wah","bolo na","kya hua","kidhar the","aa gaye","welcome","are tu"]
S2=["kese ho","kya kar rhe ho","khana hua","kaha the","kya chal rha","bore ho rhe","neend aa rhi","kya soch rhe","kahan ghum rhe","kya khaya","padhai hui","kaam hua","mood kesa","kya plan hai","kaha ja rhe","kisse baat kar rhe","kya dekh rhe","kya sun rhe","thak gaye","maza aa rha"]
S3=["batao na","bol na","tu bata","me sun rhi hu","jaldi bata","are batao","chalo batao","kuch to bolo","are kuch bolo","has kyu rhe","sach batao","jhooth mat bolo","are pagal","tu to funny hai","chal rehne de","acha chhodo","me to yahi hu","me kahi nahi ja rhi","tu hi bata de","ab tu bata","phir kya hua","aage bolo","or batao","kuch naya batao"]
SHORT_12K=[a+" "+b+"? "+c for a in S1 for b in S2 for c in S3]
random.shuffle(SHORT_12K)
SHORT_IDX=0
LAST_REPLY={}
def get_short_answer(bot_name):
    global SHORT_IDX
    if bot_name=="Iuuru":
        return random.choice(PERSONALITY["Iuuru"])
    if random.random()<0.6:
        return random.choice(PERSONALITY[bot_name])
    ans=SHORT_12K[SHORT_IDX]
    SHORT_IDX+=1
    if SHORT_IDX>=len(SHORT_12K):
        SHORT_IDX=0
        random.shuffle(SHORT_12K)
    return ans
def get_no_repeat(bot_name, chat_id, options):
    key=(bot_name, chat_id)
    last=LAST_REPLY.get(key)
    choices=[x for x in options if x!=last] or options
    ans=random.choice(choices)
    LAST_REPLY[key]=ans
    return ans

FIGHT=["oye chup kar","tu zyada mat bol","teri wajah se hua ye","bakwas mat kar"]
LOVE=["kese ho jaan","miss kar rhi thi","tum bahut cute ho"]
NORMAL=["hi","kese ho","kya kar rhe ho","khana hua","acha","hmm"]
MASTI=["lol","chal game khelte he","tu to funny he","party karte he"]
DRAMA=["Mummy ko bata dungi, tune mera charger liya!","Papa ko bata dungi tune paise churaye!","Are bas karo dono, ghar me shanti nahi he kya?","Tu to dadi ka ladla he!","Mummy! Ye log phir lad rahe he!","Chalo chhodo, khana kha lo"]
SAD_SAD=["breakup ho gaya mera","wo chhod ke chali gayi","ab me kya karu yaar, dil toot gaya"]
SAD_FUNNY=["are ro mat, usse achi mil jayegi","bhai uske liye rona band kar, chal momo khate he","are wo gayi to kya, hum he na!","breakup hua he, duniya khatam nahi hui"]
HORROR_S=["Fash chuki hu, madhat karo","koi he? bacha lo","wo yahi he..."]
HORROR_T=["suno","wo tumhare piche hai","uski aankhe red thi","tum hilna mat","bhaago bhaago","piche mat dekhna"]
MODES={"fight":FIGHT,"love":LOVE,"normal":NORMAL,"masti":MASTI,"drama":DRAMA,"sad":SAD_FUNNY}
def can_start(gid):
    return True
def get_name(bot):
    n=bot.first_name or "Tikku"
    for v in NAMES.values():
        if v.lower() in n.lower():
            return v
    u=(bot.username or "").lower()
    for name, handle in HANDLES.items():
        if handle.replace("@","").lower() in u:
            return name
    return "Tikku"
def kb(u):
    return InlineKeyboardMarkup([[InlineKeyboardButton("Add Me Babu", url="https://t.me/"+u)],[InlineKeyboardButton("Owner", url="https://t.me/ownersween"), InlineKeyboardButton("Support", url=SUPPORT)],[InlineKeyboardButton("Friends", callback_data="friends")]])
def is_admin(u,c):
    uid=u.effective_user.id
    if uid==ADMIN:
        return True
    if u.effective_chat.type=="private":
        return False
    try:
        m=c.bot.get_chat_member(u.effective_chat.id, uid)
        return m.status in ["creator","administrator"]
    except:
        return False
def admin_only(f):
    def w(u,c):
        if not is_admin(u,c):
            try:
                u.message.reply_text("Only Group Admin / Bot Admin use kar sakta hai!")
            except:
                pass
            return
        return f(u,c)
    return w
def start(u,c):
    n=get_name(c.bot)
    BOT_USERS[n].add(u.effective_user.id)
    USERS.add(u.effective_user.id)
    u.message.reply_text("Hi, me "+n+" hu\nGroup me add karke /chaton likho.\n\n"+ALL_HANDLES_TEXT, reply_markup=kb(c.bot.username))
def handles_cmd(u,c):
    u.message.reply_text(ALL_HANDLES_TEXT)
def test_cmd(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    mark_bot_in_group(gid,n)
    u.message.reply_text("Me zinda hu! Me "+n+" hu\nIs group me bots: "+str(get_group_bots(gid)))
@admin_only
def status(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    mark_bot_in_group(gid,n)
    bots_in_group=get_group_bots(gid)
    nxt=bots_in_group[GROUP_TURN.get(gid,0)%len(bots_in_group)]
    u.message.reply_text("STATUS - "+n+"\nIs group me: "+str(bots_in_group)+"\nNext: "+nxt+"\nFunny: "+str(FUNNY_IDX)+"/50000")
@admin_only
def broadcast(u,c):
    n=get_name(c.bot)
    if u.message.reply_to_message:
        m=u.message.reply_to_message
        cnt=0
        for uid in list(BOT_USERS[n]):
            try:
                c.bot.forward_message(uid,m.chat_id,m.message_id)
                cnt+=1
            except:
                pass
        for gid in list(BOT_ON_GROUPS[n]):
            try:
                c.bot.forward_message(gid,m.chat_id,m.message_id)
                cnt+=1
            except:
                pass
        u.message.reply_text(n+" se Broadcast: "+str(cnt)+" jagah")
        return
    txt=" ".join(c.args)
    if not txt:
        u.message.reply_text("/broadcast + text")
        return
    cnt=0
    for uid in list(BOT_USERS[n]):
        try:
            c.bot.send_message(uid, txt)
            cnt+=1
        except:
            pass
    for gid in list(BOT_ON_GROUPS[n]):
        try:
            c.bot.send_message(gid, txt)
            cnt+=1
        except:
            pass
    u.message.reply_text(n+" se Broadcast done "+str(cnt)+" jagah")
@admin_only
def setpic(u,c):
    fid=None
    if u.message.reply_to_message and u.message.reply_to_message.photo:
        fid=u.message.reply_to_message.photo[-1].file_id
    elif u.message.photo:
        fid=u.message.photo[-1].file_id
    if not fid:
        u.message.reply_text("Photo ko reply karke /setpic likho")
        return
    n=get_name(c.bot)
    SET[n]["pic"]=fid
    u.message.reply_text(n+" ka welcome pic set!")
@admin_only
def setcap(u,c):
    n=get_name(c.bot)
    if not c.args:
        u.message.reply_text("Likho aise:\n/setcap Welcome {name} "+n+" ki duniya me!\n\nAbhi cap:\n"+SET[n]["cap"])
        return
    SET[n]["cap"]=" ".join(c.args)
    u.message.reply_text(n+" ka caption set!\n"+SET[n]["cap"])
@admin_only
def setwelcome(u,c):
    return setcap(u,c)
@admin_only
def chaton(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    mark_bot_in_group(gid,n)
    GROUPS.add(gid)
    CHAT_ON_GROUPS.add(gid)
    BOT_GROUPS[n].add(gid)
    BOT_ON_GROUPS[n].add(gid)
    if gid not in GROUP_MODE:
        GROUP_MODE[gid]="normal"
    GROUP_TURN[gid]=0
    u.message.reply_text("Chat ON! - "+n+" se\nIs group me bots: "+str(get_group_bots(gid)))
@admin_only
def chatoff(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    CHAT_ON_GROUPS.discard(gid)
    BOT_ON_GROUPS[n].discard(gid)
    u.message.reply_text("Chat OFF! - "+n)
@admin_only
def ghost_on(u,c):
    n=get_name(c.bot)
    gid=u.effective_chat.id
    mark_bot_in_group(gid,n)
    GROUPS.add(gid)
    CHAT_ON_GROUPS.add(gid)
    GHOST_GROUPS.add(gid)
    GROUP_MODE[gid]="horror"
    BOT_GROUPS[n].add(gid)
    BOT_ON_GROUPS[n].add(gid)
    u.message.reply_text("Ghost ON!")
@admin_only
def ghost_off(u,c):
    GHOST_GROUPS.discard(u.effective_chat.id)
    u.message.reply_text("Ghost OFF!")
@admin_only
def modes_cmd(u,c):
    u.message.reply_text("Modes:\n/fight /love /normal /masti /drama /sad /horror\n/ghost\n/setpic /setcap\n/handles")
def set_mode(mode):
    @admin_only
    def fn(u,c):
        GROUP_MODE[u.effective_chat.id]=mode
        GROUPS.add(u.effective_chat.id)
        CHAT_ON_GROUPS.add(u.effective_chat.id)
        n=get_name(c.bot)
        mark_bot_in_group(u.effective_chat.id,n)
        BOT_GROUPS[n].add(u.effective_chat.id)
        BOT_ON_GROUPS[n].add(u.effective_chat.id)
        msgs={"fight":"Fight ON","love":"Love ON","normal":"Normal ON","masti":"Masti ON","horror":"Horror ON","drama":"Drama ON!","sad":"Sad ON!"}
        u.message.reply_text(msgs[mode])
    return fn
def friends_btn(u,c):
    q=u.callback_query
    q.answer()
    q.edit_message_text(ALL_HANDLES_TEXT+"\nSupport: "+SUPPORT)
def welcome(u,c):
    GROUPS.add(u.message.chat_id)
    n=get_name(c.bot)
    BOT_GROUPS[n].add(u.message.chat_id)
    mark_bot_in_group(u.message.chat_id,n)
    for m in u.message.new_chat_members:
        if m.id==c.bot.id:
            u.message.reply_text("Hi, me "+n+" hu\nMe akeli hu is group me\nKam se kam mera 1 friend to add karo, tab maza aayega!\n\n"+ALL_HANDLES_TEXT+"\n\nPhir /chaton likhna, me chat karungi!")
            continue
        d=SET.get(n, SET["Tikku"])
        txt=d["cap"].replace("{name}", m.first_name)
        try:
            if d["pic"]:
                c.bot.send_photo(u.message.chat_id, d["pic"], caption=txt, reply_markup=kb(c.bot.username))
            else:
                c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
        except:
            try:
                c.bot.send_message(u.message.chat_id, txt, reply_markup=kb(c.bot.username))
            except:
                pass
def real_reply(u,c):
    if u.message.from_user.is_bot:
        return
    n=get_name(c.bot)
    if u.effective_chat.type=="private":
        BOT_USERS[n].add(u.effective_user.id)
        USERS.add(u.effective_user.id)
        u.message.reply_text(get_short_answer(n))
        return
    gid=u.effective_chat.id
    mark_bot_in_group(gid,n)
    if gid not in CHAT_ON_GROUPS:
        return
    with TURN_LOCK:
        bots_in_group=get_group_bots(gid)
        expected=bots_in_group[GROUP_TURN.get(gid,0) % len(bots_in_group)]
    if n!=expected:
        return
    with TURN_LOCK:
        GROUP_TURN[gid]=GROUP_TURN.get(gid,0)+1
    t=(u.message.text or "").lower()
    if len(t)>1:
        ans=get_short_answer(n)
        if LAST_REPLY.get((n,gid))==ans:
            ans=get_no_repeat(n, gid, PERSONALITY[n])
        LAST_REPLY[(n,gid)]=ans
        u.message.reply_text(ans)
def safe_send(bots, name, gid, text):
    if name in bots:
        try:
            bots[name].send_message(gid, text)
            return True
        except:
            pass
    for b in bots.values():
        try:
            b.send_message(gid, text)
            return True
        except:
            continue
    return False
def chat_loop(bots):
    sone_done=False
    while True:
        try:
            if CHAT_ON_GROUPS:
                allowed=[g for g in CHAT_ON_GROUPS if can_start(g)]
                if not allowed:
                    time.sleep(1)
                    continue
                gid=random.choice(allowed)
                mode=GROUP_MODE.get(gid,"normal")
                bots_in_group=get_group_bots(gid)
                if not sone_done:
                    sone_done=True
                    for i, line in enumerate(SONE_WALI_BAAT):
                        bot_name=bots_in_group[i % len(bots_in_group)]
                        if bot_name=="Iuuru" and len(line)>10:
                            line=random.choice(PERSONALITY["Iuuru"])
                        safe_send(bots, bot_name, gid, line)
                        time.sleep(1)
                    time.sleep(2)
                    continue
                starter,_=get_next_bot(gid)
                if starter not in bots_in_group:
                    starter=bots_in_group[0]
                funny_line=get_next_funny()
                safe_send(bots, starter, gid, funny_line)
                time.sleep(1)
                for bot_name in bots_in_group:
                    if bot_name==starter:
                        continue
                    if mode in MODES and mode not in ["normal"]:
                        reply=random.choice(MODES[mode])
                    else:
                        reply=random.choice(FUNNY_REPLY[bot_name])
                    safe_send(bots, bot_name, gid, reply)
                    time.sleep(1)
                time.sleep(2)
            else:
                time.sleep(1)
        except Exception as e:
            print(e)
            time.sleep(1)

ups=[]
bots_dict={}
for i,t in enumerate(TOKENS):
    up=Updater(t,use_context=True)
    dp=up.dispatcher
    dp.add_handler(CommandHandler("start",start))
    dp.add_handler(CommandHandler("status",status))
    dp.add_handler(CommandHandler("test",test_cmd))
    dp.add_handler(CommandHandler("handles",handles_cmd))
    dp.add_handler(CommandHandler("friends",handles_cmd))
    dp.add_handler(CommandHandler("broadcast",broadcast))
    dp.add_handler(CommandHandler("bcast",broadcast))
    dp.add_handler(CommandHandler("setpic",setpic))
    dp.add_handler(CommandHandler("setcap",setcap))
    dp.add_handler(CommandHandler("setwelcome",setwelcome))
    dp.add_handler(CommandHandler("chaton",chaton))
    dp.add_handler(CommandHandler("chatoff",chatoff))
    dp.add_handler(CommandHandler("modes",modes_cmd))
    dp.add_handler(CommandHandler("fight",set_mode("fight")))
    dp.add_handler(CommandHandler("love",set_mode("love")))
    dp.add_handler(CommandHandler("normal",set_mode("normal")))
    dp.add_handler(CommandHandler("masti",set_mode("masti")))
    dp.add_handler(CommandHandler("horror",set_mode("horror")))
    dp.add_handler(CommandHandler("drama",set_mode("drama")))
    dp.add_handler(CommandHandler("sad",set_mode("sad")))
    dp.add_handler(CommandHandler("ghost",ghost_on))
    dp.add_handler(CommandHandler("ghostoff",ghost_off))
    dp.add_handler(CallbackQueryHandler(friends_btn, pattern="friends"))
    dp.add_handler(MessageHandler(Filters.status_update.new_chat_members, welcome))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, real_reply))
    ups.append(up)
    bots_dict[NAMES.get(i,"Bot"+str(i))]=up.bot
threading.Thread(target=chat_loop, args=(bots_dict,), daemon=True).start()
for up in ups:
    up.start_polling(drop_pending_updates=True)
print("RUNNING")
for up in ups:
    up.idle()
