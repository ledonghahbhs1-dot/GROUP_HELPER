import re
from utils.text_cleaner import cached_search
from typing import Set, Tuple
from utils.text_cleaner import normalize_keep_accents

# Asking whether the shop is honest is a question for the AI, not a report.
TRUST_QUESTION = re.compile(
    r"^(is|are)\s+(it|this|that|wolfmod|you|the (mod|shop|tool|script|site))\b[^.!]*\?$"
    r"|\b(lừa( đảo)?|lua( dao)?|scam)\s*(không|khong|ko)\b"
)

# 100+ Scam/Fraud Related Keywords (Multiple Languages: English, Vietnamese, Spanish, Portuguese, Chinese, Russian, French, etc.)
SCAM_KEYWORDS_RAW = [
    # ===== ENGLISH (30+ keywords) =====
    # Removed as too generic / common in normal chat: "fake" (fake news etc.),
    # "con" (collides with Spanish/Portuguese "con" = "with"), "scheme" (e.g.
    # "control scheme" in a game-mod bot), "hacker" (this bot's own customers
    # describe their tools that way).
    "scam", "scammer", "scamming", "fraud", "fraudster", "con artist", "phishing", "phish",
    "stealing", "steal", "money laundering", "ponzi", "pyramid scheme",
    "counterfeit", "bogus", "deceive", "deception", "misleading",
    "hustle", "ripoff", "rip off", "ripoff artist",
    "blackmail", "extortion", "embezzlement", "swindle", "spammer", "spam bot", "is spamming", "keeps spamming", "nó spam", "đang spam",

    # ===== VIETNAMESE (30+ keywords) =====
    # Removed: "độc quyền"/"độc lập" (monopoly/independent - unrelated),
    # "công cộng" (public - unrelated), "bán thân" (unrelated), "lạm dụng"
    # (too broad), "tội danh" (legal jargon, too broad), "hacker" (see above).
    "lừa", "lừa đảo", "lừa danh", "lừa tiền", "lừa dối", "lua dao", "lua tien", "scam", "scammer",
    "gian lận", "gian dối", "chiếm đoạt", "chiếm doat", "đánh cắp", "danh cap",
    "khống chế tài khoản", "giả mạo", "gia mao", "mạo danh", "mao danh",
    "ăn cơm nhà không trả tiền", "khũ khu", "khư khư", "chơi xấu", "chơi khăm",
    "lũng đoạn", "lung doan", "thao túng", "thao tung",
    "tham nhũng", "tham nhung", "rửa tiền", "rua tien",
    "bùng tiền", "bung tien", "quỵt tiền", "quyt tien", "bóc phốt", "boc phot", "phốt", "tố cáo", "tố scam", "to scam",

    # ===== SPANISH (15+ keywords) =====
    # Removed "falso"/"falsa" (too common as plain "wrong/incorrect").
    "estafa", "estafador", "fraude", "defraudador", "engaño", "engañar",
    "falsificación", "ladrón", "hurto", "robo",
    "extorsión", "chantaje", "timador", "timar", "suplantación",

    # ===== PORTUGUESE (15+ keywords) =====
    # Removed "duvidoso"/"suspeito" (mild everyday words, not accusations).
    "fraude", "fraudador", "estelionatário", "golpe", "golpista",
    "enganação", "enganar", "falsificação", "falsificado", "roubo",
    "furto", "extorsão", "chantagem", "saque",

    # ===== CHINESE (15+ keywords) =====
    "诈骗", "欺诈", "骗子", "骗人", "假冒", "冒充", "盗用", "盗窃",
    "抢劫", "勒索", "敲诈", "洗钱", "欺骗", "信息盗窃",

    # ===== RUSSIAN (10+ keywords) =====
    "мошенничество", "мошенник", "обман", "обманщик", "подделка",
    "фальшивый", "кража", "воровство", "шантаж", "вымогательство",

    # ===== FRENCH (10+ keywords) =====
    # Removed "faux" (everyday "wrong/false") and "vol" (collides with "flight").
    "arnaque", "arnaqueur", "fraude", "escroc", "escroquerie",
    "contrefait", "extorsion", "chantage", "usurpation",

    # ===== ITALIAN (8+ keywords) =====
    # Removed "falso" (everyday "wrong/false").
    "truffa", "truffatore", "frode", "falsificazione", "furto", "estorsione", "ricatto",

    # ===== GERMAN (8+ keywords) =====
    "Betrug", "Betrüger", "Betrugsmasche", "Fälschung", "gefälscht", "Raub", "Erpressung", "Diebstahl",

    # ===== TURKISH (8+ keywords) =====
    # Removed "gasp" (collides with the English exclamation "gasp").
    "dolandırma", "dolandırıcı", "sahtekarlık", "sahte", "hırsızlık", "şantaj", "iz kaybı",

    # ===== THAI (5+ keywords) =====
    "ฉ้อโกง", "โกง", "ลวงโลก", "ปลอม", "ปล้น", "อดฮัก",

    # ===== JAPANESE (5+ keywords) =====
    "詐欺", "詐欺師", "偽造", "偽物", "窃盗", "恐喝", "架空",

    # ===== INDONESIAN (5+ keywords) =====
    "penipuan", "penipu", "penyelundupan", "pemalsuan", "pencuri",

    # ===== MALAY (5+ keywords) =====
    "penipuan", "penipu", "pengganas", "pemalsuan", "pencuri",
]

class ScamDetector:
    def __init__(self):
        keywords_set: Set[str] = set()
        self.language_map = {}

        for kw in SCAM_KEYWORDS_RAW:
            keywords_set.add(kw.strip().lower())

        # Sort by length descending so longer compound phrases match first
        self.keywords_sorted = sorted(keywords_set, key=lambda x: len(x), reverse=True)

    def is_scam_message(self, text: str) -> Tuple[bool, str]:
        """
        Detects if the message contains scam/fraud keywords.
        Returns: (is_scam, matched_keyword)
        """
        if not text:
            return False, ""

        text_lower = text.lower().strip()
        normalized = normalize_keep_accents(text_lower)
        if TRUST_QUESTION.search(text_lower):
            return False, ""

        # Check keywords with word boundaries
        for kw in self.keywords_sorted:
            pattern = r'(?:\b|\s|^)' + re.escape(kw) + r'(?:\b|\s|$)'
            if cached_search(pattern, text_lower) or cached_search(pattern, normalized):
                return True, kw

        return False, ""

scam_detector = ScamDetector()
