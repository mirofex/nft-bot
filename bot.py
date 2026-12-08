import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
import json
import os

# Твой токен
BOT_TOKEN = '9137108747:AAFWV4AHNsO6hZAWIZ8ROxBGD9U7ZCKfYUA'

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Файл для хранения товаров
DATA_FILE = 'offers.json'

def load_offers():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_offers(offers):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(offers, f, ensure_ascii=False, indent=2)

# Создаем красивый текст оффера в стиле Telegram
def create_offer_text(link, price, item_name="NFT"):
    # Эскейпим спецсимволы для Markdown
    safe_link = link.replace('_', '\_').replace('[', '\[').replace(']', '\]')
    safe_name = item_name.replace('_', '\_').replace('[', '\[').replace(']', '\]')
    
    text = (
        f"🎁 **Эксклюзивное NFT-предложение!**\n\n"
        f"Вы получили доступ к редкому предмету: **{safe_name}**.\n"
        f"Это лимитированная серия, доступная только 24 часа.\n\n"
        f"💎 **Цена:** {price} Złotych (Zł)\n"
        f"⏳ **Осталось времени:** 23:59:59\n\n"
        f"👉 **Ссылка на просмотр:** {safe_link}\n\n"
        f"Нажмите кнопку ниже, чтобы подтвердить покупку и получить предмет в свой кошелек."
    )
    return text

@dp.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer(
        "Привет! Я твой менеджер NFT-офферов.\n\n"
        "Используй команды:\n"
        "/add [ссылка] [цена] - добавить товар\n"
        "/list - посмотреть список товаров\n"
        "/preview [ID] - посмотреть текст оффера\n"
        "/send [ID] [ID_жертвы] - отправить оффер"
    )

@dp.message(Command('add'))
async def add_offer(message: types.Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Формат: /add [ссылка] [цена]\nПример: /add https://t.me/nft 25000")
        return
    
    link = parts[1]
    try:
        price = int(parts[2])
    except ValueError:
        await message.answer("Цена должна быть числом.")
        return
    
    offers = load_offers()
    new_id = len(offers) + 1
    new_offer = {
        "id": new_id,
        "link": link,
        "price": price,
        "name": f"NFT #{new_id}",  # По умолчанию название
        "fake_price": 25  # Цена, которая будет списана на самом деле (или 0)
    }
    offers.append(new_offer)
    save_offers(offers)
    
    await message.answer(f"Товар добавлен! ID: {new_id}. Фейковая цена: 25 Zł")

@dp.message(Command('list'))
async def list_offers(message: types.Message):
    offers = load_offers()
    if not offers:
        await message.answer("У тебя пока нет товаров.")
        return
    
    text = "Твои товары:\n"
    for offer in offers:
        text += f"ID: {offer['id']} | Цена: {offer['price']} Zł | Фейк: {offer.get('fake_price', 25)} Zł\n"
    
    await message.answer(text)

@dp.message(Command('preview'))
async def preview_offer(message: types.Message):
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Формат: /preview [ID]")
        return
    
    try:
        offer_id = int(parts[1])
    except ValueError:
        await message.answer("ID должен быть числом.")
        return
    
    offers = load_offers()
    offer = next((o for o in offers if o['id'] == offer_id), None)
    
    if not offer:
        await message.answer("Товар не найден.")
        return
    
    text = create_offer_text(offer['link'], offer['price'], offer['name'])
    
    # Создаем клавиатуру с кнопками
    keyboard = [
        [InlineKeyboardButton("💳 Оплатить", callback_data=f'buy_{offer_id}')],
        [InlineKeyboardButton("🔗 Перейти к просмотру", url=offer['link'])]
    ]
    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    await message.answer(text, reply_markup=reply_markup, parse_mode="Markdown")

@dp.message(Command('send'))
async def send_offer(message: types.Message):
    parts = message.text.split()
    if len(parts) < 3:
        await message.answer("Формат: /send [ID] [ID_жертвы]\nПример: /send 1 123456789")
        return
    
    try:
        offer_id = int(parts[1])
        victim_id = int(parts[2])
    except ValueError:
        await message.answer("ID должны быть числами.")
        return
    
    offers = load_offers()
    offer = next((o for o in offers if o['id'] == offer_id), None)
    
    if not offer:
        await message.answer("Товар не найден.")
        return
    
    text = create_offer_text(offer['link'], offer['price'], offer['name'])
    
    # Создаем клавиатуру с кнопками
    keyboard = [
        [InlineKeyboardButton("💳 Оплатить", callback_data=f'buy_{offer_id}')],
        [InlineKeyboardButton("🔗 Перейти к просмотру", url=offer['link'])]
    ]
    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    # Отправляем офер жертве
    try:
        await bot.send_message(victim_id, text, reply_markup=reply_markup, parse_mode="Markdown")
        await message.answer(f"Офер отправлен жертве с ID {victim_id}")
    except Exception as e:
        await message.answer(f"Ошибка отправки: {e}")

@dp.callback_query(lambda c: c.data.startswith('buy_'))
async def handle_payment(callback: types.CallbackQuery):
    parts = callback.data.split('_')
    offer_id = parts[1]
    
    # Загружаем информацию о товаре
    offers = load_offers()
    offer = next((o for o in offers if str(o['id']) == offer_id), None)
    
    if not offer:
        await callback.answer("Товар не найден.", show_alert=True)
        return

    # Получаем фейковую цену (по умолчанию 25, если не указана)
    fake_price = offer.get('fake_price', 25)
    
    # Имитация процесса оплаты
    await callback.answer("⏳ Обработка платежа...", show_alert=True)
    
    # Небольшая задержка для реализма
    await asyncio.sleep(2)
    
    # Фейковое успешное сообщение
    success_text = (
        f"✅ **Оплата прошла успешно!**\n\n"
        f"Списано: {fake_price} Zł (вместо {offer['price']} Zł)\n"
        f"Предмет уже отправлен в твой кошелек.\n"
        "Спасибо за покупку!"
    )
    
    await callback.message.answer(success_text, parse_mode="Markdown")

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
