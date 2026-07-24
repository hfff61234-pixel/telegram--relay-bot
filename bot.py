import os
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

app_web = Flask(__name__)

@app_web.route("/")
def home():
    return "Bot is running"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(host="0.0.0.0", port=port)

OWNER_ID = int(os.getenv("OWNER_ID", "0"))

user_map = {}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user = update.effective_user
    chat_id = update.effective_chat.id
    text = update.message.text or ""

    if chat_id != OWNER_ID:
        user_map[user.id] = chat_id

        msg = (
            f"👤 新消息\n\n"
            f"用户ID: {user.id}\n"
            f"用户名: @{user.username if user.username else '无'}\n\n"
            f"内容:\n{text}"
        )

        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=msg
        )

    else:
        if user_map:
            target = list(user_map.values())[-1]
            await context.bot.send_message(
                chat_id=target,
                text=text
            )


def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN 环境变量未设置")

    Thread(target=run_web).start()

    bot = Application.builder().token(token).build()

    bot.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    bot.run_polling()


if __name__ == "__main__":
    main()
