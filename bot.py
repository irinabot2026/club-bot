import logging
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ОБЯЗАТЕЛЬНО ВСТАВЬТЕ ВАШ ТОКЕН В КАВЫЧКИ НИЖЕ
TOKEN = "9087345339:AAG6xnIowGf-79gbqk0G_2sbrI0aBqljgsw"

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
    # Используем effective_message, чтобы бот видел пересланные сообщения
    msg = update.effective_message
    if not msg:
        return

    # Проверяем, есть ли во входящем сообщении медиа
    if not (msg.photo or msg.video or msg.document or msg.audio):
        await msg.reply_text("Пожалуйста, перешлите мне сообщение с фото или видео.")
        return

    try:
        # Копируем сообщение без текста (remove_caption=True)
        await context.bot.copy_message(
            chat_id=msg.chat_id,
            from_chat_id=msg.chat_id,
            message_id=msg.message_id,
            remove_caption=True 
        )
    except Exception as e:
        await msg.reply_text(f"Ошибка при копировании: {e}")

def main() -> None:
    # Запускаем фоновый сервер для Render
    threading.Thread(target=run_dummy_server, daemon=True).start()

    application = Application.builder().token(TOKEN).build()
    # Обрабатываем все сообщения, кроме команд
    application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, clean_media))
    application.run_polling()

if __name__ == "__main__":
    main()
