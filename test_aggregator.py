from datetime import datetime
from aggregator import SalaryAggregator

# Тест генерации меток
def test_label_generation():
    """Тестирует генерацию меток для разных типов группировки."""
    aggregator = SalaryAggregator()
    
    # Тест для месяца
    start = datetime.fromisoformat("2022-09-01T00:00:00")
    end = datetime.fromisoformat("2022-12-31T23:59:00")
    labels = aggregator._generate_labels(start, end, "month")
    print("Месяцы:")
    for label in labels:
        print(f"  {label.isoformat()}")
    print(f"Всего: {len(labels)}")
    print()
    
    # Тест для дня
    start = datetime.fromisoformat("2022-10-01T00:00:00")
    end = datetime.fromisoformat("2022-11-30T23:59:00")
    labels = aggregator._generate_labels(start, end, "day")
    print("Дни (первые 5 и последние 5):")
    for i, label in enumerate(labels):
        if i < 5 or i >= len(labels) - 5:
            print(f"  {label.isoformat()}")
    print(f"Всего: {len(labels)}")
    print()
    
    # Тест для часа
    start = datetime.fromisoformat("2022-02-01T00:00:00")
    end = datetime.fromisoformat("2022-02-02T00:00:00")
    labels = aggregator._generate_labels(start, end, "hour")
    print("Часы:")
    for label in labels:
        print(f"  {label.isoformat()}")
    print(f"Всего: {len(labels)}")
    print()
    
    aggregator.close()

if __name__ == "__main__":
    test_label_generation()

