import html
import re
from typing import Dict, List, Optional
from aiogram.exceptions import TelegramBadRequest
import config
from database.db import db

class EmojiManager:
    """
    Helper to render Telegram Premium Custom Emojis using <tg-emoji emoji-id="ID">Fallback</tg-emoji>
    """
    def __init__(self):
        self._db_emojis: Dict[str, Dict[str, str]] = {}

    async def load_emojis(self):
        """Forces the bot to use hardcoded safe config emojis to prevent DOCUMENT_INVALID bugs"""
        self._db_emojis = {}


    def get(self, key: str, fallback_override: Optional[str] = None) -> str:
        """
        Returns formatted HTML tg-emoji tag or standard emoji fallback
        """
        key_lower = key.lower().strip()
        emoji_id = ""
        fallback = fallback_override or ""

        # Check DB first
        if key_lower in self._db_emojis:
            emoji_id = self._db_emojis[key_lower].get("id", "").strip()
            if not fallback:
                fallback = self._db_emojis[key_lower].get("fallback", "")

        # Fallback to config
        if not emoji_id and key_lower in config.DEFAULT_EMOJIS:
            emoji_id = config.DEFAULT_EMOJIS[key_lower].get("id", "").strip()
            if not fallback:
                fallback = config.DEFAULT_EMOJIS[key_lower].get("fallback", "")

        if emoji_id and emoji_id.isdigit():
            return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'

        # No valid custom emoji ID — return the Unicode fallback character so
        # the emoji still renders (plain text) instead of silently vanishing.
        return fallback

    # Custom Emojis requested by user (Real valid IDs)
    @property
    def tele_logo(self) -> str:
        return self.get("tele_logo", "✈️")

    @property
    def clock(self) -> str:
        return self.get("clock", "⏳")

    @property
    def signature(self) -> str:
        """Required footer for every message: [5211129162206560202] :@wolfmodyt"""
        return f"\n\n{self.tele_logo} :@wolfmodyt"

    def format_msg(self, text: str) -> str:
        """Appends the mandatory signature to the message"""
        return f"{text}{self.signature}"

    def strip_tg_emojis(self, text: str) -> str:
        """Strips <tg-emoji> tags down to standard fallback emojis in case of invalid custom IDs"""
        return re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)

    # Convenient VIP Emoji methods — fallback chars: only ⭐ ⚠️ 👑 ✈️ confirmed safe in groups
    @property
    def vip(self) -> str:
        return self.get("vip", "👑")

    @property
    def shield(self) -> str:
        return self.get("shield", "⚠️")   # safe fallback

    @property
    def warn(self) -> str:
        return self.get("warn", "⚠️")

    @property
    def ban(self) -> str:
        return self.get("ban", "⚠️")      # safe fallback

    @property
    def mute(self) -> str:
        return self.get("mute", "⚠️")     # safe fallback

    @property
    def link(self) -> str:
        return self.get("link", "⭐")      # safe fallback

    @property
    def bot(self) -> str:
        return self.get("bot", "⚠️")      # safe fallback

    @property
    def spam(self) -> str:
        return self.get("spam", "⚠️")     # safe fallback

    @property
    def success(self) -> str:
        return self.get("success", "⭐")   # safe fallback

    @property
    def error(self) -> str:
        return self.get("error", "⚠️")    # safe fallback

    @property
    def settings(self) -> str:
        return self.get("settings", "⭐")  # safe fallback

    @property
    def diamond(self) -> str:
        return self.get("diamond", "⭐")   # ⭐ safe — 💎 causes DOCUMENT_INVALID

    @property
    def star(self) -> str:
        return self.get("star", "⭐")

    @property
    def lock(self) -> str:
        return self.get("lock", "⚠️")     # safe fallback

    @property
    def bell(self) -> str:
        return self.get("bell", "⭐")      # safe fallback

    @property
    def admin(self) -> str:
        """Returns VIP Crown icon for Administrators"""
        return self.get("vip", "👑")

    @property
    def welcome(self) -> str:
        """Animated megaphone — used to open/close the welcome message."""
        return self.get("welcome", "📢")

    @property
    def fire(self) -> str:
        """Animated fire — used for Dragon VIP feature section headers."""
        return self.get("fire", "🔥")

    @property
    def check(self) -> str:
        """Animated checkmark — used as the bullet for individual features."""
        return self.get("check", "✅")

    @property
    def prohibited(self) -> str:
        """Animated prohibition sign — used for "No ..." group rule bullets."""
        return self.get("prohibited", "🚫")

    @property
    def key(self) -> str:
        """Animated key icon — used where a license key is delivered to the buyer."""
        return self.get("key", "🔑")

    @property
    def choose(self) -> str:
        """Animated pointer icon — used on "Choose a plan/method" prompts."""
        return self.get("choose", "👉")

    @property
    def uid(self) -> str:
        """Animated ID-badge icon — shown before a member's Telegram ID."""
        return self.get("uid", "🆔")

    @property
    def sale(self) -> str:
        """Animated price-tag icon — used on flash-sale announcements."""
        return self.get("sale", "🏷️")

    @property
    def moneybag(self) -> str:
        return self.get("moneybag", "💰")

    @property
    def bank(self) -> str:
        return self.get("bank", "🏦")

    @property
    def card(self) -> str:
        return self.get("card", "💳")

    @property
    def memo(self) -> str:
        return self.get("memo", "📝")

    @property
    def free_script(self) -> str:
        return self.get("free_script", "🎁")

    @property
    def tool_title(self) -> str:
        return self.get("tool_title", "👑")

    @property
    def tool_access(self) -> str:
        return self.get("tool_access", "🌐")

    @property
    def openlink(self) -> str:
        return self.get("openlink", "🔗")

    @property
    def download_header(self) -> str:
        return self.get("download_header", "🔥")

    @property
    def features_header(self) -> str:
        return self.get("features_header", "💎")

    @property
    def daily_key_bullet(self) -> str:
        return self.get("daily_key_bullet", "🚀")

    @property
    def automation_bullet(self) -> str:
        return self.get("automation_bullet", "🤖")

    @property
    def download_prompt(self) -> str:
        return self.get("download_prompt", "📥")

    @property
    def pay_title(self) -> str:
        return self.get("pay_title", "👑")

    @property
    def pay_instant(self) -> str:
        return self.get("pay_instant", "🔥")

    @property
    def pay_manual(self) -> str:
        return self.get("pay_manual", "💎")

    @property
    def pay_paypal(self) -> str:
        return self.get("pay_paypal", "💵")

    @property
    def pay_binance(self) -> str:
        return self.get("pay_binance", "🪙")

    @property
    def pay_sociabuzz(self) -> str:
        return self.get("pay_sociabuzz", "☕")

    @property
    def pay_vcb(self) -> str:
        return self.get("pay_vcb", "🏦")

    @property
    def pay_check_note(self) -> str:
        return self.get("pay_check_note", "⚠️")

    @property
    def pay_ff_note(self) -> str:
        return self.get("pay_ff_note", "⚠️")

    @property
    def pay_gift_note(self) -> str:
        return self.get("pay_gift_note", "🎁")

    @property
    def pay_confirm_key(self) -> str:
        return self.get("pay_confirm_key", "🔑")

    @property
    def pay_confirm_vip(self) -> str:
        return self.get("pay_confirm_vip", "👑")

    @property
    def price_title(self) -> str:
        return self.get("price_title", "👑")

    @property
    def price_2days(self) -> str:
        return self.get("price_2days", "⏳")

    @property
    def price_30days(self) -> str:
        return self.get("price_30days", "💎")

    @property
    def price_how_to(self) -> str:
        return self.get("price_how_to", "🛒")

    @property
    def price_online(self) -> str:
        return self.get("price_online", "🌐")

    @property
    def price_pay_method(self) -> str:
        return self.get("price_pay_method", "💳")

    @property
    def price_dm(self) -> str:
        return self.get("price_dm", "📩")

    @property
    def price_admin(self) -> str:
        return self.get("price_admin", "👑")


