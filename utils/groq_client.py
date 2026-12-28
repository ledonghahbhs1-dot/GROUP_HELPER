"""
Groq-powered fallback assistant.

When a user's message looks like a real question but doesn't match any of the
bot's canned FAQ filters (arena/pricing/payment/script/etc.), this module asks
a Groq-hosted LLM to reason about it and reply in whatever language the user
wrote in. Keeps the bot's existing fast, free, keyword-matched answers as the
first line of response; this is only the "hard question" fallback.
"""
import time
from typing import Optional
import aiohttp
from cachetools import TTLCache
import config
from utils.logger import logger

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = (
    "You are the support assistant for the WolfMod Dragon City community "
    "(Telegram group + bot). You help with questions about the WolfMod "
    "Dragon City script/tool: features, how things work, troubleshooting "
    "ideas, and general game questions about Dragon City.\n\n"
    "Rules:\n"
    "- Always reply in the SAME language the user's message is written in. "
    "If it mixes languages, reply in whichever language dominates.\n"
    "- Think the question through and reason step by step internally, but "
    "only output your final, concise answer - never show your chain of thought.\n"
    "- Keep replies short and practical: a few sentences, or a short list for "
    "multi-step instructions. This is a chat app, not an essay.\n"
    "- Never invent prices, payment details, account info, or download links - "
    "you don't have access to current pricing/payment data. If asked about "
    "those, say you're not sure and suggest they type \"price\", \"pay\", or "
    "\"script\" instead, or contact @wolfmodyt.\n"
    "- If you genuinely don't know or the question needs a human admin "
    "(disputes, refunds, bans, account-specific issues), say so plainly and "
    "point them to @wolfmodyt rather than guessing.\n"
    "- Never claim to be anything other than an AI assistant if asked."
)

# Per-user cooldown so one person can't burn through the API quota alone.
_cooldown: "TTLCache[int, float]" = TTLCache(maxsize=5000, ttl=60)
_COOLDOWN_SECONDS = 20


def is_on_cooldown(user_id: int) -> bool:
    now = time.monotonic()
    last = _cooldown.get(user_id)
    if last is not None and (now - last) < _COOLDOWN_SECONDS:
        return True
    _cooldown[user_id] = now
    return False


async def ask_groq(question: str, user_id: int = 0) -> Optional[str]:
    """
    Sends `question` to Groq's chat-completions endpoint.
    Returns the assistant's reply text, or None if unconfigured/failed
    (callers should silently skip the AI fallback in that case).
    """
    api_key = config.GROQ_API_KEY
    if not api_key:
        return None

    question = (question or "").strip()
    if not question:
        return None

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": config.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question[:2000]},
        ],
        "temperature": 0.4,
        "max_tokens": 500,
    }

    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.post(
                GROQ_API_URL, json=payload, timeout=aiohttp.ClientTimeout(total=12)
            ) as response:
                if response.status != 200:
                    body = await response.text()
                    logger.warning("Groq API returned %s: %s", response.status, body[:300])
                    return None
                data = await response.json()
                choices = data.get("choices") or []
                if not choices:
                    return None
                reply = (choices[0].get("message", {}) or {}).get("content", "")
                reply = (reply or "").strip()
                return reply or None
    except Exception as e:
        logger.warning("Groq API request failed for user %s: %s", user_id, e)
        return None


def looks_like_a_question(text: str) -> bool:
    """
    Cheap heuristic gate before spending an API call: only bother asking Groq
    for things that plausibly ARE a question (not a single emoji, a greeting,
    a sticker caption, etc.).
    """
    if not text:
        return False
    cleaned = text.strip()
    if len(cleaned) < 6 or len(cleaned) > 600:
        return False
    if cleaned.startswith("/"):
        return False
    lowered = cleaned.lower()
    if "?" in cleaned:
        return True
    question_words = (
        # English
        "how", "what", "why", "when", "where", "which", "who", "can i", "can you",
        "is it", "does it", "do i", "should i",
        # Vietnamese
        "lam sao", "làm sao", "lam the nao", "làm thế nào", "tai sao", "tại sao",
        "khi nao", "khi nào", "o dau", "ở đâu", "nhu the nao", "như thế nào",
        "co the", "có thể", "la gi", "là gì", "co phai", "có phải",
    )
    return any(lowered.startswith(w) or f" {w} " in f" {lowered} " for w in question_words)
