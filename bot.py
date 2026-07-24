import os
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

OWNER_ID = int(os.getenv("OWNER_ID", "0"))

# 保存用户ID和聊天ID的对应关系
user_map = {}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user = update.effective_user
    chat_id = update.effective_chat.id
    text = update.message.text or ""

    # 用户给机器人发消息
    if chat_id != OWNER_ID:
        user_map[user.id] = chat_id

        message = (
            "👤 新消息\n\n"
            f"用户ID: {user.id}\n"
            f"用户名: @{user.username if user.username else '无'}\n\n"
            f"内容:\n{text}"
        )

        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=message
        )

    # 你回复机器人
    else:
        if user_map:
            target_chat = list(user_map.values())[-1]

            await context.bot.send_message(
                chat_id=target_chat,
                text=text
            )


def main():
    token = os.getenv("BOT_TOKEN")

    app = Application.builder().token(token).build()

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    app.run_polling()


if name == "main":
    main()
