"""Tests for selective custom emoji validation and fallback without flattening all animated icons."""
import unittest
from types import SimpleNamespace

from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import SendMessage

import config
from utils.emoji_helper import (
    EmojiManager,
    _try_send_stripping_bad_emojis,
    emoji_mgr,
    get_features_info_text,
    safe_answer,
    safe_reply,
    safe_send_message,
)


def _bad_req(msg: str = "Bad Request: DOCUMENT_INVALID") -> TelegramBadRequest:
    return TelegramBadRequest(method=SendMessage(chat_id=1, text="x"), message=msg)


class EmojiFallbackTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        await emoji_mgr.load_emojis()

    async def asyncTearDown(self):
        await emoji_mgr.load_emojis()

    async def test_validate_emojis_marks_only_missing_ids_invalid(self):
        bad_id = config.DIAMOND_ID

        class FakeBot:
            async def get_custom_emoji_stickers(self, custom_emoji_ids):
                return [
                    SimpleNamespace(custom_emoji_id=eid)
                    for eid in custom_emoji_ids
                    if eid != bad_id
                ]

        mgr = EmojiManager()
        invalid = await mgr.validate_emojis(FakeBot())
        self.assertEqual(invalid, {bad_id})
        self.assertIn("5204100216298432738", mgr.vip)
        self.assertNotIn("<tg-emoji", mgr.diamond)
        self.assertEqual(mgr.diamond, "⭐")

    async def test_validate_ids_ignores_api_errors(self):
        class FailingBot:
            async def get_custom_emoji_stickers(self, custom_emoji_ids):
                raise RuntimeError("network down")

        mgr = EmojiManager()
        invalid = await mgr.validate_ids(FailingBot(), [config.VIP_ID, config.DIAMOND_ID])
        self.assertEqual(invalid, set())
        self.assertIn(config.DIAMOND_ID, mgr.diamond)

    async def test_selective_strip_via_api_preserves_valid_animated_icons_in_features(self):
        bad_id = config.PROHIBITED_ID
        sent = []

        class FakeBot:
            async def get_custom_emoji_stickers(self, custom_emoji_ids):
                return [
                    SimpleNamespace(custom_emoji_id=eid)
                    for eid in custom_emoji_ids
                    if eid != bad_id
                ]

        async def fake_send(text, **kwargs):
            if f'emoji-id="{bad_id}"' in text:
                raise _bad_req("Bad Request: DOCUMENT_INVALID")
            sent.append(text)
            return SimpleNamespace(text=text)

        text = emoji_mgr.format_msg(get_features_info_text())
        res = await _try_send_stripping_bad_emojis(fake_send, text, bot=FakeBot(), parse_mode="HTML")
        self.assertIsNotNone(res)
        self.assertEqual(len(sent), 1)
        self.assertNotIn(bad_id, sent[0])
        self.assertIn(f'<tg-emoji emoji-id="{config.FIRE_ID}">', sent[0])
        self.assertIn(f'<tg-emoji emoji-id="{config.VIP_ID}">', sent[0])
        self.assertIn(f'<tg-emoji emoji-id="{config.TELE_ID}">', sent[0])

    async def test_half_and_confirmed_fallback_without_bot_preserves_working_icons(self):
        bad_id = config.DIAMOND_ID
        sent = []

        async def fake_send(text, **kwargs):
            if f'emoji-id="{bad_id}"' in text:
                raise _bad_req("Bad Request: DOCUMENT_INVALID")
            sent.append(text)
            return SimpleNamespace(text=text)

        text = emoji_mgr.format_msg(get_features_info_text())
        res = await _try_send_stripping_bad_emojis(fake_send, text, bot=None, parse_mode="HTML")
        self.assertIsNotNone(res)
        self.assertEqual(len(sent), 1)
        self.assertNotIn(bad_id, sent[0])
        self.assertIn("<tg-emoji emoji-id=", sent[0])

    async def test_full_strip_when_all_custom_emojis_rejected(self):
        sent = []

        async def fake_send(text, **kwargs):
            if "<tg-emoji" in text:
                raise _bad_req("Bad Request: CUSTOM_EMOJI_INVALID")
            sent.append(text)
            return SimpleNamespace(text=text)

        text = emoji_mgr.format_msg(get_features_info_text())
        res = await _try_send_stripping_bad_emojis(fake_send, text, bot=None, parse_mode="HTML")
        self.assertIsNotNone(res)
        self.assertEqual(len(sent), 1)
        self.assertNotIn("<tg-emoji", sent[0])
        self.assertIn("<b>WOLFMOD", sent[0])

    async def test_safe_wrappers_accept_parse_mode_without_duplicate_kwarg_error(self):
        delivered = []

        class FakeMsg:
            bot = None

            async def answer(self, text, **kwargs):
                delivered.append(("answer", text, kwargs))
                return SimpleNamespace(text=text)

            async def reply(self, text, **kwargs):
                delivered.append(("reply", text, kwargs))
                return SimpleNamespace(text=text)

        class FakeBot:
            async def send_message(self, chat_id, text, **kwargs):
                delivered.append(("send", text, kwargs))
                return SimpleNamespace(text=text)

        msg = FakeMsg()
        await safe_answer(msg, f"{emoji_mgr.vip} Hello", parse_mode="HTML")
        await safe_reply(msg, f"{emoji_mgr.vip} Hello", parse_mode="HTML")
        await safe_send_message(FakeBot(), 123, f"{emoji_mgr.vip} Hello", parse_mode="HTML")
        self.assertEqual(len(delivered), 3)


if __name__ == "__main__":
    unittest.main()
