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

SCRIPT = 'loadstring(game:HttpGet("https://gist.githubusercontent.com/testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/9fe47b2a969505d217e96e55fefab80d70775bf0/lunex.lua"))()'


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="cообщество.", url="https://t.me/LUNEXCOMMUNITYCHAT")],
            [InlineKeyboardButton(text="канал.", url="https://t.me/LUNEXVIS")],
            [InlineKeyboardButton(text="поддержка.", url="https://t.me/podderskalunex_bot")],
            [InlineKeyboardButton(text="скрипт.", callback_data="get_script")],
        ]
    )


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "<b>добро пожаловать в нашего бота..</b>\n\nвыберите нужный раздел:",
        reply_markup=main_menu(),
    )


@dp.callback_query(F.data == "get_script")
async def send_script(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="скопировать",
                    copy_text=CopyTextButton(text=SCRIPT),
                )
            ],
            [InlineKeyboardButton(text="назад", callback_data="back")],
        ]
    )
    await callback.message.answer(
        f"<b>скрипт:</b>\n\n<code>{SCRIPT}</code>",
        reply_markup=keyboard,
    )
    await callback.answer()


@dp.callback_query(F.data == "back")
async def back(callback: CallbackQuery):
    await callback.message.answer(
        "<b>добро пожаловать в нашего бота.</b>\n\nвыберите нужный раздел:",
        reply_markup=main_menu(),
    )
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
