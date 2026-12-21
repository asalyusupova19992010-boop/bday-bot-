import asyncio
import sqlite3
from datetime import datetime, date
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, ReplyKeyboardMarkup,
    KeyboardButton
)

# Bot tokeni
TOKEN = "9137399523:AAFvXumpTICZeS7Iz7LeIizz383j_mp-GO8"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Ma'lumotlar bazasi
db = sqlite3.connect("birthday.db")

db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    birthday TEXT
)
""")

db.commit()

# Tugmalar
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎂 Necha kun qoldi?")],
        [KeyboardButton(text="✏️ Sanani o'zgartirish")]
    ],
    resize_keyboard=True
)

waiting = set()


# Start
@dp.message(CommandStart())
async def start(message: Message):
    waiting.add(message.from_user.id)

    await message.answer(
        "🎉 Salom! Birthday Botga xush kelibsiz!\n\n"
        "Tug'ilgan kuningizni kiriting.\n"
        "Masalan: 15.03.2010"
    )


# Sanani o'zgartirish
@dp.message(F.text == "✏️ Sanani o'zgartirish")
async def change_date(message: Message):
    waiting.add(message.from_user.id)

    await message.answer(
        "📅 Yangi sanani kiriting.\n"
        "Masalan: 15.03.2010"
    )


# Qancha kun qolganini hisoblash
@dp.message(F.text == "🎂 Necha kun qoldi?")
async def days_left(message: Message):
    user_id = message.from_user.id

    result = db.execute(
        "SELECT birthday FROM users WHERE user_id = ?",
        (user_id,)
    ).fetchone()

    if not result:
        await message.answer("Avval sanani kiriting!")
        return

    birthday = datetime.strptime(
        result[0], "%d.%m.%Y"
    ).date()

    today = datetime.now(
        ZoneInfo("Asia/Tashkent")
    ).date()

    def next_birthday(year):
        try:
            return date(year, birthday.month, birthday.day)
        except ValueError:
            return date(year, 2, 28)

    next_date = next_birthday(today.year)

    if next_date < today:
        next_date = next_birthday(today.year + 1)

    days = (next_date - today).days

    if days == 0:
        await message.answer(
            "🎉 Tug'ilgan kuningiz muborak!"
        )
    else:
        await message.answer(
            f"🎂 Tug'ilgan kuningizga "
            f"{days} kun qoldi!"
        )


# Sanani saqlash
@dp.message(F.text)
async def save_date(message: Message):
    user_id = message.from_user.id

    if user_id not in waiting:
        await message.answer(
            "Quyidagi tugmalardan foydalaning.",
            reply_markup=keyboard
        )
        return

    try:
        birthday = datetime.strptime(
            message.text, "%d.%m.%Y"
        ).date()

        today = datetime.now(
            ZoneInfo("Asia/Tashkent")
        ).date()

        if birthday > today:
            await message.answer("Sana noto'g'ri!")
            return

        db.execute(
            "INSERT OR REPLACE INTO users VALUES (?, ?)",
            (user_id, message.text)
        )

        db.commit()
        waiting.discard(user_id)

        await message.answer(
            "✅ Tug'ilgan kuningiz saqlandi!\n"
            "🎂 Tugmani bosing.",
            reply_markup=keyboard
        )

    except ValueError:
        await message.answer(
            "❌ Noto'g'ri format!\n"
            "Masalan: 15.03.2010"
        )


# Botni ishga tushirish
async def main():
    print("Birthday Bot ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
