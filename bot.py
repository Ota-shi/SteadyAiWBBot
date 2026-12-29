import os, random, time, threading
from collections import deque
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

# ====== PERSONALITY - Tikku LADKA, Iasthu LADKA ======
PERSONALITY={
 "Tikku": ["are sun na","haye tu aa gaya","bolo na","miss kar raha tha","sach me bata na","tu to best hai","kya kar raha hai","accha sun","me so gaya tha kal","me jhooth nahi bol raha"],
 "Susu": ["lol tu pagal hai","are chup kar na","maza aa gaya","tu to comedy hai","are bas kar hasi aa rahi","oye hoye","chal party karte hai","tu funny hai yaar"],
 "Richu": ["hmm samajh gaya","accha idea hai","sahi bola tune","soch ke bata","ye to interesting hai","cool","samajhdar ho gaya tu","chal dekhte hai"],
 "Iasthu": ["tum bahut achi ho","tumse baat karke acha lagta hai","tum to cute ho yaar","tumhare saath time acha jata hai","tum gussa to nahi ho na","tumhari baat sunna acha lagta hai","tum special ho mere liye","me bhi thak gaya tha","me sach bol raha hu","me to 12 baje soya tha"],
 "Iuuru": ["haan bolo","kya hua","accha","hmm","sahi hai","lol","are wah","kaha the","bol na","thik hai","maza aaya","chal bye","sun na","kya kar rha","bore ho rha"],
 "Tulip": ["are mera baccha","tum thak gaye hoge na","tumhari yaad aa rahi thi","tum khana kha lena time se","tumhare bina maza nahi aata","tum kitne pyare ho","me hu na tumhare saath","tum udaas mat ho, me hu na"],
 "Ivven": ["hmm...","mujhe sharm aa rahi hai","me simple si hu","tum log bahut ache ho","mujhe zyada bolna nahi aata","sach me?","tum aisa kyu bol rahe ho","me to bas aisi hi hu"],
}

# ====== REPEAT FIX ======
GLOBAL_USED=deque(maxlen=100)
def fix_gender(bot_name, txt):
    if bot_name in ["Tikku","Iasthu"]:
        txt=txt.replace("rhi thi","raha tha").replace("rhi hu","raha hu").replace("rhi hai","raha hai").replace("rhi thi","raha tha").replace("kar rhi","kar raha").replace("so gayi","so gaya").replace("aa gayi","aa gaya").replace("ho gayi","ho gaya")
    return txt
def get_unique_reply(bot_name, options):
    fresh=[x for x in options if x not in GLOBAL_USED]
    if not fresh:
        GLOBAL_USED.clear()
        fresh=options
    ans=random.choice(fresh)
    GLOBAL_USED.append(ans)
    return fix_gender(bot_name, ans)

# ====== 50K GENERATOR - HAR MODE KE LIYE ======
def make_50k(start, mid1, mid2, mid3, end):
    out=[]
    for s in start:
        for a in mid1:
            for b in mid2:
                for c in mid3:
                    for e in end:
                        out.append(s+" "+a+", "+b+", "+c+", "+e)
    random.shuffle(out)
    return out

# --- NORMAL 50K ---
NORMAL_50K=make_50k(
 ["Kal","Aaj","Parso","Kal raat","Subah","Shaam ko","Abhi abhi","Thodi der pehle","Pichle hafte","Ravivar ko"],
 ["bazar me","school me","raste me","ghar pe","chhat pe","dukan pe","ground me","station pe","dost ke ghar","online me"],
 ["bahut bheed thi","sir ne daant diya","phone gir gaya","paise khatam ho gaye","bahut maza aaya","neend aa gayi","ladai ho gayi","bahut hasa","mood kharab ho gaya","ek nayi cheez dekhi"],
 ["light chali gayi","baarish shuru ho gayi","network chala gaya","mummy bula rahi thi","dost aa gaya","khana ban raha tha","exam ka tension tha","movie dekh raha tha","game khel raha tha","gaana sun raha tha"],
 ["tu sunega to hasega","ab me kya karu","tu bata kya karu","ispe baad me baat karenge","me to soch bhi nahi pa raha"])

