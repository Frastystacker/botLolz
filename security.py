"""
security.py — Система безопасности LolzLoader Support Bot
===========================================================
Защиты:
  • Rate limiting (антиспам по сообщениям)
  • Anti-flood (слишком частые запросы — временный бан)
  • Глобальный лимит запросов в секунду (anti-DDoS)
  • Бан-лист (постоянный + временный)
  • Лимит длины сообщений
  • Фильтр опасного контента (SQL injection, команды, ссылки)
  • Лимит тикетов на пользователя за сутки
  • Защита callback_data (валидация формата)
  • Логирование подозрительной активности
  • Автоматический unban по истечению времени
"""

import time
import re
import logging
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Optional

log = logging.getLogger("security")

# ─────────────────────────────────────────────
#  НАСТРОЙКИ ЗАЩИТЫ
# ─────────────────────────────────────────────

# Антиспам: максимум сообщений за окно времени
RATE_LIMIT_MESSAGES  = 5    # макс. сообщений
RATE_LIMIT_WINDOW    = 10   # за N секунд

# Anti-flood: при превышении — временный бан
FLOOD_THRESHOLD      = 15   # сообщений
FLOOD_WINDOW         = 30   # за N секунд
FLOOD_BAN_DURATION   = 300  # бан на 5 минут (сек)

# Глобальный лимит запросов в секунду (anti-DDoS)
GLOBAL_RPS_LIMIT     = 30   # макс. запросов в секунду по всем юзерам

# Лимит тикетов за 24 часа на пользователя
MAX_TICKETS_PER_DAY  = 5

# Лимит сообщений в тикете в минуту
MAX_MSGS_PER_MINUTE  = 10

# Максимальная длина сообщения (символов)
MAX_MESSAGE_LENGTH   = 2000

# Максимальная длина callback_data
MAX_CALLBACK_LENGTH  = 64

# Подозрительные паттерны в тексте
DANGEROUS_PATTERNS = [
    r"(?i)(drop\s+table|delete\s+from|insert\s+into|union\s+select)",  # SQL injection
    r"(?i)(exec\s*\(|eval\s*\(|__import__|subprocess)",                 # Code injection
    r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]",                              # Управляющие символы
]

# Паттерны ссылок (разрешить или нет — настраивается)
LINK_PATTERN = re.compile(
    r"(https?://|t\.me/|@\w{5,}|bit\.ly|tinyurl)",
    re.IGNORECASE
)

# Разрешать ли ссылки от пользователей
ALLOW_LINKS = False

# ─────────────────────────────────────────────

@dataclass
class UserRecord:
    """Запись об активности пользователя."""
    # Очередь временных меток сообщений
    msg_timestamps: deque = field(default_factory=lambda: deque(maxlen=50))
    # Временный бан
    banned_until: float = 0.0
    # Счётчик нарушений
    violations: int = 0
    # Перманентный бан
    permanent_ban: bool = False
    # Тикеты за сегодня
    tickets_today: int = 0
    tickets_today_date: str = ""
    # Сообщения в минуту
    msgs_this_minute: deque = field(default_factory=lambda: deque(maxlen=20))


