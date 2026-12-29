import re
from utils.text_cleaner import cached_search
import unicodedata
from typing import Tuple
from utils.text_cleaner import normalize_text_for_filter, normalize_keep_accents
from database.db import db

# Explicit accented profanity (checked against raw text with word boundaries)
# Excludes ambiguous words like 'đi' (to go), 'dù' (though), 'các' (plural), 'lon' (can), 'cụ' (elder)
ACCENTED_BAD_WORDS = [
    "đĩ", "con đĩ", "đồ đĩ", "làm đĩ", "đĩ thoã", "đĩ mẹ",
    "địt", "địt mẹ", "địt con mẹ", "địt cụ", "địtmẹ",
    "đụ", "đụ má", "đụ mẹ", "đụmẹ", "đụmá", "đụ bà",
    "lồn", "hãm lồn", "xạo lồn", "xàm lồn", "như lồn", "con lồn",
    "cặc", "như cặc", "con cặc", "buồi", "đầu buồi",
    "óc chó", "chó đẻ", "súc vật", "súc sinh",
    "thằng chó", "thằng điên", "con mẹ mày", "mả mày", "mả cha mày", "tổ sư", "bố mày",
    "cút đi", "cút mẹ", "đéo", "đéo cần",
    "mất dạy", "đồ khốn", "khốn nạn", "bú cu"
]

# Unaccented profanity: only forms with no innocent reading. Phrases such as
# "con di", "lam di", "bo may", "du ma", "cho de" or "con lon" are ordinary
# Vietnamese typed without accents, and "dm" means Direct Message.
UNACCENTED_BAD_WORDS = [
    "dmm", "dkm", "dcm", "clm", "clmm", "vcl", "vkl",
    "dit me", "ditme", "dit con me", "dit cu", "duma", "dume",
    "con me may", "ma cha may", "suc vat", "sucsinh", "cut me", "cut di",
    "bitch", "fuck", "fucker", "fucking", "asshole", "motherfucker", "cunt", "whore", "nigger", "pussy", "dick"
]

# Slurs spelled out one letter at a time: d.u.m.a, f u c k, d_m_m
SPACED_LETTERS = re.compile(r'(?<![^\W_])[^\W_](?:[\W_]+[^\W_](?![^\W_])){2,}')
STRONG_SLURS = ["duma", "dume", "ditme", "fuck", "bitch", "cunt", "asshole", "clmm", "vcl"]

class ProfanityFilter:
    async def check_profanity(self, text: str, chat_id: int) -> Tuple[bool, str]:
        """
        Detects vulgar, abusive or insulting language using precise word boundaries.
        Prevents false positives on normal words like 'đi' (to go), 'media', 'condition'.
        Returns (is_violated: bool, matched_word: str)
        """
        if not text:
            return False, ""

        raw_lower = unicodedata.normalize("NFC", text.lower())
        normalized = normalize_text_for_filter(text)
        cleaned = normalize_keep_accents(text)

        # 1. Check accented profanity on raw text with boundary
        for bad in ACCENTED_BAD_WORDS:
            pattern = r'(?<!\w)' + re.escape(bad) + r'(?!\w)'
            if cached_search(pattern, raw_lower, re.IGNORECASE):
                return True, bad

        # 2. Check unaccented profanity, never on accent-stripped text
        for bad in UNACCENTED_BAD_WORDS:
            pattern = r'(?<!\w)' + re.escape(bad) + r'(?!\w)'
            if cached_search(pattern, raw_lower) or cached_search(pattern, cleaned):
                return True, bad

        # 3. Check custom banned words from DB for this chat
        custom_words = await db.get_banned_words(chat_id)
        for custom in custom_words:
            c_clean = custom.strip().lower()
            if not c_clean:
                continue
            # If custom word has accents, check raw text; otherwise check normalized
            if any(ord(char) > 127 for char in c_clean):
                pattern = r'(?<!\w)' + re.escape(c_clean) + r'(?!\w)'
                if cached_search(pattern, raw_lower, re.IGNORECASE):
                    return True, custom
            else:
                pattern = r'(?<!\w)' + re.escape(c_clean) + r'(?!\w)'
                if cached_search(pattern, normalized, re.IGNORECASE):
                    return True, custom

        # 4. Obfuscated slurs: only letters typed apart, never substrings of words
        for run in SPACED_LETTERS.findall(raw_lower):
            letters = re.sub(r'[\W_]', '', run)
            for slur in STRONG_SLURS:
                if slur in letters:
                    return True, slur

        return False, ""

profanity_filter = ProfanityFilter()
