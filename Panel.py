import os
import requests
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN", "SIZNING_BOT_TOKENINGIZ")
ADMIN_TG_IDS = {8075439463}  # O'zingizning Telegram ID ingiz
FIREBASE_URL = "https://gense-survival-default-rtdb.europe-west1.firebasedatabase.app"

bot = telebot.TeleBot(BOT_TOKEN)


def patch_player(player_id: str, data: dict) -> bool:
    resp = requests.patch(f"{FIREBASE_URL}/players/{player_id}.json", json=data, timeout=10)
    return resp.status_code == 200


@bot.message_handler(commands=["giveprime"])
def give_prime(message):
    if message.from_user.id not in ADMIN_TG_IDS:
        bot.reply_to(message, "Sizda admin huquqi yo'q.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "Ishlatish: `/giveprime <player_id>`", parse_mode="Markdown")
        return
    pid = parts[1].strip()
    if patch_player(pid, {"is_prime": True}):
        bot.reply_to(message, f"`{pid}` o'yinchiga *PRIME* berildi!", parse_mode="Markdown")
    else:
        bot.reply_to(message, "Xatolik yuz berdi.")


@bot.message_handler(commands=["giveadmin"])
def give_admin(message):
    if message.from_user.id not in ADMIN_TG_IDS:
        bot.reply_to(message, "Sizda admin huquqi yo'q.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "Ishlatish: `/giveadmin <player_id>`", parse_mode="Markdown")
        return
    pid = parts[1].strip()
    if patch_player(pid, {"is_admin": True}):
        bot.reply_to(message, f"`{pid}` o'yinchi *ADMIN* qilindi!", parse_mode="Markdown")
    else:
        bot.reply_to(message, "Xatolik yuz berdi.")


bot.infinity_polling()
  