class SecurityManager:
    """Центральный менеджер безопасности."""

    def __init__(self):
        self._users: dict[int, UserRecord] = defaultdict(UserRecord)
        # Глобальная очередь для RPS лимита
        self._global_requests: deque = deque(maxlen=1000)
        # Постоянный список забаненных (persistent через БД — здесь in-memory копия)
        self._perm_banned: set[int] = set()
        # Кэш подозрительных паттернов (скомпилированные regex)
        self._danger_re = [re.compile(p) for p in DANGEROUS_PATTERNS]

    # ── Бан-лист ──────────────────────────────────────────────────────────

    def ban_user(self, user_id: int, permanent: bool = False,
                 duration: int = FLOOD_BAN_DURATION, reason: str = ""):
        rec = self._users[user_id]
        if permanent:
            rec.permanent_ban = True
            self._perm_banned.add(user_id)
            log.warning(f"🚫 PERMANENT BAN: user {user_id} | reason: {reason}")
        else:
            rec.banned_until = time.time() + duration
            log.warning(f"⏱ TEMP BAN: user {user_id} for {duration}s | reason: {reason}")

    def unban_user(self, user_id: int):
        rec = self._users[user_id]
        rec.permanent_ban = False
        rec.banned_until = 0.0
        rec.violations = 0
        self._perm_banned.discard(user_id)
        log.info(f"✅ UNBANNED: user {user_id}")

    def is_banned(self, user_id: int) -> tuple[bool, str]:
        """
        Возвращает (True, причина) если забанен, иначе (False, "").
        Автоматически снимает временный бан по истечению времени.
        """
        rec = self._users[user_id]
        if rec.permanent_ban:
            return True, "permanent"
        if rec.banned_until > time.time():
            remaining = int(rec.banned_until - time.time())
            return True, f"temp:{remaining}"
        elif rec.banned_until > 0:
            # Бан истёк — сбрасываем
            rec.banned_until = 0.0
            log.info(f"🔓 Temp ban expired for user {user_id}")
        return False, ""

    # ── Rate Limiting ──────────────────────────────────────────────────────

    def check_rate_limit(self, user_id: int) -> tuple[bool, str]:
        """
        Проверяет спам/флуд.
        Возвращает (ok, reason). ok=False — запрос нужно заблокировать.
        """
        now = time.time()
        rec = self._users[user_id]
        rec.msg_timestamps.append(now)

        # Считаем сообщения за RATE_LIMIT_WINDOW секунд
        window_msgs = sum(1 for ts in rec.msg_timestamps
                          if now - ts <= RATE_LIMIT_WINDOW)

        # Считаем сообщения за FLOOD_WINDOW секунд
        flood_msgs = sum(1 for ts in rec.msg_timestamps
                         if now - ts <= FLOOD_WINDOW)

        if flood_msgs >= FLOOD_THRESHOLD:
            rec.violations += 1
            # При повторных нарушениях — бан дольше
            ban_time = FLOOD_BAN_DURATION * min(rec.violations, 5)
            self.ban_user(user_id, duration=ban_time,
                          reason=f"flood ({flood_msgs} msgs in {FLOOD_WINDOW}s)")
            return False, "flood"

        if window_msgs > RATE_LIMIT_MESSAGES:
            log.info(f"⚠️ Rate limit: user {user_id} ({window_msgs} msgs/{RATE_LIMIT_WINDOW}s)")
            return False, "rate_limit"

        return True, ""

    def check_per_minute(self, user_id: int) -> bool:
        """Лимит сообщений в тикете за минуту."""
        now = time.time()
        rec = self._users[user_id]
        rec.msgs_this_minute.append(now)
        count = sum(1 for ts in rec.msgs_this_minute if now - ts <= 60)
        return count <= MAX_MSGS_PER_MINUTE

    # ── Глобальный RPS лимит ──────────────────────────────────────────────

    def check_global_rps(self) -> bool:
        """Глобальный anti-DDoS: ограничение запросов в секунду."""
        now = time.time()
        self._global_requests.append(now)
        rps = sum(1 for ts in self._global_requests if now - ts <= 1.0)
        if rps > GLOBAL_RPS_LIMIT:
            log.warning(f"🔥 Global RPS exceeded: {rps} req/s")
            return False
        return True

    # ── Тикеты за сутки ───────────────────────────────────────────────────

    def check_ticket_limit(self, user_id: int) -> bool:
        """Проверяет лимит тикетов за 24 часа."""
        from datetime import date
        today = date.today().isoformat()
        rec = self._users[user_id]
        if rec.tickets_today_date != today:
            rec.tickets_today = 0
            rec.tickets_today_date = today
        if rec.tickets_today >= MAX_TICKETS_PER_DAY:
            log.info(f"⚠️ Ticket limit: user {user_id} ({rec.tickets_today} tickets today)")
            return False
        return True

    def increment_ticket_count(self, user_id: int):
        from datetime import date
        today = date.today().isoformat()
        rec = self._users[user_id]
        if rec.tickets_today_date != today:
            rec.tickets_today = 0
            rec.tickets_today_date = today
        rec.tickets_today += 1

    # ── Валидация контента ────────────────────────────────────────────────

    def validate_message(self, text: str) -> tuple[bool, str]:
        """
        Проверяет текст сообщения.
        Возвращает (ok, reason).
        """
        if not text:
            return True, ""

        # Длина
        if len(text) > MAX_MESSAGE_LENGTH:
            return False, f"too_long:{len(text)}"

        # Опасные паттерны
        for pattern in self._danger_re:
            if pattern.search(text):
                return False, "dangerous_content"

        # Ссылки
        if not ALLOW_LINKS and LINK_PATTERN.search(text):
            return False, "links_not_allowed"

        return True, ""

    def validate_callback(self, data: str) -> bool:
        """Проверяет callback_data на валидность."""
        if not data or len(data) > MAX_CALLBACK_LENGTH:
            return False
        # Разрешены только: буквы, цифры, : _ -
        if not re.match(r'^[\w:\-]+$', data):
            return False
        return True

    # ── Получить статус пользователя ─────────────────────────────────────

    def get_user_violations(self, user_id: int) -> int:
        return self._users[user_id].violations

    def get_banned_list(self) -> list[int]:
        result = []
        now = time.time()
        for uid, rec in self._users.items():
            if rec.permanent_ban or rec.banned_until > now:
                result.append(uid)
        return result

    def get_stats(self) -> dict:
        now = time.time()
        total = len(self._users)
        temp_banned = sum(1 for r in self._users.values()
                          if r.banned_until > now and not r.permanent_ban)
        perm_banned = len(self._perm_banned)
        rps = sum(1 for ts in self._global_requests if now - ts <= 1.0)
        return {
            "total_users": total,
            "temp_banned": temp_banned,
            "perm_banned": perm_banned,
            "current_rps": rps,
        }


