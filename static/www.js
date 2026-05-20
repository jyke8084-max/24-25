// ==================================================
// ОБЩИЕ ПЕРЕМЕННЫЕ И ФУНКЦИИ ДЛЯ ВСЕГО САЙТА
// ==================================================

// Глобальная переменная для текущего пользователя (устанавливается из base.html)
// Не объявляем здесь, чтобы не конфликтовать - используем window.currentUser

// ==================================================
// КОРЗИНА (ОБЩАЯ ФУНКЦИОНАЛЬНОСТЬ)
// ==================================================

// Обновление счётчика корзины
function updateCartCount() {
    fetch('/api/cart')
        .then(res => res.json())
        .then(data => {
            const cart = data.cart || [];
            const count = cart.reduce((sum, item) => sum + (item.quantity || 1), 0);
            const badge = document.getElementById('cartCount');
            if (badge) badge.innerText = count;
        })
        .catch(err => console.error("Ошибка получения корзины:", err));
}

// Открытие корзины
function openCart() {
    const currentUser = window.currentUser || null;

    if (!currentUser) {
        alert("⚠️ Войдите в аккаунт, чтобы увидеть корзину!");
        window.location.href = "/login";
        return;
    }

    fetch('/api/cart')
        .then(res => res.json())
        .then(data => {
            const cart = data.cart || [];
            const body = document.getElementById('cartModalBody');

            if (!body) return;

            if (cart.length === 0) {
                body.innerHTML = '<div style="text-align:center; padding:30px;">🛒 Корзина пуста</div>';
            } else {
                let total = 0;
                let html = '';
                for (let i = 0; i < cart.length; i++) {
                    const item = cart[i];
                    total += item.price * (item.quantity || 1);
                    html += `
                        <div style="display:flex; justify-content:space-between; padding:12px 0; border-bottom:1px solid #eee;">
                            <div><b>${escapeHtml(item.name)}</b> x ${item.quantity || 1}</div>
                            <div>${(item.price * (item.quantity || 1)).toLocaleString()} ₽</div>
                        </div>
                    `;
                }
                body.innerHTML = html + `
                    <div style="padding:15px 0; font-weight:bold; font-size:18px; border-top:2px solid #ddd; margin-top:10px;">
                        Итого: ${total.toLocaleString()} ₽
                    </div>
                    <button onclick="checkout()" class="btn" style="width:100%; margin-top:15px; background:#27ae60; cursor:pointer;">✅ Оформить заказ</button>
                `;
            }
            const modal = document.getElementById('cartModal');
            if (modal) modal.style.display = 'flex';
        })
        .catch(err => console.error("Ошибка:", err));
}

// Оформление заказа
function checkout() {
    fetch('/api/cart', {method: 'DELETE'})
        .then(() => {
            alert("✅ Заказ оформлен! Спасибо за покупку!");
            updateCartCount();
            closeCartModal();
        })
        .catch(err => console.error("Ошибка:", err));
}

// Закрытие модального окна корзины
function closeCartModal() {
    const modal = document.getElementById('cartModal');
    if (modal) modal.style.display = 'none';
}

// ==================================================
// МОДАЛЬНЫЕ ОКНА
// ==================================================

// Закрытие модального окна по клику вне его
window.onclick = function(event) {
    const cartModal = document.getElementById('cartModal');
    if (event.target === cartModal) {
        closeCartModal();
    }

    const authModal = document.getElementById('authModal');
    if (event.target === authModal) {
        closeAuthModal();
    }
}

// ==================================================
// АВТОРИЗАЦИЯ (если есть модальные окна)
// ==================================================

function openAuthModal() {
    const modal = document.getElementById('authModal');
    if (modal) modal.style.display = 'flex';
}

function closeAuthModal() {
    const modal = document.getElementById('authModal');
    if (modal) modal.style.display = 'none';
}

// ==================================================
// ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
// ==================================================

// Защита от XSS - экранирование HTML
function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

// Показ уведомлений
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    if (!toast) return;

    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.add('show');

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// ==================================================
// ИНИЦИАЛИЗАЦИЯ ПРИ ЗАГРУЗКЕ
// ==================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log("www.js загружен");

    // Назначаем обработчики для корзины
    const openCartBtn = document.getElementById('openCartBtn');
    if (openCartBtn) {
        openCartBtn.addEventListener('click', openCart);
    }

    const closeModalBtn = document.getElementById('closeModalBtn');
    if (closeModalBtn) {
        closeModalBtn.addEventListener('click', closeCartModal);
    }

    // Обновляем счётчик корзины при загрузке
    updateCartCount();
});

// Экспортируем функции в глобальную область (для использования в HTML)
window.updateCartCount = updateCartCount;
window.openCart = openCart;
window.checkout = checkout;
window.closeCartModal = closeCartModal;
window.showToast = showToast;
window.escapeHtml = escapeHtml;