from utils.logger import logger

emoji_mgr = EmojiManager()

async def _try_send_stripping_bad_emojis(send_fn, text: str, **kwargs):
    """
    Attempts to send `text`. If Telegram rejects it (e.g. DOCUMENT_INVALID, bad entities, boost required),
    falls back cleanly to stripped standard emojis, and then plain text.
    """
    try:
        return await send_fn(text, **kwargs)
    except TelegramBadRequest as e:
        logger.warning("TelegramBadRequest sending formatted text (%s) — falling back to plain HTML", e)
        plain_text = emoji_mgr.strip_tg_emojis(text)
        try:
            return await send_fn(plain_text, **kwargs)
        except TelegramBadRequest as e2:
            logger.error("Failed to send stripped HTML: %s — falling back to raw text", e2)
            clean_kwargs = {k: v for k, v in kwargs.items() if k != "parse_mode"}
            raw_text = re.sub(r'<[^>]+>', '', plain_text)
            try:
                return await send_fn(raw_text, **clean_kwargs)
            except Exception as e3:
                logger.error("Final send failure: %s", e3)
                return None

async def safe_answer(message, text: str, delay_sec: int = 0, **kwargs):
    """Helper to reply to a message safely handling tg-emoji tags with auto-retry and auto-delete"""
    msg = None
    try:
        msg = await _try_send_stripping_bad_emojis(message.answer, text, **kwargs)
    except Exception as e:
        logger.error(f"Error in safe_answer: {e}")
        try:
            msg = await message.answer(emoji_mgr.strip_tg_emojis(text), parse_mode="HTML", **kwargs)
        except Exception:
            pass

    if msg and delay_sec > 0:
        import asyncio
        asyncio.create_task(_delayed_delete(msg, delay_sec))
    return msg

