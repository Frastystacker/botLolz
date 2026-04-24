"""
locales.py — Переводы для LolzLoader Support Bot
Поддерживаемые языки: ru, en, uk (украинский)
"""

LOCALES: dict[str, dict[str, str]] = {

    # ──────────────────────────────────────────────────────────────────────
    "ru": {
        "lang_name": "🇷🇺 Русский",

        # Старт
        "start_user": (
            "👋 Добро пожаловать в <b>поддержку LolzLoader</b>!\n\n"
            "Нажмите кнопку ниже, чтобы создать тикет и задать вопрос."
        ),
        "start_admin": (
            "👋 <b>LolzLoader — Панель администратора</b>\n\n"
            "Здесь вы получаете тикеты от пользователей и отвечаете на них."
        ),

        # Выбор языка
        "choose_lang": "🌐 Выберите язык / Choose language / Оберіть мову:",
        "lang_set": "✅ Язык изменён на <b>Русский</b>.",

        # Кнопки юзера
        "btn_open_ticket": "📩 Написать в поддержку",
        "btn_close_ticket": "❌ Закрыть тикет",
        "btn_change_lang": "🌐 Язык",

        # Кнопки админа
        "btn_active": "📋 Активные тикеты",
        "btn_all": "📦 Все тикеты",

        # Категории
        "choose_category": "📂 Выберите <b>категорию</b> вашего вопроса:",
        "cat_loader": "⚙️ Проблема с загрузчиком",
        "cat_payment": "💳 Оплата / Подписка",
        "cat_bug": "🐛 Баг / Ошибка",
        "cat_other": "❓ Другое",

        # Приоритет
        "choose_priority": "🔥 Выберите <b>приоритет</b> тикета:",
        "priority_low": "🟢 Низкий",
        "priority_medium": "🟡 Средний",
        "priority_high": "🔴 Высокий",

        # Тикет
        "ticket_created": (
            "✅ <b>Тикет #{id} создан!</b>\n"
            "📂 Категория: {category}\n"
            "🔥 Приоритет: {priority}\n\n"
            "Опишите вашу проблему — администратор ответит здесь.\n"
            "Нажмите <b>«Закрыть тикет»</b> когда вопрос решён."
        ),
        "already_open": (
            "⚠️ У вас уже есть открытый тикет #{id}.\n"
            "Напишите вопрос или закройте текущий тикет."
        ),
        "ticket_closed_user": (
            "✅ Тикет закрыт. Спасибо за обращение в поддержку LolzLoader!\n\n"
            "Если возникнут новые вопросы — нажмите «Написать в поддержку»."
        ),
        "msg_sent": "📨 Сообщение отправлено. Ожидайте ответа.",
        "no_ticket": "⚠️ Тикет не найден. Создайте новый.",

        # Для администратора — уведомления
        "admin_new_ticket": (
            "🆕 <b>Новый тикет #{id}</b>\n"
            "👤 {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {created_at}"
        ),
        "admin_new_message": (
            "💬 <b>Тикет #{id}</b> | {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {time}\n\n{text}"
        ),
        "admin_ticket_closed_by_user": (
            "🔒 <b>Тикет #{id} закрыт пользователем</b>\n"
            "👤 {full_name} (@{username})"
        ),
        "admin_no_open": "✅ Нет активных тикетов.",
        "admin_no_tickets": "📭 Тикетов пока нет.",
        "admin_reply_prompt": (
            "✏️ <b>Ответ на тикет #{id}</b>\n"
            "Напишите ответ для {full_name}:"
        ),
        "admin_reply_sent": "✅ Ответ отправлен пользователю {full_name}.",
        "admin_reply_fail": "⚠️ Не удалось доставить сообщение: {error}",
        "admin_closed": "✅ Тикет #{id} закрыт.",
        "admin_reopened": "🔓 Тикет #{id} переоткрыт.",
        "admin_priority_changed": "🔥 Приоритет тикета #{id} изменён на {priority}.",

        # Ответ пользователю от поддержки
        "support_reply": (
            "💼 <b>Ответ от поддержки LolzLoader</b>\n"
            "🕐 {time}\n\n{text}"
        ),
        "ticket_closed_by_admin": (
            "🔒 Ваш тикет закрыт администратором.\n\n"
            "Если остались вопросы — создайте новый тикет."
        ),
        "ticket_reopened_by_admin": (
            "🔓 Ваш тикет #{id} переоткрыт администратором.\n"
            "Вы можете продолжить переписку."
        ),

        # /ticket команда
        "ticket_info": (
            "<b>Тикет #{id}</b> — {status}\n"
            "👤 {full_name} (@{username})\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 Создан: {created_at}\n\n"
            "<b>История (последние 10):</b>\n{history}"
        ),
        "ticket_not_found": "❌ Тикет #{id} не найден.",
        "ticket_cmd_usage": "Использование: /ticket <номер>",

        # Pro версия
        "btn_buy_pro": "💎 Купить PRO версию",
        "pro_info": (
            "💎 <b>LolzLoader PRO — что вы получите:</b>\n\n"
            "🎮 <b>ЛЮБОЙ ЧИТ</b> на любую игру по запросу\n"
            "🔫 <b>Наш чит на CS2</b> — топовый, с обходом VAC\n"
            "🕹 <b>Читы на другие популярные игры</b>\n"
            "   (Valorant, Rust, EFT, Warzone и другие)\n"
            "⚡ <b>Улучшенная оптимизация</b> — меньше нагрузки на ПК\n"
            "🖥 <b>Улучшенный интерфейс</b> — удобнее и быстрее\n"
            "🔒 <b>Приоритетная поддержка</b> 24/7\n\n"
            "Нажмите <b>«Далее»</b>, чтобы выбрать тариф."
        ),
        "btn_pro_next": "➡️ Далее — выбрать тариф",
        "btn_pro_back": "◀️ Назад",
        "pro_choose_plan": (
            "💳 <b>Выберите тариф PRO:</b>\n\n"
            "⭐ <b>30 дней</b> — 4.50$\n"
            "🔥 <b>14 дней</b> — 2.50$\n"
            "👑 <b>Навсегда</b> — 10.00$\n\n"
            "💡 Оплата через <b>CryptoBot</b> — USDT, TON, BTC и другие криптовалюты."
        ),
        "pro_invoice_created": (
            "✅ <b>Счёт успешно создан!</b>\n\n"
            "📦 Тариф: <b>{label}</b>\n"
            "💰 Сумма: <b>{amount}$</b>\n\n"
            "👇 Нажмите кнопку ниже для оплаты через CryptoBot.\n"
            "⏳ Счёт действителен <b>60 минут</b>.\n\n"
            "После оплаты напишите нам в поддержку — активируем PRO вручную."
        ),
        "pro_pay_btn": "💳 Оплатить {amount}$ → CryptoBot",
        "pro_invoice_error": (
            "❌ <b>Не удалось создать счёт.</b>\n\n"
            "Попробуйте позже или напишите в поддержку."
        ),
        "pro_no_payment": (
            "⚠️ Оплата временно недоступна.\n"
            "Обратитесь к администратору."
        ),

        # Статусы
        "status_open": "🟢 Открыт",
        "status_closed": "🔴 Закрыт",

        # Кнопки тикета (inline)
        "btn_reply": "✏️ Ответить",
        "btn_close": "🔒 Закрыть",
        "btn_reopen": "🔓 Переоткрыть",
        "btn_set_priority": "🔥 Приоритет",
        "btn_history": "📜 История",

        # Приоритеты (метки)
        "p_low": "🟢 Низкий",
        "p_medium": "🟡 Средний",
        "p_high": "🔴 Высокий",
    },

    # ──────────────────────────────────────────────────────────────────────
    "en": {
        "lang_name": "🇬🇧 English",

        "start_user": (
            "👋 Welcome to <b>LolzLoader Support</b>!\n\n"
            "Press the button below to create a ticket and ask a question."
        ),
        "start_admin": (
            "👋 <b>LolzLoader — Admin Panel</b>\n\n"
            "You receive tickets from users and reply to them here."
        ),

        "choose_lang": "🌐 Выберите язык / Choose language / Оберіть мову:",
        "lang_set": "✅ Language changed to <b>English</b>.",

        "btn_open_ticket": "📩 Contact Support",
        "btn_close_ticket": "❌ Close Ticket",
        "btn_change_lang": "🌐 Language",

        "btn_active": "📋 Active Tickets",
        "btn_all": "📦 All Tickets",

        "choose_category": "📂 Choose a <b>category</b> for your question:",
        "cat_loader": "⚙️ Loader Issue",
        "cat_payment": "💳 Payment / Subscription",
        "cat_bug": "🐛 Bug / Error",
        "cat_other": "❓ Other",

        "choose_priority": "🔥 Choose ticket <b>priority</b>:",
        "priority_low": "🟢 Low",
        "priority_medium": "🟡 Medium",
        "priority_high": "🔴 High",

        "ticket_created": (
            "✅ <b>Ticket #{id} created!</b>\n"
            "📂 Category: {category}\n"
            "🔥 Priority: {priority}\n\n"
            "Describe your issue — a support agent will reply here.\n"
            "Press <b>«Close Ticket»</b> when your question is resolved."
        ),
        "already_open": (
            "⚠️ You already have an open ticket #{id}.\n"
            "Write your question or close the current ticket."
        ),
        "ticket_closed_user": (
            "✅ Ticket closed. Thanks for contacting LolzLoader Support!\n\n"
            "If you have more questions, press «Contact Support»."
        ),
        "msg_sent": "📨 Message sent. Please wait for a reply.",
        "no_ticket": "⚠️ Ticket not found. Please create a new one.",

        "admin_new_ticket": (
            "🆕 <b>New Ticket #{id}</b>\n"
            "👤 {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {created_at}"
        ),
        "admin_new_message": (
            "💬 <b>Ticket #{id}</b> | {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {time}\n\n{text}"
        ),
        "admin_ticket_closed_by_user": (
            "🔒 <b>Ticket #{id} closed by user</b>\n"
            "👤 {full_name} (@{username})"
        ),
        "admin_no_open": "✅ No active tickets.",
        "admin_no_tickets": "📭 No tickets yet.",
        "admin_reply_prompt": (
            "✏️ <b>Reply to Ticket #{id}</b>\n"
            "Write your reply for {full_name}:"
        ),
        "admin_reply_sent": "✅ Reply sent to {full_name}.",
        "admin_reply_fail": "⚠️ Failed to deliver message: {error}",
        "admin_closed": "✅ Ticket #{id} closed.",
        "admin_reopened": "🔓 Ticket #{id} reopened.",
        "admin_priority_changed": "🔥 Ticket #{id} priority changed to {priority}.",

        "support_reply": (
            "💼 <b>LolzLoader Support Reply</b>\n"
            "🕐 {time}\n\n{text}"
        ),
        "ticket_closed_by_admin": (
            "🔒 Your ticket was closed by an admin.\n\n"
            "If you have more questions, please create a new ticket."
        ),
        "ticket_reopened_by_admin": (
            "🔓 Your ticket #{id} was reopened by an admin.\n"
            "You can continue the conversation."
        ),

        "ticket_info": (
            "<b>Ticket #{id}</b> — {status}\n"
            "👤 {full_name} (@{username})\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 Created: {created_at}\n\n"
            "<b>History (last 10):</b>\n{history}"
        ),
        "ticket_not_found": "❌ Ticket #{id} not found.",
        "ticket_cmd_usage": "Usage: /ticket <number>",

        # Pro version
        "btn_buy_pro": "💎 Buy PRO version",
        "pro_info": (
            "💎 <b>LolzLoader PRO — what you get:</b>\n\n"
            "🎮 <b>ANY CHEAT</b> for any game on request\n"
            "🔫 <b>Our CS2 cheat</b> — top-tier, VAC bypass\n"
            "🕹 <b>Cheats for other popular games</b>\n"
            "   (Valorant, Rust, EFT, Warzone and more)\n"
            "⚡ <b>Improved optimization</b> — less PC load\n"
            "🖥 <b>Improved interface</b> — faster & cleaner\n"
            "🔒 <b>Priority support</b> 24/7\n\n"
            "Press <b>«Next»</b> to choose a plan."
        ),
        "btn_pro_next": "➡️ Next — choose plan",
        "btn_pro_back": "◀️ Back",
        "pro_choose_plan": (
            "💳 <b>Choose PRO plan:</b>\n\n"
            "⭐ <b>30 days</b> — $4.50\n"
            "🔥 <b>14 days</b> — $2.50\n"
            "👑 <b>Forever</b> — $10.00\n\n"
            "💡 Pay via <b>CryptoBot</b> — USDT, TON, BTC and more."
        ),
        "pro_invoice_created": (
            "✅ <b>Invoice created!</b>\n\n"
            "📦 Plan: <b>{label}</b>\n"
            "💰 Amount: <b>${amount}</b>\n\n"
            "👇 Click the button below to pay via CryptoBot.\n"
            "⏳ Invoice valid for <b>60 minutes</b>.\n\n"
            "After payment, contact support — we'll activate PRO manually."
        ),
        "pro_pay_btn": "💳 Pay ${amount} → CryptoBot",
        "pro_invoice_error": (
            "❌ <b>Failed to create invoice.</b>\n\n"
            "Please try again later or contact support."
        ),
        "pro_no_payment": (
            "⚠️ Payments are temporarily unavailable.\n"
            "Please contact the administrator."
        ),

        "status_open": "🟢 Open",
        "status_closed": "🔴 Closed",

        "btn_reply": "✏️ Reply",
        "btn_close": "🔒 Close",
        "btn_reopen": "🔓 Reopen",
        "btn_set_priority": "🔥 Priority",
        "btn_history": "📜 History",

        "p_low": "🟢 Low",
        "p_medium": "🟡 Medium",
        "p_high": "🔴 High",
    },

    # ──────────────────────────────────────────────────────────────────────
    "uk": {
        "lang_name": "🇺🇦 Українська",

        "start_user": (
            "👋 Ласкаво просимо до <b>підтримки LolzLoader</b>!\n\n"
            "Натисніть кнопку нижче, щоб створити тікет і задати питання."
        ),
        "start_admin": (
            "👋 <b>LolzLoader — Панель адміністратора</b>\n\n"
            "Тут ви отримуєте тікети від користувачів і відповідаєте на них."
        ),

        "choose_lang": "🌐 Выберите язык / Choose language / Оберіть мову:",
        "lang_set": "✅ Мову змінено на <b>Українська</b>.",

        "btn_open_ticket": "📩 Написати в підтримку",
        "btn_close_ticket": "❌ Закрити тікет",
        "btn_change_lang": "🌐 Мова",

        "btn_active": "📋 Активні тікети",
        "btn_all": "📦 Усі тікети",

        "choose_category": "📂 Оберіть <b>категорію</b> вашого питання:",
        "cat_loader": "⚙️ Проблема з завантажувачем",
        "cat_payment": "💳 Оплата / Підписка",
        "cat_bug": "🐛 Баг / Помилка",
        "cat_other": "❓ Інше",

        "choose_priority": "🔥 Оберіть <b>пріоритет</b> тікету:",
        "priority_low": "🟢 Низький",
        "priority_medium": "🟡 Середній",
        "priority_high": "🔴 Високий",

        "ticket_created": (
            "✅ <b>Тікет #{id} створено!</b>\n"
            "📂 Категорія: {category}\n"
            "🔥 Пріоритет: {priority}\n\n"
            "Опишіть вашу проблему — адміністратор відповість тут.\n"
            "Натисніть <b>«Закрити тікет»</b> коли питання вирішено."
        ),
        "already_open": (
            "⚠️ У вас вже є відкритий тікет #{id}.\n"
            "Напишіть питання або закрийте поточний тікет."
        ),
        "ticket_closed_user": (
            "✅ Тікет закрито. Дякуємо за звернення до підтримки LolzLoader!\n\n"
            "Якщо виникнуть нові питання — натисніть «Написати в підтримку»."
        ),
        "msg_sent": "📨 Повідомлення надіслано. Очікуйте відповіді.",
        "no_ticket": "⚠️ Тікет не знайдено. Створіть новий.",

        "admin_new_ticket": (
            "🆕 <b>Новий тікет #{id}</b>\n"
            "👤 {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {created_at}"
        ),
        "admin_new_message": (
            "💬 <b>Тікет #{id}</b> | {full_name} (@{username}) [{user_id}]\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 {time}\n\n{text}"
        ),
        "admin_ticket_closed_by_user": (
            "🔒 <b>Тікет #{id} закрито користувачем</b>\n"
            "👤 {full_name} (@{username})"
        ),
        "admin_no_open": "✅ Немає активних тікетів.",
        "admin_no_tickets": "📭 Тікетів поки немає.",
        "admin_reply_prompt": (
            "✏️ <b>Відповідь на тікет #{id}</b>\n"
            "Напишіть відповідь для {full_name}:"
        ),
        "admin_reply_sent": "✅ Відповідь надіслана користувачу {full_name}.",
        "admin_reply_fail": "⚠️ Не вдалося доставити повідомлення: {error}",
        "admin_closed": "✅ Тікет #{id} закрито.",
        "admin_reopened": "🔓 Тікет #{id} переоткрито.",
        "admin_priority_changed": "🔥 Пріоритет тікету #{id} змінено на {priority}.",

        "support_reply": (
            "💼 <b>Відповідь від підтримки LolzLoader</b>\n"
            "🕐 {time}\n\n{text}"
        ),
        "ticket_closed_by_admin": (
            "🔒 Ваш тікет закрито адміністратором.\n\n"
            "Якщо залишились питання — створіть новий тікет."
        ),
        "ticket_reopened_by_admin": (
            "🔓 Ваш тікет #{id} переоткрито адміністратором.\n"
            "Ви можете продовжити переписку."
        ),

        "ticket_info": (
            "<b>Тікет #{id}</b> — {status}\n"
            "👤 {full_name} (@{username})\n"
            "📂 {category} | 🔥 {priority}\n"
            "🕐 Створено: {created_at}\n\n"
            "<b>Історія (останні 10):</b>\n{history}"
        ),
        "ticket_not_found": "❌ Тікет #{id} не знайдено.",
        "ticket_cmd_usage": "Використання: /ticket <номер>",

        # Pro версія
        "btn_buy_pro": "💎 Купити PRO версію",
        "pro_info": (
            "💎 <b>LolzLoader PRO — що ви отримаєте:</b>\n\n"
            "🎮 <b>БУДЬ-ЯКИЙ ЧІТ</b> на будь-яку гру за запитом\n"
            "🔫 <b>Наш чіт на CS2</b> — топовий, з обходом VAC\n"
            "🕹 <b>Чіти на інші популярні ігри</b>\n"
            "   (Valorant, Rust, EFT, Warzone та інші)\n"
            "⚡ <b>Покращена оптимізація</b> — менше навантаження\n"
            "🖥 <b>Покращений інтерфейс</b> — зручніше і швидше\n"
            "🔒 <b>Пріоритетна підтримка</b> 24/7\n\n"
            "Натисніть <b>«Далі»</b>, щоб обрати тариф."
        ),
        "btn_pro_next": "➡️ Далі — обрати тариф",
        "btn_pro_back": "◀️ Назад",
        "pro_choose_plan": (
            "💳 <b>Оберіть тариф PRO:</b>\n\n"
            "⭐ <b>30 днів</b> — 4.50$\n"
            "🔥 <b>14 днів</b> — 2.50$\n"
            "👑 <b>Назавжди</b> — 10.00$\n\n"
            "💡 Оплата через <b>CryptoBot</b> — USDT, TON, BTC та інші."
        ),
        "pro_invoice_created": (
            "✅ <b>Рахунок успішно створено!</b>\n\n"
            "📦 Тариф: <b>{label}</b>\n"
            "💰 Сума: <b>{amount}$</b>\n\n"
            "👇 Натисніть кнопку нижче для оплати через CryptoBot.\n"
            "⏳ Рахунок дійсний <b>60 хвилин</b>.\n\n"
            "Після оплати напишіть нам — активуємо PRO вручну."
        ),
        "pro_pay_btn": "💳 Оплатити {amount}$ → CryptoBot",
        "pro_invoice_error": (
            "❌ <b>Не вдалося створити рахунок.</b>\n\n"
            "Спробуйте пізніше або зверніться до підтримки."
        ),
        "pro_no_payment": (
            "⚠️ Оплата тимчасово недоступна.\n"
            "Зверніться до адміністратора."
        ),

        "status_open": "🟢 Відкритий",
        "status_closed": "🔴 Закритий",

        "btn_reply": "✏️ Відповісти",
        "btn_close": "🔒 Закрити",
        "btn_reopen": "🔓 Переоткрити",
        "btn_set_priority": "🔥 Пріоритет",
        "btn_history": "📜 Історія",

        "p_low": "🟢 Низький",
        "p_medium": "🟡 Середній",
        "p_high": "🔴 Високий",
    },
}

SUPPORTED_LANGS = list(LOCALES.keys())


def t(lang: str, key: str, **kwargs) -> str:
    """Получить перевод строки."""
    locale = LOCALES.get(lang, LOCALES["ru"])
    text = locale.get(key, LOCALES["ru"].get(key, f"[{key}]"))
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    return text


# Категории: ключ → локализованное название
CATEGORIES = {
    "loader": ("cat_loader", "⚙️"),
    "payment": ("cat_payment", "💳"),
    "bug": ("cat_bug", "🐛"),
    "other": ("cat_other", "❓"),
}

PRIORITIES = {
    "low": ("p_low", "🟢"),
    "medium": ("p_medium", "🟡"),
    "high": ("p_high", "🔴"),
}


def category_label(key: str, lang: str) -> str:
    if key in CATEGORIES:
        loc_key, _ = CATEGORIES[key]
        return t(lang, loc_key)
    return key


def priority_label(key: str, lang: str) -> str:
    if key in PRIORITIES:
        loc_key, _ = PRIORITIES[key]
        return t(lang, loc_key)
    return key
