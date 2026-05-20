from flask import Flask, render_template, request, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
import bcrypt

app = Flask(__name__)
app.secret_key = 'gameshop-secret-key-2026'

# НАСТРОЙКИ БАЗЫ ДАННЫХ
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ==================================================
# ДЕКОРАТОР ДЛЯ ЗАЩИТЫ МАРШРУТОВ
# ==================================================
def login_required(f):
    """
    Декоратор для маршрутов, требующих авторизации.
    Если пользователь не авторизован — перенаправляет на страницу входа.
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


# ==================================================
# МОДЕЛЬ ПОЛЬЗОВАТЕЛЯ (с хэшированием bcrypt)
# ==================================================
class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    bio = db.Column(db.Text, nullable=True)  # О себе
    avatar = db.Column(db.String(200), nullable=True)  # Аватар (URL)
    is_active = db.Column(db.Boolean, default=True)  # Активен ли аккаунт

    def set_password(self, password):
        """Хэширует пароль с помощью bcrypt"""
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        self.password_hash = hashed.decode('utf-8')

    def check_password(self, password):
        """Проверяет введённый пароль с хэшем в базе"""
        password_bytes = password.encode('utf-8')
        stored_hash_bytes = self.password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, stored_hash_bytes)

    def get_full_info(self):
        """Возвращает словарь с полной информацией о пользователе"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'bio': self.bio or 'Пользователь пока ничего не рассказал о себе',
            'avatar': self.avatar or '/static/default-avatar.png',
            'created_at': self.created_at.strftime('%d.%m.%Y'),
            'last_login': self.last_login.strftime('%d.%m.%Y %H:%M') if self.last_login else 'Ни разу',
            'is_active': self.is_active
        }

    def update_last_login(self):
        """Обновляет время последнего входа"""
        self.last_login = datetime.utcnow()
        db.session.commit()

    def update_profile(self, bio=None, avatar=None):
        """Обновляет профиль пользователя"""
        if bio is not None:
            self.bio = bio
        if avatar is not None:
            self.avatar = avatar
        db.session.commit()

    @staticmethod
    def get_by_username(username):
        """Находит пользователя по имени"""
        return User.query.filter_by(username=username).first()

    @staticmethod
    def get_by_email(email):
        """Находит пользователя по email"""
        return User.query.filter_by(email=email).first()

    def __repr__(self):
        return f'<User {self.username}>'


# ==================================================
# МОДЕЛЬ ОБРАТНОЙ СВЯЗИ
# ==================================================
class Feedback(db.Model):
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ==================================================
# СЧЁТЧИК ПОСЕЩЕНИЙ
# ==================================================
@app.before_request
def count_visits():
    if 'visit_count' in session:
        session['visit_count'] = session['visit_count'] + 1
    else:
        session['visit_count'] = 1

    session['last_visit'] = datetime.now().strftime('%d.%m.%Y %H:%M')


# ==================================================
# СТРАНИЦЫ
# ==================================================
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/games')
def games():
    return render_template('games.html')


# ==================================================
# РЕГИСТРАЦИЯ (с хэшированием bcrypt)
# ==================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        # Проверяем, существует ли пользователь
        existing_user = User.get_by_username(username)
        if existing_user:
            return "Пользователь с таким именем уже существует!"

        existing_email = User.get_by_email(email)
        if existing_email:
            return "Пользователь с таким email уже существует!"

        # Создаём нового пользователя с хэшированным паролем
        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        # Автоматический вход после регистрации
        session['username'] = username
        session['user_id'] = new_user.id
        session['registered_date'] = datetime.now().strftime('%d.%m.%Y')

        return redirect(url_for('index'))

    return render_template('register.html')


# ==================================================
# ВХОД (с проверкой bcrypt)
# ==================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Ищем пользователя в базе
        user = User.get_by_username(username)

        # Проверяем: существует ли пользователь и правильный ли пароль
        if user and user.check_password(password):
            session['username'] = username
            session['user_id'] = user.id
            session['registered_date'] = user.created_at.strftime(
                '%d.%m.%Y') if user.created_at else datetime.now().strftime('%d.%m.%Y')

            user.update_last_login()

            return redirect(url_for('index'))
        else:
            return "Неверное имя пользователя или пароль!"

    return render_template('login.html')


# ==================================================
# ВЫХОД
# ==================================================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


# ==================================================
# ЛИЧНЫЙ КАБИНЕТ (ПРОФИЛЬ) - ЗАЩИЩЁННЫЙ МАРШРУТ
# ==================================================
@app.route('/profile')
@login_required
def profile():
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('login'))

    return render_template('profile.html', user=user.get_full_info())


