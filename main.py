import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

user_lang = {}


class LangState(StatesGroup):
    choosing = State()


def lang_kb():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="русский", callback_data="lang_ru"),
            InlineKeyboardButton(text="english", callback_data="lang_en"),
        ]
    ])
    return kb


def menu_kb(lang):
    if lang == "ru":
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="канал", url="https://t.me/LUNEXVIS")],
            [InlineKeyboardButton(text="сообщество", url="https://t.me/LUNEXCOMMUNITYCHAT")],
            [InlineKeyboardButton(text="поддержка", url="https://t.me/podderskalunex_bot")],
            [InlineKeyboardButton(text="скрипт", callback_data="script")],
            [InlineKeyboardButton(text="выбрать снова язык", callback_data="change_lang")],
        ])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="channel", url="https://t.me/LUNEXVIS")],
            [InlineKeyboardButton(text="community", url="https://t.me/LUNEXCOMMUNITYCHAT")],
            [InlineKeyboardButton(text="support", url="https://t.me/podderskalunex_bot")],
            [InlineKeyboardButton(text="script", callback_data="script")],
            [InlineKeyboardButton(text="choose language again", callback_data="change_lang")],
        ])
    return kb


SCRIPT_TEXT = 'loadstring(game:HttpGet("https://gist.githubusercontent.com/testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/f1f5fc179e67dd117f371d94f95929cd8a6f9033/lunex.lua"))()'


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    uid = message.from_user.id

    if uid in user_lang:
        lang = user_lang[uid]
        text = "выберите кнопку" if lang == "ru" else "choose a button"
        await message.answer(text, reply_markup=menu_kb(lang))
    else:
        await message.answer("выбирайте язык\n\nchoose language", reply_markup=lang_kb())
        await state.set_state(LangState.choosing)


@dp.callback_query(F.data.startswith("lang_"))
async def set_lang(callback: CallbackQuery, state: FSMContext):
    uid = callback.from_user.id
    lang = callback.data.split("_")[1]
    user_lang[uid] = lang

    await state.clear()

    text = "выберите кнопку" if lang == "ru" else "choose a button"
    await callback.message.edit_text(text, reply_markup=menu_kb(lang))
    await callback.answer()


@dp.callback_query(F.data == "change_lang")
async def change_lang(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("выбирайте язык\n\nchoose language", reply_markup=lang_kb())
    await state.set_state(LangState.choosing)
    await callback.answer()


@dp.callback_query(F.data == "script")
async def send_script(callback: CallbackQuery):
    uid = callback.from_user.id
    lang = user_lang.get(uid, "ru")

    await callback.message.answer(f"`{SCRIPT_TEXT}`", parse_mode="Markdown")
    if lang == "ru":
        await callback.answer("скрипт отправлен")
    else:
        await callback.answer("script sent")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