# --- FUNNY / MASTI 50K ---
MASTI_50K=make_50k(
 ["Kal mummy ne","Kal papa ne","Kal didi ne","Kal sir ne","Kal dost ne","Kal billi ne","Kal kutte ne","Kal padosi ne","Kal mere bhai ne","Kal meri behan ne"],
 ["mujhe jhadu se mara","mujhe chappal se mara","mujhe daant diya","mera phone chheen liya","mera charger chura liya","mera khana kha liya","mujhe ullu bana diya","meri chappal chhupa di","mujhe murga bana diya","mera homework phaad diya"],
 ["kyuki me game khel raha tha","kyuki me so gaya tha","kyuki me khana nahi khaya","kyuki me late utha","kyuki me has raha tha","kyuki me phone me ghusa tha","kyuki me nach raha tha","kyuki me gaana gaa raha tha","kyuki me masti kar raha tha","kyuki me padhai nahi kar raha tha"],
 ["aur me bhag gaya","aur me chhup gaya","aur me hasne laga","aur me roone laga","aur me dar gaya","aur me sofa ke peeche chhup gaya","aur me bahana bana diya","aur me mummy ko mana liya","aur me bhai ko fasa diya","aur me chup chap sun liya"],
 ["tu sunega to hasega","ab tu hi bata me kya karu","isliye me online nahi aaya","isliye me kal gayab tha","tu hota to tu bhi hasta"])

# --- SAD 50K ---
SAD_50K=make_50k(
 ["Kal usne","Kal mere dost ne","Kal us ladki ne","Kal mere bhai ne","Kal teacher ne","Kal mummy ne","Kal papa ne","Kal mere best friend ne","Kal usne message me","Kal call pe"],
 ["mujhe block kar diya","mujhe ignore kar diya","mera dil tod diya","mujhe daant diya","mera mazak uda diya","mujhe chhod diya","mera phone nahi uthaya","mujhe jhooth bola","meri baat nahi suni","mujhe akela chhod diya"],
 ["isliye me bahut udaas hu","isliye me ro raha tha","isliye me so nahi paya","isliye me khana nahi khaya","isliye me kisi se baat nahi kar raha","isliye me phone band kar diya","isliye me chhat pe baith gaya","isliye me gaana sun raha tha","isliye me so gaya tha","isliye me bore ho raha tha"],
 ["aur koi samajh nahi raha","aur sab has rahe the","aur me akela tha","aur me soch raha tha","aur me chup tha","aur me gussa tha","aur me thak gaya tha","aur me rona chahta tha","aur me bhag jana chahta tha","aur me sab bhoolna chahta tha"],
 ["ab me kya karu","tu hi bata kya karu","koi to samjhao","ab dil nahi lag raha","ab mann nahi kar raha"])

# --- FIGHT 50K ---
FIGHT_50K=make_50k(
 ["Oye tu","Abe tu","Sun tu","Dekh tu","Oye hoye tu","Arey tu","Chup kar tu","Bas kar tu","Hatt tu","Ja tu"],
 ["hamesha jhooth bolta hai","hamesha late aata hai","hamesha masti karta hai","hamesha phone me ghusa rehta hai","hamesha khana kha jata hai","hamesha meri cheez le leta hai","hamesha daant khata hai","hamesha ladai karta hai","hamesha hasata rehta hai","hamesha bore karta hai"],
 ["isliye me gussa hu","isliye me baat nahi kar raha","isliye me tujhe nahi bula raha","isliye me chup hu","isliye me tujhse naraz hu","isliye me door hu","isliye me ignore kar raha hu","isliye me chilla raha hu","isliye me lad raha hu","isliye me pareshan hu"],
 ["aur tu sunta hi nahi","aur tu hasta rehta hai","aur tu bhag jata hai","aur tu bahana banata hai","aur tu mummy ko bata deta hai","aur tu phone dekh raha hai","aur tu masti kar raha hai","aur tu chup hai","aur tu gussa dilata hai","aur tu samajhta hi nahi"],
 ["ab tu hi bata kya karu","ab me kya karu","ab chup ho ja","ab bas kar","ab maan ja"])

