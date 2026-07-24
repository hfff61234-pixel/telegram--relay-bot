import os
from flask import Flask
from threading import Thread

from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters
)


# =========================
# Web 保活
# =========================

app_web = Flask(__name__)


@app_web.route("/")
def home():
    return "Bot is running"


def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(
        host="0.0.0.0",
        port=port
    )


# =========================
# 配置
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))


# 保存用户ID
user_map = {}


# =========================
# 消息处理
# =========================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    print("收到更新:", update)

    if not update.message:
        return


    user = update.effective_user
    chat_id = update.effective_chat.id
    text = update.message.text or ""


    print(
        f"收到消息 用户:{user.id} 内容:{text}"
    )


    # 普通用户发送
    if chat_id != OWNER_ID:

        user_map[user.id] = chat_id


        msg = (
            "👤 新消息\n\n"
            f"用户ID: {user.id}\n"
            f"用户名: @{user.username if user.username else '无'}\n\n"
            f"内容:\n{text}"
        )


        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=msg
        )


    # 管理员回复
    else:

        if user_map:

            target = list(user_map.values())[-1]


            await context.bot.send_message(
                chat_id=target,
                text=text
            )

        else:

            await context.bot.send_message(
                chat_id=OWNER_ID,
                text="暂无用户消息"
            )



# =========================
# 主程序
# =========================

def main():

    if not BOT_TOKEN:
        raise ValueError(
            "BOT_TOKEN 环境变量未设置"
        )


    if OWNER_ID == 0:
        raise ValueError(
            "OWNER_ID 环境变量未设置"
        )


    print("Bot 正在启动...")


    # 启动网页服务
    Thread(
        target=run_web,
        daemon=True
    ).start()



    application = (
        Application
        .builder()
        .token(BOT_TOKEN)
        .build()
    )


    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )


    print("Bot 已启动，等待消息...")


    application.run_polling(
        drop_pending_updates=True,
        allowed_updates=Update.ALL_TYPES
    )



if __name__ == "__main__":
    main()