import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

# Твой токен
BOT_TOKEN = '9137108747:AAFWV4AHNsO6hZAWIZ8ROxBGD9U7ZCKfYUA'

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def create_official_offer(link, price):
    # Форматируем цену с пробелами для красоты (например, 3 000)
    formatted_price = f"{price:,}".replace(',', ' ')
    
    # HTML-текст, имитирующий официальный стиль Telegram
    text = (
        f"<b>🎁 NFT Offer</b>\n\n"
        f"Ты получил предложение от пользователя.\n"
        f"Это лимитированный предмет коллекционирования.\n\n"
        f"💎 <b>Цена:</b> {formatted_price} Złotych (Zł)\n"
        f"⏳ <b>Доступно до:</b> 23:59:59\n\n"
        f"🔗 <b>Ссылка на просмотр:</b> <a href='{link}'>Открыть</a>\n\n"
        f"Нажми кнопку ниже, чтобы подтвердить покупку и получить предмет в свой кошелек."
    )
    return text

@dp.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer(
        "Привет! Я создам для тебя фейковый NFT-офер.\n\n"
        "Используй команду:\n"
        "/offer [ссылка] [цена]\n\n"
        "Пример:\n"
        "/offer https://t.me/my_nft 3000\n\n"
        "Бот выдаст тебе готовое сообщение с кнопками. Просто перешли его жертве!"
    )

@dp.message(Command('offer'))
async def generate_offer(message: types.Message):
    parts = message.text.split(maxsplit=2)
    
    if len(parts) < 3:
        await message.answer("Формат: /offer [ссылка] [цена]\nПример: /offer https://t.me/nft 3000")
        return
    
    link = parts[1]
    try:
        price = int(parts[2])
    except ValueError:
        await message.answer("Цена должна быть числом.")
        return
    
    # Создаем текст офера
    text = create_official_offer(link, price)
    
    # Создаем кнопки
    keyboard = [
        [InlineKeyboardButton("💳 Оплатить", callback_data=f'buy_{price}')],
        [InlineKeyboardButton("🔗 Перейти к просмотру", url=link)]
    ]
    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    # Отправляем готовый офер тебе (админу), чтобы ты мог его переслать
    await message.answer(text, reply_markup=reply_markup, parse_mode="HTML")

@dp.callback_query(lambda c: c.data.startswith('buy_'))
async def handle_payment(callback: types.CallbackQuery):
    # Эта часть срабатывает, когда ЖЕРТВА нажимает кнопку "Оплатить"
    # Имитация официального экрана оплаты Telegram
    
    # Получаем цену из callback
    price = callback.data.split('_')[1]
    
    # Имитация задержки обработки
    await callback.answer("⏳ Обработка платежа...", show_alert=True)
    await asyncio.sleep(1)
    
    # Фейковое успешное сообщение
    success_text = (
        f"✅ <b>Оплата прошла успешно!</b>\n\n"
        f"Предмет уже отправлен в твой кошелек.\n"
        "Спасибо за покупку!"
    )
    
    await callback.message.answer(success_text, parse_mode="HTML")

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
