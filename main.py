import telebot
from telebot import types
import random
import sqlite3

# ------------------------
# BOT CONFIG
# ------------------------
TOKEN = "7210282037:AAEwMxHrBqfo12I733EsilO2BNeQZrljlBQ"  # Sizning Telegram bot tokeningiz
bot = telebot.TeleBot(TOKEN)

# ADMIN CONFIG
MAIN_ADMIN = 1896321851  # Siz bergan admin ID
OTHER_ADMINS = []  # Keyin admin qo‘shish mumkin

# CHANNELS majburi obuna
CHANNELS = ["@shokh_vss", "@tg_premium_olish_shop"]

PREMIUM_COST = 100
SERVICES = [
    ("🇺🇸 USA nomer", "usa_number"),
    ("📈 Nakrutka", "nakrutka"),
    ("📸 Instagram galichka", "instagram"),
    ("🎮 O‘yinlar uchun donation", "donation"),
    ("🖌️ Logotip", "logotip"),
    ("💎 Premium emoji yaratish", "premium_emoji"),
    ("🤖 Botlar yaratish", "bots"),
    ("🎁 Telegram hadiyalari", "telegram_gift")
]
SERVICES_PRICES = {s[1]: 10*(i+1) for i, s in enumerate(SERVICES)}
PROMOS = {"BONUS100":100, "VIP50":50}
GAMES = ["🎯 Trivia", "🎲 Roulette", "🎁 Surprise box"]