# --- LOVE 50K ---
LOVE_50K=make_50k(
 ["Tum","Tum to","Are tum","Suno tum","Dekho tum","Haye tum","Uff tum","Sach me tum","Aaj tum","Kal tum"],
 ["bahut cute ho","bahut ache ho","bahut pyare ho","bahut sweet ho","bahut funny ho","bahut smart ho","bahut special ho","bahut khubsurat ho","bahut masoom ho","bahut best ho"],
 ["isliye tumse baat karke acha lagta hai","isliye tumhari yaad aa rahi thi","isliye tumhe miss kar raha tha","isliye tumhara wait kar raha tha","isliye tumhare bina maza nahi aata","isliye tumhe dekh ke khush ho jata hu","isliye tumhara message ka wait tha","isliye tumhe haste dekh ke acha lagta hai","isliye tumse baat karna acha lagta hai","isliye tum mere best ho"],
 ["aur tum haste ho to acha lagta hai","aur tum gussa hote ho to cute lagte ho","aur tum sharma jate ho","aur tum mujhe samajhte ho","aur tum hamesha saath rehte ho","aur tum meri baat sunte ho","aur tum mujhe hasate ho","aur tum mujhe mana lete ho","aur tum mere liye special ho","aur tum bahut ache ho"],
 ["sach me yaar","pakka wala","dil se bol raha hu","jhooth nahi bol raha","maan lo na"])

# --- GHOST / HORROR 50K ---
GHOST_50K=make_50k(
 ["Kal raat","Aadhi raat ko","Raat 12 baje","Andhere me","Chhat pe","Kamre me","Bathroom me","Seedhi pe","Balcony me","Khali ghar me"],
 ["mujhe koi dikha","mujhe awaaz aayi","mujhe dar lag gaya","mujhe chhaya dikhi","mujhe koi bula raha tha","mera naam koi le raha tha","light apne aap band ho gayi","darwaza apne aap khul gaya","mujhe thand lag gayi","mujhe koi peeche laga"],
 ["isliye me dar gaya","isliye me bhaag gaya","isliye me chhup gaya","isliye me chillaya","isliye me mummy ko bulaya","isliye me phone on kar liya","isliye me blanket me ghus gaya","isliye me so nahi paya","isliye me roone laga","isliye me hasne laga"],
 ["aur wo abhi bhi wahi hai","aur wo mujhe dekh raha tha","aur uski aankhe red thi","aur wo has raha tha","aur wo paas aa raha tha","aur me hil nahi paya","aur me chilla nahi paya","aur light chali gayi","aur sab chup ho gaya","aur me akela tha"],
 ["piche mat dekhna","bhaago bhaago","tum hilna mat","koi hai? bacha lo","me fash gaya hu"])

MODE_50K={"normal":NORMAL_50K,"masti":MASTI_50K,"sad":SAD_50K,"fight":FIGHT_50K,"love":LOVE_50K,"ghost":GHOST_50K,"horror":GHOST_50K}
MODE_IDX={k:0 for k in MODE_50K}
def get_next_topic(mode):
    if mode not in MODE_50K: mode="normal"
    lst=MODE_50K[mode]
    idx=MODE_IDX[mode]
    line=lst[idx]
    MODE_IDX[mode]=idx+1
    if MODE_IDX[mode]>=len(lst):
        MODE_IDX[mode]=0
        random.shuffle(lst)
    return line

