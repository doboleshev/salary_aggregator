from datetime import datetime, timedelta
from typing import Dict, List
from pymongo import MongoClient
from collections import defaultdict


class SalaryAggregator:
    """Класс для агрегации статистических данных о зарплатах сотрудников."""
    
    def __init__(self, db_uri: str = "mongodb://localhost:27017/", db_name: str = "sampleDB", collection_name: str = "sample_collection"):
        """
        Инициализация агрегатора.
        
        Args:
            db_uri: URI подключения к MongoDB
            db_name: Имя базы данных
            collection_name: Имя коллекции с данными о зарплатах
        """
        self.client = MongoClient(db_uri)
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]
    
    def aggregate(self, dt_from: str, dt_upto: str, group_type: str) -> Dict[str, List]:
        """
        Агрегирует данные о зарплатах по указанному временному промежутку.
        
        Args:
            dt_from: Дата и время старта агрегации в ISO формате
            dt_upto: Дата и время окончания агрегации в ISO формате
            group_type: Тип агрегации (hour, day, month)
        
        Returns:
            Словарь с ключами 'dataset' (массив сумм) и 'labels' (массив дат в ISO формате)
        """
        # Парсим даты и нормализуем (убираем timezone для единообразия)
        start_date = datetime.fromisoformat(dt_from.replace('Z', '+00:00') if 'Z' in dt_from else dt_from)
        if start_date.tzinfo is not None:
            start_date = start_date.replace(tzinfo=None)
        end_date = datetime.fromisoformat(dt_upto.replace('Z', '+00:00') if 'Z' in dt_upto else dt_upto)
        if end_date.tzinfo is not None:
            end_date = end_date.replace(tzinfo=None)
        
        # Генерируем все временные метки для группировки
        labels = self._generate_labels(start_date, end_date, group_type)
        
        # Получаем данные из базы данных
        query = {
            "dt": {
                "$gte": start_date,
                "$lte": end_date
            }
        }
        
        # Агрегируем данные по группам
        aggregated_data = defaultdict(int)
        
        # Получаем все записи в диапазоне
        records = self.collection.find(query)
        
        for record in records:
            record_date = record["dt"]
            if isinstance(record_date, str):
                record_date = datetime.fromisoformat(record_date.replace('Z', '+00:00') if 'Z' in record_date else record_date)
            
            # Нормализуем timezone (убираем для единообразия)
            if record_date.tzinfo is not None:
                record_date = record_date.replace(tzinfo=None)
            
            # Определяем ключ группировки
            group_key = self._get_group_key(record_date, group_type)
            
            # Добавляем значение к соответствующей группе
            aggregated_data[group_key] += record.get("value", 0)
        
        # Формируем dataset и labels
        dataset = []
        result_labels = []
        
        for label in labels:
            label_key = self._get_group_key(label, group_type)
            dataset.append(aggregated_data.get(label_key, 0))
            # Форматируем дату в ISO формат без timezone
            result_labels.append(label.isoformat())
        
        return {
            "dataset": dataset,
            "labels": result_labels
        }
    
    def _generate_labels(self, start_date: datetime, end_date: datetime, group_type: str) -> List[datetime]:
        """
        Генерирует список временных меток для группировки.
        
        Args:
            start_date: Начальная дата
            end_date: Конечная дата
            group_type: Тип группировки (hour, day, month)
        
        Returns:
            Список дат для группировки
        """
        labels = []
        current = self._round_to_period(start_date, group_type)
        end = self._round_to_period(end_date, group_type)
        
        if group_type == "hour":
            while current <= end:
                labels.append(current)
                current += timedelta(hours=1)
        elif group_type == "day":
            while current <= end:
                labels.append(current)
                current += timedelta(days=1)
        elif group_type == "month":
            while current <= end:
                labels.append(current)
                # Переходим к следующему месяцу
                if current.month == 12:
                    current = current.replace(year=current.year + 1, month=1)
                else:
                    current = current.replace(month=current.month + 1)
        
        return labels
    
    def _round_to_period(self, dt: datetime, group_type: str) -> datetime:
        """
        Округляет дату до начала периода группировки.
        
        Args:
            dt: Исходная дата
            group_type: Тип группировки
        
        Returns:
            Округленная дата
        """
        if group_type == "hour":
            return dt.replace(minute=0, second=0, microsecond=0)
        elif group_type == "day":
            return dt.replace(hour=0, minute=0, second=0, microsecond=0)
        elif group_type == "month":
            return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return dt
    
    def _get_group_key(self, dt: datetime, group_type: str) -> datetime:
        """
        Получает ключ группировки для даты.
        
        Args:
            dt: Дата
            group_type: Тип группировки
        
        Returns:
            Ключ группировки (округленная дата)
        """
        return self._round_to_period(dt, group_type)
    
    def close(self):
        """Закрывает соединение с базой данных."""
        self.client.close()
