"""
bot.py — LolzLoader Support Bot (Защищённая версия)
=====================================================
• SQLite база данных
• Языки: RU / EN / UK
• Категории и приоритеты тикетов
• Токен в config.csv
• Rate limiting, anti-flood, anti-DDoS
• Бан-лист, фильтр контента
• Валидация всего входящего
• Команды безопасности для админа
"""

import logging
import asyncio
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
)
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

import database as db
from locales import (
    t, SUPPORTED_LANGS, LOCALES,
    CATEGORIES, PRIORITIES,
    category_label, priority_label,
)
from config import get_config, ensure_gitignore
from security import (
    security, SecurityMiddleware, ContentFilterMiddleware,
    MAX_TICKETS_PER_DAY, FLOOD_BAN_DURATION,
)
from payments import create_invoice, PLANS, CURRENCIES

# Load config from CSV
ensure_gitignore()
BOT_TOKEN, ADMIN_IDS, CRYPTOBOT_TOKEN = get_config()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ]
)
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

dp.message.middleware(SecurityMiddleware())
dp.callback_query.middleware(SecurityMiddleware())
dp.message.middleware(ContentFilterMiddleware())


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def now_str() -> str:
    return datetime.now().strftime("%H:%M")


class UserFlow(StatesGroup):
    choosing_lang     = State()
    choosing_category = State()
    choosing_priority = State()
    in_ticket         = State()
    pro_info          = State()
    pro_plan          = State()


class AdminFlow(StatesGroup):
    replying          = State()
    choosing_priority = State()


def user_main_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_open_ticket"))],
            [KeyboardButton(text=t(lang, "btn_buy_pro"))],
            [KeyboardButton(text=t(lang, "btn_change_lang"))],
        ],
        resize_keyboard=True,
    )


def user_in_ticket_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "btn_close_ticket"))]],
        resize_keyboard=True,
    )


def admin_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Активные тикеты"), KeyboardButton(text="Все тикеты")],
            [KeyboardButton(text="Безопасность"),    KeyboardButton(text="Статистика")],
        ],
        resize_keyboard=True,
    )


def lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=LOCALES[lang]["lang_name"], callback_data=f"lang:{lang}")]
        for lang in SUPPORTED_LANGS
    ])


def category_kb(lang: str) -> InlineKeyboardMarkup:
    rows = []
    for key, (loc_key, _) in CATEGORIES.items():
        rows.append([InlineKeyboardButton(
            text=t(lang, loc_key),
            callback_data=f"cat:{key}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def priority_kb(lang: str, prefix: str = "pri") -> InlineKeyboardMarkup:
    rows = []
    for key, (loc_key, _) in PRIORITIES.items():
        rows.append([InlineKeyboardButton(
            text=t(lang, loc_key),
            callback_data=f"{prefix}:{key}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def ticket_actions_kb(ticket_id: int, closed: bool = False) -> InlineKeyboardMarkup:
    if closed:
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="Переоткрыть", callback_data=f"reopen:{ticket_id}"),
        ]])
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Ответить",  callback_data=f"reply:{ticket_id}"),
            InlineKeyboardButton(text="Закрыть",   callback_data=f"close:{ticket_id}"),
        ],
        [
            InlineKeyboardButton(text="⚡ Шаблоны", callback_data=f"qreply:{ticket_id}"),
            InlineKeyboardButton(text="Приоритет", callback_data=f"admpri:{ticket_id}"),
        ],
        [
            InlineKeyboardButton(text="История",   callback_data=f"history:{ticket_id}"),
        ],
    ])


# ─────────────────────────────────────────────
#  ШАБЛОННЫЕ ОТВЕТЫ
# ─────────────────────────────────────────────

QUICK_REPLIES = [
    ("🔍 Уточните версию",        "Уточните, пожалуйста, версию LolzLoader которую вы используете."),
    ("⏳ Проверяем",               "Ваш запрос принят, мы проверяем ситуацию. Ожидайте ответа."),
    ("✅ Проблема решена",         "Проблема была исправлена. Попробуйте обновить LolzLoader и проверьте снова."),
    ("🔄 Переустановите",         "Попробуйте полностью переустановить LolzLoader и запустить от имени администратора."),
    ("📋 Скиньте логи",           "Пожалуйста, прикрепите лог-файл из папки LolzLoader/logs для диагностики."),
    ("💳 Проверьте оплату",       "Проверьте статус оплаты в личном кабинете на lolz.live. Если списание прошло — напишите транзакцию."),
    ("🚫 Не поддерживается",      "К сожалению, данная функция не поддерживается в текущей версии LolzLoader."),
    ("📞 Свяжитесь позже",        "Наши специалисты временно недоступны. Пожалуйста, повторите обращение через некоторое время."),
]


