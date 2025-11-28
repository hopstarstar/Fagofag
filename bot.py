from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
import asyncio

TOKEN = "ТОКЕН_ТУТ"

VALID_CODES = {
    "1111": "https://example.com/file1",
    "2222": "https://example.com/file2",
    "VIP123": "https://example.com/vip"
}

dp = Dispatcher()

user_messages = {}

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Проверить код")]
    ],
    resize_keyboard=True
)

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    uid = message.from_user.id
    user_messages[uid] = []
    msg = await message.answer("Привет! Нажми кнопку ниже, чтобы проверить код 👇", reply_markup=main_kb)
    user_messages[uid].append(msg.message_id)

@dp.message(lambda m: m.text == "Проверить код")
async def ask_code(message: types.Message):
    uid = message.from_user.id
    msg = await message.answer("Введи свой код:")
    user_messages.setdefault(uid, []).append(msg.message_id)

@dp.message()
async def check_code(message: types.Message):
    uid = message.from_user.id
    user_messages.setdefault(uid, []).append(message.message_id)

    code = message.text.strip()

    if code in VALID_CODES:
        msg1 = await message.answer("Код верный! Вот твоя ссылка:")
        msg2 = await message.answer(VALID_CODES[code])
        user_messages[uid].extend([msg1.message_id, msg2.message_id])
        asyncio.create_task(delete_chat_after_hour(message.bot, uid, message.chat.id))
    else:
        msg = await message.answer("❌ Неверный код. Попробуй снова.")
        user_messages[uid].append(msg.message_id)

async def delete_chat_after_hour(bot: Bot, user_id: int, chat_id: int):
    await asyncio.sleep(3600)
    if user_id in user_messages:
        for msg_id in user_messages[user_id]:
            try:
                await bot.delete_message(chat_id, msg_id)
            except:
                pass
        del user_messages[user_id]

async def main():
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
