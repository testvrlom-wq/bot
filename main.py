
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CopyTextButton
)
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties


TOKEN = os.getenv("BOT_TOKEN")

SCRIPT = 'loadstring(game:HttpGet("https://gist.githubusercontent.com/testvrlom-wq/f0798ca3804470eb51674a7fa8759a68/raw/9415735ae672c082fb247b7f1916becaa4fb819e/gistfile1.lua"))()'


def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="сообщество",
                url="https://t.me/LUNEXCOMMUNITYCHAT"
            ),
            InlineKeyboardButton(
                text="канал",
                url="https://t.me/LUNEXVIS"
            )
        ],
        [
            InlineKeyboardButton(
                text="скрипт",
                callback_data="get_script"
            ),
            InlineKeyboardButton(
                text="поддержка",
                url="https://t.me/podderskalunex_bot"
            )
        ]
    ])


def script_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="копировать",
                copy_text=CopyTextButton(text=SCRIPT)
            )
        ]
    ])


dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "<b>добро пожаловать на наш базар</b>\n\n"
        "официальный бот проекта LUNEX\n"
        "выбирай нужный раздел ниже",
        reply_markup=main_keyboard()
    )


@dp.callback_query(F.data == "get_script")
async def get_script(callback: CallbackQuery):
    await callback.message.answer(
        f"<pre><code class=\"language-lua\">{SCRIPT}</code></pre>",
        reply_markup=script_keyboard()
    )
    await callback.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("не задан BOT_TOKEN")

    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