async def safe_reply(message, text: str, delay_sec: int = 0, **kwargs):
    """Helper to reply directly to a message safely handling tg-emoji tags with auto-retry and auto-delete"""
    msg = None
    try:
        msg = await _try_send_stripping_bad_emojis(message.reply, text, **kwargs)
    except Exception as e:
        logger.error(f"Error in safe_reply: {e}")
        try:
            msg = await message.reply(emoji_mgr.strip_tg_emojis(text), parse_mode="HTML", **kwargs)
        except Exception:
            pass

    if msg and delay_sec > 0:
        import asyncio
        asyncio.create_task(_delayed_delete(msg, delay_sec))
    return msg

async def safe_send_message(bot, chat_id: int, text: str, delay_sec: int = 0, **kwargs):
    """Helper to send a message to a chat safely handling tg-emoji tags with auto-retry and auto-delete"""
    msg = None
    try:
        async def _sender(t, **kw):
            return await bot.send_message(chat_id=chat_id, text=t, **kw)
        msg = await _try_send_stripping_bad_emojis(_sender, text, **kwargs)
    except Exception as e:
        logger.error(f"Error in safe_send_message: {e}")
        try:
            msg = await bot.send_message(chat_id=chat_id, text=emoji_mgr.strip_tg_emojis(text), parse_mode="HTML", **kwargs)
        except Exception:
            pass

    if msg and delay_sec > 0:
        import asyncio
        asyncio.create_task(_delayed_delete(msg, delay_sec))
    return msg

async def safe_reply(message, text: str, delay_sec: int = 0, **kwargs):
    """Helper to reply directly to a message safely handling tg-emoji tags with auto-retry and auto-delete"""
    msg = None
    try:
        msg = await _try_send_stripping_bad_emojis(message.reply, text, **kwargs)
    except Exception as e:
        logger.error(f"Error in safe_reply: {e}")
        try:
            msg = await message.reply(emoji_mgr.strip_tg_emojis(text), parse_mode="HTML", **kwargs)
        except Exception:
            pass

    if msg and delay_sec > 0:
        import asyncio
        asyncio.create_task(_delayed_delete(msg, delay_sec))
    return msg

async def _delayed_delete(msg, delay_sec: int):
    import asyncio
    await asyncio.sleep(delay_sec)
    try:
        await msg.delete()
    except Exception:
        pass

def schedule_auto_delete(msg, delay_sec: int = 30):
    """Schedules a non-blocking background task to auto-delete msg after delay_sec seconds"""
    if msg:
        import asyncio
        asyncio.create_task(_delayed_delete(msg, delay_sec))

