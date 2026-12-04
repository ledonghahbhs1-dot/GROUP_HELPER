import asyncio
import os
import sys
import time

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

import config
from database.db import db
from utils.text_cleaner import normalize_text_for_filter, strip_all_delimiters
from utils.emoji_helper import emoji_mgr
from utils.auth import is_user_allowed_private, is_admin_or_owner
from filters.spam_filter import spam_filter
from filters.profanity_filter import profanity_filter
from filters.link_filter import link_filter

class MockUser:
    def __init__(self, user_id, username, full_name=None, is_bot=False):
        self.id = user_id
        self.username = username
        self.full_name = full_name or username
        self.is_bot = is_bot

class MockBot:
    pass

async def test():
    print("1. Testing Database init...")
    await db.init_db()
    
    settings = await db.get_chat_settings(-100999999999)
    print("Settings loaded:", settings)
    assert settings["max_warns"] == 5, "Default max_warns must be 5!"
    assert settings["warn_action"] == "ban", "Default warn_action must be ban!"
    
    print("2. Testing Master Auth for @wolfmodyt...")
    user_wolfmod = MockUser(12345, "wolfmodyt")
    user_wolfmod_caps = MockUser(12345, "WolfModYT")
    user_stranger = MockUser(67890, "stranger_guy")
    
    bot = MockBot()
    assert await is_admin_or_owner(-100123456, user_wolfmod, bot) == True, "@wolfmodyt must have master admin access everywhere!"
    assert await is_admin_or_owner(0, user_wolfmod, bot) == True, "@wolfmodyt must have access in private chat!"
    assert is_user_allowed_private(user_wolfmod_caps) == True, "@WolfModYT must be allowed!"
    assert is_user_allowed_private(user_stranger) == False, "Strangers must be denied in private!"
    print("Auth tests passed ✅")
    
    print("3. Testing Custom Emojis...")
    await emoji_mgr.load_emojis()
    sig = emoji_mgr.signature
    print("Signature:", repr(sig))
    assert "5211129162206560202" in sig or "wolfmodyt" in sig
    assert "5213205860498549992" in emoji_mgr.clock
    assert "5213205860498549992" in emoji_mgr.warn
    assert emoji_mgr.get("unknown_non_vip_key") == "", "Any icon without a VIP ID must not be used (return empty string)"

    
    print("4. Testing Emoji Fallback Stripper...")
    raw_html = '<tg-emoji emoji-id="12345">👑</tg-emoji> Hello <tg-emoji emoji-id="67890">⚠️</tg-emoji>'
    clean_html = emoji_mgr.strip_tg_emojis(raw_html)
    print("Stripped fallback:", clean_html)
    assert clean_html == "👑 Hello ⚠️", "Fallback stripping failed!"
    
    print("5. Testing Payment Detection (Bilingual)...")
    from filters.payment_filter import payment_detector
    from utils.emoji_helper import get_payment_info_text
    
    assert payment_detector.is_payment_query("pay") == True
    assert payment_detector.is_payment_query("how to pay?") == True
    assert payment_detector.is_payment_query("xin stk chuyen khoan") == True
    assert payment_detector.is_payment_query("cho minh xin gia vip voi") == True
    assert payment_detector.is_payment_query("thanh toan the nao") == True
    assert payment_detector.is_payment_query("paypal me") == True
    assert payment_detector.is_payment_query("vcb le dong ha") == True
    assert payment_detector.is_payment_query("rewarble code") == True
    assert payment_detector.is_payment_query("hello good morning") == False
    
    pay_text = get_payment_info_text()
    assert "paypal.me/wolfmod243" in pay_text
    assert "dameyt123@gmail.com" in pay_text
    assert "9382382864" in pay_text
    assert "rewarble.com" in pay_text
    assert "PAYMENT METHODS" in pay_text

    print("5.5 Testing Multilingual Pricing Detector (100+ keywords)...")
    from filters.pricing_filter import pricing_detector
    from utils.emoji_helper import get_pricing_info_text

    # English
    assert pricing_detector.is_pricing_query("price")[0] == True
    assert pricing_detector.is_pricing_query("how much is vip key?")[0] == True
    assert pricing_detector.is_pricing_query("what is the cost of subscription?")[0] == True
    assert pricing_detector.is_pricing_query("pricing")[0] == True
    assert pricing_detector.is_pricing_query("check price")[0] == True

    # Vietnamese
    assert pricing_detector.is_pricing_query("giá bao nhiêu")[0] == True
    assert pricing_detector.is_pricing_query("xin bảng giá vip với ad")[0] == True
    assert pricing_detector.is_pricing_query("gia key het bao nhieu tien")[0] == True
    assert pricing_detector.is_pricing_query("cho em xin gia 30 ngay")[0] == True
    assert pricing_detector.is_pricing_query("cho em xin gia 7 ngay")[0] == True

    # Spanish & Portuguese
    assert pricing_detector.is_pricing_query("cuanto cuesta el vip?")[0] == True
    assert pricing_detector.is_pricing_query("precio")[0] == True
    assert pricing_detector.is_pricing_query("qual o valor da key?")[0] == True
    assert pricing_detector.is_pricing_query("quanto custa o vip")[0] == True

    # Russian & Translit
    assert pricing_detector.is_pricing_query("сколько стоит вип?")[0] == True
    assert pricing_detector.is_pricing_query("цена ключа")[0] == True
    assert pricing_detector.is_pricing_query("skolko stoit vip")[0] == True

    # Indonesian & Turkish
    assert pricing_detector.is_pricing_query("berapa harga vip key?")[0] == True
    assert pricing_detector.is_pricing_query("vip fiyati ne kadar?")[0] == True

    # French & German
    assert pricing_detector.is_pricing_query("combien coute le vip?")[0] == True
    assert pricing_detector.is_pricing_query("wie viel kostet der key?")[0] == True

    # Tagalog & Arabic & Hindi
    assert pricing_detector.is_pricing_query("magkano ang vip key?")[0] == True
    assert pricing_detector.is_pricing_query("كم سعر")[0] == True
    assert pricing_detector.is_pricing_query("vip key price kya hai?")[0] == True

    # Negative test
    assert pricing_detector.is_pricing_query("hello how are you")[0] == False

    # Tool PC pricing queries
    assert pricing_detector.is_pricing_query("tool pc price")[0] == True
    assert pricing_detector.is_pricing_query("gia tool pc")[0] == True
    assert pricing_detector.is_pricing_query("pc price")[0] == True

    pricing_text = get_pricing_info_text()
    assert "$3 USD" in pricing_text or "3$" in pricing_text
    assert "7 Days" in pricing_text or "7 ngày" in pricing_text
    assert "$1 USD" not in pricing_text and "2 Days" not in pricing_text
    assert "$7 USD" in pricing_text or "7$" in pricing_text
    assert "30 Days" in pricing_text or "30 ngày" in pricing_text
    from handlers.vip_handlers import VIP_PLANS
    assert "7day" in VIP_PLANS and VIP_PLANS["7day"]["usd"] == "3" and VIP_PLANS["7day"]["vnd"] == 75000
    assert "2day" not in VIP_PLANS
    assert "$5 USD" in pricing_text
    assert "$15 USD" in pricing_text
    assert "$35 USD" in pricing_text
    assert "7-Day Trial" in pricing_text
    assert "1-Month Plan" in pricing_text
    assert "3-Month Plan" in pricing_text
    assert "wolfmod.xyz/dragon-city" in pricing_text or "dragon-city" in pricing_text
    assert "pay" in pricing_text
    print("Multilingual pricing detector tests passed ✅")

    print("5.8 Testing Multilingual Feature & VIP Mod Menu Detector...")
    from filters.feature_filter import feature_detector
    from utils.emoji_helper import get_features_info_text

    assert feature_detector.is_feature_query("features")[0] == True
    assert feature_detector.is_feature_query("what are the vip features?")[0] == True
    assert feature_detector.is_feature_query("cho xem danh sach tinh nang voi")[0] == True
    assert feature_detector.is_feature_query("script co chuc nang gi vay ad?")[0] == True
    assert feature_detector.is_feature_query("que funciones tiene")[0] == True
    assert feature_detector.is_feature_query("quais sao as funcoes do vip")[0] == True
    assert feature_detector.is_feature_query("какие функции у вип скрипта")[0] == True
    assert feature_detector.is_feature_query("apa saja fitur vip script")[0] == True
    assert feature_detector.is_feature_query("hello good morning")[0] == False

    feat_text = get_features_info_text()
    assert "WOLFMOD — DRAGON CITY SCRIPT (CLOUD EDITION)" in feat_text
    assert "FREE EDITION FEATURES (V3.0)" in feat_text
    assert "VIP EDITION FEATURES (V11.2 — FULL)" in feat_text
    assert "Easy Arena" in feat_text
    assert "Always Your Turn" in feat_text
    assert "Auto-Battle &amp; Loop" in feat_text
    assert "Auto Collect &amp; Claim" in feat_text
    assert "No-Sample Orb Trade" in feat_text
    assert "Unlimited Ad Speedup" in feat_text
    assert "DEVICE SUPPORT &amp; REQUIREMENTS" in feat_text
    assert "wolfmod.xyz/dragon-city" in feat_text
    assert "$3 / 7 Days" in feat_text
    assert "$1 / 2 Days" not in feat_text
    assert len(emoji_mgr.strip_tg_emojis(emoji_mgr.format_msg(feat_text))) <= 4096
    print("Feature detector tests passed ✅")

    print("5.9 Testing Bypass Verified Skill & Skill Hacks Detector (Multilingual)...")
    from filters.bypassverify_filter import bypassverify_detector
    assert bypassverify_detector.is_bypassverify_query("skill")[0] == True
    assert bypassverify_detector.is_bypassverify_query("skills")[0] == True
    assert bypassverify_detector.is_bypassverify_query("bypass skill")[0] == True
    assert bypassverify_detector.is_bypassverify_query("skill hack")[0] == True
    assert bypassverify_detector.is_bypassverify_query("hack skill")[0] == True
    assert bypassverify_detector.is_bypassverify_query("kỹ năng")[0] == True
    assert bypassverify_detector.is_bypassverify_query("habilidad")[0] == True
    assert bypassverify_detector.is_bypassverify_query("bypass verified skill")[0] == True
    assert bypassverify_detector.is_bypassverify_query("how to bypass skill verification")[0] == True
    assert bypassverify_detector.is_bypassverify_query("hello friend")[0] == False
    print("Bypass Verified Skill detector tests passed ✅")

    print("5.10 Testing Buy VIP & Free Key Multilingual Detectors...")
    from filters.buyvip_filter import buyvip_detector
    from filters.freekey_filter import freekey_detector
    assert buyvip_detector.is_buyvip_query("buy vip")[0] == True
    assert buyvip_detector.is_buyvip_query("mua vip")[0] == True
    assert buyvip_detector.is_buyvip_query("comprar vip")[0] == True
    assert buyvip_detector.is_buyvip_query("beli vip")[0] == True
    assert buyvip_detector.is_buyvip_query("vip satin al")[0] == True
    assert freekey_detector.is_freekey_query("free key")[0] == True
    assert freekey_detector.is_freekey_query("key free")[0] == True
    assert freekey_detector.is_freekey_query("nhan key free")[0] == True
    assert freekey_detector.is_freekey_query("clave gratis")[0] == True
    print("Buy VIP & Free Key detector tests passed ✅")

    print("5.11 Testing Multilingual Translator to English...")
    from utils.translator import translate_to_english, is_translatable_text
    assert is_translatable_text("/tr hello") == False
    assert is_translatable_text("https://t.me/youtubewolfmod") == False
    assert is_translatable_text("12345") == False
    assert is_translatable_text("xin chao moi nguoi") == True
    trans_vi = await translate_to_english("xin chào tất cả các bạn")
    assert trans_vi is not None
    assert trans_vi[0] == "vi"
    assert "hello" in trans_vi[2].lower() or "everyone" in trans_vi[2].lower()
    print("Multilingual translator tests passed ✅")

    print("6. Testing Script & Tool Detection (Bilingual)...")
    from filters.script_filter import script_detector
    from utils.emoji_helper import get_script_tool_info_text, get_vip_script_text, get_free_script_text, get_pc_tool_text
    from handlers.member_handlers import build_vip_script_keyboard, build_free_script_keyboard, build_pc_tool_keyboard, build_all_scripts_keyboard
    
    assert script_detector.is_script_query("script") == True
    assert script_detector.is_script_query("tool") == True
    assert script_detector.is_script_query("dragon city tool") == True
    assert script_detector.is_script_query("how to get vip key?") == True
    assert script_detector.is_script_query("cho xin key free voi") == True
    assert script_detector.is_script_query("lay key dc o dau") == True
    assert script_detector.is_script_query("wolfmod dragon city") == True
    assert script_detector.is_script_query("hello how are you") == False

    # VIP Script queries
    assert script_detector.is_vip_script_query("script vip") == True
    assert script_detector.is_vip_script_query("vip script") == True
    assert script_detector.is_vip_script_query("tải script vip") == True
    assert script_detector.is_vip_script_query("cho link script vip") == True
    assert script_detector.is_vip_script_query("script free") == False

    # Free Script queries
    assert script_detector.is_free_script_query("script free") == True
    assert script_detector.is_free_script_query("free script") == True
    assert script_detector.is_free_script_query("tai script free") == True
    assert script_detector.is_free_script_query("script mien phi") == True
    assert script_detector.is_free_script_query("script vip") == False

    # PC Tool queries
    assert script_detector.is_pc_tool_query("tool pc") == True
    assert script_detector.is_pc_tool_query("tai tool pc") == True
    assert script_detector.is_pc_tool_query("link tool pc") == True
    assert script_detector.is_pc_tool_query("script vip") == False
    
    script_text = get_script_tool_info_text()
    assert "wolfmod.xyz/dragon-city" in script_text
    assert "DRAGON CITY TOOL AND SCRIPT" in script_text
    assert "https://t.me/youtubewolfmod/492" in script_text
    assert "https://t.me/youtubewolfmod/604" in script_text
    assert config.VIP_SCRIPT_URL == "https://t.me/youtubewolfmod/604"
    assert config.FREE_SCRIPT_URL == "https://t.me/youtubewolfmod/604"

    pc_text = get_pc_tool_text()
    assert "https://t.me/youtubewolfmod/492" in pc_text
    assert "DRAGON CITY TOOL PC" in pc_text
    assert "$5 USD" in pc_text
    assert "$15 USD" in pc_text
    assert "$35 USD" in pc_text
    assert "7-Day Trial" in pc_text

    vip_text = get_vip_script_text()
    assert "https://t.me/youtubewolfmod/604" in vip_text
    assert "DRAGON CITY VIP SCRIPT" in vip_text

    free_text = get_free_script_text()
    assert "https://t.me/youtubewolfmod/604" in free_text
    assert "DRAGON CITY FREE SCRIPT" in free_text

    # Test keyboards
    class MockMeBot:
        async def get_me(self):
            return type("BotMe", (), {"username": "guard_bot"})()

    mbot = MockMeBot()
    vip_kb = await build_vip_script_keyboard(mbot, "group")
    assert any(btn.url == config.VIP_SCRIPT_URL for row in vip_kb.inline_keyboard for btn in row)
    assert any(btn.icon_custom_emoji_id == config.VIP_SCRIPT_BUTTON_ICON_ID for row in vip_kb.inline_keyboard for btn in row if btn.url == config.VIP_SCRIPT_URL)

    pc_kb = await build_pc_tool_keyboard(mbot, "group")
    assert any(btn.url == config.PC_TOOL_URL for row in pc_kb.inline_keyboard for btn in row)
    assert any(btn.icon_custom_emoji_id == config.PC_TOOL_BUTTON_ICON_ID for row in pc_kb.inline_keyboard for btn in row if btn.url == config.PC_TOOL_URL)

    free_kb = await build_free_script_keyboard(mbot, "group")
    assert any(btn.url == config.FREE_SCRIPT_URL for row in free_kb.inline_keyboard for btn in row)
    assert any(btn.icon_custom_emoji_id == config.FREE_SCRIPT_BUTTON_ICON_ID for row in free_kb.inline_keyboard for btn in row if btn.url == config.FREE_SCRIPT_URL)

    all_kb = await build_all_scripts_keyboard(mbot, "group")
    all_urls = [btn.url for row in all_kb.inline_keyboard for btn in row if btn.url]
    assert config.VIP_SCRIPT_URL in all_urls
    assert config.PC_TOOL_URL in all_urls
    assert config.FREE_SCRIPT_URL in all_urls
    assert any(btn.icon_custom_emoji_id == config.FREE_SCRIPT_BUTTON_ICON_ID for row in all_kb.inline_keyboard for btn in row if btn.url == config.FREE_SCRIPT_URL)

    print("Script detector tests passed ✅")

    print("6.5 Testing Issue / Not Working / No Effect Detector (Bilingual)...")
    from filters.issue_filter import issue_detector
    from utils.emoji_helper import get_issue_support_text
    
    assert issue_detector.is_issue_query("sao tool khong hoat dong vay ad?")[0] == True
    assert issue_detector.is_issue_query("script này không có tác dụng gì cả")[0] == True
    assert issue_detector.is_issue_query("the key is not working today")[0] == True
    assert issue_detector.is_issue_query("why is it not work")[0] == True
    assert issue_detector.is_issue_query("tool bị lỗi rồi ad")[0] == True
    assert issue_detector.is_issue_query("k chay dc roi")[0] == True
    assert issue_detector.is_issue_query("it broke and won't work")[0] == True
    assert issue_detector.is_issue_query("hello how are you")[0] == False
    
    issue_text = get_issue_support_text(987654, "Test Member")
    assert "PLEASE PROVIDE VIDEO OR PHOTO PROOF" in issue_text
    assert "@wolfmodyt" in issue_text
    assert "video recording" in issue_text or "screenshot" in issue_text
    print("Issue / Not Working detector tests passed ✅")

    print("7. Testing Bot Forward Detection...")
    from handlers.message_handlers import check_bot_forward
    from aiogram.types import MessageOriginUser, User
    
    bot_origin = MessageOriginUser(type="user", date=12345, sender_user=User(id=999, is_bot=True, first_name="SpamBot", username="spambot"))
    human_origin = MessageOriginUser(type="user", date=12345, sender_user=User(id=888, is_bot=False, first_name="RealHuman", username="human"))
    
    class MockMsg:
        def __init__(self, forward_origin=None, forward_from=None, via_bot=None):
            self.forward_origin = forward_origin
            self.forward_from = forward_from
            self.via_bot = via_bot
    
    is_fwd_bot, desc1 = check_bot_forward(MockMsg(forward_origin=bot_origin))
    assert is_fwd_bot == True, "Bot origin should be detected"
    assert "@spambot" in desc1

    is_fwd_human, _ = check_bot_forward(MockMsg(forward_origin=human_origin))
    assert is_fwd_human == False, "Human origin should not be detected as bot"

    is_via_bot, desc2 = check_bot_forward(MockMsg(via_bot=User(id=777, is_bot=True, first_name="InlineBot", username="inline_bot")))
    assert is_via_bot == True, "Inline bot should be detected"
    assert "@inline_bot" in desc2
    print("Bot forward tests passed ✅")
    
    print("8. Testing Link Filter & Bot Link Detection & Masking...")
    from filters.link_filter import link_filter, mask_link_preview
    from aiogram.types import MessageEntity
    
    class MockLinkMsg:
        def __init__(self, text=None, caption=None, entities=None, caption_entities=None):
            self.text = text
            self.caption = caption
            self.entities = entities or []
            self.caption_entities = caption_entities or []

    # 8.1 Bot link detection & masking (only 3-4 keywords of link shown)
    has_link_bot1, desc_bot1, is_bot1 = await link_filter.check_links(MockLinkMsg(text="Tham gia bot https://t.me/tapswap_bot?start=r_123456789abc nhe"), -100999999999, own_bot_username="my_guard_bot")
    assert has_link_bot1 == True and is_bot1 == True, "Bot URL should be detected as bot link"
    assert "..." in desc_bot1, "Link must be masked with ..."
    assert "r_123456789abc" not in desc_bot1, "Full query parameters must NOT be shown in warning"
    print("Bot link masked preview:", desc_bot1)

    has_link_bot2, desc_bot2, is_bot2 = await link_filter.check_links(MockLinkMsg(text="Nhan token tai @dogshouse_bot"), -100999999999, own_bot_username="my_guard_bot")
    assert has_link_bot2 == True and is_bot2 == True, "Bot mention should be detected as bot link"

    # 8.2 Own bot link should NOT be detected as violation
    has_own_bot, _, _ = await link_filter.check_links(MockLinkMsg(text="Chat voi bot nha @my_guard_bot"), -100999999999, own_bot_username="my_guard_bot")
    assert has_own_bot == False, "Own bot mention should not be flagged"

    # 8.3 General Telegram group link
    has_link1, desc1, is_bot_gen1 = await link_filter.check_links(MockLinkMsg(text="Join my group t.me/somegroup"), -100999999999)
    assert has_link1 == True, "Telegram link should be detected"
    assert "..." in desc1, "General link must also be masked with ..."

    # 8.4 General web URL
    has_link2, desc2, _ = await link_filter.check_links(MockLinkMsg(text="Check this link https://spam-site.xyz/promo/long/path/query"), -100999999999)
    assert has_link2 == True, "Web URL should be detected"
    assert "..." in desc2, "Web URL must be masked"

    # 8.5 Telegram invite link
    has_link3, desc3, _ = await link_filter.check_links(MockLinkMsg(text="Join private invite https://t.me/+AbCdEfGh123"), -100999999999)
    assert has_link3 == True, "Telegram invite + link should be detected"

    # 8.6 Normal message
    has_link4, _, _ = await link_filter.check_links(MockLinkMsg(text="Hello bro how are you"), -100999999999)
    assert has_link4 == False, "Normal message without link should pass"
    print("8.5 Testing Profanity Filter (0 False Positives)...")
    from filters.profanity_filter import profanity_filter
    
    # False positive prevention test cases
    assert (await profanity_filter.check_profanity("Akhnaf Giovanna ࣩࣩࣧࣧࣧࣧࣧࣧࣧࣧࣧࣧࣧࣧ", -100999999999))[0] == False
    assert (await profanity_filter.check_profanity("Chung ta cung di choi nhe", -100999999999))[0] == False
    assert (await profanity_filter.check_profanity("Minh mua 1 lon coca", -100999999999))[0] == False
    assert (await profanity_filter.check_profanity("Xin audio va media", -100999999999))[0] == False
    assert (await profanity_filter.check_profanity("Dieu kien tham gia the nao", -100999999999))[0] == False
    
    # Real profanity detection test cases
    assert (await profanity_filter.check_profanity("con đĩ này", -100999999999))[0] == True
    assert (await profanity_filter.check_profanity("đĩ", -100999999999))[0] == True
    assert (await profanity_filter.check_profanity("duma thang kia", -100999999999))[0] == True
    assert (await profanity_filter.check_profanity("you are a fucking bitch", -100999999999))[0] == True
    print("Profanity filter tests passed (0 false positives) ✅")

    print("9. Testing Scam & Spam Accusation Detection...")
    from filters.scam_filter import scam_detector
    
    is_scam1, kw1 = scam_detector.is_scam_message("thằng này lừa đảo anh em cẩn thận")
    assert is_scam1 == True and ("lừa đảo" in kw1 or "lua dao" in kw1 or "lừa" in kw1)
    
    is_scam2, kw2 = scam_detector.is_scam_message("this guy is a scammer and fraud")
    assert is_scam2 == True and ("scam" in kw2 or "fraud" in kw2)
    
    is_scam3, kw3 = scam_detector.is_scam_message("report thằng này spam bot")
    assert is_scam3 == True and "spam" in kw3
    
    is_scam4, kw4 = scam_detector.is_scam_message("nó bùng tiền của tôi rồi")
    assert is_scam4 == True and ("bùng tiền" in kw4 or "bung tien" in kw4)
    
    is_scam5, _ = scam_detector.is_scam_message("hello admin, how are you today?")
    assert is_scam5 == False
    print("Scam & Spam detection tests passed ✅")
    
    print("10. Testing Welcome Message & Admin Info...")
    from handlers.member_handlers import build_welcome_text, should_welcome
    
    welcome_str = build_welcome_text("Dragon City VIP", 112233, "Nguyen Van A")
    assert "WELCOME TO DRAGON CITY VIP!" in welcome_str
    assert "@wolfmodyt" in welcome_str
    assert "ADMIN & SUPPORT" in welcome_str
    assert "GROUP SECURITY & RULES" in welcome_str
    assert "5 warnings" in welcome_str
    
    assert should_welcome(-100123, 9999) == True
    assert should_welcome(-100123, 9999) == False, "Duplicate welcome within 30s should be prevented"
    print("Welcome message tests passed ✅")
    
    print("10.5 Testing Math Captcha Verification (Addition & 4 Buttons)...")
    from handlers.member_handlers import (
        generate_captcha_problem,
        build_captcha_keyboard,
        build_captcha_text,
        should_start_captcha,
        is_pending_captcha,
        clear_pending_captcha,
        _pending_captchas
    )

    # 1. Test generate_captcha_problem
    for _ in range(20):
        n1, n2, ans, opts = generate_captcha_problem()
        assert n1 + n2 == ans, "Math addition must be correct!"
        assert len(opts) == 4, "Must generate exactly 4 options!"
        assert len(set(opts)) == 4, "All 4 options must be unique!"
        assert ans in opts, "Correct answer must be present in options!"
        assert all(isinstance(x, int) and x > 0 for x in opts), "All options must be positive integers!"

    # 2. Test build_captcha_keyboard
    kb = build_captcha_keyboard(123456, 15, [10, 15, 12, 8])
    total_buttons = [btn for row in kb.inline_keyboard for btn in row]
    assert len(total_buttons) == 4, "Keyboard must contain exactly 4 buttons!"
    assert any(btn.callback_data == "vcap:123456:15:15" for btn in total_buttons), "Must have correct answer button"
    assert any(btn.callback_data == "vcap:123456:10:15" for btn in total_buttons), "Must have option button"

    # 3. Test build_captcha_text
    cap_text = build_captcha_text("Dragon City VIP", 98765, "Test User", 8, 9)
    assert "8 + 9 = ?" in cap_text
    assert "MEMBER VERIFICATION" in cap_text
    assert "98765" in cap_text
    assert "Test User" in cap_text

    # 4. Test rate limiting & pending status
    test_chat = -100987654
    test_u = 554433
    assert should_start_captcha(test_chat, test_u) == True
    assert should_start_captcha(test_chat, test_u) == False, "Duplicate start should be prevented"

    _pending_captchas[(test_chat, test_u)] = {"created_at": time.time(), "correct_ans": 15}
    assert is_pending_captcha(test_chat, test_u) == True
    clear_pending_captcha(test_chat, test_u)
    assert is_pending_captcha(test_chat, test_u) == False

    # 5. Test on_captcha_callback behavior
    from handlers.member_handlers import on_captcha_callback

    class MockCallback:
        def __init__(self, data, from_user, chat_id, message_id=1):
            self.data = data
            self.from_user = from_user
            self.message = type("MockMsg", (), {
                "chat": type("MockChat", (), {"id": chat_id, "title": "Test Group"})(),
                "message_id": message_id,
                "delete": self._del,
            })()
            self.answered_text = None
            self.alert = None
            self.deleted = False

        async def answer(self, text=None, show_alert=False):
            self.answered_text = text
            self.alert = show_alert

        async def _del(self):
            self.deleted = True

    class MockRestrictBot:
        def __init__(self):
            self.restricted = []

        async def restrict_chat_member(self, chat_id, user_id, permissions=None):
            self.restricted.append((chat_id, user_id, permissions.can_send_messages))

        async def send_message(self, *args, **kwargs):
            return None

        async def get_me(self):
            return type("MockBotMe", (), {"id": 12345, "username": "testbot"})()

    mock_bot = MockRestrictBot()
    user_target = MockUser(777, "newguy", "New Guy")
    user_other = MockUser(888, "otherguy", "Other Guy")

    _pending_captchas[(test_chat, 777)] = {"created_at": time.time(), "correct_ans": 14}

    # Case A: Other user clicks button
    cb_other = MockCallback("vcap:777:14:14", user_other, test_chat)
    await on_captcha_callback(cb_other, mock_bot)
    assert cb_other.alert == True
    assert "not for you" in cb_other.answered_text.lower()
    assert is_pending_captcha(test_chat, 777) == True

    # Case B: Target user clicks wrong answer
    cb_wrong = MockCallback("vcap:777:10:14", user_target, test_chat)
    await on_captcha_callback(cb_wrong, mock_bot)
    assert cb_wrong.alert == True
    assert "incorrect" in cb_wrong.answered_text.lower()
    assert is_pending_captcha(test_chat, 777) == True

    # Case C: Target user clicks correct answer
    cb_correct = MockCallback("vcap:777:14:14", user_target, test_chat)
    await on_captcha_callback(cb_correct, mock_bot)
    assert cb_correct.alert == False
    assert "verified successfully" in cb_correct.answered_text.lower()
    assert cb_correct.deleted == True
    assert is_pending_captcha(test_chat, 777) == False
    assert any(c == test_chat and u == 777 and can_send == True for c, u, can_send in mock_bot.restricted)

    # Case D: Message blocked while pending captcha
    from handlers.message_handlers import inspect_message

    class MockPendingUserMsg:
        def __init__(self, chat_id, user, text="hello group"):
            self.chat = type("MockChat", (), {"id": chat_id, "type": "supergroup", "title": "Test Group"})()
            self.from_user = user
            self.sender_chat = None
            self.text = text
            self.caption = None
            self.deleted = False
            self.bot = mock_bot

        async def delete(self):
            self.deleted = True

    _pending_captchas[(test_chat, 999)] = {"created_at": time.time(), "correct_ans": 10}
    pending_user = MockUser(999, "pending_guy", "Pending Guy")
    msg_pending = MockPendingUserMsg(test_chat, pending_user, "Can I chat now?")
    await inspect_message(msg_pending, mock_bot)
    assert msg_pending.deleted == True, "Message from user pending captcha must be deleted!"
    clear_pending_captcha(test_chat, 999)

    print("Math Captcha verification tests passed ✅")
    
    print("11. Testing Target ID Resolution & Admin Command Parser...")
    from handlers.admin_handlers import resolve_target, parse_admin_cmd
    from aiogram.filters import CommandObject
    
    class MockTargetMsg:
        def __init__(self, reply_to_message=None, entities=None, chat=None):
            self.reply_to_message = reply_to_message
            self.entities = entities or []
            self.chat = chat or type("MockChat", (), {"id": -100123456, "type": "supergroup"})()

    class MockRepliedMsg:
        def __init__(self, from_user=None, sender_chat=None):
            self.from_user = from_user
            self.sender_chat = sender_chat

    # Save user into DB cache for @username resolution test
    await db.save_user(111222333, "masteroogwayv1", "Master Oogway")

    # Case 1: ID provided in arguments (/warn 987654321 spam)
    cmd_with_id = CommandObject(prefix="/", command="warn", args="987654321 spamming links")
    t_id1, t_name1, rem1 = await resolve_target(MockTargetMsg(), MockBot(), cmd_with_id)
    assert t_id1 == 987654321
    assert rem1 == "spamming links"

    # Case 2: Plain text command with ID (warn 987654321 spam or ban 987654321)
    t_id1_plain, _, rem1_plain = await resolve_target(MockTargetMsg(), MockBot(), raw_args="987654321 spamming links")
    assert t_id1_plain == 987654321
    assert rem1_plain == "spamming links"

    # Case 3: Username provided in arguments (/unban @masteroogwayv1 and unwarn @masteroogwayv1)
    cmd_unban_user = CommandObject(prefix="/", command="unban", args="@masteroogwayv1")
    t_id_u1, t_name_u1, _ = await resolve_target(MockTargetMsg(), MockBot(), cmd_unban_user)
    assert t_id_u1 == 111222333, f"Expected 111222333, got {t_id_u1}"
    assert "Master Oogway" in t_name_u1

    t_id_u2, t_name_u2, _ = await resolve_target(MockTargetMsg(), MockBot(), raw_args="@masteroogwayv1")
    assert t_id_u2 == 111222333

    # Case 4: ID resolved from reply message (/ban reason)
    cmd_no_args = CommandObject(prefix="/", command="ban", args="rule violation")
    replied_user = MockUser(555666, "badguy")
    t_id2, t_name2, rem2 = await resolve_target(MockTargetMsg(reply_to_message=MockRepliedMsg(from_user=replied_user)), MockBot(), cmd_no_args)
    assert t_id2 == 555666
    assert rem2 == "rule violation"

    # Case 5: No ID provided and no reply -> Must return None
    cmd_empty = CommandObject(prefix="/", command="kick", args="")
    t_id3, _, _ = await resolve_target(MockTargetMsg(), MockBot(), cmd_empty)
    assert t_id3 is None, "Should not resolve target when no ID and no reply"

    # Case 6: Banned Users Database & Username Resolution for already-banned users
    await db.add_banned_user(-100123456, 777888999, "bannedguy", "Banned Guy", "Violated rules")
    banned_list = await db.get_banned_users(-100123456)
    assert any(u["user_id"] == 777888999 for u in banned_list), "Banned user must be in banned_list"
    
    # Resolving already banned user by @username
    t_id_banned, _, _ = await resolve_target(MockTargetMsg(), MockBot(), raw_args="@bannedguy")
    assert t_id_banned == 777888999, f"Expected 777888999 for @bannedguy, got {t_id_banned}"
    
    # Remove from banned list
    await db.remove_banned_user(-100123456, 777888999)
    banned_list_after = await db.get_banned_users(-100123456)
    assert not any(u["user_id"] == 777888999 for u in banned_list_after)

    # Case 7: parse_admin_cmd helper with username, banlist and numeric ID
    assert parse_admin_cmd("warn 123456789 spam", False) == ("warn", "123456789 spam")
    assert parse_admin_cmd("unban @masteroogwayv1", False) == ("unban", "@masteroogwayv1")
    assert parse_admin_cmd("unwarn @masteroogwayv1", False) == ("unwarn", "@masteroogwayv1")
    assert parse_admin_cmd("ban @masteroogwayv1", False) == ("ban", "@masteroogwayv1")
    assert parse_admin_cmd("/unban @masteroogwayv1", False) == ("unban", "@masteroogwayv1")
    assert parse_admin_cmd("/unwarn @masteroogwayv1", False) == ("unwarn", "@masteroogwayv1")
    assert parse_admin_cmd("banlist", False) == ("banlist", "")
    assert parse_admin_cmd("banned", False) == ("banned", "")
    assert parse_admin_cmd("/banlist", False) == ("banlist", "")
    assert parse_admin_cmd("warn", True) == ("warn", "")
    assert parse_admin_cmd("ban", True) == ("ban", "")
    assert parse_admin_cmd("i warn you", False) is None
    assert parse_admin_cmd("pay", False) is None, "'pay' must NOT be parsed as an admin moderation command"

    # Case 8: PlainAdminCommandFilter filter check
    from handlers.admin_handlers import PlainAdminCommandFilter
    class MockFilterMsg:
        def __init__(self, text, reply_to_message=None):
            self.text = text
            self.reply_to_message = reply_to_message

    filter_inst = PlainAdminCommandFilter()
    assert await filter_inst(MockFilterMsg("pay")) == False, "Filter must return False for 'pay' so message falls through to payment detector!"
    assert await filter_inst(MockFilterMsg("warn 123456789")) == {"parsed_admin_cmd": ("warn", "123456789")}
    print("Target ID Resolution, Banned Users Registry & Command Parser tests passed ✅")

    print("\n==========================================")
    print("ALL TESTS PASSED WITH 100% SUCCESS! ✅")
    print("==========================================\n")

if __name__ == "__main__":
    asyncio.run(test())
