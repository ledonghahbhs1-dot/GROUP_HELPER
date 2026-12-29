from aiogram import Bot
from typing import Optional
from cachetools import TTLCache
import config

# Group-admin status per (chat, user). Dropped as soon as Telegram reports a
# member change (see main.py), otherwise after a minute.
_admin_cache: "TTLCache[tuple[int, int], bool]" = TTLCache(maxsize=10000, ttl=60)

def forget_admin_status(chat_id: int, user_id: int) -> None:
    _admin_cache.pop((chat_id, user_id), None)

def is_user_allowed_private(user) -> bool:
    """Checks if the user is @wolfmodyt or in OWNER_IDS"""
    if not user:
        return False
    if user.id in config.OWNER_IDS:
        return True
    if user.username:
        clean_uname = user.username.strip().lower().lstrip("@")
        allowed_list = [u.strip().lower().lstrip("@") for u in config.ALLOWED_PRIVATE_USERNAMES]
        if clean_uname in allowed_list:
            return True
    return False

async def is_admin_or_owner(chat_id: int, user, bot: Bot, sender_chat=None) -> bool:
    """
    Checks if a user or sender is:
    1. Anonymous Admin / Sending as Group / Sending as Channel (`sender_chat`)
    2. Telegram GroupAnonymousBot (ID: 1087968824)
    3. Super Admin @wolfmodyt or OWNER_IDS
    4. Group Administrator or Creator
    """
    # 1. When sending as Group or Channel (Telegram Anonymous Admin)
    if sender_chat is not None:
        return True

    if not user:
        return False

    # 2. Telegram Official Anonymous Bot & Service Notifications
    if user.id in [1087968824, 777000] or getattr(user, "username", "") == "GroupAnonymousBot":
        return True

    # 3. @wolfmodyt and OWNER_IDS always have super admin permission everywhere
    if is_user_allowed_private(user):
        return True

    # 4. Telegram Group Admin / Creator status check
    if chat_id < 0:
        cached = _admin_cache.get((chat_id, user.id))
        if cached is not None:
            return cached
        try:
            member = await bot.get_chat_member(chat_id, user.id)
        except Exception:
            return False
        is_admin = member.status in ["administrator", "creator"]
        _admin_cache[(chat_id, user.id)] = is_admin
        return is_admin

    return False
