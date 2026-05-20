# create_db.py
# Скрипт для пересоздания таблиц с новыми полями
# ВНИМАНИЕ! Удаляет все старые данные!

from app import app, db

with app.app_context():
    # Удаляем все таблицы
    db.drop_all()
    print("🗑️ Старые таблицы удалены")

    # Создаём таблицы заново с новыми полями
    db.create_all()
    print("✅ Новые таблицы созданы")

    print("=" * 50)
    print("⚠️ ВНИМАНИЕ! Все старые данные удалены!")
    print("📁 Созданные таблицы:", list(db.metadata.tables.keys()))
    print("🔐 bcrypt хэширование включено!")
    print("=" * 50)