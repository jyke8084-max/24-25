# add_user.py
from app import app, db
from app import User
from datetime import datetime

with app.app_context():
    existing_user = User.query.filter_by(username="testuser").first()

    if existing_user:
        print("⚠️ Пользователь testuser уже существует!")
    else:
        new_user = User(username="testuser", email="test@example.com")
        new_user.set_password("123456")  # Хэшируем пароль!
        new_user.favorite_game = "Cyberpunk 2077"

        db.session.add(new_user)
        db.session.commit()

        print("=" * 50)
        print("✅ Тестовый пользователь успешно добавлен!")
        print("=" * 50)
        print(f"   ID: {new_user.id}")
        print(f"   Имя: {new_user.username}")
        print(f"   Email: {new_user.email}")
        print(f"   Пароль: 123456")
        print(f"   Хэш пароля: {new_user.password_hash[:30]}...")
        print("=" * 50)