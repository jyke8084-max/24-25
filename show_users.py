# show_users.py
from app import app, db
from app import User

with app.app_context():
    all_users = User.query.all()

    print("=" * 60)
    print("📋 СПИСОК ПОЛЬЗОВАТЕЛЕЙ В БАЗЕ ДАННЫХ")
    print("=" * 60)

    if not all_users:
        print("⚠️ В базе данных пока нет пользователей!")
    else:
        for user in all_users:
            print(f"\n👤 Пользователь #{user.id}")
            print(f"   ├─ Имя: {user.username}")
            print(f"   ├─ Email: {user.email}")
            print(f"   ├─ Хэш пароля: {user.password_hash[:40]}...")
            print(f"   ├─ Любимая игра: {user.favorite_game or 'не выбрана'}")
            print(f"   ├─ Дата регистрации: {user.created_at}")
            print(f"   └─ Последний вход: {user.last_login or 'никогда'}")
            print("-" * 40)

        print(f"\n📊 ИТОГО: {len(all_users)} пользователь(ей)")

    print("=" * 60)