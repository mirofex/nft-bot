import asyncio
import logging
import os
import random
import re
import sqlite3
from datetime import datetime, date
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
TOKEN = os.getenv("BOT_TOKEN", "9137108747:AAFWV4AHNsO6hZAWIZ8ROxBGD9U7ZCKfYUA")
DB_PATH = os.getenv("DB_PATH", "/data/giftverse.sqlite3")
logging.basicConfig(level=logging.INFO)
bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
def db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        xp INTEGER DEFAULT 0,
        coins INTEGER DEFAULT 0,
        referred_by INTEGER,
        created_at TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS gifts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        gift_name TEXT NOT NULL,
        gift_number TEXT,
        model TEXT,
        symbol TEXT,
        backdrop TEXT,
        gift_url TEXT,
        created_at TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS battles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        gift_id INTEGER NOT NULL,
        votes INTEGER DEFAULT 0,
        created_at TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS votes (
        user_id INTEGER NOT NULL,
        battle_id INTEGER NOT NULL,
        PRIMARY KEY(user_id, battle_id)
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS daily_rewards (
        user_id INTEGER NOT NULL,
        reward_date TEXT NOT NULL,
        PRIMARY KEY(user_id, reward_date)
    )
    """)
    conn.commit()
    conn.close()
def register_user(user_id, username, referrer=None):
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    exists = cur.fetchone()
    if not exists:
        valid_referrer = None
        if referrer and referrer != user_id:
            cur.execute(
                "SELECT user_id FROM users WHERE user_id = ?",
                (referrer,)
            )
            if cur.fetchone():
                valid_referrer = referrer
        cur.execute("""
        INSERT INTO users
        (user_id, username, xp, coins, referred_by, created_at)
        VALUES (?, ?, 0, 0, ?, ?)
        """, (
            user_id,
            username or "",
            valid_referrer,
            datetime.now().isoformat()
        ))
        if valid_referrer:
            cur.execute("""
            UPDATE users
            SET xp = xp + 25, coins = coins + 10
            WHERE user_id = ?
            """, (valid_referrer,))
    else:
        cur.execute(
            "UPDATE users SET username = ? WHERE user_id = ?",
            (username or "", user_id)
        )
    conn.commit()
    conn.close()
def get_user(user_id):
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    result = cur.fetchone()
    conn.close()
    return result
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🎁 Моя коллекция", callback_data="collection"),
            InlineKeyboardButton(text="➕ Добавить NFT", callback_data="add")
        ],
        [
            InlineKeyboardButton(text="⚔️ Битва подарков", callback_data="battle"),
            InlineKeyboardButton(text="🧠 Викторина", callback_data="quiz")
        ],
        [
            InlineKeyboardButton(text="🏆 Рейтинг", callback_data="rating"),
            InlineKeyboardButton(text="👤 Профиль", callback_data="profile")
        ],
        [
            InlineKeyboardButton(text="🎁 Ежедневная награда", callback_data="daily")
        ],
        [
            InlineKeyboardButton(text="👥 Пригласить друзей", callback_data="referrals")
        ]
    ])
def back_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Главное меню", callback_data="menu")]
    ])
def add_gift_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="menu")]
    ])
@dp.message(CommandStart())
async def start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username
    referrer = None
    args = message.text.split(maxsplit=1)
    if len(args) > 1:
        payload = args[1].strip()
        if payload.startswith("ref_"):
            try:
                referrer = int(payload.replace("ref_", "", 1))
            except ValueError:
                pass
    register_user(user_id, username, referrer)
    await message.answer(
        "🌌 <b>GIFTVERSE</b>\n\n"
        "Твоя вселенная Telegram-подарков.\n"
        "Собирай коллекцию, участвуй в битвах и зарабатывай XP.\n\n"
        "Выбирай действие:",
        reply_markup=main_menu()
    )
@dp.message(Command("menu"))
async def menu_command(message: Message):
    await message.answer(
        "🌌 <b>GIFTVERSE</b>",
        reply_markup=main_menu()
    )
@dp.callback_query(F.data == "menu")
async def menu_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "🌌 <b>GIFTVERSE</b>\n\nВыбирай действие:",
        reply_markup=main_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    if not user:
        await callback.answer("Профиль не найден", show_alert=True)
        return
    conn = db()
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*) AS total FROM gifts WHERE user_id = ?",
        (callback.from_user.id,)
    )
    gifts_count = cur.fetchone()["total"]
    conn.close()
    await callback.message.edit_text(
        "👤 <b>ТВОЙ ПРОФИЛЬ</b>\n\n"
        f"🆔 ID: <code>{user['user_id']}</code>\n"
        f"⭐ XP: <b>{user['xp']}</b>\n"
        f"🪙 Монеты: <b>{user['coins']}</b>\n"
        f"🎁 NFT в коллекции: <b>{gifts_count}</b>\n",
        reply_markup=back_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "collection")
async def collection(callback: CallbackQuery):
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM gifts
    WHERE user_id = ?
    ORDER BY id DESC
    LIMIT 30
    """, (callback.from_user.id,))
    gifts = cur.fetchall()
    conn.close()
    if not gifts:
        await callback.message.edit_text(
            "🎁 <b>ТВОЯ КОЛЛЕКЦИЯ</b>\n\n"
            "Здесь пока пусто.\n"
            "Добавь свой первый Telegram-подарок.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Добавить NFT", callback_data="add")],
                [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")]
            ])
        )
        await callback.answer()
        return
    text = "🎁 <b>ТВОЯ КОЛЛЕКЦИЯ</b>\n\n"
    for gift in gifts:
        text += f"✨ <b>{gift['gift_name']}</b>\n"
        if gift["gift_number"]:
            text += f"🔢 Номер: #{gift['gift_number']}\n"
        if gift["model"]:
            text += f"🎨 Модель: {gift['model']}\n"
        if gift["symbol"]:
            text += f"🔣 Символ: {gift['symbol']}\n"
        if gift["backdrop"]:
            text += f"🌈 Фон: {gift['backdrop']}\n"
        if gift["gift_url"]:
            text += f'<a href="{gift["gift_url"]}">Открыть подарок</a>\n'
        text += "\n"
    await callback.message.edit_text(
        text[:4000],
        reply_markup=back_menu(),
        disable_web_page_preview=True
    )
    await callback.answer()