def quick_replies_kb(ticket_id: int) -> InlineKeyboardMarkup:
    rows = []
    for i, (label, _) in enumerate(QUICK_REPLIES):
        rows.append([InlineKeyboardButton(
            text=label,
            callback_data=f"qr:{ticket_id}:{i}"
        )])
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data=f"qr_cancel:{ticket_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def ban_actions_kb(target_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Temp ban 5m",  callback_data=f"ban:temp:{target_id}:300"),
            InlineKeyboardButton(text="Temp ban 1h",  callback_data=f"ban:temp:{target_id}:3600"),
        ],
        [
            InlineKeyboardButton(text="Перм. бан",    callback_data=f"ban:perm:{target_id}"),
            InlineKeyboardButton(text="Разбанить",    callback_data=f"ban:unban:{target_id}"),
        ],
    ])


def pro_info_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t(lang, "btn_pro_next"), callback_data="pro:plans"),
    ]])


def pro_plans_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ 30 дней — 4.50$",   callback_data="pro_buy:pro_30")],
        [InlineKeyboardButton(text="🔥 14 дней — 2.50$",   callback_data="pro_buy:pro_14")],
        [InlineKeyboardButton(text="👑 Навсегда — 10.00$", callback_data="pro_buy:pro_forever")],
        [InlineKeyboardButton(text="◀️ Назад",              callback_data="pro:back")],
    ])


def pro_currency_kb(plan_key: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора валюты для конкретного тарифа."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💵 USDT", callback_data=f"pro_pay:{plan_key}:USDT")],
        [InlineKeyboardButton(text="💎 TON",  callback_data=f"pro_pay:{plan_key}:TON")],
        [InlineKeyboardButton(text="◀️ Назад к тарифам", callback_data="pro:plans")],
    ])


@dp.message(CommandStart())
async def cmd_start(msg: Message, state: FSMContext):
    await state.clear()
    uid = msg.from_user.id
    db.upsert_user(uid, msg.from_user.username, msg.from_user.full_name)
    if is_admin(uid):
        await msg.answer(t("ru", "start_admin"), parse_mode="HTML", reply_markup=admin_main_kb())
        return
    lang = db.get_user_language(uid)
    await msg.answer(t(lang, "start_user"), parse_mode="HTML", reply_markup=user_main_kb(lang))


LANG_BTN_TEXTS = {t(lang, "btn_change_lang") for lang in SUPPORTED_LANGS}
BUY_PRO_TEXTS  = {t(lang, "btn_buy_pro")     for lang in SUPPORTED_LANGS}


@dp.message(F.text.in_(BUY_PRO_TEXTS))
async def user_buy_pro(msg: Message, state: FSMContext):
    if is_admin(msg.from_user.id):
        return
    lang = db.get_user_language(msg.from_user.id)
    await state.set_state(UserFlow.pro_info)
    await msg.answer(t(lang, "pro_info"), parse_mode="HTML", reply_markup=pro_info_kb(lang))


@dp.callback_query(F.data == "pro:plans")
async def cb_pro_plans(call: CallbackQuery, state: FSMContext):
    if is_admin(call.from_user.id):
        await call.answer()
        return
    lang = db.get_user_language(call.from_user.id)
    await state.set_state(UserFlow.pro_plan)
    await call.message.edit_text(
        t(lang, "pro_choose_plan"),
        parse_mode="HTML",
        reply_markup=pro_plans_kb(),
    )
    await call.answer()


@dp.callback_query(F.data == "pro:back")
async def cb_pro_back(call: CallbackQuery, state: FSMContext):
    lang = db.get_user_language(call.from_user.id)
    await state.set_state(UserFlow.pro_info)
    await call.message.edit_text(
        t(lang, "pro_info"),
        parse_mode="HTML",
        reply_markup=pro_info_kb(lang),
    )
    await call.answer()


