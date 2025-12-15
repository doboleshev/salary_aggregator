import os
import sys
import json
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Добавляем путь к модулю для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aggregator import SalaryAggregator

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Получаем токен бота из переменной окружения
BOT_TOKEN = os.getenv('BOT_TOKEN', '')
DB_URI = os.getenv('DB_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'sampleDB')
COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'sample_collection')


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start."""
    await update.message.reply_text(
        "Привет! Я бот для агрегации статистических данных о зарплатах.\n\n"
        "Отправь мне JSON с параметрами:\n"
        '{"dt_from": "2022-09-01T00:00:00", "dt_upto": "2022-12-31T23:59:00", "group_type": "month"}\n\n'
        "Поддерживаемые типы группировки: hour, day, month"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений с JSON."""
    try:
        # Парсим JSON из сообщения
        message_text = update.message.text.strip()
        data = json.loads(message_text)
        
        # Проверяем наличие обязательных полей
        required_fields = ['dt_from', 'dt_upto', 'group_type']
        for field in required_fields:
            if field not in data:
                await update.message.reply_text(
                    f"Ошибка: отсутствует обязательное поле '{field}'"
                )
                return
        
        # Проверяем тип группировки
        if data['group_type'] not in ['hour', 'day', 'month']:
            await update.message.reply_text(
                "Ошибка: group_type должен быть 'hour', 'day' или 'month'"
            )
            return
        
        # Создаем агрегатор и выполняем агрегацию
        aggregator = SalaryAggregator(DB_URI, DB_NAME, COLLECTION_NAME)
        try:
            result = aggregator.aggregate(
                data['dt_from'],
                data['dt_upto'],
                data['group_type']
            )
            
            # Отправляем результат в формате JSON
            response = json.dumps(result, ensure_ascii=False, indent=2)
            await update.message.reply_text(f"```json\n{response}\n```", parse_mode='Markdown')
        finally:
            aggregator.close()
            
    except json.JSONDecodeError:
        await update.message.reply_text(
            "Ошибка: неверный формат JSON. Проверьте синтаксис."
        )
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {e}", exc_info=True)
        await update.message.reply_text(
            f"Произошла ошибка при обработке запроса: {str(e)}"
        )


def main():
    """Запуск бота."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN не установлен! Установите переменную окружения BOT_TOKEN.")
        return
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Запускаем бота
    logger.info("Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()

