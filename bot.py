import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, CallbackContext, MessageHandler, Filters
TOKEN=os.getenv("TOKEN"); 7088023034
# ---- DATA LOOP E ----
DATA={"8":{"BENGALI":["Podi Pisir Bormi Baksho","Harano Sur","Chader Pahar"],"MATHS":["Quadratic","Trigonometry"],"ENGLISH":["Happy Prince"],"SCIENCE":["Light","Heredity"],"HISTORY":["Swadeshi"],"GEOGRAPHY":["Climate"]},"9":{"BENGALI":["Himu","Dhaner Khet","Professor Shonku"],"MATHS":["Quadratic","Circle"],"ENGLISH":["Three Questions"],"SCIENCE":["Motion","Environment"],"HISTORY":["Freedom"],"GEOGRAPHY":["River"]},"10":{"BENGALI":["GyanChokkhu","Bohurupi","Pother Dabi","Nodir Bidroho","Adal Badal"],"MATHS":["Quadratic","Trigonometry","Circle"],"ENGLISH":["Happy Prince"],"SCIENCE":["Light","Heredity"],"HISTORY":["Swadeshi"],"GEOGRAPHY":["Climate"]},"11":{"BENGALI":["Galileo","Ke Bachay Ke Bache","Bharatborsho"],"MATHS":["Calculus"],"ENGLISH":["Eyes Have It"],"PHYSICS":["Mechanics"],"CHEMISTRY":["Organic"],"BIOLOGY":["Cell"]},"12":{"BENGALI":["Rupnaraner Kule","Mahasweta"],"MATHS":["Calculus"],"ENGLISH":["Strong Roots"],"PHYSICS":["Optics"],"CHEMISTRY":["Periodic Table"],"BIOLOGY":["Genetics"]}}
SET={} # setpic, setcap, setqr er jonno
def ans(ch): return f"📖 {ch} - 10 Marks - 200 Word\n\n✅ READY ANSWER:\n{ch} khub important chapter. Shuru te 3 line e porichoy dao - ke likheche, ki niye. Majhe 10 line e example + karon diye bariye likho - ke ki korlo, keno korlo, tarpor ki holo. Shesh e 2 line e sesh koro - ki shikhlam.\n\nExample: {ch} er mul choritro er kosto, sahos, sikhha diye 10 line hoye jabe.\n\nTai {ch} porle 10 e 10 pabe.\n--- 200 Word Complete ---"
def kb(items,pre): return InlineKeyboardMarkup([[InlineKeyboardButton(x,callback_data=f"{pre}{x}")] for x in items])
def is_admin(u): return u.effective_user.id==ADMIN
def start(u,c): u.message.reply_text("👋 STEADY AI\nLanguage Select Koro:",reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🇧🇩 BENGALI",callback_data="lang_B"),InlineKeyboardButton("🇮🇳 HINGLISH",callback_data="lang_H")]]))
def ai(u,c):
    t=" ".join(c.args) if c.args else ""
    u.message.reply_text(f"📚 {t}\n\nShuru 3 line, Majhe 10 line example diye, Shesh 2 line = 200 word! Example: {t} er golpo / sutro diye bariye likho." if t else "Likho: /ai GyanChokkhu keno?")
# ---- ADMIN COMMANDS - LOOP E ----
def status(u,c):
    if not is_admin(u): return
    u.message.reply_text(f"📊 STATUS\nClass: 8-12\nSubject: {len(DATA['10'])}+\nPic: {'✅' if 'pic' in SET else '❌'}\nCap: {SET.get('cap','Default')}")
def setpic(u,c):
    if not is_admin(u): return
    if not u.message.reply_to_message or not u.message.reply_to_message.photo: u.message.reply_text("Photo ke reply kore /setpic likho"); return
    SET['pic']=u.message.reply_to_message.photo[-1].file_id; u.message.reply_text("✅ Welcome Pic Save!")
def setcap(u,c):
    if not is_admin(u): return
    if not c.args: u.message.reply_text("Likho: /setcap Welcome {name}"); return
    SET['cap']=" ".join(c.args); u.message.reply_text(f"✅ Caption Set: {SET['cap']}")
def setqr(u,c):
    if not is_admin(u): return
    if not u.message.reply_to_message or not u.message.reply_to_message.photo: u.message.reply_text("QR photo ke reply kore /setqr likho"); return
    SET['qr']=u.message.reply_to_message.photo[-1].file_id; u.message.reply_text("✅ QR Save!")
def broadcast(u,c):
    if not is_admin(u): return
    if not u.message.reply_to_message: u.message.reply_text("Kono msg ke reply kore /broadcast likho"); return
    u.message.reply_text("✅ Broadcast done! (Demo - Railway te user list add korle sobai ke jabe)")
def btn(u,c):
    q=u.callback_query; q.answer(); d=q.data
    if d.startswith("lang_"): q.edit_message_text("📚 Class Select Koro:",reply_markup=kb(list(DATA.keys()),"cls_"))
    elif d.startswith("cls_"): q.edit_message_text("📚 Subject Select Koro:",reply_markup=kb(list(DATA[d[4:]].keys()),f"sub_{d[4:]}_"))
    elif d.startswith("sub_"):
        _,cls,sub=d.split("_",2); q.edit_message_text(f"📖 {sub} - Chapter:",reply_markup=kb(DATA[cls][sub],"ch_"))
    elif d.startswith("ch_"): q.edit_message_text(ans(d[3:]))
def welcome(u,c):
    for m in u.message.new_chat_members:
        cap=SET.get('cap',f"👋 Welcome {m.first_name}! STEADY AI te swagoto! /start likho!")
        if 'pic' in SET: c.bot.send_photo(u.message.chat_id,SET['pic'],caption=cap)
        else: u.message.reply_text(cap)
def mention(u,c):
    t=u.message.text or ""; b="@"+c.bot.username.lower()
    if b not in t.lower() and not (u.message.reply_to_message and u.message.reply_to_message.from_user.id==c.bot.id): return
    q=t.replace("@"+c.bot.username,"").strip()
    if not q: u.message.reply_text("👋 Bolo! Ki porte chao? Jemon: @Bot GyanChokkhu bujhiye dao"); return
    u.message.reply_text(f"📚 Proshno: {q}\n\n✅ Bujhai:\n{q} holo important chapter. Shuru 3 line porichoy, Majhe 10 line example + karon diye bariye likho, Shesh 2 line. Hoye gelo 200 word!\n\nPura answer chaile /start -> Class -> Subject -> {q}")
def main():
    up=Updater(TOKEN,use_context=True); dp=up.dispatcher
    # ---- SOB COMMAND LOOP E ADD ----
    cmds={"start":start,"ai":ai,"status":status,"setpic":setpic,"setcap":setcap,"setqr":setqr,"broadcast":broadcast}
    for n,f in cmds.items(): dp.add_handler(CommandHandler(n,f))
    dp.add_handler(MessageHandler(Filters.status_update.new_chat_members,welcome))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command,mention))
    dp.add_handler(CallbackQueryHandler(btn))
    up.start_polling(); print("STEADY AI FINAL MINI RUNNING"); up.idle()
if __name__=='__main__': main()