@dp.callback_query(F.data.startswith("pro_buy:"))
async def cb_pro_buy(call: CallbackQuery, state: FSMContext):
    """Показывает выбор валюты после выбора тарифа."""
    if is_admin(call.from_user.id):
        await call.answer()
        return

    plan_key = call.data.split(":")[1]
    plan = PLANS.get(plan_key)
    if not plan:
        await call.answer("Тариф не найден.", show_alert=True)
        return

    await call.message.edit_text(
        f"💳 <b>{plan['label']}</b> — <b>${plan['amount_usd']:.2f}</b>\n\n"
        f"Выберите валюту оплаты:",
        parse_mode="HTML",
        reply_markup=pro_currency_kb(plan_key),
    )
    await call.answer()


@dp.callback_query(F.data.startswith("pro_pay:"))
async def cb_pro_pay(call: CallbackQuery, state: FSMContext):
    """Создаёт счёт в выбранной валюте (USDT / TON)."""
    if is_admin(call.from_user.id):
        await call.answer()
        return

    parts = call.data.split(":")
    plan_key = parts[1]
    currency = parts[2] if len(parts) > 2 else "USDT"

    uid = call.from_user.id
    lang = db.get_user_language(uid)

    if not CRYPTOBOT_TOKEN:
        await call.message.edit_text(t(lang, "pro_no_payment"), parse_mode="HTML")
        await call.answer()
        return

    cur_emoji = {"USDT": "💵", "TON": "💎"}.get(currency, "💰")
    await call.answer(f"⏳ Создаём счёт в {cur_emoji} {currency}...", show_alert=False)

    invoice = await create_invoice(CRYPTOBOT_TOKEN, plan_key, uid, currency)

    if not invoice:
        await call.message.edit_text(t(lang, "pro_invoice_error"), parse_mode="HTML",
                                     reply_markup=pro_currency_kb(plan_key))
        return

    plan = PLANS[plan_key]
    usd_amount = invoice.get("_usd_amount", f"{plan['amount_usd']:.2f}")

    # Формируем строку суммы с учётом валюты
    if currency == "USDT":
        amount_str = f"{usd_amount} USDT"
        amount_line = f"💵 <b>{amount_str}</b>"
    else:  # TON
        ton_amount = invoice.get("_crypto_amount", "?")
        amount_str = f"{ton_amount} TON"
        amount_line = f"💎 <b>{amount_str}</b> (~${usd_amount})"

    pay_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"💳 Оплатить {amount_str} → CryptoBot",
            url=invoice["bot_invoice_url"],
        )],
        [InlineKeyboardButton(text="🔄 Другая валюта", callback_data=f"pro_buy:{plan_key}")],
        [InlineKeyboardButton(text="◀️ К тарифам",     callback_data="pro:plans")],
    ])

    await call.message.edit_text(
        f"✅ <b>Счёт успешно создан!</b>\n\n"
        f"📦 Тариф: <b>{plan['label']}</b>\n"
        f"💰 Сумма: {amount_line}\n\n"
        f"👇 Нажмите кнопку ниже для оплаты через CryptoBot.\n"
        f"⏳ Счёт действителен <b>60 минут</b>.\n\n"
        f"После оплаты напишите нам в поддержку — активируем PRO вручную.",
        parse_mode="HTML",
        reply_markup=pay_kb,
    )


@dp.message(F.text.in_(LANG_BTN_TEXTS))
async def user_change_lang_btn(msg: Message, state: FSMContext):
    if is_admin(msg.from_user.id):
        return
    await state.set_state(UserFlow.choosing_lang)
    lang = db.get_user_language(msg.from_user.id)
    await msg.answer(t(lang, "choose_lang"), reply_markup=lang_kb())


@dp.message(Command("lang"))
async def cmd_lang(msg: Message, state: FSMContext):
    if is_admin(msg.from_user.id):
        return
    await state.set_state(UserFlow.choosing_lang)
    lang = db.get_user_language(msg.from_user.id)
    await msg.answer(t(lang, "choose_lang"), reply_markup=lang_kb())


@dp.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(call: CallbackQuery, state: FSMContext):
    lang = call.data.split(":")[1]
    if lang not in SUPPORTED_LANGS:
        await call.answer("Unknown language.")
        return
    db.set_user_language(call.from_user.id, lang)
    await state.clear()
    await call.message.edit_text(t(lang, "lang_set"), parse_mode="HTML")
    await call.message.answer(t(lang, "start_user"), parse_mode="HTML", reply_markup=user_main_kb(lang))
    await call.answer()


OPEN_TICKET_TEXTS = {t(lang, "btn_open_ticket") for lang in SUPPORTED_LANGS}


