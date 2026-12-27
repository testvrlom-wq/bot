import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- Токен из переменных окружения ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- Простое хранилище в памяти: user_id -> "ru"/"en" ---
user_lang: dict[int, str] = {}

# --- Тексты ---
TEXTS = {
    "ru": {
        "choose_lang": "Выберите язык:",
        "choose_button": "Выберите кнопку:",
        "channel": "канал",
        "community": "сообщество",
        "support": "поддержка",
        "script": "скрипт",
        "change_lang": "выбрать язык снова",
        "script_text": (
            "скрипт:\n\n"
            "```lua\n"
            'loadstring(game:HttpGet("https://gist.githubusercontent.com/'
            'testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/'
            '38db939bd4e27a37850a64de9248a6315d9de9b2/lunex.lua"))()\n'
            "```"
        ),
    },
    "en": {
        "choose_lang": "Choose language:",
        "choose_button": "Choose a button:",
        "channel": "channel",
        "community": "community",
        "support": "support",
        "script": "script",
        "change_lang": "choose language again",
        "script_text": (
            "script:\n\n"
            "```lua\n"
            'loadstring(game:HttpGet("https://gist.githubusercontent.com/'
            'testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/'
            '38db939bd4e27a37850a64de9248a6315d9de9b2/lunex.lua"))()\n'
            "```"
        ),
    },
}

# --- Ссылки ---
LINKS = {
    "channel": "https://t.me/+BQCCOAu9KpdjYjdi",
    "community": "https://t.me/+wmj6Jvan9XU0NmMy",
    "support": "https://t.me/podderskalunex_bot",
}


def lang_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🇷🇺 Русский", callback_data="lang:ru")
    kb.button(text="🇬🇧 English", callback_data="lang:en")
    kb.adjust(2)
    return kb.as_markup()


def menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    kb = InlineKeyboardBuilder()
    kb.button(text=t["channel"], url=LINKS["channel"])
    kb.button(text=t["community"], url=LINKS["community"])
    kb.button(text=t["support"], url=LINKS["support"])
    kb.button(text=t["script"], callback_data="menu:script")
    kb.button(text=t["change_lang"], callback_data="menu:change_lang")
    kb.adjust(2, 2, 1)
    return kb.as_markup()


# --- /start ---
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        TEXTS["ru"]["choose_lang"],
        reply_markup=lang_keyboard(),
    )


# --- Выбор языка ---
@dp.callback_query(F.data.startswith("lang:"))
async def on_lang(callback: CallbackQuery):
    lang = callback.data.split(":")[1]
    user_lang[callback.from_user.id] = lang
    t = TEXTS[lang]

    await callback.message.edit_text(
        t["choose_button"],
        reply_markup=menu_keyboard(lang),
    )
    await callback.answer()


# --- Кнопка "Скрипт" ---
@dp.callback_query(F.data == "menu:script")
async def on_script(callback: CallbackQuery):
    lang = user_lang.get(callback.from_user.id, "ru")
    await callback.message.answer(TEXTS[lang]["script_text"])
    await callback.answer()


# --- Кнопка "Выбрать язык снова" ---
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