def get_payment_info_text() -> str:
    """Returns formatted VIP Payment Methods message using exclusively Premium VIP custom emojis"""
    return (
        f"{emoji_mgr.pay_title} <b>PAYMENT METHODS</b> {emoji_mgr.pay_title}\n\n"
        f"{emoji_mgr.pay_instant} <b>Want it instantly?</b> Tap <b>BUY VIP NOW</b> below for automated "
        f"checkout (USDT or bank QR) with your key delivered the moment payment is confirmed.\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.pay_manual} <i>Prefer to pay manually instead? Use any of these:</i>\n\n"
        f"{emoji_mgr.pay_paypal} <b>PayPal</b> <i>[GLOBAL]</i>\n"
        f"   ├ <code>paypal.me/wolfmod243</code>\n"
        f"   └ <code>dameyt123@gmail.com</code>\n\n"
        f"{emoji_mgr.pay_binance} <b>Binance ID</b> <i>[GLOBAL]</i>\n"
        f"   ├ ID: <code>1158594960</code>\n"
        f"   └ Deposit <i>(BEP20)</i>: <code>0xff924e6b692567a4d9462a3bbef33f48a138dd2e</code>\n\n"
        f"{emoji_mgr.pay_sociabuzz} <b>SociaBuzz TRIBE</b> <i>[GLOBAL]</i>\n"
        f"   └ <a href=\"https://sociabuzz.com/ldh/tribe\">Tap to open</a>\n\n"
        f"{emoji_mgr.pay_vcb} <b>Vietcombank</b> <i>[VIETNAM]</i>\n"
        f"   └ <code>9382382864</code> — LE DONG HA\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.pay_check_note} <i>Please double-check the details before sending.</i>\n"
        f"{emoji_mgr.pay_ff_note} <i>PayPal must be sent as <b>Friends &amp; Family</b>.</i>\n"
        f"{emoji_mgr.pay_gift_note} You can also redeem gift codes via <a href=\"https://rewarble.com/\">rewarble.com</a>\n\n"
        f"{emoji_mgr.pay_confirm_key} <b>After sending, DM</b> {emoji_mgr.pay_confirm_vip} :@wolfmodyt {emoji_mgr.pay_confirm_vip} <b>with your proof to confirm.</b>"
    )

def get_vip_script_text() -> str:
    """Returns formatted VIP Script V11.2 (Cloud Edition) download instructions with direct link"""
    return (
        f"{emoji_mgr.vip} <b>DRAGON CITY VIP SCRIPT V11.2 (CLOUD EDITION)</b> {emoji_mgr.vip}\n\n"
        f"{emoji_mgr.fire} <b>Dragon City VIP Script Download Link:</b>\n"
        f"{emoji_mgr.choose} <a href=\"{config.VIP_SCRIPT_URL}\">{config.VIP_SCRIPT_URL}</a>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.star} <b>VIP Features Included (V11.2 — FULL):</b>\n"
        f"• Auto-Battle &amp; Loop (Arena / League / Quest on x86_64)\n"
        f"• Easy Arena, Leagues / Friendly / Rescue &amp; Easy Quest Battle\n"
        f"• One-Hit Titan &amp; All Modes, God Mode, Remove Opponent Perks\n"
        f"• Set Level (1–70), Unlock Skins, Feed Ads, Clone Dragon, Bypass Busy\n"
        f"• No-Sample Trade, No-Duplicate Recall, Bypass Skills &amp; No Cooldown\n"
        f"• Unlimited Ad Speedup (-6h), Skip Hatch/Breed &amp; Event Cooldown\n"
        f"• Auto Collect &amp; Claim, Move Habitats, Block Ads &amp; Connection Error\n\n"
        f"{emoji_mgr.warn} <i>Supports Android 7.0+/12L+ (Root, Non-Root Virtual, PC Emulators; GG v101.1).</i>\n"
        f"{emoji_mgr.key} <b>To Buy VIP Key:</b> Type <code>/pay</code> or DM {emoji_mgr.vip} :@wolfmodyt {emoji_mgr.vip}"
    )