# Глобальный экземпляр
security = SecurityManager()


# ─────────────────────────────────────────────
#  MIDDLEWARE
# ─────────────────────────────────────────────

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from typing import Callable, Awaitable, Any


class SecurityMiddleware(BaseMiddleware):
    """
    Middleware — применяется ко всем входящим событиям.
    Проверяет бан, rate limit, глобальный RPS.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        user = None
        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user

        if user is None:
            return await handler(event, data)

        uid = user.id

        # 1. Глобальный RPS
        if not security.check_global_rps():
            log.warning(f"Global RPS exceeded, dropping event from {uid}")
            if isinstance(event, Message):
                try:
                    await event.answer("⚠️ Сервер перегружен. Попробуйте позже.")
                except Exception:
                    pass
            return  # дропаем

        # 2. Бан
        banned, reason = security.is_banned(uid)
        if banned:
            if reason == "permanent":
                if isinstance(event, Message):
                    try:
                        await event.answer("🚫 Вы заблокированы.")
                    except Exception:
                        pass
                elif isinstance(event, CallbackQuery):
                    try:
                        await event.answer("🚫 Вы заблокированы.", show_alert=True)
                    except Exception:
                        pass
            elif reason.startswith("temp:"):
                remaining = reason.split(":")[1]
                if isinstance(event, Message):
                    try:
                        await event.answer(
                            f"⏳ Вы временно заблокированы за спам.\n"
                            f"Осталось: {remaining} сек."
                        )
                    except Exception:
                        pass
                elif isinstance(event, CallbackQuery):
                    try:
                        await event.answer(
                            f"⏳ Заблокированы за спам. Осталось: {remaining}с",
                            show_alert=True
                        )
                    except Exception:
                        pass
            return  # не пускаем дальше

        # 3. Rate limit (только для сообщений)
        if isinstance(event, Message) and event.text:
            ok, rate_reason = security.check_rate_limit(uid)
            if not ok:
                if rate_reason == "flood":
                    try:
                        await event.answer(
                            "🚫 Вы заблокированы за флуд.\n"
                            f"Бан на {FLOOD_BAN_DURATION} секунд."
                        )
                    except Exception:
                        pass
                elif rate_reason == "rate_limit":
                    try:
                        await event.answer(
                            f"⚠️ Слишком много сообщений. "
                            f"Подождите {RATE_LIMIT_WINDOW} секунд."
                        )
                    except Exception:
                        pass
                return

        # 4. Валидация callback_data
        if isinstance(event, CallbackQuery):
            if not security.validate_callback(event.data or ""):
                log.warning(f"Invalid callback_data from {uid}: {event.data!r}")
                try:
                    await event.answer("❌ Неверный запрос.", show_alert=True)
                except Exception:
                    pass
                return

        return await handler(event, data)


class ContentFilterMiddleware(BaseMiddleware):
    """
    Middleware для фильтрации контента сообщений.
    Применяется только к Message.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        # Проверяем только текстовые сообщения
        if event.text:
            ok, reason = security.validate_message(event.text)
            if not ok:
                uid = event.from_user.id if event.from_user else 0
                log.warning(f"Content blocked from {uid}: reason={reason}")

                if reason.startswith("too_long"):
                    try:
                        await event.answer(
                            f"⚠️ Сообщение слишком длинное.\n"
                            f"Максимум {MAX_MESSAGE_LENGTH} символов."
                        )
                    except Exception:
                        pass
                elif reason == "dangerous_content":
                    try:
                        await event.answer("⚠️ Сообщение содержит недопустимый контент.")
                    except Exception:
                        pass
                    # Фиксируем нарушение
                    if event.from_user:
                        rec = security._users[event.from_user.id]
                        rec.violations += 1
                        if rec.violations >= 3:
                            security.ban_user(
                                event.from_user.id,
                                duration=3600,
                                reason="repeated dangerous content"
                            )
                elif reason == "links_not_allowed":
                    try:
                        await event.answer("⚠️ Отправка ссылок запрещена.")
                    except Exception:
                        pass
                return

        return await handler(event, data)
