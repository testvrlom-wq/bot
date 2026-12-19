import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CopyTextButton,
)
from aiogram.client.default import DefaultBotProperties

# Токен берётся из переменной окружения BOT_TOKEN
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

SCRIPT = 'loadstring(game:HttpGet("https://gist.githubusercontent.com/testvrlom-wq/9a335c5e62883ef2b142c0762809a606/raw/20d4b7fd7a108d0780ac654c337eee8a6e5e237d/lunex.lua"))()'


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💬 Сообщество", url="https://t.me/LUNEXCOMMUNITYCHAT")],
            [InlineKeyboardButton(text="📢 Канал", url="https://t.me/LUNEXVIS")],
            [InlineKeyboardButton(text="🛠 Поддержка", url="https://t.me/podderskalunex_bot")],
            [InlineKeyboardButton(text="📜 Скрипт", callback_data="get_script")],
        ]
    )


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🎉 <b>Добро пожаловать на наш базар!</b>\n\nВыберите нужный раздел:",
        reply_markup=main_menu(),
    )


@dp.callback_query(F.data == "get_script")
async def send_script(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📋 Скопировать",
                    copy_text=CopyTextButton(text=SCRIPT),
                )
            ],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back")],
        ]
    )
    await callback.message.answer(
        f"📜 <b>Скрипт:</b>\n\n<code>{SCRIPT}</code>",
        reply_markup=keyboard,
    )
    await callback.answer()


@dp.callback_query(F.data == "back")
async def back(callback: CallbackQuery):
    await callback.message.answer(
        "🎉 <b>Добро пожаловать на наш базар!</b>\n\nВыберите нужный раздел:",
        reply_markup=main_menu(),
    )
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