def get_free_script_text() -> str:
    """Returns formatted Free Script V3.0 (Cloud Edition) download instructions with direct link"""
    return (
        f"{emoji_mgr.free_script} <b>DRAGON CITY FREE SCRIPT V3.0 (CLOUD EDITION)</b> {emoji_mgr.free_script}\n\n"
        f"{emoji_mgr.free_script} <b>Dragon City Free Script Download Link:</b>\n"
        f"{emoji_mgr.choose} <a href=\"{config.FREE_SCRIPT_URL}\">{config.FREE_SCRIPT_URL}</a>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.star} <b>Unlocked for Free (V3.0):</b>\n"
        f"• Easy Arena\n"
        f"• Always Your Turn\n"
        f"• Speed Hack (Animation Speed)\n"
        f"• Tools: Revert All Values, Hide GG Icon, Force Close Game &amp; VIP Tree Preview\n\n"
        f"{emoji_mgr.warn} <i>Tap the button below to download, or use <code>/freescript</code> to get a Free Key!</i>\n"
        f"{emoji_mgr.diamond} <i>Want full V11.2 features (Auto-Battle, Auto Collect, One-Hit, God Mode)? Upgrade to VIP!</i>\n"
        f"{emoji_mgr.star} Type <code>/pay</code> or <code>/price</code> to view VIP plans."
    )

def get_pc_tool_text() -> str:
    """Returns formatted Tool PC download instructions and VIP packages with direct link"""
    return (
        f"{emoji_mgr.tool_title} <b>DRAGON CITY TOOL PC DOWNLOAD & VIP PACKAGES</b> {emoji_mgr.tool_title}\n\n"
        f"{emoji_mgr.vip} <b>Dragon City Tool PC Download Link:</b>\n"
        f"{emoji_mgr.choose} <a href=\"{config.PC_TOOL_URL}\">{config.PC_TOOL_URL}</a>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.vip} <b>VIP TOOL PC PACKAGES:</b>\n"
        f"{emoji_mgr.price_2days} <b>1. 7-Day Trial (Trial / Weekly):</b> <code>$5 USD</code>\n"
        f"   └ <i>• For new users who want to test before full commitment.</i>\n\n"
        f"{emoji_mgr.price_30days} <b>2. 1-Month Plan (Standard 30 Days):</b> <code>$15 USD</code>\n"
        f"   └ <i>• Most popular plan & best seller.</i>\n\n"
        f"{emoji_mgr.fire} <b>3. 3-Month Plan (Pro Combo):</b> <code>$35 USD</code> <i>(Save ~22%)</i>\n"
        f"   └ <i>• Best value for long-term access & maximum savings.</i>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.features_header} <b>Tool PC Features:</b>\n"
        f"• Full Dragon City PC automation tool\n"
        f"• Auto Heroic Race, Quests, Arenas, Chests & Breed Bot\n\n"
        f"{emoji_mgr.download_prompt} <i>Tap the button below to download Tool PC!</i>\n"
        f"{emoji_mgr.card} <b>To Buy VIP:</b> Type <code>/pay</code> or DM {emoji_mgr.vip} :@wolfmodyt {emoji_mgr.vip}"
    )

def get_pc_pricing_text() -> str:
    """Returns formatted VIP Tool PC Pricing & Packages with custom emojis"""
    return (
        f"{emoji_mgr.price_title} <b>DRAGON CITY VIP TOOL PC PACKAGES</b> {emoji_mgr.price_title}\n\n"
        f"{emoji_mgr.price_2days} <b>1. 7-Day Trial (Trial / Weekly):</b> <code>$5 USD</code>\n"
        f"   └ <i>• For new users who want to test before full commitment.</i>\n\n"
        f"{emoji_mgr.price_30days} <b>2. 1-Month Plan (Standard 30 Days):</b> <code>$15 USD</code>\n"
        f"   └ <i>• Most popular plan & best seller.</i>\n\n"
        f"{emoji_mgr.fire} <b>3. 3-Month Plan (Pro Combo):</b> <code>$35 USD</code> <i>(Save ~22%)</i>\n"
        f"   └ <i>• Best value for long-term access & maximum savings.</i>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.price_how_to} <b>HOW TO PURCHASE VIP:</b>\n"
        f"{emoji_mgr.price_online} <b>Tool PC Link:</b> <a href=\"{config.PC_TOOL_URL}\">{config.PC_TOOL_URL}</a>\n"
        f"{emoji_mgr.price_pay_method} <b>Payment Methods:</b> Type <code>pay</code> or <code>/pay</code>\n"
        f"{emoji_mgr.price_dm} <b>Direct Purchase via DM:</b> Contact Master Admin {emoji_mgr.price_admin} :@wolfmodyt {emoji_mgr.price_admin}"
    )

