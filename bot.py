import asyncio, os, random
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = "9137108747:AAFWV4AHNsO6hZAWIZ8ROxBGD9U7ZCKfYUA"
W, H = 1200, 630

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Пытаемся загрузить нормальный шрифт, если нет - берем дефолтный
def font(sz, bold=True):
    paths = ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"]
    if not bold:
        paths = ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf"]
    for p in paths:
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()

def gen_wallet():
    c = "0123456789abcdef"
    return f"0x{''.join(random.choices(c, k=4))}...{''.join(random.choices(c, k=4))}"

def make_offer(collection, nft_name, price, currency, usd):
    # Темный фон с легким градиентом
    img = Image.new("RGB", (W, H), (12, 12, 16))
    grad = Image.new("RGB", (W, H))
    gd = ImageDraw.Draw(grad)
    c1 = (30, 35, 50)
    c2 = (10, 10, 15)
    for y in range(H):
        t = y / H
        gd.line([(0, y), (W, y)], fill=(
            int(c1[0]*(1-t)+c2[0]*t),
            int(c1[1]*(1-t)+c2[1]*t),
            int(c1[2]*(1-t)+c2[2]*t)))
    img = Image.blend(img, grad, 0.9)

    # Размытие фона (эффект глубины)
    img = img.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(img, "RGBA")

    # Карточка по центру (стеклянная)
    cw, ch = 900, 460
    cx, cy = (W - cw) // 2, (H - ch) // 2
    d.rounded_rectangle((cx, cy, cx + cw, cy + ch), radius=40, fill=(22, 24, 30, 230), outline=(70, 75, 90, 150), width=2)

    # Шрифты
    f_lbl = font(24, False)
    f_title = font(48)
    f_sub = font(28, False)
    f_price = font(72)
    f_usd = font(32, False)
    f_small = font(22)
    f_tiny = font(18, False)

    # Верхняя часть карточки: Коллекция и NFT
    d.text((cx + 50, cy + 50), "OFFER FOR", font=f_lbl, fill=(150, 150, 160))
    d.text((cx + 50, cy + 85), collection[:30], font=f_title, fill=(255, 255, 255))
    d.text((cx + 50, cy + 145), nft_name[:40], font=f_sub, fill=(180, 180, 190))

    # Квадрат для NFT (слева)
    sq_y = cy + 210
    d.rounded_rectangle((cx + 50, sq_y, cx + 230, sq_y + 180), radius=20, fill=(35, 38, 45), outline=(60, 65, 75), width=2)
    # Текст внутри квадрата (заглушка вместо картинки)
    d.text((cx + 115, sq_y + 70), "NFT", font=font(40), fill=(100, 105, 115))

    # Блок с ценой (справа от квадрата)
    px = cx + 270
    d.text((px, sq_y + 10), "PRICE", font=f_lbl, fill=(150, 150, 160))
    d.text((px, sq_y + 35), f"{price} {currency}", font=f_price, fill=(255, 255, 255))
    d.text((px, sq_y + 115), f"≈ ${usd}", font=f_usd, fill=(120, 220, 150))

    # Реквизиты (снизу карточки)
    addr_y = cy + 410
    d.text((cx + 50, addr_y - 25), "FROM", font=f_tiny, fill=(130, 130, 140))
    d.text((cx + 50, addr_y), gen_wallet(), font=f_small, fill=(220, 220, 230))

    d.text((cx + 250, addr_y - 25), "TO", font=f_tiny, fill=(130, 130, 140))
    d.text((cx + 250, addr_y), gen_wallet(), font=f_small, fill=(220, 220, 230))

    # Кнопка Accept (справа снизу)
    btn_w, btn_h = 160, 54
    bx, by = cx + cw - btn_w - 50, cy + ch - btn_h - 30
    d.rounded_rectangle((bx, by, bx + btn_w, by + btn_h), radius=27, fill=(255, 255, 255))
    d.text((bx + 35, by + 15), "Accept", font=font(22), fill=(0, 0, 0))

    # Таймер (слева снизу)
    d.text((cx + 50, cy + ch - 40), "Expires in 23h 59m", font=f_tiny, fill=(130, 130, 140))

    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

class F(StatesGroup):
    col = State(); nft = State(); price = State(); cur = State(); usd = State()

@dp.message(CommandStart())
async def start(m: Message):
    await m.answer("NFT Offer Bot\n\n/new - по шагам\nИли строкой:\nКоллекция | NFT | Цена | Валюта | USD\nНапример: Azuki | #1234 | 12.5 | ETH | 42000")

@dp.message(Command("new"))
async def new(m: Message, s: FSMContext):
    await s.set_state(F.col)
    await m.answer("Название коллекции? (например: Azuki)")

@dp.message(F.col)
async def s1(m: Message, s: FSMContext):
    await s.update_data(col=m.text.strip()); await s.set_state(F.nft); await m.answer("Название NFT? (например: #1234)")

@dp.message(F.nft)
async def s2(m: Message, s: FSMContext):
    await s.update_data(nft=m.text.strip()); await s.set_state(F.price); await m.answer("Цена? (только число, например: 12.5)")

@dp.message(F.price)
async def s3(m: Message, s: FSMContext):
    await s.update_data(price=m.text.strip()); await s.set_state(F.cur); await m.answer("Валюта? (ETH/WETH/MATIC)")

@dp.message(F.cur)
async def s4(m: Message, s: FSMContext):
    await s.update_data(cur=m.text.strip().upper()); await s.set_state(F.usd); await m.answer("Сумма в USD?")

@dp.message(F.usd)
async def s5(m: Message, s: FSMContext):
    await s.update_data(usd=m.text.strip()); d = await s.get_data(); await s.clear()
    await send(m, d["col"], d["nft"], d["price"], d["cur"], d["usd"])

@dp.message(F.text & ~F.text.startswith("/"))
async def free(m: Message, s: FSMContext):
    if await s.get_state(): return
    p = [x.strip() for x in m.text.split("|")]
    if len(p) < 5:
        await m.answer("Формат: Коллекция | NFT | Цена | Валюта | USD")
        return
    await send(m, p[0], p[1], p[2], p[3].upper(), p[4])

async def send(m: Message, col, nft, price, cur, usd):
    st = await m.answer("Генерирую...")
    try:
        buf = make_offer(col, nft, price, cur, usd)
        await m.answer_photo(BufferedInputFile(buf.getvalue(), "offer.png"),
                             caption=f"Готово!\nЦена: {price} {cur}")
    except Exception as e:
        await m.answer(f"Ошибка: {e}")
    finally:
        try: await st.delete()
        except: pass

async def main():
    print("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
