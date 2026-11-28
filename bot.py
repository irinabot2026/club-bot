import logging
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ОБЯЗАТЕЛЬНО ВСТАВЬТЕ ВАШ ТОКЕН В КАВЫЧКИ НИЖЕ
TOKEN = "9087345339:AAG6xnIowGf-79gbqk0G_2sbrI0aBqljgsw" 

# Этот мини-сервер нужен только для того, чтобы Render увидел порт и дал статус Live
class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Bot is running')

def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    httpd = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    httpd.serve_forever()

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
    # Запускаем сервер в фоне, чтобы Render был доволен
    threading.Thread(target=run_dummy_server, daemon=True).start()

    # Запускаем самого бота
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(~filters.COMMAND, clean_media))
    application.run_polling()

if __name__ == "__main__":
    main()