def get_script_tool_info_text() -> str:
    """Returns formatted VIP V11.2 & Free V3.0 Dragon City Tool and Script instructions with download links"""
    return (
        f"{emoji_mgr.tool_title} <b>DRAGON CITY TOOL AND SCRIPT (CLOUD EDITION)</b> {emoji_mgr.tool_title}\n\n"
        f"{emoji_mgr.tool_access} <b>Access Tools, Scripts and VIP Keys here:</b>\n"
        f"{emoji_mgr.openlink} <a href=\"https://www.wolfmod.xyz/dragon-city\">https://www.wolfmod.xyz/dragon-city</a>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.download_header} <b>DOWNLOAD SCRIPT &amp; TOOL LINKS:</b>\n"
        f"{emoji_mgr.vip} <b>Tool PC:</b> <a href=\"{config.PC_TOOL_URL}\">{config.PC_TOOL_URL}</a>\n"
        f"{emoji_mgr.vip} <b>Script VIP (V11.2):</b> <a href=\"{config.VIP_SCRIPT_URL}\">{config.VIP_SCRIPT_URL}</a>\n"
        f"{emoji_mgr.free_script} <b>Script Free (V3.0):</b> <a href=\"{config.FREE_SCRIPT_URL}\">{config.FREE_SCRIPT_URL}</a>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.features_header} <b>Key and Edition Highlights:</b>\n"
        f"{emoji_mgr.daily_key_bullet} <b>Free Edition (V3.0):</b> Easy Arena, Always Your Turn, Speed Hack &amp; GG Tools (get key via <code>/freescript</code>).\n"
        f"{emoji_mgr.automation_bullet} <b>VIP Edition (V11.2):</b> Auto-Battle &amp; Loop, Auto Collect &amp; Claim, One-Hit / God Mode, Unlimited Ad Speedup, Skip Timers &amp; more!\n"
        f"{emoji_mgr.download_prompt} <i>Visit the links above or tap buttons below to download!</i>\n\n"
        f"{emoji_mgr.card} <b>To Buy VIP directly:</b> Type <code>/pay</code> or DM {emoji_mgr.vip} :@wolfmodyt {emoji_mgr.vip}"
    )

def get_issue_support_text(user_id: int = 0, user_name: str = "") -> str:
    """Returns formatted English support message requesting video or photo evidence for not-working/issue reports"""
    user_line = ""
    if user_id and user_name:
        user_mention = f"<a href='tg://user?id={user_id}'>{html.escape(user_name)}</a>"
        user_line = f"{emoji_mgr.star} <b>Reported by:</b> {user_mention} (<code>{user_id}</code>)\n\n"
    elif user_id:
        user_line = f"{emoji_mgr.star} <b>User ID:</b> <code>{user_id}</code>\n\n"

    return (
        f"{emoji_mgr.shield} <b>TECHNICAL SUPPORT & ISSUE ASSISTANCE</b> {emoji_mgr.vip}\n\n"
        f"{user_line}"
        f"{emoji_mgr.warn} <b>Issue Notice:</b> <i>If the tool, script, or key is not working / has no effect:</i>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.star} <b>PLEASE PROVIDE VIDEO OR PHOTO PROOF:</b>\n"
        f"• Please reply with a <b>video recording</b> or <b>screenshot / photos</b> demonstrating the problem.\n"
        f"• Make sure to capture any error code, console log, or the exact behavior occurring.\n\n"
        f"{emoji_mgr.diamond} <b>ADMIN REVIEW:</b>\n"
        f"• Master Admin {emoji_mgr.tele_logo} <b>@wolfmodyt</b> will carefully inspect your evidence and provide assistance as soon as possible.\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.star} <b>Direct Admin Contact:</b> @wolfmodyt"
    )

