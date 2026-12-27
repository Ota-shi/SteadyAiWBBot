import sqlite3, os, random, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackContext, CallbackQueryHandler, MessageHandler, Filters

TOKEN = os.getenv("TOKEN")
ADMIN_ID = 7088023034 # 👈 Apna Telegram ID daalo

# ================= DATABASE =================
def db(q,p=()):
    conn=sqlite3.connect("steady_v6.db"); c=conn.cursor(); c.execute(q,p); conn.commit(); conn.close()
def dbf(q,p=()):
    conn=sqlite3.connect("steady_v6.db"); c=conn.cursor(); c.execute(q,p); r=c.fetchall(); conn.close(); return r

def init():
    db("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, name TEXT, username TEXT, lang TEXT DEFAULT 'HINGLISH', class TEXT DEFAULT 'Not Set', score INTEGER DEFAULT 0, premium INTEGER DEFAULT 0)")
    db("CREATE TABLE IF NOT EXISTS groups_tbl (group_id INTEGER PRIMARY KEY, title TEXT)")
    db("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, class TEXT, lang TEXT, file_id TEXT, title TEXT)")
    db("CREATE TABLE IF NOT EXISTS suggestions (id INTEGER PRIMARY KEY AUTOINCREMENT, class TEXT, lang TEXT, file_id TEXT, title TEXT)")
    db("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    db("INSERT OR IGNORE INTO settings VALUES ('welcome_cap', '🔥 WELCOME TO STEADY AI 🔥\\n\\nHey {name}! 👋\\n\\nClass {class} | Lang {lang}\\n\\nAI se padho, Topper bano!\\nNeeche se apni Class select karo 👇')")
    db("INSERT OR IGNORE INTO settings VALUES ('welcome_pic', '')")
    db("INSERT OR IGNORE INTO settings VALUES ('top_pic', '')")
    db("INSERT OR IGNORE INTO settings VALUES ('qr_pic', '')")
    db("INSERT OR IGNORE INTO settings VALUES ('link1', 'https://t.me/OwnerSween')")
    db("INSERT OR IGNORE INTO settings VALUES ('link2', 'https://t.me/YourGroup')")
    db("INSERT OR IGNORE INTO settings VALUES ('bot_username', 'SteadyAiBot')")

def get_setting(k):
    r=dbf("SELECT value FROM settings WHERE key=?",(k,))
    return r[0][0] if r else ""
def get_user(uid,name,username=""):
    db("INSERT OR IGNORE INTO users (user_id, name, username) VALUES (?,?,?)",(uid,name,username))
    return dbf("SELECT name, lang, class, score, premium FROM users WHERE user_id=?",(uid,))[0]
def notify_admin(context, text):
    try: context.bot.send_message(ADMIN_ID, text)
    except: pass

# ================= STEADY AI DATA =================
AI_DATA = {
    "7": {"sugg": "1. Fractions 2. English Grammar 3. Science - Ye 3 pakke!", "q": "1/2 + 1/2 = ?", "ans": "1", "tags": "#Class7 #SteadyAI", "video": "https://youtube.com/search?q=Class+7+Maths"},
    "8": {"sugg": "1. Algebra 2. History 3. Geography - 40% yahi se!", "q": "2x + 3 = 7, x = ?", "ans": "x = 2", "tags": "#Class8 #SteadyAI", "video": "https://youtube.com/search?q=Class+8+Algebra"},
    "9": {"sugg": "1. Number System 2. Motion 3. English - Base strong karo!", "q": "Speed ka formula?", "ans": "Speed = Distance / Time", "tags": "#Class9 #SteadyAI", "video": "https://youtube.com/search?q=Class+9+Science"},
    "10": {"sugg": "⭐ CLASS 10 BEST SUGGESTION ⭐\n1. Real Numbers - 6 Marks\n2. Trigonometry - 8 Marks\n3. Quadratic - 7 Marks\n4. Light - 10 Marks\n5. Electricity - 8 Marks\nTotal 40% yahi se!", "q": "Sin 30° ka maan?", "ans": "Sin 30° = 1/2 - Board me har saal aata hai!", "tags": "#Class10 #Maths #Board2026 #SteadyAI", "video": "https://youtube.com/search?q=Class+10+Trigonometry"},
    "11": {"sugg": "1. Organic 2. Trigonometry 3. Physics!", "q": "sin²θ + cos²θ = ?", "ans": "= 1", "tags": "#Class11 #SteadyAI", "video": "https://youtube.com/search?q=Class+11+Trigonometry"},
    "12": {"sugg": "1. Organic Chemistry 2. Calculus 3. Current Electricity - 50% yahi se!", "q": "Integration of x² ?", "ans": "x³/3 + C", "tags": "#Class12 #Board2026 #SteadyAI", "video": "https://youtube.com/search?q=Class+12+Calculus"},
    "WB-SEM1": {"sugg": "1. Bengali Sahitya 2. English Grammar 3. History - WB Sem1 pakke!", "q": "Kazi Nazrul Islam ko kya kehte hai?", "ans": "Bidrohi Kobi - 5 marks pakka!", "tags": "#WBSem1 #Bengali #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+1+Bengali"},
    "WB-SEM2": {"sugg": "1. Bengali 2. English 3. Pol Science!", "q": "WB Sem2 ka main subject?", "ans": "Bengali + English", "tags": "#WBSem2 #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+2"},
    "WB-SEM3": {"sugg": "1. Core Paper 2. SEC 3. AEC!", "q": "SEC ka full form?", "ans": "Skill Enhancement Course", "tags": "#WBSem3 #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+3"},
    "WB-SEM4": {"sugg": "1. Core 2. GE 3. SEC!", "q": "GE ka full form?", "ans": "Generic Elective", "tags": "#WBSem4 #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+4"},
    "WB-SEM5": {"sugg": "1. DSE 2. Core 3. SEC!", "q": "DSE ka full form?", "ans": "Discipline Specific Elective", "tags": "#WBSem5 #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+5"},
    "WB-SEM6": {"sugg": "1. DSE 2. Core 3. Project - Final Sem!", "q": "Sem6 me sabse important?", "ans": "Project + DSE", "tags": "#WBSem6 #SteadyAI", "video": "https://youtube.com/search?q=WB+Semester+6"},
}
DEFAULT_AI = {"sugg": "Roz 2 chapter revise + 10 MCQ + 1 PYQ - Topper formula!", "q": "Pehle /Class select karo!", "ans": "Pehle Class select karo!", "tags": "#Study #Topper #SteadyAI", "video": "https://youtube.com/search?q=Study+Tips"}
def get_ai(cls): return AI_DATA.get(str(cls), DEFAULT_AI)

# ================= /start =================
def start(update: Update, context: CallbackContext):
    uid = update.effective_user.id
    name, lang, cls, score, prem = get_user(uid, update.effective_user.first_name, update.effective_user.username or "")
    if uid != ADMIN_ID:
        notify_admin(context, f"🆕 NEW USER START\n\nNaam: {update.effective_user.first_name}\nUsername: @{update.effective_user.username}\nID: {uid}")
    cap = get_setting('welcome_cap').format(name=update.effective_user.first_name, class=cls, lang=lang)
    pic = get_setting('welcome_pic')
    link1 = get_setting('link1'); link2 = get_setting('link2'); botname = get_setting('bot_username')
    kb = [
        [InlineKeyboardButton("🌐 Language: Hindi / Bengali / English", callback_data="lang")],
        [InlineKeyboardButton("🎓 /Class Select Karo", callback_data="class")],
        [InlineKeyboardButton("📝 Quiz", callback_data="quiz"), InlineKeyboardButton("📚 /Note", callback_data="note")],
        [InlineKeyboardButton("⭐ /Suggestion - Steady AI", callback_data="sugg"), InlineKeyboardButton("🏆 Top 10 Rank", callback_data="top")],
        [InlineKeyboardButton("🤖 AI Padhao", callback_data="ai_study"), InlineKeyboardButton("📝 Homework", callback_data="homework")],
        [InlineKeyboardButton("💎 /Premium", callback_data="prem")],
        [InlineKeyboardButton("➕ Add Me To Your Group", url=f"https://t.me/{botname}?startgroup=true")],
        [InlineKeyboardButton("👑 Owner", url=link1), InlineKeyboardButton("👥 Groups", url=link2)],
    ]
    if pic: update.message.reply_photo(pic, caption=cap, reply_markup=InlineKeyboardMarkup(kb))
    else: update.message.reply_text(cap, reply_markup=InlineKeyboardMarkup(kb))

def new_group(update: Update, context: CallbackContext):
    for m in update.message.new_chat_members:
        if m.is_bot:
            gid = update.effective_chat.id; title = update.effective_chat.title
            db("INSERT OR IGNORE INTO groups_tbl VALUES (?,?)",(gid, title))
            notify_admin(context, f"✅ BOT GROUP ME ADD HUA\n\nGroup: {title}\nID: {gid}\nAdded By: {update.effective_user.first_name}")
            update.message.reply_text(f"🔥 Thanks for adding me to {title}!\n/start likho!")

# ================= USER COMMANDS =================
def profile(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    rank = dbf("SELECT COUNT(*)+1 FROM users WHERE score > ?", (score,))[0][0]
    update.message.reply_text(f"👤 PROFILE\n\nNaam: {name}\nLang: {lang}\nClass: {cls}\nScore: {score}\nRank: #{rank}\nPremium: {'✅ YES' if prem else '❌ NO'}\n\n/Class se class badlo")

def class_cmd(update: Update, context: CallbackContext):
    if context.args:
        raw = context.args[0].upper()
        cls = raw.replace("TH","").replace("CLASS","").strip()
        if "WB" in raw or "SEM" in raw:
            if "WB" not in cls: cls = "WB-" + cls
        db("UPDATE users SET class=? WHERE user_id=?", (cls, update.effective_user.id))
        update.message.reply_text(f"✅ Class Set Ho Gayi: {cls}\n\nAb /Note likho, /Suggestion likho!")
        return
    kb = [
        [InlineKeyboardButton("Class 7", callback_data="setclass_7"), InlineKeyboardButton("Class 8", callback_data="setclass_8")],
        [InlineKeyboardButton("Class 9", callback_data="setclass_9"), InlineKeyboardButton("Class 10", callback_data="setclass_10")],
        [InlineKeyboardButton("Class 11", callback_data="setclass_11"), InlineKeyboardButton("Class 12", callback_data="setclass_12")],
        [InlineKeyboardButton("WB SEM 1", callback_data="setclass_WB-SEM1"), InlineKeyboardButton("WB SEM 2", callback_data="setclass_WB-SEM2")],
        [InlineKeyboardButton("WB SEM 3", callback_data="setclass_WB-SEM3"), InlineKeyboardButton("WB SEM 4", callback_data="setclass_WB-SEM4")],
        [InlineKeyboardButton("WB SEM 5", callback_data="setclass_WB-SEM5"), InlineKeyboardButton("WB SEM 6", callback_data="setclass_WB-SEM6")],
    ]
    update.message.reply_text("🎓 Class Select Karo (13-19 saal):\n\nYa direct likho: /Class 10", reply_markup=InlineKeyboardMarkup(kb))

def lang_cmd(update: Update, context: CallbackContext):
    kb = [[InlineKeyboardButton("🇮🇳 Hinglish / Hindi", callback_data="setlang_HINGLISH")],
          [InlineKeyboardButton("🇧🇩 Bengali / Bangla", callback_data="setlang_BENGALI")],
          [InlineKeyboardButton("🇬🇧 English", callback_data="setlang_ENGLISH")]]
    msg = update.message if update.message else update.callback_query.message
    msg.reply_text("🌐 Language Select Karo:", reply_markup=InlineKeyboardMarkup(kb))

def note(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    if cls == "Not Set":
        update.message.reply_text("Pehle /Class se class select karo! Jaise /Class 10"); return
    rows = dbf("SELECT title, file_id FROM notes WHERE class=? AND lang=?", (cls, lang))
    if not rows:
        update.message.reply_text(f"📚 {cls} - {lang} Notes abhi nahi hai. Admin jald add karega.\nAI se padhne ke liye /ai likho!"); return
    for t,f in rows: update.message.reply_document(f, caption=f"📚 {t} | {cls}")

def suggestion(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    ai = get_ai(cls)
    msg = update.message if update.message else update.callback_query.message
    msg.reply_text(f"🤖 STEADY AI - BEST SUGGESTION\n\n🎓 Class: {cls} | {lang}\n\n⭐ Best Suggestion:\n{ai['sugg']}\n\n❓ Best Question:\n{ai['q']}\n\n✅ Best Answer:\n{ai['ans']}\n\n🏷️ Best Tags:\n{ai['tags']}\n\n🎥 Best Video:\n{ai['video']}")

def ai_study(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    ai = get_ai(cls)
    msg = update.message if update.message else update.callback_query.message
    kb = [[InlineKeyboardButton("📄 Page 1 - Concept", callback_data="page1")],
          [InlineKeyboardButton("📄 Page 2 - Example", callback_data="page2")],
          [InlineKeyboardButton("📝 Homework Lo", callback_data="homework")],
          [InlineKeyboardButton("🎥 Video Dekho", url=ai['video'])]]
    msg.reply_text(f"🤖 STEADY AI PADHA RAHA HAI\n\nClass: {cls}\nTopic: {ai['sugg']}\n\nNeeche se Page select karo!", reply_markup=InlineKeyboardMarkup(kb))

def homework(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    ai = get_ai(cls)
    msg = update.message if update.message else update.callback_query.message
    msg.reply_text(f"📝 AAJ KA HOMEWORK - {cls}\n\n1. {ai['q']} - Jawab likho\n2. Suggestion wale 3 topic ke 5-5 MCQ banao\n3. Kal ke quiz ke liye revise karo\n\nTags: {ai['tags']}")

def top(update: Update, context: CallbackContext):
    top_list = dbf("SELECT name, score FROM users ORDER BY score DESC LIMIT 10")
    pic = get_setting('top_pic')
    text = "🏆 TOP 10 RANK - STEADY AI 🏆\n\n"
    for i,(n,s) in enumerate(top_list,1):
        medal = ["🥇","🥈","🥉"][i-1] if i<=3 else f"{i}."
        text += f"{medal} {n} - {s} Points\n"
    if not top_list: text += "Abhi koi nahi, tum pehle bano!"
    msg = update.message if update.message else update.callback_query.message
    if pic: msg.reply_photo(pic, caption=text)
    else: msg.reply_text(text)

# ================= PREMIUM + PAYMENT - FULL =================
def premium(update: Update, context: CallbackContext):
    msg = update.message if update.message else update.callback_query.message
    kb = [[InlineKeyboardButton("💰 Balance Add Karo - /addbal", callback_data="addbal_btn")]]
    msg.reply_text("💎 PREMIUM - 49₹/Month\n\n✅ Saare Notes PDF Unlimited\n✅ Saare Suggestion PDF\n✅ AI Page by Page Padhayega\n✅ Daily Homework + Video Suggest\n✅ WB Semester Special\n\nKharidne ke liye:\n1. /addbal likho - QR aayega\n2. 49₹ Pay karo\n3. Screenshot bhejo\n4. Admin approve karega - Premium ON!", reply_markup=InlineKeyboardMarkup(kb))

def addbal(update: Update, context: CallbackContext):
    qr = get_setting('qr_pic')
    if not qr:
        msg = update.message if update.message else update.callback_query.message
        msg.reply_text("❌ Admin ne abhi QR set nahi kiya!"); return
    msg = update.message if update.message else update.callback_query.message
    # Photo bhejna hai to message se hi bhejna padega
    if update.message: update.message.reply_photo(qr, caption="📸 Scan & Pay 49₹\n\nPay karke Screenshot yahi bhejo!\nAdmin check karke Premium de dega!")
    else: msg.reply_text("QR dekhne ke liye /addbal likho!")

def setqr(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        update.message.reply_text("Apne QR photo ko reply karke /setqr likho"); return
    fid = update.message.reply_to_message.photo[-1].file_id
    db("INSERT OR REPLACE INTO settings VALUES ('qr_pic',?)", (fid,))
    update.message.reply_text("✅ QR Save Ho Gaya! Ab /addbal pe yehi QR dikhega!")

def handle_photo(update: Update, context: CallbackContext):
    # Admin ka photo (setpic/setqr) ko ignore karo, sirf user ka screenshot lo
    if update.effective_user.id == ADMIN_ID: return
    uid = update.effective_user.id
    fid = update.message.photo[-1].file_id
    notify_admin(context, f"💰 PREMIUM PAYMENT SCREENSHOT\n\nUser: {update.effective_user.first_name}\nUsername: @{update.effective_user.username}\nID: {uid}\n\nApprove: /approve {uid}\nReject: /reject {uid}")
    context.bot.send_photo(ADMIN_ID, fid, caption=f"Payment Screenshot - ID: {uid}")
    update.message.reply_text("✅ Screenshot mil gaya! Admin check karke 5-10 min me Premium ON kar dega!")

def approve(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not context.args: update.message.reply_text("Use: /approve 123456789"); return
    target = int(context.args[0])
    db("UPDATE users SET premium=1 WHERE user_id=?", (target,))
    update.message.reply_text(f"✅ Premium ON kar diya ID: {target}")
    try: context.bot.send_message(target, "🎉 CONGRATS! Tumhara PREMIUM ON ho gaya!\n\nAb /Note, /Suggestion sab Unlimited!")
    except: pass

def reject(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not context.args: update.message.reply_text("Use: /reject 123456789"); return
    target = int(context.args[0])
    try: context.bot.send_message(target, "❌ Payment verify nahi hua. Dobara sahi screenshot bhejo ya Owner ko msg karo.")
    except: pass
    update.message.reply_text(f"❌ Reject kar diya ID: {target}")

# ================= QUIZ =================
QUESTIONS = {
    "HINGLISH": [{"q":"Bharat ka Rashtriya Pashu?", "opt":["Sher","Bagh","Hathi","Harin"], "ans":1},
                 {"q":"Ganga kaha se nikalti hai?", "opt":["Gangotri","Yamunotri","Badrinath","Manali"], "ans":0},
                 {"q":"2 + 2 x 3 = ?", "opt":["10","8","12","6"], "ans":1},
                 {"q":"Taj Mahal kaha hai?", "opt":["Delhi","Agra","Jaipur","Lucknow"], "ans":1},
                 {"q":"Class 10 me Sin 30° = ?", "opt":["0","1/2","1","√3/2"], "ans":1}],
    "BENGALI": [{"q":"Bharoter Jatiyo Poshu konta?", "opt":["Singho","Bagh","Hati","Horin"], "ans":1},
                {"q":"Ganga kotha theke?", "opt":["Gangotri","Yamunotri","Badrinath","Manali"], "ans":0},
                {"q":"Taj Mahal kothay?", "opt":["Delhi","Agra","Jaipur","Lucknow"], "ans":1}],
    "ENGLISH": [{"q":"National Animal of India?", "opt":["Lion","Tiger","Elephant","Deer"], "ans":1},
                {"q":"Ganga originates from?", "opt":["Gangotri","Yamunotri","Badrinath","Manali"], "ans":0},
                {"q":"Taj Mahal is in?", "opt":["Delhi","Agra","Jaipur","Lucknow"], "ans":1}],
}
def quiz(update: Update, context: CallbackContext):
    name, lang, cls, score, prem = get_user(update.effective_user.id, update.effective_user.first_name)
    qs = QUESTIONS.get(lang, QUESTIONS['HINGLISH'])
    context.user_data['qs']=random.sample(qs, min(3, len(qs))); context.user_data['q_index']=0; context.user_data['score_now']=0
    send_q(update, context)
def send_q(update: Update, context: CallbackContext):
    idx=context.user_data['q_index']; qs=context.user_data['qs']
    if idx>=len(qs):
        total=context.user_data['score_now']; db("UPDATE users SET score=score+? WHERE user_id=?",(total, update.effective_user.id))
        msg=update.message if update.message else update.callback_query.message
        msg.reply_text(f"✅ Quiz Khatam! Score: {total}/{len(qs)}\n/top me rank dekho!"); return
    q=qs[idx]; kb=[[InlineKeyboardButton(o, callback_data=f"ans_{i}")] for i,o in enumerate(q['opt'])]
    if update.callback_query: update.callback_query.edit_message_text(f"Q{idx+1}: {q['q']}", reply_markup=InlineKeyboardMarkup(kb))
    else: update.message.reply_text(f"Q{idx+1}: {q['q']}", reply_markup=InlineKeyboardMarkup(kb))
def answer(update: Update, context: CallbackContext):
    q=update.callback_query; q.answer(); chosen=int(q.data.split("_")[1]); idx=context.user_data['q_index']
    correct=context.user_data['qs'][idx]['ans']
    if chosen==correct: context.user_data['score_now']+=1; q.edit_message_text("✅ Sahi! +1")
    else: q.edit_message_text(f"❌ Galat! Sahi: {context.user_data['qs'][idx]['opt'][correct]}")
    context.user_data['q_index']+=1; time.sleep(1); send_q(update, context)

# ================= ADMIN =================
def status(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    total_user = dbf("SELECT COUNT(*) FROM users")[0][0]
    total_group = dbf("SELECT COUNT(*) FROM groups_tbl")[0][0]
    total_prem = dbf("SELECT COUNT(*) FROM users WHERE premium=1")[0][0]
    groups = dbf("SELECT title FROM groups_tbl")
    glist = "\n".join([f"- {g[0]}" for g in groups]) if groups else "Koi group nahi"
    update.message.reply_text(f"📊 BOT STATUS\n\n👥 Total Users: {total_user}\n👥 Total Groups: {total_group}\n💎 Premium Users: {total_prem}\n\nGroups List:\n{glist}")

def setpic(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        update.message.reply_text("Photo ko reply karke /setpic likho"); return
    fid=update.message.reply_to_message.photo[-1].file_id
    db("INSERT OR REPLACE INTO settings VALUES ('welcome_pic',?)",(fid,)); update.message.reply_text("✅ Welcome Photo Save Ho Gaya!")

def setT(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        update.message.reply_text("Top wali photo ko reply karke /SetT likho"); return
    fid=update.message.reply_to_message.photo[-1].file_id
    db("INSERT OR REPLACE INTO settings VALUES ('top_pic',?)",(fid,)); update.message.reply_text("✅ Top 10 Photo Set Ho Gaya!")

def setC(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not context.args: update.message.reply_text("Use: /setC Naya welcome message\n{name} {class} {lang} use kar sakte ho"); return
    cap=" ".join(context.args); db("INSERT OR REPLACE INTO settings VALUES ('welcome_cap',?)",(cap,)); update.message.reply_text(f"✅ Welcome Caption Change!\n\n{cap}")

def link_cmd(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if len(context.args)<2: update.message.reply_text("Use:\n/link 1 https://t.me/OwnerLink - Owner button\n/link 2 https://t.me/GroupLink - Groups button"); return
    num=context.args[0]; link=context.args[1]
    if num=="1": db("INSERT OR REPLACE INTO settings VALUES ('link1',?)",(link,)); update.message.reply_text(f"✅ Owner Button Link Change: {link}")
    elif num=="2": db("INSERT OR REPLACE INTO settings VALUES ('link2',?)",(link,)); update.message.reply_text(f"✅ Groups Button Link Change: {link}")

def addnote(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message or not update.message.reply_to_message.document:
        update.message.reply_text("PDF ko reply karke /addnote 10 BENGALI likho"); return
    cls=context.args[0] if context.args else "10"; lang=context.args[1] if len(context.args)>1 else "HINGLISH"
    fid=update.message.reply_to_message.document.file_id
    db("INSERT INTO notes (class, lang, file_id, title) VALUES (?,?,?,?)",(cls,lang,fid,"Notes")); update.message.reply_text(f"✅ Note Add: {cls} | {lang}")

def addsugg(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message or not update.message.reply_to_message.document:
        update.message.reply_text("PDF ko reply karke /addsugg 10 BENGALI likho"); return
    cls=context.args[0] if context.args else "10"; lang=context.args[1] if len(context.args)>1 else "BENGALI"
    fid=update.message.reply_to_message.document.file_id
    db("INSERT INTO suggestions (class, lang, file_id, title) VALUES (?,?,?,?)",(cls,lang,fid,"Suggestion")); update.message.reply_text(f"✅ Suggestion Add: {cls} | {lang}")

def broadcast(update: Update, context: CallbackContext):
    if update.effective_user.id != ADMIN_ID: return
    if not update.message.reply_to_message: update.message.reply_text("Kisi msg ko reply karke /broadcast likho"); return
    users = dbf("SELECT user_id FROM users")
    msg = update.message.reply_to_message
    for u in users:
        try:
            if msg.text: context.bot.send_message(u[0], msg.text)
            elif msg.photo: context.bot.send_photo(u[0], msg.photo[-1].file_id, caption=msg.caption)
        except: pass
    update.message.reply_text(f"✅ Broadcast {len(users)} users ko bhej diya!")

# ================= BUTTONS =================
def button(update: Update, context: CallbackContext):
    q=update.callback_query; q.answer()
    if q.data=="quiz": quiz(q, context)
    elif q.data.startswith("ans_"): answer(update, context)
    elif q.data=="profile": profile(q.message, context)
    elif q.data=="class": class_cmd(q.message, context)
    elif q.data=="note": note(q.message, context)
    elif q.data=="sugg": suggestion(q, context)
    elif q.data=="prem": premium(q, context)
    elif q.data=="lang": lang_cmd(q, context)
    elif q.data=="top": top(q, context)
    elif q.data=="ai_study": ai_study(q, context)
    elif q.data=="homework": homework(q, context)
    elif q.data=="addbal_btn": addbal(q, context)
    elif q.data=="page1": q.edit_message_text("📄 PAGE 1 - CONCEPT\n\nPehle concept samjho, example baad me.\nYe topic exam me 5 marks ka pakka hai!")
    elif q.data=="page2": q.edit_message_text("📄 PAGE 2 - EXAMPLE\n\nExample dekh ke khud 2 question banao.\nFir homework karo!")
    elif q.data.startswith("setclass_"):
        cls=q.data.replace("setclass_",""); db("UPDATE users SET class=? WHERE user_id=?",(cls, q.from_user.id))
        q.edit_message_text(f"✅ Class Set: {cls}\nAb /Note likho!")
    elif q.data.startswith("setlang_"):
        lang=q.data.replace("setlang_",""); db("UPDATE users SET lang=? WHERE user_id=?",(lang, q.from_user.id))
        q.edit_message_text(f"✅ Language Set: {lang}")

# ================= MAIN =================
def main():
    init()
    up=Updater(TOKEN, use_context=True); dp=up.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("profile", profile))
    dp.add_handler(CommandHandler("Profile", profile))
    dp.add_handler(CommandHandler("class", class_cmd))
    dp.add_handler(CommandHandler("Class", class_cmd))
    dp.add_handler(CommandHandler("language", lang_cmd))
    dp.add_handler(CommandHandler("note", note))
    dp.add_handler(CommandHandler("Note", note))
    dp.add_handler(CommandHandler("suggestion", suggestion))
    dp.add_handler(CommandHandler("Suggestion", suggestion))
    dp.add_handler(CommandHandler("ai", ai_study))
    dp.add_handler(CommandHandler("homework", homework))
    dp.add_handler(CommandHandler("Homework", homework))
    dp.add_handler(CommandHandler("top", top))
    dp.add_handler(CommandHandler("Top", top))
    dp.add_handler(CommandHandler("top10", top))
    dp.add_handler(CommandHandler("Top10", top))
    dp.add_handler(CommandHandler("quiz", quiz))
    dp.add_handler(CommandHandler("premium", premium))
    dp.add_handler(CommandHandler("Premium", premium))
    dp.add_handler(CommandHandler("addbal", addbal))
    dp.add_handler(CommandHandler("setqr", setqr))
    dp.add_handler(CommandHandler("approve", approve))
    dp.add_handler(CommandHandler("reject", reject))
    dp.add_handler(CommandHandler("status", status))
    dp.add_handler(CommandHandler("Status", status))
    dp.add_handler(CommandHandler("setpic", setpic))
    dp.add_handler(CommandHandler("sett", setT))
    dp.add_handler(CommandHandler("SetT", setT))
    dp.add_handler(CommandHandler("setc", setC))
    dp.add_handler(CommandHandler("setC", setC))
    dp.add_handler(CommandHandler("link", link_cmd))
    dp.add_handler(CommandHandler("addnote", addnote))
    dp.add_handler(CommandHandler("addsugg", addsugg))
    dp.add_handler(CommandHandler("broadcast", broadcast))
    dp.add_handler(MessageHandler(Filters.status_update.new_chat_members, new_group))
    dp.add_handler(MessageHandler(Filters.photo, handle_photo))
    dp.add_handler(CallbackQueryHandler(button))
    up.start_polling(); print("STEADY AI V6 RUNNING"); up.idle()

if __name__=='__main__': main()
