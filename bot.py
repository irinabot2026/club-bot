import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TOKEN = "9087345339:AAG6xnIowGf-79gbqk0G_2sbrI0aBqljgsw"

async def clean_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not (update.message.photo or update.message.video or update.message.document or update.message.audio):
        await update.message.reply_text("Пожалуйста, перешлите мне сообщение с фото или видео.")
        return

    await context.bot.copy_message(
        chat_id=update.effective_chat.id,
        from_chat_id=update.effective_chat.id,
        message_id=update.message.message_id,
        remove_caption=True 
    )

def main() -> None:
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(~filters.COMMAND, clean_media))
    application.run_polling()

if __name__ == "__main__":
    main()
