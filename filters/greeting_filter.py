"""Replies to messages that are nothing but a greeting ("hi", "xin chào", ...)."""
import re
from typing import Optional

from cachetools import TTLCache

_GREETINGS = {
    "en": ("hi", "hello", "hey", "good morning", "good evening"),
    "vi": ("xin chào", "xin chao", "chào", "chào bạn", "chao ban", "chào shop", "chào ad"),
    "es": ("hola", "buenos días", "buenas"),
    "pt": ("oi", "olá", "bom dia", "boa noite"),
    "id": ("halo", "hai"),
    "fr": ("bonjour", "salut"),
    "tr": ("merhaba", "selam"),
    "ru": ("привет", "здравствуйте"),
    "zh": ("你好", "您好", "大家好"),
    "ar": ("مرحبا", "السلام عليكم"),
    "th": ("สวัสดี", "สวัสดีครับ", "สวัสดีค่ะ"),
}

_REPLIES = {
    "en": "Hello{name}! How can I help you?",
    "vi": "Xin chào{name}! Mình giúp gì được cho bạn?",
    "es": "¡Hola{name}! ¿En qué puedo ayudarte?",
    "pt": "Olá{name}! Como posso ajudar?",
    "id": "Halo{name}! Ada yang bisa dibantu?",
    "fr": "Bonjour{name} ! Comment puis-je vous aider ?",
    "tr": "Merhaba{name}! Nasıl yardımcı olabilirim?",
    "ru": "Привет{name}! Чем могу помочь?",
    "zh": "你好{name}！有什么可以帮你的？",
    "ar": "مرحبا{name}! كيف يمكنني مساعدتك؟",
    "th": "สวัสดี{name}! ให้ช่วยอะไรได้บ้าง?",
}

# Words that may follow a greeting without turning it into a real request.
_FILLERS = ("", " all", " everyone", " guys", " admin", " bro", " mọi người", " a todos", " pessoal")

_PHRASES = {
    greeting + filler: lang
    for lang, greetings in _GREETINGS.items()
    for greeting in greetings
    for filler in _FILLERS
}

_recently_greeted: TTLCache = TTLCache(maxsize=5000, ttl=30)


def greeting_language(text: str) -> Optional[str]:
    """Language code when `text` is only a greeting, else None."""
    cleaned = (text or "").strip().lower()
    # Trim punctuation/emoji at both ends without touching letters or combining marks (Thai, Vietnamese).
    cleaned = re.sub(r"^[\W_]+|[!.,?~…！。？\s\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]+$", "", cleaned)
    return _PHRASES.get(" ".join(cleaned.split()))


def greeting_reply(chat_id: int, user_id: int, text: str, name: str = "") -> Optional[str]:
    """Plain-text answer to a greeting (plus an English line if needed), at most once per 30s per user."""
    lang = greeting_language(text)
    if not lang or (chat_id, user_id) in _recently_greeted:
        return None
    _recently_greeted[(chat_id, user_id)] = True
    name = f" {name}" if name else ""
    reply = _REPLIES[lang].format(name=name)
    if lang != "en":
        reply += "\nEnglish: " + _REPLIES["en"].format(name=name)
    return reply
