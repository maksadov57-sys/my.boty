import telebot, time, threading, re
from flask import Flask
from telebot import types

# --- 1. SOZLAMALAR ---
TOKEN = "8639157744:AAHsWkKxtZKurqStoFl_x3N7PPj7llWcJpE"
bot = telebot.TeleBot(TOKEN)
# Sizning shaxsiy Telegram ID raqamingiz
OWNER_ID = 6385063814 
app = Flask(__name__)

@app.route('/')
def home(): return "Bot is live!"

def run_flask(): app.run(host='0.0.0.0', port=8080)

# Kengaytirilgan qora ro'yxat
BAD_PATTERNS = [
    r"qotoq", r"sikaman", r"gottinga", r"ko't", r"am", r"jalap", r"qanjiq", 
    r"gandon", r"dalbayob", r"suka", r"blyat", r"itvachcha", r"foxisha",
    r"onangni", r"oyangni", r"sotiladi", r"sotaman", r"akkaunt", r"uc sotaman",
    r"olaman", r"lichka", r"murojaat", r"elon", r"e'lon"
]

def is_admin(chat_id, user_id):
    try:
        status = bot.get_chat_member(chat_id, user_id).status
        return status in ['administrator', 'creator']
    except: return False

# --- 2. START BUYRUG'I (MAXFIY TUGMA BILAN) ---
@bot.message_handler(commands=['start'])
def start(m):
    if m.chat.type == 'private':
        markup = types.InlineKeyboardMarkup()
        
        # Hamma uchun ko'rinadigan tugma
        link = f"https://t.me/{bot.get_me().username}?startgroup=true"
        btn_add = types.InlineKeyboardButton("➕ Guruhga qo'shish (Admin)", url=link)
        markup.add(btn_add)
        
        # FAQAT SIZ UCHUN ko'rinadigan tugma (E'lon berish)
        if m.from_user.id == OWNER_ID:
            btn_ads = types.InlineKeyboardButton("📢 E'lon berish (Faqat sizga)", callback_data="send_ads")
            markup.add(btn_ads)
        
        text = ("Assalomu alaykum! Men guruhlarni so'kinish va reklamadan himoya qiluvchi botman.\n\n"
                "Ishlashim uchun meni guruhingizga qo'shing va **Admin** qiling.")
        bot.send_message(m.chat.id, text, reply_markup=markup, parse_mode="HTML")

# --- 3. ADMIN BUYRUQLARI ---
@bot.message_handler(commands=['mute'])
def mute_user(m):
    if not is_admin(m.chat.id, m.from_user.id) or not m.reply_to_message: return
    try:
        args = m.text.split()
        time_str = args[1]
        unit = time_str[-1]; amount = int(time_str[:-1])
        seconds = amount * 60 if unit == 'm' else amount * 3600
        bot.restrict_chat_member(m.chat.id, m.reply_to_message.from_user.id, until_date=int(time.time() + seconds))
        bot.reply_to(m, f"🔇 Foydalanuvchi {time_str} ga bloklandi.")
    except: pass

@bot.message_handler(commands=['ban'])
def ban_user(m):
    if is_admin(m.chat.id, m.from_user.id) and m.reply_to_message:
        bot.ban_chat_member(m.chat.id, m.reply_to_message.from_user.id)
        bot.reply_to(m, "🚫 Foydalanuvchi haydaldi.")

# --- 4. ASOSIY FILTR (QAT'IY NAZORAT) ---
@bot.message_handler(func=lambda m: m.chat.type in ['group', 'supergroup'])
def monitor(m):
    text = (m.text or m.caption or "").lower()
    uid = m.from_user.id
    
    if is_admin(m.chat.id, uid): return

    # @, havolalar va so'kinishlarni tekshirish
    is_bad = any(re.search(p, text) for p in BAD_PATTERNS)
    is_promo = "@" in text or "t.me/" in text or "http" in text

    if is_bad or is_promo:
        try:
            bot.delete_message(m.chat.id, m.message_id)
            msg = "Reklama va havolalar taqiqlangan!" if is_promo else "So'kinish/Sotuv taqiqlangan!"
            bot.send_message(m.chat.id, f"⚠️ <a href='tg://user?id={uid}'>Foydalanuvchi</a>, {msg}", parse_mode="HTML")
        except: pass

# --- 5. ISHGA TUSHIRISH ---
if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    bot.infinity_polling(skip_pending=True)