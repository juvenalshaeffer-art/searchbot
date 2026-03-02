from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import config
from database import db
from processors import get_processor
from utils import logger
import os
from datetime import datetime

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Бот готов.\nЗагрузите файл (только админ) или напишите запрос для поиска.")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    logger.info(f"Попытка загрузки от пользователя {user_id}")
    
    if user_id not in config.ADMIN_IDS:
        logger.warning(f"Отказано в загрузке пользователю {user_id}")
        await update.message.reply_text("❌ Доступ запрещен. Загрузка только для админов.")
        return

    doc = update.message.document
    file_size_mb = doc.file_size / (1024 * 1024)
    
    if file_size_mb > config.MAX_FILE_SIZE_MB:
        await update.message.reply_text(f"❌ Файл слишком большой ({file_size_mb:.1f} МБ). Максимум {config.MAX_FILE_SIZE_MB} МБ.")
        return
    
    file_name = doc.file_name
    processor = get_processor(file_name)
    
    if not processor:
        await update.message.reply_text(f"❌ Формат не поддерживается.")
        return

    file_path = config.DOWNLOADS_DIR / file_name
    try:
        file = await context.bot.get_file(doc.file_id)
        await file.download_to_drive(file_path)
        logger.info(f"Файл {file_name} загружен")
        
        await update.message.reply_text(f"⏳ Обрабатываю {file_name}...")
        
        chunks = processor(str(file_path))
        if not chunks:
            await update.message.reply_text("⚠️ Файл пуст или не читается.")
            return

        db.add_documents(chunks, {
            "filename": file_name,
            "user_id": user_id,
            "date": datetime.now().isoformat()
        })
        await update.message.reply_text(f"✅ Готово! Добавлено {len(chunks)} фрагментов.")
        logger.info(f"Файл {file_name} успешно обработан")
        
    except Exception as e:
        logger.error(f"Ошибка обработки файла {file_name}: {e}", exc_info=True)
        await update.message.reply_text("❌ Ошибка обработки. Проверьте логи.")
    finally:
        if file_path.exists():
            os.remove(file_path)
            logger.debug(f"Временный файл {file_name} удален")

async def handle_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    logger.info(f"Поиск по запросу: {query}")
    
    try:
        results = db.search(query, limit=5)
        if not results:
            await update.message.reply_text("🔍 Ничего не найдено.")
            return

        response = f"🔍 Найдено {len(results)} совпадений:\n\n"
        for r in results:
            response += f"📄 **Файл:** `{r['filename']}`\n📝 **Текст:** {r['text'][:200]}...\n🎯 **Точность:** {r['score']:.2f}\n\n"
        
        await update.message.reply_text(response, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Ошибка поиска: {e}", exc_info=True)
        await update.message.reply_text("❌ Ошибка поиска. Попробуйте позже.")

def main():
    logger.info("🚀 Запуск бота...")
    app = Application.builder().token(config.BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_search))
    
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()
