import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# запоминаем язык: user_id -> "ru"/"en"
user_lang: dict[int, str] = {}

TEXTS = {
    "ru": {
        "choose_lang": "выберите язык:",
        "choose_button": "выберите кнопку:",
        "channel": "канал",
        "community": "сообщество",
        "support": "поддержка",
        "script": "скрипт",
        "about": "о боте",
        "change_lang": "выбрать язык снова",
        "about_text": (
            "lunex bot это бот который имеет доступ к каналу а также "
            "направляет на каналы сообщества и поддержки, он обновляется "
            "часто и периодически чтобы заменить скрипт и т.д."
        ),
        "script_text": (
            "скрипт:\n\n"
            "<pre><code class=\"language-lua\">"
            'loadstring(game:HttpGet("https://gist.githubusercontent.com/'
            'https://gist.githubusercontent.com/testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/'
            '19be80c386cd08304174c8840d3ac539c39593c0/lunex.lua"))()'
            "</code></pre>"
        ),
    },
    "en": {
        "choose_lang": "choose language:",
        "choose_button": "choose a button:",
        "channel": "channel",
        "community": "community",
        "support": "support",
        "script": "script",
        "about": "about the bot",
        "change_lang": "choose language again",
        "about_text": (
            "lunex bot is a bot that has access to the channel and also "
            "redirects to community and support channels, it is updated "
            "often and periodically to replace the script and so on."
        ),
        "script_text": (
            "script:\n\n"
            "<pre><code class=\"language-lua\">"
             'loadstring(game:HttpGet("https://gist.githubusercontent.com/'
            'https://gist.githubusercontent.com/testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/'
            '19be80c386cd08304174c8840d3ac539c39593c0/lunex.lua"))()'
            "</code></pre>"
        ),
    },
}

LINKS = {
    "channel": "https://t.me/+BQCCOAu9KpdjYjdi",
    "community": "https://t.me/+wmj6Jvan9XU0NmMy",
    "support": "https://t.me/podderskalunex_bot",
}


def lang_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="русский", callback_data="lang:ru")
    kb.button(text="english", callback_data="lang:en")
    kb.adjust(2)
    return kb.as_markup()


def menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    kb = InlineKeyboardBuilder()
    kb.button(text=t["channel"], url=LINKS["channel"])
    kb.button(text=t["community"], url=LINKS["community"])
    kb.button(text=t["support"], url=LINKS["support"])
    kb.button(text=t["script"], callback_data="menu:script")
    kb.button(text=t["about"], callback_data="menu:about")
    kb.button(text=t["change_lang"], callback_data="menu:change_lang")
    kb.adjust(2, 2, 2)
    return kb.as_markup()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    lang = user_lang.get(message.from_user.id)

    if lang:
        # язык уже выбран ранее — сразу показываем меню на его языке
        await message.answer(
            TEXTS[lang]["choose_button"],
            reply_markup=menu_keyboard(lang),
        )
    else:
        # язык ещё не выбран — предлагаем выбрать
        await message.answer(
            TEXTS["ru"]["choose_lang"],
            reply_markup=lang_keyboard(),
        )


@dp.callback_query(F.data.startswith("lang:"))
async def on_lang(callback: CallbackQuery):
    lang = callback.data.split(":")[1]
    user_lang[callback.from_user.id] = lang  # запоминаем язык и id
    t = TEXTS[lang]

    await callback.message.edit_text(
        t["choose_button"],
        reply_markup=menu_keyboard(lang),
    )
    await callback.answer()


@dp.callback_query(F.data == "menu:script")
async def on_script(callback: CallbackQuery):
    lang = user_lang.get(callback.from_user.id, "ru")
    await callback.message.answer(
        TEXTS[lang]["script_text"],
        parse_mode=ParseMode.HTML,
    )
    await callback.answer()


@dp.callback_query(F.data == "menu:about")
async def on_about(callback: CallbackQuery):
    lang = user_lang.get(callback.from_user.id, "ru")
    await callback.message.answer(TEXTS[lang]["about_text"])
    await callback.answer()


@dp.callback_query(F.data == "menu:change_lang")
async def on_change_lang(callback: CallbackQuery):
    await callback.message.edit_text(
        TEXTS["ru"]["choose_lang"],
        reply_markup=lang_keyboard(),
    )
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
