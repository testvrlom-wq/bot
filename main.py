import asyncio
import html
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

ADMIN_ID = 1234106072
CHANNEL_ID = "@LUNEXVIS"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

user_lang: dict[int, str] = {}


class AdminStates(StatesGroup):
    choosing_style = State()
    waiting_message = State()


# ---------- Клавиатуры ----------

def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
        ]
    ])


def direction_keyboard(lang: str) -> InlineKeyboardMarkup:
    if lang == "ru":
        texts = {
            "channel": "Канал",
            "chat": "Чат",
            "support": "Поддержка",
            "script": "Скрипт",
            "change_lang": "Выбрать язык вновь",
        }
    else:
        texts = {
            "channel": "Channel",
            "chat": "Chat",
            "support": "Support",
            "script": "Script",
            "change_lang": "Change language",
        }

    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=texts["channel"], url="https://t.me/LUNEXVIS")],
        [InlineKeyboardButton(text=texts["chat"], url="https://t.me/LUNEXCOMMUNITYCHAT")],
        [InlineKeyboardButton(text=texts["support"], url="http://t.me/podderskalunex_bot")],
        [InlineKeyboardButton(text=texts["script"], callback_data="action:script")],
        [InlineKeyboardButton(text=texts["change_lang"], callback_data="action:change_lang")],
    ])


def admin_style_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text='В рамочке ковычек', callback_data="style:quote"),
            InlineKeyboardButton(text="В рамке копировать", callback_data="style:copy"),
        ],
        [InlineKeyboardButton(text="Обычное сообщение", callback_data="style:plain")],
    ])


# ---------- Хелперы ----------

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


async def show_language_choice(message: Message):
    await message.answer("Выберите язык:\nChoose language:", reply_markup=lang_keyboard())


async def show_direction_choice(message: Message, lang: str):
    if lang == "ru":
        text = "Выберите направление от бота:"
    else:
        text = "Choose a direction from the bot:"
    await message.answer(text, reply_markup=direction_keyboard(lang))


# ---------- Хендлеры ----------

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if is_admin(user_id):
        await state.clear()
        await message.answer(
            "Привет! Выбери сообщение, которое отправится в канал:",
            reply_markup=admin_style_keyboard(),
        )
        await state.set_state(AdminStates.choosing_style)
        return

    if user_id in user_lang:
        await show_direction_choice(message, user_lang[user_id])
    else:
        await show_language_choice(message)


@dp.callback_query(F.data.startswith("lang:"))
async def cb_lang(call: CallbackQuery):
    lang = call.data.split(":")[1]
    user_lang[call.from_user.id] = lang
    await call.message.edit_text("Язык сохранён ✅\nLanguage saved ✅")
    await show_direction_choice(call.message, lang)
    await call.answer()


@dp.callback_query(F.data == "action:change_lang")
async def cb_change_lang(call: CallbackQuery):
    await call.message.edit_reply_markup(reply_markup=None)
    await show_language_choice(call.message)
    await call.answer()


@dp.callback_query(F.data == "action:script")
async def cb_script(call: CallbackQuery):
    script = 'loadstring(game:HttpGet("https://gist.githubusercontent.com/testvrlom-wq/5189b37302ea4fb809241c0771833224/raw/f1f5fc179e67dd117f371d94f95929cd8a6f9033/lunex.lua"))()'
    await call.message.answer(f"<code>{html.escape(script)}</code>", parse_mode="HTML")
    await call.answer()


# ---------- Админ: выбор стиля ----------

@dp.callback_query(F.data.startswith("style:"))
async def cb_admin_style(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Недостаточно прав", show_alert=True)
        return

    style = call.data.split(":")[1]
    await state.update_data(style=style)

    await call.message.edit_text(
        "Отличный выбор! Теперь напишите, что отправится в канал с вашим выбором:"
    )
    await state.set_state(AdminStates.waiting_message)
    await call.answer()


@dp.message(AdminStates.waiting_message)
async def admin_send_to_channel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()
    style = data.get("style", "plain")
    text = message.text or ""
    safe = html.escape(text)

    if style == "quote":
        formatted = f"<blockquote>{safe}</blockquote>"
        send_kwargs = {"text": formatted, "parse_mode": "HTML"}
    elif style == "copy":
        formatted = f"<pre>{safe}</pre>"
        send_kwargs = {"text": formatted, "parse_mode": "HTML"}
    else:
        send_kwargs = {"text": text}

    try:
        await bot.send_message(CHANNEL_ID, **send_kwargs)
        await message.answer("✅ Сообщение отправлено в канал.")
    except Exception as e:
        if "not a member" in str(e):
            await message.answer(
                "❌ Бот не добавлен в канал @LUNEXVIS как администратор.\n"
                "Добавьте его в админы канала с правом публикации и повторите."
            )
        else:
            await message.answer(f"❌ Ошибка отправки: {e}")

    await state.clear()


# ---------- Запуск ----------

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
