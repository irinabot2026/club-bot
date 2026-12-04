import logging
import os
import threading
import asyncio
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InputMediaPhoto, InputMediaVideo
from telegram.ext import Application, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ОБЯЗАТЕЛЬНО ВСТАВЬТЕ ВАШ ТОКЕН В КАВЫЧКИ НИЖЕ
TOKEN = "9087345339:AAFhku0SAehaKqdtOfoyUkujnBhsEnqJsT8"

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Bot is running')

def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    httpd = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    httpd.serve_forever()

# Временное хранилище для альбомов
album_cache = defaultdict(list)

async def process_album(media_group_id, chat_id, context):
    # Ждем 2 секунды, чтобы собрать все фото из альбома
    await asyncio.sleep(2) 
    items = album_cache.pop(media_group_id, [])
    if not items:
        return
    
    media_group = []
    for item in items:
        if item['type'] == 'photo':
            media_group.append(InputMediaPhoto(media=item['file_id'], caption=""))
        elif item['type'] == 'video':
            media_group.append(InputMediaVideo(media=item['file_id'], caption=""))
            
    if media_group:
        try:
            await context.bot.send_media_group(chat_id=chat_id, media=media_group)
        except Exception as e:
            print(f"Ошибка при отправке альбома: {e}")

async def clean_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg:
        return

    # Если это часть альбома (медиагруппы)
    if msg.media_group_id:
        file_id = None
        item_type = None
        if msg.photo:
            file_id = msg.photo[-1].file_id
            item_type = 'photo'
        elif msg.video:
            file_id = msg.video.file_id
            item_type = 'video'
            
        if file_id:
            album_cache[msg.media_group_id].append({'file_id': file_id, 'type': item_type})
            # Если это первое фото в группе, запускаем таймер обработки
            if len(album_cache[msg.media_group_id]) == 1:
                asyncio.create_task(process_album(msg.media_group_id, msg.chat_id, context))
            return

    # Если это одиночное фото/видео
    if msg.photo or msg.video or msg.document or msg.audio:
        try:
            await context.bot.copy_message(
                chat_id=msg.chat_id,
                from_chat_id=msg.chat_id,
                message_id=msg.message_id,
                caption=""
            )
        except Exception as e:
            await msg.reply_text(f"Ошибка: {e}")
    else:
        await msg.reply_text("Пожалуйста, перешлите мне сообщение с фото или видео.")

def main() -> None:
    threading.Thread(target=run_dummy_server, daemon=True).start()
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, clean_media))
    application.run_polling()

if __name__ == "__main__":
    main()