@dp.callback_query(F.data == "add")
async def add_gift(callback: CallbackQuery):
    await callback.message.edit_text(
        "➕ <b>ДОБАВЛЕНИЕ ПОДАРКА</b>\n\n"
        "Отправь ссылку на настоящий Telegram NFT-подарок.\n\n"
        "Пример:\n"
        "<code>https://t.me/nft/...</code>\n\n"
        "После этого бот попросит указать характеристики подарка.",
        reply_markup=add_gift_keyboard()
    )
    dp["waiting_gift"].add(callback.from_user.id)
    await callback.answer()
@dp.message(F.text)
async def handle_text(message: Message):
    user_id = message.from_user.id
    if user_id not in dp.get("waiting_gift", set()):
        return
    url = message.text.strip()
    if not re.match(r"^https://t\.me/nft/[A-Za-z0-9_]+$", url):
        await message.answer(
            "❌ Неверная ссылка.\n"
            "Нужна ссылка формата https://t.me/nft/..."
        )
        return
    dp["waiting_gift"].discard(user_id)
    dp["gift_data"][user_id] = {"url": url}
    await message.answer(
        "🎁 <b>ХАРАКТЕРИСТИКИ ПОДАРКА</b>\n\n"
        "Отправь данные одной строкой в формате:\n\n"
        "<code>Название | Номер | Модель | Символ | Фон</code>\n\n"
        "Если характеристика неизвестна, поставь дефис.\n\n"
        "Пример:\n"
        "<code>Plush Pepe | 1234 | Green | Star | Blue</code>"
    )
@dp.message(F.text)
async def save_gift(message: Message):
    user_id = message.from_user.id
    gift_data = dp.get("gift_data", {})
    if user_id not in gift_data:
        return
    parts = [x.strip() for x in message.text.split("|")]
    if len(parts) != 5:
        await message.answer(
            "❌ Нужно указать ровно 5 полей через символ |."
        )
        return
    name, number, model, symbol, backdrop = parts
    url = gift_data[user_id]["url"]
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO gifts
    (user_id, gift_name, gift_number, model, symbol, backdrop, gift_url, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        name[:100],
        number[:30] if number != "-" else "",
        model[:100] if model != "-" else "",
        symbol[:100] if symbol != "-" else "",
        backdrop[:100] if backdrop != "-" else "",
        url,
        datetime.now().isoformat()
    ))
    cur.execute("""
    UPDATE users
    SET xp = xp + 10, coins = coins + 5
    WHERE user_id = ?
    """, (user_id,))
    conn.commit()
    conn.close()
    del gift_data[user_id]
    await message.answer(
        "✅ <b>ПОДАРОК ДОБАВЛЕН</b>\n\n"
        f"🎁 {name}\n"
        f"🔢 Номер: {number}\n"
        f"🎨 Модель: {model}\n"
        f"🔣 Символ: {symbol}\n"
        f"🌈 Фон: {backdrop}\n\n"
        "Начислено: +10 XP и +5 монет.",
        reply_markup=main_menu()
    )
