# main.py
# Aiogram==3.22.0
# pip install aiogram==3.22.0 aiosqlite

import asyncio
import logging
import random
import aiosqlite
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ---------------------
# Sozlamalar
# ---------------------
BOT_TOKEN = "8227758186:AAFPTqkS8yQASnmmiMunI6SjAfH5I9ICotI"   # Bot token
CHANNEL_ID = "@sardor_academmy"  # Kanal username yoki id
ADMINS = [7752032178]  # Admin ID larni qo‘shing (o‘zingizni IDingiz)

logging.basicConfig(level=logging.INFO)

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# ---------------------
# Database funksiyalari
# ---------------------
async def init_db():
    async with aiosqlite.connect("users.db") as db:
        await db.execute(
            "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, user_id INTEGER, name TEXT, student_id TEXT)"
        )
        await db.commit()

async def add_user(user_id: int, name: str, student_id: str):
    async with aiosqlite.connect("users.db") as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, name, student_id) VALUES (?, ?, ?)",
            (user_id, name, student_id),
        )
        await db.commit()

async def get_all_users():
    async with aiosqlite.connect("users.db") as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            return [row[0] for row in await cursor.fetchall()]

# ---------------------
# /start komandasi
# ---------------------
@dp.message(F.text == "/start")
async def start_handler(message: Message):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ Tasdiqlash", callback_data="verify")
    keyboard.adjust(1)

    await message.answer(
        f"Salom, <b>{message.from_user.first_name}</b> 👋\n\n"
        "🎓 <b>Sardor Academy</b> ga xush kelibsiz!\n\n"
        "👉 Iltimos, ro‘yxatdan o‘tish uchun kanalga qo‘shiling:\n"
        f"{CHANNEL_ID}\n\n"
        "So‘ng <b>Tasdiqlash</b> tugmasini bosing.",
        reply_markup=keyboard.as_markup()
    )

# ---------------------
# Tasdiqlash tugmasi
# ---------------------
@dp.callback_query(F.data == "verify")
async def verify_user(callback: CallbackQuery):
    user_id = callback.from_user.id
    name = callback.from_user.first_name

    try:
        member = await bot.get_chat_member(CHANNEL_ID, user_id)
        if member.status in ["member", "administrator", "creator"]:
            # Maxsus ID (2007xxx formatda)
            student_id = f"2007{random.randint(100, 999)}"

            await add_user(user_id, name, student_id)

            keyboard = InlineKeyboardBuilder()
            keyboard.button(text="📚 Kurslar bilan tanishish", callback_data="courses")
            if user_id in ADMINS:
                keyboard.button(text="🛠 Admin panel", callback_data="admin_panel")
            keyboard.adjust(1)

            await callback.message.edit_text(
                f"🎉 Siz ro‘yxatdan o‘tdingiz!\n\n"
                f"👤 Ism: <b>{name}</b>\n"
                f"🆔 Maxsus ID: <code>{student_id}</code>\n\n"
                "🔒 Sizning ma’lumotlaringiz hech kimga berilmaydi.\n\n"
                "📌 Endi kurslar bilan tanishmoqchimisiz?",
                reply_markup=keyboard.as_markup()
            )
        else:
            await callback.answer("❌ Iltimos, avval kanalga qo‘shiling!", show_alert=True)
    except Exception:
        await callback.answer("⚠️ Avval kanalga qo‘shiling!", show_alert=True)

# ---------------------
# Kurslar haqida
# ---------------------
@dp.callback_query(F.data == "courses")
async def show_courses(callback: CallbackQuery):
    text = (
        "📚 <b>Kurslar ro‘yxati:</b>\n\n"
        "1️⃣ <b>Web dasturlash</b>\n"
        "🌐 Sayt va web-ilovalar yaratish san’ati.\n"
        "💰 Daromad: $200–$500 (boshlovchi), $2000–$5000 (tajribali)\n\n"

        "2️⃣ <b>Backend</b>\n"
        "🔧 Saytning miyasi: login, bazalar, to‘lov tizimlari.\n"
        "💰 Daromad: $300–$600 (boshlovchi), $3000+ (professional)\n\n"

        "3️⃣ <b>Kompyuter savodxonligi</b>\n"
        "💻 Word, Excel, PowerPoint, internet va fayllar.\n"
        "💰 Daromad: $150–$400\n\n"

        "4️⃣ <b>Photoshop</b>\n"
        "🎨 Dizayn, logotip, reklama, banner.\n"
        "💰 Daromad: $200–$1000 (freelancer), $2000+ (agentlik)\n\n"

        "5️⃣ <b>Video va audio montaj</b>\n"
        "🎬 YouTube, reklama, film, klip.\n"
        "💰 Daromad: $150–$400 (boshlovchi), $1500–$4000 (tajribali)\n\n"


        "🔥 <b>Xulosa</b>:\n"
        "💸 Web dasturlash & Backend — eng katta daromad\n"
        "🎨 Photoshop & Montaj — ijodkorlar uchun super\n"
        "🖥️ Kompyuter savodxonligi — hammaga kerak\n"
        "Sardor Academy da barcha kurslar mavjut mutlaqo Tekin"
    )
    await callback.message.edit_text(text)

# ---------------------
# Admin panel
# ---------------------
@dp.callback_query(F.data == "admin_panel")
async def admin_panel(callback: CallbackQuery):
    if callback.from_user.id not in ADMINS:
        await callback.answer("❌ Siz admin emassiz!", show_alert=True)
        return

    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="📢 Habar yuborish", callback_data="send_message")
    keyboard.adjust(1)

    await callback.message.edit_text("🛠 <b>Admin Panel</b>", reply_markup=keyboard.as_markup())

# ---------------------
# Admin - habar yuborish
# ---------------------
@dp.callback_query(F.data == "send_message")
async def ask_broadcast(callback: CallbackQuery):
    if callback.from_user.id not in ADMINS:
        await callback.answer("❌ Siz admin emassiz!", show_alert=True)
        return

    await callback.message.edit_text("✍️ Yubormoqchi bo‘lgan xabaringizni yozing:")

    @dp.message()
    async def broadcast(message: Message):
        if message.from_user.id not in ADMINS:
            return

        users = await get_all_users()
        count = 0
        for user in users:
            try:
                await bot.send_message(user, message.text)
                count += 1
            except:
                pass

        await message.answer(f"✅ Xabar {count} ta foydalanuvchiga yuborildi.")

        dp.message.handlers.unregister(broadcast)  # faqat 1 marta ishlaydi

# ---------------------
# Run
# ---------------------
async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