# ==================================================
# РЕДАКТИРОВАНИЕ ПРОФИЛЯ - ЗАЩИЩЁННЫЙ МАРШРУТ
# ==================================================
@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('login'))

    if request.method == 'POST':
        new_username = request.form.get('username')
        new_email = request.form.get('email')
        new_bio = request.form.get('bio')
        new_password = request.form.get('new_password')

        # Проверяем уникальность нового имени
        if new_username != user.username:
            existing_user = User.get_by_username(new_username)
            if existing_user:
                return "Пользователь с таким именем уже существует!"

        # Проверяем уникальность нового email
        if new_email != user.email:
            existing_email = User.get_by_email(new_email)
            if existing_email:
                return "Пользователь с таким email уже существует!"

        # Обновляем данные
        user.username = new_username
        user.email = new_email
        user.bio = new_bio

        # Обновляем пароль, если указан
        if new_password and len(new_password) >= 4:
            user.set_password(new_password)

        db.session.commit()

        # Обновляем имя в сессии
        session['username'] = user.username

        return redirect(url_for('profile'))

    return render_template('edit_profile.html', user=user)


# ==================================================
# СЕКРЕТНАЯ СТРАНИЦА (только для авторизованных)
# ==================================================
@app.route('/secret')
@login_required
def secret_page():
    return """
    <div style="max-width: 600px; margin: 50px auto; text-align: center; font-family: Arial;">
        <h1>🔐 Секретная страница</h1>
        <p>Только авторизованные пользователи могут это видеть!</p>
        <p>👋 Привет, {}!</p>
        <a href="/profile" style="color: #667eea;">→ В профиль</a>
        <br><br>
        <a href="/games" style="color: #667eea;">← В магазин</a>
    </div>
    """.format(session.get('username', 'Гость'))


# ==================================================
# ОБРАТНАЯ СВЯЗЬ
# ==================================================
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        new_feedback = Feedback(
            name=name,
            email=email,
            message=message
        )
        db.session.add(new_feedback)
        db.session.commit()

        session['feedback_sent'] = True
        return redirect(url_for('feedback'))

    return render_template('feedback.html')


# ==================================================
# ВОССТАНОВЛЕНИЕ ПАРОЛЯ
# ==================================================
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.get_by_email(email)

        if not user:
            return render_template('forgot_password.html',
                                   error="Пользователь с таким email не найден!")

        # В реальном проекте здесь отправляют email
        # Для обучения просто показываем форму сброса
        return render_template('forgot_password.html',
                               reset_mode=True, email=email)

    return render_template('forgot_password.html')


@app.route('/reset_password', methods=['POST'])
def reset_password():
    email = request.form.get('email')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')

    if new_password != confirm_password:
        return render_template('forgot_password.html',
                               error="Пароли не совпадают!",
                               reset_mode=True, email=email)

    if len(new_password) < 4:
        return render_template('forgot_password.html',
                               error="Пароль должен быть не менее 4 символов!",
                               reset_mode=True, email=email)

    user = User.get_by_email(email)
    if user:
        user.set_password(new_password)
        db.session.commit()
        return render_template('forgot_password.html',
                               message="Пароль успешно изменён! Теперь вы можете войти.")

    return render_template('forgot_password.html', error="Ошибка при сбросе пароля!")


# ==================================================
# API ДЛЯ КОРЗИНЫ
# ==================================================
@app.route('/api/cart', methods=['GET', 'POST', 'DELETE'])
def api_cart():
    if 'user_id' not in session:
        return {'error': 'Unauthorized'}, 401

    if request.method == 'GET':
        cart = session.get('cart', [])
        return {'cart': cart}

    elif request.method == 'POST':
        cart = session.get('cart', [])
        item = request.json

        existing = next((i for i in cart if i['id'] == item['id']), None)
        if existing:
            existing['quantity'] = existing.get('quantity', 1) + 1
        else:
            item['quantity'] = 1
            cart.append(item)

        session['cart'] = cart
        return {'success': True, 'cart': cart}

    elif request.method == 'DELETE':
        session['cart'] = []
        return {'success': True}


# ==================================================
# API ДЛЯ ПОЛЬЗОВАТЕЛЯ
# ==================================================
@app.route('/api/user')
def api_user():
    if 'user_id' in session:
        return {
            'username': session.get('username'),
            'user_id': session.get('user_id'),
            'visit_count': session.get('visit_count', 0),
            'registered_date': session.get('registered_date'),
            'last_visit': session.get('last_visit')
        }
    return {'username': None}


# ==================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ==================================================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("=" * 50)
        print("✅ База данных GameShop готова!")
        print("📁 Таблицы:", list(db.metadata.tables.keys()))
        print("🔐 Хэширование паролей (bcrypt) включено!")
        print("🛡️ Защищённые маршруты работают!")
        print("=" * 50)
    app.run(debug=True)