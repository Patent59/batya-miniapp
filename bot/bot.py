import asyncio, json, logging, os
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.exceptions import TelegramAPIError
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://YOUR-USERNAME.github.io/batya-miniapp/")

dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🍔 ОТКРЫТЬ МЕНЮ", web_app=WebAppInfo(url=WEBAPP_URL))
    ]])
    await message.answer(
        "🌯 Добро пожаловать в «Шаурма на районе»!\n\n"
        "ГОРЯЧО • СОЧНО • ПО-СОСЕДСКИ\n\n"
        "Выбирай, заказывай и наслаждайся!\n"
        "📍 Холмогорская улица, 4г",
        reply_markup=kb
    )

@dp.message(lambda m: m.web_app_data is not None)
async def receive_order(message: Message, bot: Bot):
    try:
        data = json.loads(message.web_app_data.data)
        if data.get("type") != "shawarma_order":
            return
        lines = "\\n".join(f"• {x['name']} × {x['qty']} — {x['price']*x['qty']} ₽" for x in data["items"])
        text = (
            "🌯 НОВЫЙ ЗАКАЗ — ШАУРМА НА РАЙОНЕ\\n\\n"
            f"👤 Имя: {data.get('name','—')}\\n"
            f"📞 Телефон: {data.get('phone','—')}\\n"
            f"📍 Адрес заведения: {data.get('address','—')}\\n\\n"
            f"{lines}\\n\\n"
            f"💰 ИТОГО: {data.get('total',0)} ₽\\n"
            f"💬 Комментарий: {data.get('comment') or 'нет'}"
        )
        if ADMIN_ID:
            await bot.send_message(ADMIN_ID, text)
            await message.answer("✅ Заказ отправлен! Скоро с вами свяжутся.")
        else:
            logging.error("ADMIN_ID is not configured; order received but not forwarded.")
            await message.answer("Заказ принят, но администратор ещё не настроен. Позвоните в заведение.")
    except (ValueError, KeyError, TypeError):
        logging.exception("Invalid web app order data")
        await message.answer("Не удалось обработать заказ. Попробуйте ещё раз.")

async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан в .env")
    logging.basicConfig(level=logging.INFO)
    bot=Bot(TOKEN)
    await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(main())