@dp.message(F.text.in_(OPEN_TICKET_TEXTS))
async def user_open_ticket(msg: Message, state: FSMContext):
    if is_admin(msg.from_user.id):
        return
    uid = msg.from_user.id
    lang = db.get_user_language(uid)
    if not security.check_ticket_limit(uid):
        await msg.answer(
            f"Вы достигли лимита тикетов за сегодня ({MAX_TICKETS_PER_DAY}).\n"
            "Попробуйте завтра или дождитесь ответа."
        )
        return
    existing = db.get_open_ticket_by_user(uid)
    if existing:
        await msg.answer(t(lang, "already_open", id=existing["id"]), reply_markup=user_in_ticket_kb(lang))
        await state.set_state(UserFlow.in_ticket)
        return
    await state.set_state(UserFlow.choosing_category)
    await msg.answer(t(lang, "choose_category"), parse_mode="HTML", reply_markup=category_kb(lang))


@dp.callback_query(F.data.startswith("cat:"), UserFlow.choosing_category)
async def cb_choose_category(call: CallbackQuery, state: FSMContext):
    category = call.data.split(":")[1]
    if category not in CATEGORIES:
        await call.answer()
        return
    lang = db.get_user_language(call.from_user.id)
    await state.update_data(category=category)
    await state.set_state(UserFlow.choosing_priority)
    await call.message.edit_text(t(lang, "choose_priority"), parse_mode="HTML", reply_markup=priority_kb(lang, prefix="pri"))
    await call.answer()


@dp.callback_query(F.data.startswith("pri:"), UserFlow.choosing_priority)
async def cb_choose_priority(call: CallbackQuery, state: FSMContext):
    priority = call.data.split(":")[1]
    if priority not in PRIORITIES:
        await call.answer()
        return
    uid = call.from_user.id
    lang = db.get_user_language(uid)
    data = await state.get_data()
    category = data.get("category", "other")
    tid = db.create_ticket(uid, category, priority)
    db.add_message(tid, "system", f"Ticket created. Category: {category}, Priority: {priority}")
    security.increment_ticket_count(uid)
    await state.set_state(UserFlow.in_ticket)
    cat_label = category_label(category, lang)
    pri_label = priority_label(priority, lang)
    await call.message.edit_text(t(lang, "ticket_created", id=tid, category=cat_label, priority=pri_label), parse_mode="HTML")
    await call.message.answer(t(lang, "ticket_created", id=tid, category=cat_label, priority=pri_label), parse_mode="HTML", reply_markup=user_in_ticket_kb(lang))
    await call.answer()
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                t("ru", "admin_new_ticket", id=tid, full_name=call.from_user.full_name,
                  username=call.from_user.username or "none", user_id=call.from_user.id,
                  category=cat_label, priority=pri_label,
                  created_at=datetime.now().strftime("%d.%m.%Y %H:%M")),
                parse_mode="HTML", reply_markup=ticket_actions_kb(tid),
            )
        except Exception as e:
            log.warning(f"Admin notify {admin_id}: {e}")


CLOSE_TICKET_TEXTS = {t(lang, "btn_close_ticket") for lang in SUPPORTED_LANGS}


@dp.message(F.text.in_(CLOSE_TICKET_TEXTS), UserFlow.in_ticket)
async def user_close_ticket(msg: Message, state: FSMContext):
    uid = msg.from_user.id
    lang = db.get_user_language(uid)
    ticket = db.get_open_ticket_by_user(uid)
    if ticket:
        db.close_ticket(ticket["id"])
        for admin_id in ADMIN_IDS:
            try:
                await bot.send_message(
                    admin_id,
                    t("ru", "admin_ticket_closed_by_user", id=ticket["id"],
                      full_name=ticket["full_name"], username=ticket["username"] or "none"),
                    parse_mode="HTML", reply_markup=ticket_actions_kb(ticket["id"], closed=True),
                )
            except Exception as e:
                log.warning(f"Notify: {e}")
    await state.clear()
    await msg.answer(t(lang, "ticket_closed_user"), reply_markup=user_main_kb(lang))