# Har mode ke liye alag alag reply - kabhi same nahi
MODE_REPLY={
 "normal": {"Tikku":["are sun na","haye tu aa gaya","bolo na","miss kar raha tha"],"Susu":["lol tu pagal hai","are chup kar na","maza aa gaya"],"Richu":["hmm samajh gaya","accha idea hai","sahi bola tune"],"Iasthu":["tum bahut achi ho","tumse baat karke acha lagta hai"],"Iuuru":["haan bolo","kya hua","accha"],"Tulip":["are mera baccha","tum thak gaye hoge na"],"Ivven":["hmm...","mujhe sharm aa rahi hai"]},
 "masti": {"Tikku":["pagal hai tu","are me bhi aisa hi karta hu"],"Susu":["are bas kar hasi aa rahi","tu to full comedy hai"],"Richu":["tu hamesha aisa hi karta hai"],"Iasthu":["me bhi kal aisa hi hua tha"],"Iuuru":["lol","maza aaya"],"Tulip":["are bechara","tum kitne cute ho"],"Ivven":["mujhe to hasi aa rahi hai"]},
 "sad": {"Tikku":["are ro mat yaar, me hu na","tu tension mat le, sab thik ho jayega","me samajh sakta hu"],"Susu":["are ro mat, usse achi mil jayegi","chal momo khate hai, mood thik ho jayega"],"Richu":["hmm, sab thik ho jayega, time de","soch mat zyada"],"Iasthu":["me hu na tere saath, ro mat","sab thik ho jayega yaar"],"Iuuru":["thik ho jayega","ro mat","me hu na"],"Tulip":["tum udaas mat ho, me hu na","tum ro mat, sab thik ho jayega"],"Ivven":["mujhe bhi bura lag raha hai","tum thik ho na?"]},
 "fight": {"Tikku":["oye chup kar, tu zyada mat bol","teri wajah se hua ye"],"Susu":["bakwas mat kar","tu hi to shuru hua tha"],"Richu":["bas kar dono, ladna band karo"],"Iasthu":["oye bas kar, ladna band kar"],"Iuuru":["bas kar","chup kar"],"Tulip":["are ladna band karo dono"],"Ivven":["tum log lad kyu rahe ho"]},
 "love": {"Tikku":["tum bahut achi ho yaar","tumse baat karke acha lagta hai","tum special ho"],"Susu":["tum to cute ho","miss kar rahi thi"],"Richu":["tum smart ho yaar","tum best ho"],"Iasthu":["tum bahut achi ho","tum special ho mere liye"],"Iuuru":["cute ho","miss kiya"],"Tulip":["tum kitne pyare ho","tumhari yaad aa rahi thi"],"Ivven":["tum bahut ache ho","tumse baat karke acha lagta hai"]},
 "ghost": {"Tikku":["suno, wo tumhare piche hai","bhaago bhaago","piche mat dekhna"],"Susu":["koi hai? bacha lo","mujhe dar lag raha hai"],"Richu":["ye to darawna hai","hilna mat"],"Iasthu":["bhaago, wo aa raha hai","dar mat, me hu na"],"Iuuru":["dar lag raha","bhaago"],"Tulip":["mujhe dar lag raha hai","tum paas raho"],"Ivven":["mujhe bhi dar lag raha hai","koi hai?"]},
 "horror": {"Tikku":["suno, wo tumhare piche hai","bhaago bhaago"],"Susu":["koi hai? bacha lo"],"Richu":["hilna mat"],"Iasthu":["bhaago, wo aa raha hai"],"Iuuru":["dar lag raha"],"Tulip":["mujhe dar lag raha hai"],"Ivven":["koi hai?"]},
}

SONE_WALI_BAAT=["Hi","Ha bolo","Oi tum kaal online kiu nehi aye","Aree uska kuchu puchu wala problem he","Are asi baat nehi he me kaal so gaya tha","Accha accha","Me kese manlu","Are sach me bol raha hu, me kaal so gaya tha","Kitne baje soya tha?","9 baje hi so gaya tha, bahut neend aa rahi thi","9 baje? Itni jaldi? Me to 12 baje soya tha","Tum thak gaye hoge na","Hmm... mujhe bhi neend aa rahi hai","Dekha! Isliye to bola, me jhooth nahi bol raha","Accha accha maan liya, ab gussa mat ho"]
S1=["hi","hello","hey","oye","bolo","haan bolo","are","suno","hmm","accha"]
S2=["kese ho","kya kar rhe ho","khana hua","kaha the","kya chal rha","bore ho rhe","neend aa rhi","kya soch rhe"]
S3=["batao na","bol na","tu bata","me sun rhi hu","jaldi bata","are batao","chalo batao","kuch to bolo"]
SHORT_12K=[a+" "+b+"? "+c for a in S1 for b in S2 for c in S3]
random.shuffle(SHORT_12K)
SHORT_IDX=0
LAST_REPLY={}
def get_short_answer(bot_name):
    global SHORT_IDX
    if bot_name=="Iuuru": return random.choice(PERSONALITY["Iuuru"])
    if random.random()<0.6: return random.choice(PERSONALITY[bot_name])
    ans=SHORT_12K[SHORT_IDX]; SHORT_IDX+=1
    if SHORT_IDX>=len(SHORT_12K): SHORT_IDX=0; random.shuffle(SHORT_12K)
    return fix_gender(bot_name, ans)