@dp.callback_query(F.data == "daily")
async def daily(callback: CallbackQuery):
    user_id = callback.from_user.id
    today = date.today().isoformat()
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM daily_rewards
    WHERE user_id = ? AND reward_date = ?
    """, (user_id, today))
    if cur.fetchone():
        conn.close()
        await callback.answer(
            "Ты уже забрал сегодняшнюю награду!",
            show_alert=True
        )
        return
    reward = random.randint(10, 30)
    xp = random.randint(5, 15)
    cur.execute("""
    INSERT INTO daily_rewards (user_id, reward_date)
    VALUES (?, ?)
    """, (user_id, today))
    cur.execute("""
    UPDATE users
    SET coins = coins + ?, xp = xp + ?
    WHERE user_id = ?
    """, (reward, xp, user_id))
    conn.commit()
    conn.close()
    await callback.message.edit_text(
        "🎁 <b>ЕЖЕДНЕВНАЯ НАГРАДА</b>\n\n"
        f"🪙 Монеты: +{reward}\n"
        f"⭐ XP: +{xp}\n\n"
        "Возвращайся завтра за новой наградой.",
        reply_markup=back_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "rating")
async def rating(callback: CallbackQuery):
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    SELECT username, xp, coins
    FROM users
    ORDER BY xp DESC
    LIMIT 10
    """)
    users = cur.fetchall()
    conn.close()
    text = "🏆 <b>ТОП ИГРОКОВ GIFTVERSE</b>\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, user in enumerate(users):
        medal = medals[i] if i < 3 else f"{i + 1}."
        username = user["username"] or "Игрок"
        text += f"{medal} <b>{username}</b> · {user['xp']} XP\n"
    await callback.message.edit_text(
        text,
        reply_markup=back_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "referrals")
async def referrals(callback: CallbackQuery):
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{callback.from_user.id}"
    await callback.message.edit_text(
        "👥 <b>РЕФЕРАЛЬНАЯ СИСТЕМА</b>\n\n"
        "Приглашай друзей в GIFTVERSE.\n"
        "За каждого нового участника, который впервые запустит бота:\n\n"
        "⭐ +25 XP тебе\n"
        "🪙 +10 монет тебе\n\n"
        f"Твоя ссылка:\n<code>{link}</code>",
        reply_markup=back_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "battle")
async def battle(callback: CallbackQuery):
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    SELECT b.id, b.votes, g.gift_name, g.gift_number, g.gift_url
    FROM battles b
    JOIN gifts g ON g.id = b.gift_id
    ORDER BY b.created_at DESC
    LIMIT 2
    """)
    battles = cur.fetchall()
    conn.close()
    if len(battles) < 2:
        await callback.message.edit_text(
            "⚔️ <b>БИТВА ПОДАРКОВ</b>\n\n"
            "Пока недостаточно подарков для битвы.\n"
            "Добавь подарки в коллекцию, чтобы они могли участвовать.",
            reply_markup=back_menu()
        )
        await callback.answer()
        return
    first, second = battles
    text = (
        "⚔️ <b>БИТВА ПОДАРКОВ</b>\n\n"
        f"1️⃣ <b>{first['gift_name']}</b>\n"
        f"Номер: #{first['gift_number'] or '—'}\n"
        f"Голосов: {first['votes']}\n\n"
        f"2️⃣ <b>{second['gift_name']}</b>\n"
        f"Номер: #{second['gift_number'] or '—'}\n"
        f"Голосов: {second['votes']}\n\n"
        "Выбери победителя:"
    )
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"1️⃣ {first['gift_name'][:25]}",
            callback_data=f"vote_{first['id']}"
        )],
        [InlineKeyboardButton(
            text=f"2️⃣ {second['gift_name'][:25]}",
            callback_data=f"vote_{second['id']}"
        )],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()
@dp.callback_query(F.data.startswith("vote_"))
async def vote(callback: CallbackQuery):
    try:
        battle_id = int(callback.data.split("_", 1)[1])
    except ValueError:
        await callback.answer("Ошибка голосования", show_alert=True)
        return
    conn = db()
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM votes
    WHERE user_id = ? AND battle_id = ?
    """, (callback.from_user.id, battle_id))
    if cur.fetchone():
        conn.close()
        await callback.answer(
            "Ты уже голосовал за этот подарок!",
            show_alert=True
        )
        return
    cur.execute(
        "SELECT id FROM battles WHERE id = ?",
        (battle_id,)
    )
    if not cur.fetchone():
        conn.close()
        await callback.answer("Битва не найдена", show_alert=True)
        return
    cur.execute("""
    INSERT INTO votes (user_id, battle_id)
    VALUES (?, ?)
    """, (callback.from_user.id, battle_id))
    cur.execute("""
    UPDATE battles
    SET votes = votes + 1
    WHERE id = ?
    """, (battle_id,))
    cur.execute("""
    UPDATE users
    SET xp = xp + 2
    WHERE user_id = ?
    """, (callback.from_user.id,))
    conn.commit()
    conn.close()
    await callback.answer("Голос принят! +2 XP", show_alert=True)
