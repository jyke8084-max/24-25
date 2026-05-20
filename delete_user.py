# delete_user.py
from app import app, db
from app import User


def delete_user_by_username(username):
    with app.app_context():
        user = User.query.filter_by(username=username).first()

        if user:
            db.session.delete(user)
            db.session.commit()
            print(f"✅ Пользователь '{username}' успешно удалён!")
            return True
        else:
            print(f"⚠️ Пользователь '{username}' не найден!")
            return False


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        delete_user_by_username(sys.argv[1])
    else:
        print("=" * 50)
        print("❓ Как использовать:")
        print("   python delete_user.py <имя_пользователя>")
        print("   Пример: python delete_user.py рамиль")
        print("=" * 50)