def get_no_repeat(bot_name, chat_id, options):
    key=(bot_name, chat_id); last=LAST_REPLY.get(key)
    choices=[x for x in options if x!=last] or options
    ans=random.choice(choices); LAST_REPLY[key]=ans; return fix_gender(bot_name, ans)
def can_start(gid): return True
def get_name(bot):
    n=bot.first_name or "Tikku"
    for v in NAMES.values():
        if v.lower() in n.lower(): return v
    u=(bot.username or "").lower()
    for name, handle in HANDLES.items():
        if handle.replace("@","").lower() in u: return name
    return "Tikku"
def kb(u):
    return InlineKeyboardMarkup([[InlineKeyboardButton("Add Me Babu", url="https://t.me/"+u)],[InlineKeyboardButton("Owner", url="https://t.me/ownersween"), InlineKeyboardButton("Support", url=SUPPORT)],[InlineKeyboardButton("Friends", callback_data="friends")]])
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
    u.message.reply_text("Hi, me "+n+" hu\nGroup me add karke /chaton likho.\n\n"+ALL_HANDLES_TEXT, reply_markup=kb(c.bot.username))
def handles_cmd(u,c): u.message.reply_text(ALL_HANDLES_TEXT)
def test_cmd(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; mark_bot_in_group(gid,n)
    u.message.reply_text("Me zinda hu! Me "+n+" hu\nIs group me bots: "+str(get_group_bots(gid)))
@admin_only
def status(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; mark_bot_in_group(gid,n)
    bots_in_group=get_group_bots(gid); nxt=bots_in_group[GROUP_TURN.get(gid,0)%len(bots_in_group)]
    u.message.reply_text("STATUS - "+n+"\nIs group me: "+str(bots_in_group)+"\nNext: "+nxt+"\nMode: "+GROUP_MODE.get(gid,"normal"))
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
        u.message.reply_text(n+" se Broadcast: "+str(cnt)+" jagah"); return
    txt=" ".join(c.args)
    if not txt: u.message.reply_text("/broadcast + text"); return
    cnt=0
    for uid in list(BOT_USERS[n]):
        try: c.bot.send_message(uid, txt); cnt+=1
        except: pass
    for gid in list(BOT_ON_GROUPS[n]):
        try: c.bot.send_message(gid, txt); cnt+=1
        except: pass
    u.message.reply_text(n+" se Broadcast done "+str(cnt)+" jagah")
@admin_only
def setpic(u,c):
    fid=None
    if u.message.reply_to_message and u.message.reply_to_message.photo: fid=u.message.reply_to_message.photo[-1].file_id
    elif u.message.photo: fid=u.message.photo[-1].file_id
    if not fid: u.message.reply_text("Photo ko reply karke /setpic likho"); return
    n=get_name(c.bot); SET[n]["pic"]=fid; u.message.reply_text(n+" ka welcome pic set!")
@admin_only
def setcap(u,c):
    n=get_name(c.bot)
    if not c.args: u.message.reply_text("Likho aise:\n/setcap Welcome {name} "+n+" ki duniya me!\n\nAbhi cap:\n"+SET[n]["cap"]); return
    SET[n]["cap"]=" ".join(c.args); u.message.reply_text(n+" ka caption set!\n"+SET[n]["cap"])
@admin_only
def setwelcome(u,c): return setcap(u,c)
@admin_only
def chaton(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; mark_bot_in_group(gid,n)
    GROUPS.add(gid); CHAT_ON_GROUPS.add(gid); BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    if gid not in GROUP_MODE: GROUP_MODE[gid]="normal"
    GROUP_TURN[gid]=0
    u.message.reply_text("Chat ON! - "+n+" se\nIs group me bots: "+str(get_group_bots(gid)))
@admin_only
def chatoff(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; CHAT_ON_GROUPS.discard(gid); BOT_ON_GROUPS[n].discard(gid)
    u.message.reply_text("Chat OFF! - "+n)
@admin_only
def ghost_on(u,c):
    n=get_name(c.bot); gid=u.effective_chat.id; mark_bot_in_group(gid,n); GROUPS.add(gid); CHAT_ON_GROUPS.add(gid); GHOST_GROUPS.add(gid); GROUP_MODE[gid]="horror"; BOT_GROUPS[n].add(gid); BOT_ON_GROUPS[n].add(gid)
    u.message.reply_text("Ghost ON!")
@admin_only
def ghost_off(u,c): GHOST_GROUPS.discard(u.effective_chat.id); u.message.reply_text("Ghost OFF!")
@admin_only
def modes_cmd(u,c): u.message.reply_text("Modes:\n/fight /love /normal /masti /drama /sad /horror\n/ghost\n/setpic /setcap\n/handles")
def set_mode(mode):
    @admin_only
    def fn(u,c):
                GROUP_MODE[u.effective_chat.id]=mode; GROUPS.add(u.effective_chat.id); CHAT_ON_GROUPS.add(u.effective_chat.id)
        n=get_name(c.bot); mark_bot_in_group(u.effective_chat.id,n); BOT_GROUPS[n].add(u.effective_chat.id); BOT_ON_GROUPS[n].add(u.effective_chat.id)
        msgs={"fight":"Fight ON","love":"Love ON","normal":"Normal ON","masti":"Masti ON","horror":"Horror ON","drama":"Drama ON!","sad":"Sad ON!"}
        u.message.reply_text(msgs[mode])
    return fn
def friends_btn(u,c):
    q=u.callback_query; q.answer(); q.edit_message_text(ALL_HANDLES_TEXT+"\nSupport: "+SUPPORT)
def welcome(u,c):
    GROUPS.add(u.message.chat_id); n=get_name(c.bot); BOT_GROUPS[n].add(u.message.chat_id); mark_bot_in_group(u.message.chat_id,n)
    for m in u.message.new_chat_members:
        if m.id==c.bot.id:
            u.message.reply_text("Hi, me "+n+" hu\nMe akeli hu is group me\nKam se kam mera 1 friend to add karo, tab maza aayega!\n\n"+ALL_HANDLES_TEXT+"\n\nPhir /chaton likhna, me chat karungi!")
            continue
        d=SET.get(n, SET["Tikku"]); txt=d["cap"].replace("{name}", m.first_name)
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
        BOT_USERS[n].add(u.effective_user.id); USERS.add(u.effective_user.id)
        u.message.reply_text(get_short_answer(n))
        return
    gid=u.effective_chat.id; mark_bot_in_group(gid,n)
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
        mode=GROUP_MODE.get(gid,"normal")
        opts=MODE_REPLY.get(mode, MODE_REPLY["normal"]).get(n, PERSONALITY[n])
        ans=get_unique_reply(n, opts)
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
                gid=random.choice(allowed); mode=GROUP_MODE.get(gid,"normal")
                bots_in_group=get_group_bots(gid)
                if not sone_done:
                    sone_done=True
                    for i, line in enumerate(SONE_WALI_BAAT):
                        bot_name=bots_in_group[i % len(bots_in_group)]
                        if bot_name=="Iuuru" and len(line)>10:
                            line=random.choice(PERSONALITY["Iuuru"])
                        safe_send(bots, bot_name, gid, fix_gender(bot_name, line))
                        time.sleep(1)
                    time.sleep(2)
                    continue
                starter,_=get_next_bot(gid)
                if starter not in bots_in_group:
                    starter=bots_in_group[0]
                topic=get_next_topic(mode)
                safe_send(bots, starter, gid, fix_gender(starter, topic))
                time.sleep(1)
                for bot_name in bots_in_group:
                    if bot_name==starter:
                        continue
                    opts=MODE_REPLY.get(mode, MODE_REPLY["normal"]).get(bot_name, PERSONALITY[bot_name])
                    reply=get_unique_reply(bot_name, opts)
                    safe_send(bots, bot_name, gid, reply)
                    time.sleep(1)
                time.sleep(2)
            else:
                time.sleep(1)
        except Exception as e:
            print(e)
            time.sleep(1)
ups=[]; bots_dict={}
for i,t in enumerate(TOKENS):
    up=Updater(t,use_context=True); dp=up.dispatcher
    dp.add_handler(CommandHandler("start",start)); dp.add_handler(CommandHandler("status",status)); dp.add_handler(CommandHandler("test",test_cmd))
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
    ups.append(up); bots_dict[NAMES.get(i,"Bot"+str(i))]=up.bot
threading.Thread(target=chat_loop, args=(bots_dict,), daemon=True).start()
for up in ups:
    up.start_polling(drop_pending_updates=True)
print("RUNNING - ALL MODE 50K FIXED")
for up in ups:
    up.idle()
