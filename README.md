# Агрегатор статистических данных о зарплатах

Проект для агрегации статистических данных о зарплатах сотрудников по временным промежуткам с Telegram-ботом для взаимодействия.

## Описание

Система позволяет агрегировать данные о зарплатах по следующим временным промежуткам:
- **hour** - группировка по часам
- **day** - группировка по дням
- **month** - группировка по месяцам

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Убедитесь, что MongoDB запущена и доступна

3. Установите переменные окружения:
```bash
export BOT_TOKEN="your_telegram_bot_token"
export DB_URI="mongodb://localhost:27017/"
export DB_NAME="sampleDB"
export DB_COLLECTION="sample_collection"
```

Для Windows PowerShell:
```powershell
$env:BOT_TOKEN="your_telegram_bot_token"
$env:DB_URI="mongodb://localhost:27017/"
$env:DB_NAME="sampleDB"
$env:COLLECTION_NAME="sample_collection"
```

## Структура данных в MongoDB

Коллекция должна содержать документы следующего формата:
```json
{
    "dt": "2022-09-01T00:00:00",
    "value": 100000
}
```

Где:
- `dt` - дата и время в ISO формате
- `value` - сумма выплаты

## Использование

### Запуск Telegram-бота

```bash
python bot.py
```

### Использование через бота

Отправьте боту JSON сообщение с параметрами:
```json
{
    "dt_from": "2022-09-01T00:00:00",
    "dt_upto": "2022-12-31T23:59:00",
    "group_type": "month"
}
```

Бот вернет результат в формате:
```json
{
    "dataset": [5906586, 5515874, 5889803, 6092634],
    "labels": ["2022-09-01T00:00:00", "2022-10-01T00:00:00", "2022-11-01T00:00:00", "2022-12-01T00:00:00"]
}
```

### Использование напрямую (без бота)

```python
from aggregator import SalaryAggregator

aggregator = SalaryAggregator(
    db_uri="mongodb://localhost:27017/",
    db_name="sampleDB",
    collection_name="sample_collection"
)

result = aggregator.aggregate(
    dt_from="2022-09-01T00:00:00",
    dt_upto="2022-12-31T23:59:00",
    group_type="month"
)

print(result)
aggregator.close()
```

## Примеры запросов

### Группировка по месяцам
```json
{
    "dt_from": "2022-09-01T00:00:00",
    "dt_upto": "2022-12-31T23:59:00",
    "group_type": "month"
}
```

### Группировка по дням
```json
{
    "dt_from": "2022-10-01T00:00:00",
    "dt_upto": "2022-11-30T23:59:00",
    "group_type": "day"
}
```

### Группировка по часам
```json
{
    "dt_from": "2022-02-01T00:00:00",
    "dt_upto": "2022-02-02T00:00:00",
    "group_type": "hour"
}
```

## Получение токена Telegram-бота

1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен и установите его в переменную окружения `BOT_TOKEN`