QUIZ = [
    {
        "question": "Что означает номер у Telegram NFT-подарка?",
        "answers": [
            "Уникальный номер экземпляра",
            "Количество владельцев",
            "Стоимость подарка"
        ],
        "correct": 0
    },
    {
        "question": "Что такое модель подарка?",
        "answers": [
            "Вариант внешнего оформления",
            "Имя владельца",
            "Дата покупки"
        ],
        "correct": 0
    },
    {
        "question": "Что такое фон подарка?",
        "answers": [
            "Элемент оформления",
            "Ссылка на профиль",
            "Номер коллекции"
        ],
        "correct": 0
    }
]
@dp.callback_query(F.data == "quiz")
async def quiz(callback: CallbackQuery):
    question = random.choice(QUIZ)
    buttons = []
    for i, answer in enumerate(question["answers"]):
        buttons.append([
            InlineKeyboardButton(
                text=answer,
                callback_data=f"quiz_{question['correct']}_{i}"
            )
        ])
    buttons.append([
        InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")
    ])
    await callback.message.edit_text(
        "🧠 <b>ВИКТОРИНА GIFTVERSE</b>\n\n"
        f"{question['question']}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )
    await callback.answer()
@dp.callback_query(F.data.startswith("quiz_"))
async def quiz_answer(callback: CallbackQuery):
    try:
        _, correct, selected = callback.data.split("_")
        correct = int(correct)
        selected = int(selected)
    except ValueError:
        await callback.answer("Ошибка", show_alert=True)
        return
    if correct == selected:
        conn = db()
        cur = conn.cursor()
        cur.execute("""
        UPDATE users
        SET xp = xp + 10, coins = coins + 5
        WHERE user_id = ?
        """, (callback.from_user.id,))
        conn.commit()
        conn.close()
        await callback.message.edit_text(
            "✅ <b>Правильно!</b>\n\n"
            "⭐ +10 XP\n"
            "🪙 +5 монет",
            reply_markup=back_menu()
        )
    else:
        await callback.message.edit_text(
            "❌ <b>Неверный ответ.</b>\n\n"
            "Попробуй ещё раз.",
            reply_markup=back_menu()
        )
    await callback.answer()
@dp.message(Command("stats"))
async def stats(message: Message):
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS total FROM users")
    users = cur.fetchone()["total"]
    cur.execute("SELECT COUNT(*) AS total FROM gifts")
    gifts = cur.fetchone()["total"]
    conn.close()
    await message.answer(
        "📊 <b>СТАТИСТИКА GIFTVERSE</b>\n\n"
        f"👥 Игроков: {users}\n"
        f"🎁 Добавлено подарков: {gifts}"
    )
async def main():
    if TOKEN == "9137108747:AAFWV4AHNsO6hZAWIZ8ROxBGD9U7ZCKfYUA":
        raise RuntimeError("Укажи BOT_TOKEN в переменных окружения.")
    dp["waiting_gift"] = set()
    dp["gift_data"] = {}
    init_db()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
if __name__ == "__main__":
    asyncio.run(main())
