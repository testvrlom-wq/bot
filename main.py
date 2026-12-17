import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = os.getenv("BOT_TOKEN")
dp = Dispatcher()

GREETING = "Привет! Выбери кнопку под сообщением."

SCRIPT = (
    'loadstring(game:HttpGet("https://gist.githubusercontent.com/'
    'testvrlom-wq/f0798ca3804470eb51674a7fa8759a68/raw/'
    '9415735ae672c082fb247b7f1916becaa4fb819e/gistfile1.lua"))()'
)


def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="Script Lunex", callback_data="script")
    kb.button(text="Сообщество и канал", callback_data="community")
    kb.button(text="Помощь / поддержка", callback_data="support")
    kb.adjust(1)
    return kb.as_markup()


def back_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ Назад", callback_data="back")
    return kb.as_markup()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(GREETING, reply_markup=main_menu())


@dp.callback_query(F.data == "script")
async def show_script(call: CallbackQuery):
    await call.message.edit_text(SCRIPT, reply_markup=back_menu())
    await call.answer()


@dp.callback_query(F.data == "community")
async def show_community(call: CallbackQuery):
    await call.message.edit_text(
        "Сообщество:\nhttps://t.me/netrogainenad\n\n"
        "Канал:\nhttps://t.me/LUNEX4K",
        reply_markup=back_menu()
    )
    await call.answer()


@dp.callback_query(F.data == "support")
async def show_support(call: CallbackQuery):
    await call.message.edit_text(
        "Пишите этому человеку:\n@podderskalunex",
        reply_markup=back_menu()
    )
    await call.answer()


@dp.callback_query(F.data == "back")
async def go_back(call: CallbackQuery):
    await call.message.edit_text(GREETING, reply_markup=main_menu())
    await call.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("Добавь BOT_TOKEN в Variables на Railway.")
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())