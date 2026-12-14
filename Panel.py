import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
import telebot
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_TG_IDS = {8075439463}
FIREBASE_URL = "https://gense-survival-default-rtdb.europe-west1.firebasedatabase.app"

bot = telebot.TeleBot(BOT_TOKEN)

TEXTS = {
    "uz": {
        "choose_lang": "Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "Til <b>O'zbekcha</b> etib saqlandi!",
        "no_admin": "Sizda admin huquqi yo'q.",
        "not_owner": "Bu buyruq faqat bosh admin (owner) uchun.",
        "db_error": "Bazaga ulanishda yoki yozishda xatolik yuz berdi.",
        "player_not_found": "<code>{pid}</code> ID bilan o'yinchi topilmadi.",
        "usage_givecoin": "Ishlatish: <code>/givecoin &lt;player_id&gt; &lt;miqdor&gt;</code>",
        "bad_amount": "Miqdor butun son bo'lishi kerak.",
        "coin_given": "<code>{pid}</code> o'yinchiga <b>+{amount}</b> moneta berildi. Jami: <b>{total}</b>",
        "usage_giveprime": "Ishlatish: <code>/giveprime &lt;player_id&gt;</code>",
        "prime_given": "<code>{pid}</code> o'yinchiga <b>PRIME</b> berildi!",
        "usage_giveadmin": "Ishlatish: <code>/giveadmin &lt;player_id&gt;</code>",
        "admin_given": "<code>{pid}</code> o'yinchi <b>ADMIN</b> qilindi!",
        "usage_ban": "Ishlatish: <code>/ban &lt;player_id&gt; &lt;sabab&gt;</code>",
        "banned_ok": "<code>{pid}</code> o'yinchi bloklandi.\nSabab: <b>{reason}</b>",
        "usage_unban": "Ishlatish: <code>/unban &lt;player_id&gt;</code>",
        "unbanned_ok": "<code>{pid}</code> o'yinchi blokdan chiqarildi.",
        "usage_pinfo": "Ishlatish: <code>/playerinfo &lt;player_id&gt;</code>",
        "pinfo_card": (
            "<b>O'yinchi ma'lumotlari</b>\n"
            "• ID: <code>{pid}</code>\n"
            "• Ism: <b>{name}</b>\n"
            "• Moneta: <b>{coins}</b>\n"
            "• PRIME: <b>{prime}</b>\n"
            "• ADMIN: <b>{admin}</b>\n"
            "• BAN: <b>{ban}</b>\n"
            "• Sabab: <b>{reason}</b>"
        ),
        "no_banned": "Hozircha ban olgan o'yinchilar yo'q.",
        "ban_list_hdr": "<b>Ban olgan o'yinchilar ({count} ta):</b>\n",
        "ban_item": "• <code>{pid}</code> | <b>{name}</b> | Sabab: <b>{reason}</b>",
        "usage_addadmin": "Ishlatish: <code>/addadmin &lt;telegram_id&gt;</code>",
        "tg_admin_added": "Telegram ID <code>{tid}</code> bot admini qilindi!",
        "usage_deladmin": "Ishlatish: <code>/deladmin &lt;telegram_id&gt;</code>",
        "tg_admin_removed": "Telegram ID <code>{tid}</code> adminlikdan olindi.",
        "help_text": (
            "<b>Bosh admin (Owner) buyruqlari:</b>\n"
            "• /start yoki /lang — tilni tanlash\n"
            "• /playerinfo &lt;player_id&gt; — o'yinchi ma'lumotlari (barcha uchun)\n"
            "• /givecoin &lt;player_id&gt; &lt;miqdor&gt; — moneta berish\n"
            "• /giveprime &lt;player_id&gt; — PRIME berish\n"
            "• /giveadmin &lt;player_id&gt; — o'yinga ADMIN berish\n"
            "• /ban &lt;player_id&gt; &lt;sabab&gt; — o'yinchini bloklash\n"
            "• /unban &lt;player_id&gt; — blokdan chiqarish\n"
            "• /infoban — ban olgan o'yinchilar ro'yxati\n"
            "• /addadmin &lt;telegram_id&gt; — Telegram bot admini qo'shish\n"
            "• /deladmin &lt;telegram_id&gt; — Telegram bot adminini olish\n"
            "• /help — buyruqlar ro'yxati"
        ),
        "yes": "Bor",
        "no": "Yo'q",
    },
    "ru": {
        "choose_lang": "Выберите язык / Tilni tanlang / Choose language:",
        "lang_saved": "Язык сохранён: <b>Русский</b>!",
        "no_admin": "У вас нет прав администратора.",
        "not_owner": "Эта команда доступна только главному администратору.",
        "db_error": "Ошибка при обращении к базе данных.",
        "player_not_found": "Игрок с ID <code>{pid}</code> не найден.",
        "usage_givecoin": "Использование: <code>/givecoin &lt;player_id&gt; &lt;кол-во&gt;</code>",
        "bad_amount": "Количество должно быть целым числом.",
        "coin_given": "Игроку <code>{pid}</code> начислено <b>+{amount}</b> монет. Всего: <b>{total}</b>",
        "usage_giveprime": "Использование: <code>/giveprime &lt;player_id&gt;</code>",
        "prime_given": "Игроку <code>{pid}</code> выдан <b>PRIME</b>!",
        "usage_giveadmin": "Использование: <code>/giveadmin &lt;player_id&gt;</code>",
        "admin_given": "Игроку <code>{pid}</code> выдан <b>ADMIN</b>!",
        "usage_ban": "Использование: <code>/ban &lt;player_id&gt; &lt;причина&gt;</code>",
        "banned_ok": "Игрок <code>{pid}</code> забанен.\nПричина: <b>{reason}</b>",
        "usage_unban": "Использование: <code>/unban &lt;player_id&gt;</code>",
        "unbanned_ok": "Игрок <code>{pid}</code> разбанен.",
        "usage_pinfo": "Использование: <code>/playerinfo &lt;player_id&gt;</code>",
        "pinfo_card": (
            "<b>Информация об игроке</b>\n"
            "• ID: <code>{pid}</code>\n"
            "• Имя: <b>{name}</b>\n"
            "• Монеты: <b>{coins}</b>\n"
            "• PRIME: <b>{prime}</b>\n"
            "• ADMIN: <b>{admin}</b>\n"
            "• BAN: <b>{ban}</b>\n"
            "• Причина: <b>{reason}</b>"
        ),
        "no_banned": "Забаненных игроков пока нет.",
        "ban_list_hdr": "<b>Список забаненных игроков ({count}):</b>\n",
        "ban_item": "• <code>{pid}</code> | <b>{name}</b> | Причина: <b>{reason}</b>",
        "usage_addadmin": "Использование: <code>/addadmin &lt;telegram_id&gt;</code>",
        "tg_admin_added": "Telegram ID <code>{tid}</code> назначен админом бота!",
        "usage_deladmin": "Использование: <code>/deladmin &lt;telegram_id&gt;</code>",
        "tg_admin_removed": "Telegram ID <code>{tid}</code> снят с админки.",
        "help_text": (
            "<b>Команды главного администратора (Owner):</b>\n"
            "• /start или /lang — выбор языка\n"
            "• /playerinfo &lt;player_id&gt; — информация об игроке (для всех)\n"
            "• /givecoin &lt;player_id&gt; &lt;кол-во&gt; — выдать монеты\n"
            "• /giveprime &lt;player_id&gt; — выдать PRIME\n"
            "• /giveadmin &lt;player_id&gt; — выдать ADMIN в игре\n"
            "• /ban &lt;player_id&gt; &lt;причина&gt; — забанить игрока\n"
            "• /unban &lt;player_id&gt; — разбанить игрока\n"
            "• /infoban — список забаненных игроков\n"
            "• /addadmin &lt;telegram_id&gt; — добавить админа бота\n"
            "• /deladmin &lt;telegram_id&gt; — снять админа бота\n"
            "• /help — список команд"
        ),
        "yes": "Есть",
        "no": "Нет",
    },
    "en": {
        "choose_lang": "Choose language / Tilni tanlang / Выберите язык:",
        "lang_saved": "Language set to <b>English</b>!",
        "no_admin": "You do not have admin permission.",
        "not_owner": "This command is for the main admin only.",
        "db_error": "Database error occurred.",
        "player_not_found": "Player with ID <code>{pid}</code> was not found.",
        "usage_givecoin": "Usage: <code>/givecoin &lt;player_id&gt; &lt;amount&gt;</code>",
        "bad_amount": "Amount must be an integer.",
        "coin_given": "Gave <b>+{amount}</b> coins to <code>{pid}</code>. Total: <b>{total}</b>",
        "usage_giveprime": "Usage: <code>/giveprime &lt;player_id&gt;</code>",
        "prime_given": "Gave <b>PRIME</b> to <code>{pid}</code>!",
        "usage_giveadmin": "Usage: <code>/giveadmin &lt;player_id&gt;</code>",
        "admin_given": "Gave <b>ADMIN</b> to <code>{pid}</code>!",
        "usage_ban": "Usage: <code>/ban &lt;player_id&gt; &lt;reason&gt;</code>",
        "banned_ok": "Player <code>{pid}</code> banned.\nReason: <b>{reason}</b>",
        "usage_unban": "Usage: <code>/unban &lt;player_id&gt;</code>",
        "unbanned_ok": "Player <code>{pid}</code> unbanned.",
        "usage_pinfo": "Usage: <code>/playerinfo &lt;player_id&gt;</code>",
        "pinfo_card": (
            "<b>Player Info</b>\n"
            "• ID: <code>{pid}</code>\n"
            "• Name: <b>{name}</b>\n"
            "• Coins: <b>{coins}</b>\n"
            "• PRIME: <b>{prime}</b>\n"
            "• ADMIN: <b>{admin}</b>\n"
            "• BAN: <b>{ban}</b>\n"
            "• Reason: <b>{reason}</b>"
        ),
        "no_banned": "No banned players right now.",
        "ban_list_hdr": "<b>Banned players ({count}):</b>\n",
        "ban_item": "• <code>{pid}</code> | <b>{name}</b> | Reason: <b>{reason}</b>",
        "usage_addadmin": "Usage: <code>/addadmin &lt;telegram_id&gt;</code>",
        "tg_admin_added": "Telegram ID <code>{tid}</code> is now a bot admin!",
        "usage_deladmin": "Usage: <code>/deladmin &lt;telegram_id&gt;</code>",
        "tg_admin_removed": "Telegram ID <code>{tid}</code> removed from bot admins.",
        "help_text": (
            "<b>Owner Commands:</b>\n"
            "• /start or /lang — select language\n"
            "• /playerinfo &lt;player_id&gt; — player info (for everyone)\n"
            "• /givecoin &lt;player_id&gt; &lt;amount&gt; — give coins\n"
            "• /giveprime &lt;player_id&gt; — give PRIME\n"
            "• /giveadmin &lt;player_id&gt; — give in-game ADMIN\n"
            "• /ban &lt;player_id&gt; &lt;reason&gt; — ban player\n"
            "• /unban &lt;player_id&gt; — unban player\n"
            "• /infoban — list banned players\n"
            "• /addadmin &lt;telegram_id&gt; — add Telegram bot admin\n"
            "• /deladmin &lt;telegram_id&gt; — remove Telegram bot admin\n"
            "• /help — show commands"
        ),
        "yes": "Yes",
        "no": "No",
    },
}


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass


def start_port_server():
    port = int(os.getenv("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


def db_get(path: str):
    try:
        r = requests.get(f"{FIREBASE_URL}/{path.lstrip('/')}.json", timeout=10)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def db_patch(path: str, payload: dict) -> bool:
    try:
        r = requests.patch(f"{FIREBASE_URL}/{path.lstrip('/')}.json", json=payload, timeout=10)
        return 200 <= r.status_code < 300
    except Exception:
        return False


def get_user_lang(tg_id: int) -> str:
    val = db_get(f"bot_users/{tg_id}/lang")
    if val in TEXTS:
        return val
    return "uz"


def set_user_lang(tg_id: int, lang: str) -> bool:
    if lang not in TEXTS:
        return False
    return db_patch(f"bot_users/{tg_id}", {"lang": lang})


def is_bot_admin(tg_id: int) -> bool:
    if tg_id in OWNER_TG_IDS:
        return True
    val = db_get(f"bot_admins/{tg_id}")
    return bool(val is True or (isinstance(val, dict) and val.get("active") is True))


def is_owner(tg_id: int) -> bool:
    return tg_id in OWNER_TG_IDS


def t(tg_id: int, key: str, **kwargs) -> str:
    lang = get_user_lang(tg_id)
    template = TEXTS.get(lang, TEXTS["uz"]).get(key, TEXTS["uz"].get(key, key))
    return template.format(**kwargs) if kwargs else template


@bot.message_handler(commands=["start", "lang"])
def cmd_start(message):
    kb = types.InlineKeyboardMarkup(row_width=3)
    kb.add(
        types.InlineKeyboardButton("O'zbekcha", callback_data="setlang_uz"),
        types.InlineKeyboardButton("Русский", callback_data="setlang_ru"),
        types.InlineKeyboardButton("English", callback_data="setlang_en"),
    )
    bot.reply_to(message, t(message.from_user.id, "choose_lang"), reply_markup=kb)


@bot.message_handler(commands=["help"])
def cmd_help(message):
    uid = message.from_user.id
    if not is_owner(uid):
        bot.reply_to(message, t(uid, "not_owner"), parse_mode="HTML")
        return
    bot.reply_to(message, t(uid, "help_text"), parse_mode="HTML")


@bot.callback_query_handler(func=lambda call: call.data.startswith("setlang_"))
def cb_set_lang(call):
    lang = call.data.replace("setlang_", "", 1).strip()
    tg_id = call.from_user.id
    if set_user_lang(tg_id, lang):
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, t(tg_id, "lang_saved"), parse_mode="HTML")
    else:
        bot.answer_callback_query(call.id, "Error")


@bot.message_handler(commands=["addadmin"])
def cmd_addadmin(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].strip().isdigit():
        bot.reply_to(message, t(uid, "usage_addadmin"), parse_mode="HTML")
        return
    target_id = parts[1].strip()
    if db_patch("bot_admins", {target_id: True}):
        bot.reply_to(message, t(uid, "tg_admin_added", tid=target_id), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["deladmin"])
def cmd_deladmin(message):
    uid = message.from_user.id
    if not is_owner(uid):
        bot.reply_to(message, t(uid, "not_owner"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].strip().isdigit():
        bot.reply_to(message, t(uid, "usage_deladmin"), parse_mode="HTML")
        return
    target_id = parts[1].strip()
    if db_patch("bot_admins", {target_id: False}):
        bot.reply_to(message, t(uid, "tg_admin_removed", tid=target_id), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["givecoin"])
def cmd_givecoin(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 3:
        bot.reply_to(message, t(uid, "usage_givecoin"), parse_mode="HTML")
        return
    pid = parts[1].strip()
    try:
        amount = int(parts[2].strip())
    except ValueError:
        bot.reply_to(message, t(uid, "bad_amount"), parse_mode="HTML")
        return

    player = db_get(f"players/{pid}")
    if not isinstance(player, dict):
        bot.reply_to(message, t(uid, "player_not_found", pid=pid), parse_mode="HTML")
        return

    current_coins = int(player.get("coins", 0) or 0)
    new_coins = current_coins + amount
    if db_patch(f"players/{pid}", {"coins": new_coins}):
        bot.reply_to(
            message,
            t(uid, "coin_given", pid=pid, amount=amount, total=new_coins),
            parse_mode="HTML",
        )
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["giveprime"])
def cmd_giveprime(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, t(uid, "usage_giveprime"), parse_mode="HTML")
        return
    pid = parts[1].strip()
    if db_patch(f"players/{pid}", {"is_prime": True}):
        bot.reply_to(message, t(uid, "prime_given", pid=pid), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["giveadmin"])
def cmd_giveadmin(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, t(uid, "usage_giveadmin"), parse_mode="HTML")
        return
    pid = parts[1].strip()
    if db_patch(f"players/{pid}", {"is_admin": True}):
        bot.reply_to(message, t(uid, "admin_given", pid=pid), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["ban"])
def cmd_ban(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[2].strip():
        bot.reply_to(message, t(uid, "usage_ban"), parse_mode="HTML")
        return
    pid = parts[1].strip()
    reason = parts[2].strip()
    if db_patch(f"players/{pid}", {"banned": True, "ban_reason": reason}):
        bot.reply_to(message, t(uid, "banned_ok", pid=pid, reason=reason), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["unban"])
def cmd_unban(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, t(uid, "usage_unban"), parse_mode="HTML")
        return
    pid = parts[1].strip()
    if db_patch(f"players/{pid}", {"banned": False, "ban_reason": ""}):
        bot.reply_to(message, t(uid, "unbanned_ok", pid=pid), parse_mode="HTML")
    else:
        bot.reply_to(message, t(uid, "db_error"), parse_mode="HTML")


@bot.message_handler(commands=["playerinfo"])
def cmd_playerinfo(message):
    uid = message.from_user.id
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, t(uid, "usage_pinfo"), parse_mode="HTML")
        return

    pid = parts[1].strip()
    player = db_get(f"players/{pid}")
    if not isinstance(player, dict):
        bot.reply_to(message, t(uid, "player_not_found", pid=pid), parse_mode="HTML")
        return

    yes_txt = t(uid, "yes")
    no_txt = t(uid, "no")
    reason = str(player.get("ban_reason", "") or "").strip() or "-"
    msg = t(
        uid,
        "pinfo_card",
        pid=pid,
        name=str(player.get("name", "Guest")),
        coins=int(player.get("coins", 0) or 0),
        prime=yes_txt if bool(player.get("is_prime", False)) else no_txt,
        admin=yes_txt if bool(player.get("is_admin", False)) else no_txt,
        ban=yes_txt if bool(player.get("banned", False)) else no_txt,
        reason=reason,
    )
    bot.reply_to(message, msg, parse_mode="HTML")


@bot.message_handler(commands=["infoban"])
def cmd_infoban(message):
    uid = message.from_user.id
    if not is_bot_admin(uid):
        bot.reply_to(message, t(uid, "no_admin"), parse_mode="HTML")
        return
    players = db_get("players")
    if not isinstance(players, dict):
        bot.reply_to(message, t(uid, "no_banned"), parse_mode="HTML")
        return

    banned_rows = []
    for pid, info in players.items():
        if isinstance(info, dict) and bool(info.get("banned", False)):
            name = str(info.get("name", "Guest"))
            reason = str(info.get("ban_reason", "") or "").strip() or "-"
            banned_rows.append(t(uid, "ban_item", pid=pid, name=name, reason=reason))

    if not banned_rows:
        bot.reply_to(message, t(uid, "no_banned"), parse_mode="HTML")
        return

    header = t(uid, "ban_list_hdr", count=len(banned_rows))
    bot.reply_to(message, header + "\n".join(banned_rows), parse_mode="HTML")


if __name__ == "__main__":
    threading.Thread(target=start_port_server, daemon=True).start()
    while True:
        try:
            bot.infinity_polling(
                skip_pending=True,
                timeout=20,
                long_polling_timeout=20,
            )
        except Exception as e:
            print("Polling error:", e)
            time.sleep(5)