def get_pricing_info_text() -> str:
    """Returns formatted VIP Key & Tool PC Pricing & Subscription details with VIP custom emojis"""
    return (
        f"{emoji_mgr.price_title} <b>DRAGON CITY VIP PRICING &amp; PACKAGES</b> {emoji_mgr.price_title}\n\n"
        f"{emoji_mgr.fire} <b>VIP SCRIPT V11.2 — CLOUD EDITION (Android / Emulator):</b>\n"
        f"{emoji_mgr.free_script} <b>Free Edition (V3.0):</b> <code>FREE</code> (Type <code>/freescript</code>)\n"
        f"{emoji_mgr.price_2days} <b>7 Days VIP Access:</b> <code>$3 USD</code> (3$ / 7 Days)\n"
        f"{emoji_mgr.price_30days} <b>30 Days VIP Access:</b> <code>$7 USD</code> (7$ / 30 Days)\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.vip} <b>VIP TOOL PC PACKAGES:</b>\n"
        f"{emoji_mgr.price_2days} <b>1. 7-Day Trial (Trial / Weekly):</b> <code>$5 USD</code>\n"
        f"   └ <i>• For new users who want to test before full commitment.</i>\n\n"
        f"{emoji_mgr.price_30days} <b>2. 1-Month Plan (Standard 30 Days):</b> <code>$15 USD</code>\n"
        f"   └ <i>• Most popular plan & best seller.</i>\n\n"
        f"{emoji_mgr.fire} <b>3. 3-Month Plan (Pro Combo):</b> <code>$35 USD</code> <i>(Save ~22%)</i>\n"
        f"   └ <i>• Best value for long-term access & maximum savings.</i>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.price_how_to} <b>HOW TO PURCHASE VIP:</b>\n"
        f"{emoji_mgr.price_online} <b>Buy Online:</b> <a href=\"https://www.wolfmod.xyz/dragon-city\">https://www.wolfmod.xyz/dragon-city</a>\n"
        f"{emoji_mgr.price_pay_method} <b>Payment Methods:</b> Type <code>pay</code> or <code>/pay</code>\n"
        f"{emoji_mgr.price_dm} <b>Direct Purchase via DM:</b> Contact Master Admin {emoji_mgr.price_admin} :@wolfmodyt {emoji_mgr.price_admin}"
    )