# ------------------------
# DATABASE SETUP
# ------------------------
conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    phone TEXT,
    points INTEGER DEFAULT 0,
    referrals INTEGER DEFAULT 0
)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS referrals(
    user_id INTEGER,
    ref_id INTEGER
)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS game_players(
    game_name TEXT,
    user_id INTEGER
)""")
conn.commit()

# ------------------------
# HELPERS
# ------------------------
def check_channels(user_id):
    for ch in CHANNELS:
        try:
            member = bot.get_chat_member(ch, user_id)
            if member.status not in ['member','creator','administrator']:
                return False
        except:
            return False
    return True

def add_points(user_id, points):
    cursor.execute("UPDATE users SET points = points + ? WHERE user_id = ?", (points,user_id))
    conn.commit()

def main_menu(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💰 Mening profilim", callback_data="my_account"),
        types.InlineKeyboardButton("💎 Premium olish", callback_data="premium"),
        types.InlineKeyboardButton("🏆 Top foydalanuvchilar", callback_data="top_users"),
        types.InlineKeyboardButton("🎁 Bonus olish", callback_data="bonus"),
        types.InlineKeyboardButton("🎲 O‘yinlar", callback_data="games"),
        types.InlineKeyboardButton("🛠 Umumiy xizmatlar", callback_data="services"),
        types.InlineKeyboardButton("📜 Qoidalar & Yoriqnoma", callback_data="rules")
    )
    bot.send_message(user_id,"📋 Asosiy menyu:", reply_markup=markup)

    admin_markup = types.InlineKeyboardMarkup(row_width=1)
    admin_markup.add(
        types.InlineKeyboardButton("👤 Admin 1 (Telegram)", url="https://t.me/shoxruxaxi"),
        types.InlineKeyboardButton("🤖 Admin 2 (Bot)", url="https://t.me/Shoxruh_adminbot")
    )
    bot.send_message(user_id,"📞 Adminga murojaat qilish:", reply_markup=admin_markup)

def services_menu(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    for name, cb in SERVICES:
        markup.add(types.InlineKeyboardButton(name, callback_data=cb))
    bot.send_message(user_id,"📋 Umumiy xizmatlar:", reply_markup=markup)

def start_game(user_id):
    if not check_channels(user_id):
        bot.send_message(user_id,"❌ O‘yinga qo‘shilish shartlari bajarilmagan.\n1️⃣ 2 ta kanallarga obuna bo‘ling\n2️⃣ Kanallarga boost bering")
        return
    game = random.choice(GAMES)
    cursor.execute("INSERT INTO game_players(game_name,user_id) VALUES(?,?)",(game,user_id))
    conn.commit()
    bot.send_message(user_id,f"🎮 Siz '{game}' o‘yiniga qo‘shildingiz!")

# ------------------------
# START HANDLER
# ------------------------
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    args = message.text.split()

    if not check_channels(user_id):
        bot.send_message(user_id,f"❌ Iltimos quyidagi kanallarga obuna bo‘ling:\n"+"\n".join(CHANNELS))
        return

    cursor.execute("SELECT * FROM users WHERE user_id=?",(user_id,))
    user = cursor.fetchone()
    if not user:
        markup = types.ReplyKeyboardMarkup(one_time_keyboard=True)
        markup.add(types.KeyboardButton("📲 Telefon raqam yuborish", request_contact=True))
        bot.send_message(user_id,"📌 Ro‘yxatdan o‘tish uchun telefon raqamingizni yuboring!",reply_markup=markup)
    else:
        bot.send_message(user_id,"✅ Siz allaqachon ro‘yxatdan o‘tgan ekansiz!")
        main_menu(user_id)

    # Referral
    if len(args) > 1:
        try:
            ref_id = int(args[1])
            if ref_id != user_id:
                cursor.execute("SELECT * FROM users WHERE user_id=?",(ref_id,))
                if cursor.fetchone():
                    cursor.execute("INSERT INTO referrals(user_id,ref_id) VALUES(?,?)",(user_id,ref_id))
                    add_points(ref_id,10)
                    cursor.execute("UPDATE users SET referrals=referrals+1 WHERE user_id=?",(ref_id,))
                    conn.commit()
        except:
            pass

# ------------------------
# CONTACT HANDLER
# ------------------------
@bot.message_handler(content_types=['contact'])
def contact(message):
    user_id = message.chat.id
    if message.contact is not None:
        phone = message.contact.phone_number
        cursor.execute("INSERT OR IGNORE INTO users(user_id,phone,points,referrals) VALUES(?,?,0,0)",(user_id,phone))
        conn.commit()
        bot.send_message(user_id,f"✅ Ro‘yxatdan o‘tdingiz! Telefon: {phone}")
        main_menu(user_id)

# ------------------------
# CALLBACK HANDLER
# ------------------------
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user_id = call.message.chat.id
    cursor.execute("SELECT points FROM users WHERE user_id=?",(user_id,))
    points = cursor.fetchone()[0]

    if call.data == "my_account":
        bot.send_message(user_id,f"💰 Sizning profil:\nBallar: {points} VSS Coin\nObunachilar: …\nPremium orqali qo‘shilgan: …\nReferral: …")
    elif call.data == "premium":
        if points >= PREMIUM_COST:
            cursor.execute("UPDATE users SET points = points - ? WHERE user_id=?",(PREMIUM_COST,user_id))
            conn.commit()
            bot.send_message(user_id,f"💎 Premium oldingiz! {PREMIUM_COST} ball sarflandi.")
        else:
            bot.send_message(user_id,f"❌ Sizda yetarli ball yo‘q. Premium narxi {PREMIUM_COST} ball")
    elif call.data == "top_users":
        cursor.execute("SELECT user_id, points FROM users ORDER BY points DESC LIMIT 5")
        top_list = cursor.fetchall()
        text = "🏆 Top foydalanuvchilar:\n"
        for i,(uid,p) in enumerate(top_list,1):
            text += f"{i}. User {uid} - {p} ball\n"
        bot.send_message(user_id,text)
    elif call.data == "bonus":
        bot.send_message(user_id,"🎁 Promo-kod kiriting:")
        bot.register_next_step_handler(call.message, check_promo)
    elif call.data == "games":
        start_game(user_id)
    elif call.data == "services":
        services_menu(user_id)
    elif call.data in [s[1] for s in SERVICES]:
        bot.send_message(user_id,f"{call.data} xizmati: narxi {SERVICES_PRICES[call.data]} ball")
    elif call.data == "rules":
        bot.send_message(user_id,"📜 Qoidalar:\n1️⃣ Kanalga obuna bo‘lish shart\n2️⃣ Ball tizimi orqali xizmatlar\n3️⃣ Yomon ish qilsa bloklanish…")

def check_promo(message):
    code = message.text.strip().upper()
    user_id = message.chat.id
    if code in PROMOS:
        add_points(user_id,PROMOS[code])
        bot.send_message(user_id,f"🎁 Promo kod ishladi! Sizga {PROMOS[code]} ball berildi.")
    else:
        bot.send_message(user_id,"❌ Promo kod noto‘g‘ri.")

# ------------------------
# RUN BOT
# ------------------------
bot.infinity_polling()  ()