@dp.message(UserFlow.in_ticket)
async def user_send_message(msg: Message):
    if is_admin(msg.from_user.id):
        return
    uid = msg.from_user.id
    lang = db.get_user_language(uid)
    if not security.check_per_minute(uid):
        await msg.answer("Слишком много сообщений подряд. Подождите минуту.")
        return
    ticket = db.get_open_ticket_by_user(uid)
    if not ticket:
        await msg.answer(t(lang, "no_ticket"), reply_markup=user_main_kb(lang))
        return

    # Определяем тип контента
    if msg.text:
        content_type = "text"
        display_text = msg.text
    elif msg.photo:
        content_type = "photo"
        display_text = f"[фото] {msg.caption or ''}"
    elif msg.document:
        content_type = "document"
        display_text = f"[файл: {msg.document.file_name}] {msg.caption or ''}"
    elif msg.video:
        content_type = "video"
        display_text = f"[видео] {msg.caption or ''}"
    elif msg.voice:
        content_type = "voice"
        display_text = "[голосовое сообщение]"
    elif msg.audio:
        content_type = "audio"
        display_text = f"[аудио: {msg.audio.file_name or 'audio'}]"
    elif msg.sticker:
        content_type = "sticker"
        display_text = f"[стикер: {msg.sticker.emoji or ''}]"
    elif msg.video_note:
        content_type = "video_note"
        display_text = "[видео-кружок]"
    else:
        content_type = "other"
        display_text = "[медиа]"

    db.add_message(ticket["id"], "user", display_text)
    cat_label = category_label(ticket["category"], "ru")
    pri_label = priority_label(ticket["priority"], "ru")

    header = (
        f"💬 <b>Тикет #{ticket['id']}</b> | "
        f"{ticket['full_name']} (@{ticket['username'] or 'нет'}) "
        f"[{ticket['user_id']}]\n"
        f"📂 {cat_label} | 🔥 {pri_label} | 🕐 {now_str()}\n\n"
    )

    for admin_id in ADMIN_IDS:
        try:
            if content_type == "text":
                await bot.send_message(
                    admin_id,
                    header + msg.text,
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "photo":
                await bot.send_photo(
                    admin_id,
                    msg.photo[-1].file_id,
                    caption=header + (msg.caption or ""),
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "document":
                await bot.send_document(
                    admin_id,
                    msg.document.file_id,
                    caption=header + (msg.caption or ""),
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "video":
                await bot.send_video(
                    admin_id,
                    msg.video.file_id,
                    caption=header + (msg.caption or ""),
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "voice":
                await bot.send_voice(
                    admin_id,
                    msg.voice.file_id,
                    caption=header,
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "audio":
                await bot.send_audio(
                    admin_id,
                    msg.audio.file_id,
                    caption=header,
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "sticker":
                await bot.send_message(admin_id, header, parse_mode="HTML")
                await bot.send_sticker(admin_id, msg.sticker.file_id)
                await bot.send_message(
                    admin_id, "👆 стикер от пользователя",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            elif content_type == "video_note":
                await bot.send_message(admin_id, header, parse_mode="HTML")
                await bot.send_video_note(admin_id, msg.video_note.file_id)
                await bot.send_message(
                    admin_id, "👆 видео-кружок от пользователя",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
            else:
                await bot.send_message(
                    admin_id,
                    header + "[неизвестный тип медиа]",
                    parse_mode="HTML",
                    reply_markup=ticket_actions_kb(ticket["id"]),
                )
        except Exception as e:
            log.warning(f"Forward to admin {admin_id}: {e}")

    await msg.answer(t(lang, "msg_sent"))


@dp.message(F.text == "Активные тикеты")
async def admin_active(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    tickets = db.get_open_tickets()
    if not tickets:
        await msg.answer(t("ru", "admin_no_open"))
        return
    for t_ in tickets:
        cat = category_label(t_["category"], "ru")
        pri = priority_label(t_["priority"], "ru")
        cnt = db.count_messages(t_["id"])
        v = security.get_user_violations(t_["user_id"])
        warn = f" | {v} наруш." if v > 0 else ""
        await msg.answer(
            f"<b>Тикет #{t_['id']}</b> | {cat} | {pri}{warn}\n"
            f"Пользователь: {t_['full_name']} (@{t_['username'] or 'нет'})\n"
            f"Создан: {t_['created_at']} | Сообщений: {cnt}",
            parse_mode="HTML", reply_markup=ticket_actions_kb(t_["id"]),
        )


@dp.message(F.text == "Все тикеты")
async def admin_all(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    tickets = db.get_all_tickets()
    if not tickets:
        await msg.answer(t("ru", "admin_no_tickets"))
        return
    for t_ in tickets:
        closed = t_["status"] == "closed"
        cat = category_label(t_["category"], "ru")
        pri = priority_label(t_["priority"], "ru")
        cnt = db.count_messages(t_["id"])
        status = "Закрыт" if closed else "Открыт"
        await msg.answer(
            f"[{status}] <b>Тикет #{t_['id']}</b>\n"
            f"Пользователь: {t_['full_name']} (@{t_['username'] or 'нет'})\n"
            f"{cat} | {pri} | {cnt} сообщ. | {t_['created_at']}",
            parse_mode="HTML", reply_markup=ticket_actions_kb(t_["id"], closed=closed),
        )


@dp.message(F.text == "Безопасность")
async def admin_security(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    banned = security.get_banned_list()
    stats = security.get_stats()
    text = (
        "<b>Панель безопасности</b>\n\n"
        f"Всего пользователей: {stats['total_users']}\n"
        f"Временно забанено: {stats['temp_banned']}\n"
        f"Перм. забанено: {stats['perm_banned']}\n"
        f"RPS сейчас: {stats['current_rps']}\n\n"
    )
    if banned:
        text += f"<b>Забаненные ID:</b>\n{', '.join(str(x) for x in banned[:20])}\n\n"
    text += "<b>Команды:</b>\n/ban &lt;id&gt; — управление баном\n/unban &lt;id&gt; — разбанить"
    await msg.answer(text, parse_mode="HTML")


@dp.message(F.text == "Статистика")
async def admin_stats(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    stats = security.get_stats()
    open_t = len(db.get_open_tickets())
    all_t = len(db.get_all_tickets(limit=9999))
    await msg.answer(
        "<b>Статистика бота</b>\n\n"
        f"Тикетов открыто: {open_t}\n"
        f"Тикетов всего: {all_t}\n"
        f"Пользователей: {stats['total_users']}\n"
        f"Заблокировано: {stats['temp_banned'] + stats['perm_banned']}\n"
        f"Текущий RPS: {stats['current_rps']}",
        parse_mode="HTML",
    )


@dp.message(Command("ban"))
async def cmd_ban(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    parts = msg.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await msg.answer("Использование: /ban &lt;user_id&gt;", parse_mode="HTML")
        return
    target_id = int(parts[1])
    violations = security.get_user_violations(target_id)
    banned, reason = security.is_banned(target_id)
    status = f"Нарушений: {violations}"
    if banned:
        status += f"\nСтатус: забанен ({reason})"
    else:
        status += "\nСтатус: не забанен"
    await msg.answer(
        f"<b>Управление пользователем</b> <code>{target_id}</code>\n{status}",
        parse_mode="HTML", reply_markup=ban_actions_kb(target_id),
    )


@dp.callback_query(F.data.startswith("ban:"))
async def cb_ban_action(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    parts = call.data.split(":")
    if len(parts) < 3:
        await call.answer("Неверный формат.")
        return
    action = parts[1]
    target_id = int(parts[2])
    if action == "temp":
        duration = int(parts[3]) if len(parts) > 3 else FLOOD_BAN_DURATION
        security.ban_user(target_id, duration=duration, reason=f"admin ban by {call.from_user.id}")
        await call.answer(f"Temp ban {duration}s для {target_id}", show_alert=True)
    elif action == "perm":
        security.ban_user(target_id, permanent=True, reason=f"admin perm ban by {call.from_user.id}")
        await call.answer(f"Перм. бан для {target_id}", show_alert=True)
    elif action == "unban":
        security.unban_user(target_id)
        await call.answer(f"Разбанен {target_id}", show_alert=True)
    for admin_id in ADMIN_IDS:
        if admin_id != call.from_user.id:
            try:
                await bot.send_message(admin_id, f"Админ {call.from_user.full_name} применил <b>{action}</b> к <code>{target_id}</code>", parse_mode="HTML")
            except Exception:
                pass


@dp.message(Command("unban"))
async def cmd_unban(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    parts = msg.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await msg.answer("Использование: /unban <user_id>")
        return
    security.unban_user(int(parts[1]))
    await msg.answer(f"Пользователь {parts[1]} разбанен.")


@dp.callback_query(F.data.startswith("reply:"))
async def cb_admin_reply(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    if ticket["status"] == "closed":
        await call.answer("Тикет закрыт.")
        return
    await state.set_state(AdminFlow.replying)
    await state.update_data(reply_ticket_id=tid)
    await call.message.answer(t("ru", "admin_reply_prompt", id=tid, full_name=ticket["full_name"]), parse_mode="HTML")
    await call.answer()


@dp.callback_query(F.data.startswith("qreply:"))
async def cb_quick_reply_menu(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    if ticket["status"] == "closed":
        await call.answer("Тикет закрыт.")
        return
    await call.message.answer(
        f"⚡ <b>Шаблонные ответы</b> для тикета #{tid}\nВыберите шаблон:",
        parse_mode="HTML",
        reply_markup=quick_replies_kb(tid),
    )
    await call.answer()


@dp.callback_query(F.data.startswith("qr:"))
async def cb_quick_reply_send(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    parts = call.data.split(":")
    tid = int(parts[1])
    idx = int(parts[2])
    if idx < 0 or idx >= len(QUICK_REPLIES):
        await call.answer("Неверный шаблон.")
        return
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    if ticket["status"] == "closed":
        await call.answer("Тикет закрыт.")
        return

    label, text = QUICK_REPLIES[idx]
    lang = ticket["language"]
    db.add_message(tid, "admin", text)
    try:
        await bot.send_message(
            ticket["user_id"],
            t(lang, "support_reply", time=now_str(), text=text),
            parse_mode="HTML",
        )
        await call.message.edit_text(
            f"✅ Шаблон отправлен:\n<i>{label}</i>",
            parse_mode="HTML",
        )
        await call.answer("Отправлено!")
    except Exception as e:
        await call.answer(f"Ошибка: {e}", show_alert=True)
        log.error(f"Quick reply delivery: {e}")


@dp.callback_query(F.data.startswith("qr_cancel:"))
async def cb_quick_reply_cancel(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    await call.message.delete()
    await call.answer("Отменено.")


@dp.callback_query(F.data.startswith("close:"))
async def cb_admin_close(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    db.close_ticket(tid)
    lang = ticket["language"]
    try:
        await bot.send_message(ticket["user_id"], t(lang, "ticket_closed_by_admin"), reply_markup=user_main_kb(lang))
    except Exception as e:
        log.warning(f"Notify user: {e}")
    await call.message.edit_reply_markup(reply_markup=ticket_actions_kb(tid, closed=True))
    await call.answer(t("ru", "admin_closed", id=tid))


@dp.callback_query(F.data.startswith("reopen:"))
async def cb_admin_reopen(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    db.reopen_ticket(tid)
    lang = ticket["language"]
    try:
        await bot.send_message(ticket["user_id"], t(lang, "ticket_reopened_by_admin", id=tid), reply_markup=user_in_ticket_kb(lang))
    except Exception as e:
        log.warning(f"Notify user: {e}")
    await call.message.edit_reply_markup(reply_markup=ticket_actions_kb(tid))
    await call.answer(t("ru", "admin_reopened", id=tid))


@dp.callback_query(F.data.startswith("admpri:"))
async def cb_admin_set_priority(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    await state.set_state(AdminFlow.choosing_priority)
    await state.update_data(priority_ticket_id=tid)
    await call.message.answer(f"Выберите приоритет для тикета #{tid}:", reply_markup=priority_kb("ru", prefix="apri"))
    await call.answer()


@dp.callback_query(F.data.startswith("apri:"), AdminFlow.choosing_priority)
async def cb_admin_priority_chosen(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        return
    priority = call.data.split(":")[1]
    data = await state.get_data()
    tid = data.get("priority_ticket_id")
    if tid:
        db.set_ticket_priority(tid, priority)
        await call.message.answer(t("ru", "admin_priority_changed", id=tid, priority=priority_label(priority, "ru")))
    await state.clear()
    await call.answer()


@dp.callback_query(F.data.startswith("history:"))
async def cb_admin_history(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Нет доступа.", show_alert=True)
        return
    tid = int(call.data.split(":")[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await call.answer("Тикет не найден.")
        return
    msgs = db.get_messages(tid, limit=10)
    if not msgs:
        await call.answer("Нет сообщений.")
        return
    lines = []
    for m in msgs:
        icon = "U" if m["sender"] == "user" else ("A" if m["sender"] == "admin" else "I")
        ts = m["sent_at"][11:16] if m["sent_at"] else ""
        lines.append(f"[{icon}][{ts}] {m['text'] or '[media]'}")
    cat = category_label(ticket["category"], "ru")
    pri = priority_label(ticket["priority"], "ru")
    await call.message.answer(
        t("ru", "ticket_info", id=tid,
          status=t("ru", "status_open" if ticket["status"] == "open" else "status_closed"),
          full_name=ticket["full_name"], username=ticket["username"] or "none",
          category=cat, priority=pri, created_at=ticket["created_at"],
          history="\n".join(lines)),
        parse_mode="HTML",
        reply_markup=ticket_actions_kb(tid, closed=(ticket["status"] == "closed")),
    )
    await call.answer()


@dp.message(AdminFlow.replying)
async def admin_send_reply(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    data = await state.get_data()
    tid = data.get("reply_ticket_id")
    if not tid:
        await state.clear()
        return
    ticket = db.get_ticket(tid)
    if not ticket:
        await msg.answer("Тикет не найден.")
        await state.clear()
        return

    lang = ticket["language"]
    uid = ticket["user_id"]
    caption_prefix = t(lang, "support_reply", time=now_str(), text="").rstrip()

    try:
        if msg.text:
            db.add_message(tid, "admin", msg.text)
            await bot.send_message(uid, t(lang, "support_reply", time=now_str(), text=msg.text), parse_mode="HTML")
        elif msg.photo:
            db.add_message(tid, "admin", f"[фото] {msg.caption or ''}")
            await bot.send_photo(uid, msg.photo[-1].file_id,
                                 caption=f"{caption_prefix}\n{msg.caption or ''}".strip(),
                                 parse_mode="HTML")
        elif msg.document:
            db.add_message(tid, "admin", f"[файл: {msg.document.file_name}]")
            await bot.send_document(uid, msg.document.file_id,
                                    caption=f"{caption_prefix}\n{msg.caption or ''}".strip(),
                                    parse_mode="HTML")
        elif msg.video:
            db.add_message(tid, "admin", f"[видео] {msg.caption or ''}")
            await bot.send_video(uid, msg.video.file_id,
                                 caption=f"{caption_prefix}\n{msg.caption or ''}".strip(),
                                 parse_mode="HTML")
        elif msg.voice:
            db.add_message(tid, "admin", "[голосовое]")
            await bot.send_voice(uid, msg.voice.file_id)
        elif msg.audio:
            db.add_message(tid, "admin", f"[аудио: {msg.audio.file_name or 'audio'}]")
            await bot.send_audio(uid, msg.audio.file_id)
        elif msg.sticker:
            db.add_message(tid, "admin", f"[стикер]")
            await bot.send_sticker(uid, msg.sticker.file_id)
        else:
            db.add_message(tid, "admin", "[медиа]")
            await bot.send_message(uid, t(lang, "support_reply", time=now_str(), text="[медиа]"), parse_mode="HTML")

        await msg.answer(
            t("ru", "admin_reply_sent", full_name=ticket["full_name"]),
            reply_markup=admin_main_kb(),
        )
    except Exception as e:
        await msg.answer(t("ru", "admin_reply_fail", error=str(e)))
        log.error(f"Reply delivery: {e}")

    await state.clear()


@dp.message(Command("ticket"))
async def cmd_ticket(msg: Message):
    if not is_admin(msg.from_user.id):
        return
    parts = msg.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await msg.answer(t("ru", "ticket_cmd_usage"))
        return
    tid = int(parts[1])
    ticket = db.get_ticket(tid)
    if not ticket:
        await msg.answer(t("ru", "ticket_not_found", id=tid))
        return
    msgs = db.get_messages(tid, limit=10)
    lines = []
    for m in msgs:
        icon = "U" if m["sender"] == "user" else ("A" if m["sender"] == "admin" else "I")
        ts = m["sent_at"][11:16] if m["sent_at"] else ""
        lines.append(f"[{icon}][{ts}] {m['text'] or '[media]'}")
    closed = ticket["status"] == "closed"
    await msg.answer(
        t("ru", "ticket_info", id=tid,
          status=t("ru", "status_closed" if closed else "status_open"),
          full_name=ticket["full_name"], username=ticket["username"] or "none",
          category=category_label(ticket["category"], "ru"),
          priority=priority_label(ticket["priority"], "ru"),
          created_at=ticket["created_at"],
          history="\n".join(lines) or "No messages"),
        parse_mode="HTML", reply_markup=ticket_actions_kb(tid, closed=closed),
    )


async def main():
    db.init_db()
    log.info("LolzLoader Support Bot started")
    log.info(f"Admins: {len(ADMIN_IDS)} | Security: active")
    await dp.start_polling(bot, allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    asyncio.run(main())