def get_features_info_text() -> str:
    """Returns formatted Cloud Edition Free (V3.0) & VIP (V11.2) Script feature list"""
    return (
        f"{emoji_mgr.fire} <b>WOLFMOD — DRAGON CITY SCRIPT (CLOUD EDITION)</b> {emoji_mgr.fire}\n\n"
        f"{emoji_mgr.star} <b>Supported Game Version:</b> Dragon City ALL VERSION\n"
        f"{emoji_mgr.tool_access} <b>Languages:</b> English 🇬🇧 | Tiếng Việt 🇻🇳\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.free_script} <b>FREE EDITION FEATURES (V3.0)</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.check} <b>Unlocked for Free:</b>\n"
        f"• 🏟️ Easy Arena\n"
        f"• ⏰ Always Your Turn\n"
        f"• {emoji_mgr.fire} Speed Hack (Animation Speed)\n"
        f"{emoji_mgr.settings} <b>Included Tools:</b>\n"
        f"• Revert All Values, Hide GameGuardian Icon, Force Close Game\n"
        f"• Full VIP feature tree preview built-in\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.vip} <b>VIP EDITION FEATURES (V11.2 — FULL)</b> {emoji_mgr.vip}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>(Includes everything in FREE + all 8 VIP categories unlocked)</i>\n\n"
        f"{emoji_mgr.check} <b>1. Battle Mods</b>\n"
        f"• {emoji_mgr.automation_bullet} <b>Auto-Battle &amp; Loop:</b> Auto-Battle In Fight, Auto Loop Arena / League / Quest <i>(x86_64 emulators)</i>\n"
        f"• 🏟️ <b>Easy Arena</b>\n"
        f"• 🏆 <b>Leagues / Friendly / Rescue:</b> Auto Win Once, Auto Lose Once, Auto Win Loop, Restore Original Opponents\n"
        f"• 🏰 <b>Easy Quest Battle:</b> Auto Farm Orb, Auto Quest Win / Lose, Scan Active Quest Stage\n"
        f"• {emoji_mgr.fire} <b>One-Hit Titan &amp; Break All Bars</b> | 💥 <b>One-Hit All Modes</b>\n"
        f"• {emoji_mgr.shield} <b>God Mode</b> | {emoji_mgr.prohibited} <b>Remove Opponent Perks (Arena)</b> | 📊 <b>Combat / Battle Stats</b>\n\n"
        f"{emoji_mgr.check} <b>2. Dragon Mods</b>\n"
        f"• 📊 <b>Set Dragon Level (1 - 70)</b> | 🖼 <b>Unlock All Dragon Skins</b>\n"
        f"• {emoji_mgr.free_script} <b>Dragon Feed Ads Button (FEED x1)</b> | 🟡 <b>Bypass Busy Status</b>\n"
        f"• 📜 <b>Clone Dragon:</b> Apply to 1 Dragon or All Dragons\n\n"
        f"{emoji_mgr.check} <b>3. Tree of Life Mods</b>\n"
        f"• ⚖️ <b>No-Sample Orb Trade</b> | {emoji_mgr.lock} <b>No-Duplicate Recall (2 modes)</b>\n\n"
        f"{emoji_mgr.check} <b>4. Skill Hacks</b>\n"
        f"• 🔫 <b>Bypass Verified Attack Skills</b> | 💊 <b>Train Skill Attack Early</b> | {emoji_mgr.fire} <b>No Skill Cooldown (0 Turn)</b>\n\n"
        f"{emoji_mgr.check} <b>5. Time &amp; Speed</b>\n"
        f"• 🏃‍♂ <b>Animation Speed Hack</b> | 🟡 <b>Unlimited Ad Speedup (-6h Hatch / Breed)</b> | 🐥 <b>Skip Hatch &amp; Breed Timer</b>\n\n"
        f"{emoji_mgr.check} <b>6. Event Mods</b>\n"
        f"• 🏁 <b>Skip Event Battle Cooldown (2 modes)</b> | 🗓 <b>Events Data &amp; Analyzer</b>\n\n"
        f"{emoji_mgr.check} <b>7. Island &amp; Buildings</b>\n"
        f"• 🧺 <b>Auto Collect &amp; Claim:</b> Collect &amp; Claim All, Habitats / Farms / Towers, Goals / Pass / Events, Auto Loop <i>(x86_64 emulators)</i>\n"
        f"• 🏗️ <b>Move Habitat &amp; Buildings Freely</b>\n\n"
        f"{emoji_mgr.check} <b>8. Extra Tools &amp; Protection</b>\n"
        f"• {emoji_mgr.prohibited} <b>Block Ads &amp; Private DNS AdBlocker</b> | ⏭️ <b>Skip Rewarded Ads</b> <i>(x86_64 emulators)</i>\n"
        f"• {emoji_mgr.shield} <b>Block Connection Error</b> (\"Something went wrong\")\n"
        f"• {emoji_mgr.settings} <b>Optimal Memory Ranges Setup &amp; Revert / Unfreeze Values</b> | 💼 <b>Admin Privileges / Commands</b>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.star} <b>DEVICE SUPPORT &amp; REQUIREMENTS</b>\n"
        f"• {emoji_mgr.automation_bullet} <b>OS:</b> Android 7.0+ / 12L+ | 🧩 <b>CPU:</b> 32-bit &amp; 64-bit (arm64-v8a, armeabi-v7a, x86, x86_64)\n"
        f"• {emoji_mgr.settings} <b>Environments:</b> Rooted Android, Non-Root (Virtual Space / VPhoneOS), PC Emulators (LDPlayer, BlueStacks)\n"
        f"• {emoji_mgr.warn} <b>Notes:</b> Auto-Battle &amp; Loop, Auto Collect &amp; Claim, Skip Rewarded Ads require an <b>x86_64 emulator</b>. Block Ads auto-blocks on Root or uses built-in Private DNS on Non-Root.\n"
        f"• {emoji_mgr.settings} <b>GameGuardian:</b> GG v101.1 recommended | {emoji_mgr.tool_access} <b>Network:</b> Internet required (Cloud auth)\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{emoji_mgr.diamond} <b>DOWNLOADS, PRICING &amp; SUPPORT:</b>\n"
        f"{emoji_mgr.check} <b>Website &amp; VIP Keys:</b> <a href=\"https://www.wolfmod.xyz/dragon-city\">https://www.wolfmod.xyz/dragon-city</a>\n"
        f"{emoji_mgr.check} <b>VIP Pricing:</b> Type <code>price</code> ($3 / 7 Days, $7 / 30 Days) | <b>Payment:</b> <code>/pay</code>\n"
        f"{emoji_mgr.check} <b>Facebook:</b> <a href=\"https://fb.com/wolfmodkk\">fb.com/wolfmodkk</a> | <b>Support:</b> {emoji_mgr.vip} :@wolfmodyt {emoji_mgr.vip}"
    )

