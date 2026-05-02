import asyncio
import logging
import sys
import re

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

# ТВОИ ДАННЫЕ
TOKEN = "8723023446:AAEvqPIkN1_x_9nDdK_UNvS43RPWdEFqeVg"
ADMIN_IDS = [7583568445, 8734433330]

bot = Bot(token=TOKEN)
dp = Dispatcher()

class OrderGame(StatesGroup):
    choosing_dimension = State()
    writing_genre = State()
    writing_description = State()
    writing_details = State()

def get_dimension_kb():
    kb = [[KeyboardButton(text="2D"), KeyboardButton(text="3D")]]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_skip_kb():
    kb = [[KeyboardButton(text="Пропустить")]]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer(
        f"Привет, {message.from_user.full_name}! Я бот для созданий игр, и я тебе помогу оформить заказ на игру.\n"
        "Для начала выбери тип игры:",
        reply_markup=get_dimension_kb()
    )
    await state.set_state(OrderGame.choosing_dimension)

@dp.message(OrderGame.choosing_dimension, F.text.in_(["2D", "3D"]))
async def dimension_chosen(message: types.Message, state: FSMContext):
    await state.update_data(dimension=message.text)
    await message.answer(
        "Хорошо, теперь напиши жанр игры (например: RPG, Шутер, Платформер, или то что ты хочешь):",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(OrderGame.writing_genre)

@dp.message(OrderGame.writing_genre)
async def genre_chosen(message: types.Message, state: FSMContext):
    await state.update_data(genre=message.text)
    await message.answer("Опиши вкратце, что должно происходить в игре (геймплей, сюжет, но пиши правильно чтоб было легче понять):")
    await state.set_state(OrderGame.writing_description)

@dp.message(OrderGame.writing_description)
async def description_chosen(message: types.Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer(
        "Напиши дополнительные подробности, но ето не обезательно если ты не хочешь нажми кнопку 'Пропустить':",
        reply_markup=get_skip_kb()
    )
    await state.set_state(OrderGame.writing_details)

@dp.message(OrderGame.writing_details)
async def process_finish(message: types.Message, state: FSMContext):
    details = message.text if message.text != "Пропустить" else "Не указаны"
    user_data = await state.get_data()

    order_text = (
        f"🆕 **Новый заказ!**\n\n"
        f"👤 От: @{message.from_user.username} (ID: `{message.from_user.id}`)\n"
        f"📐 Тип: {user_data.get('dimension')}\n"
        f"🎮 Жанр: {user_data.get('genre')}\n"
        f"📝 Суть: {user_data.get('description')}\n"
        f"📎 Детали: {details}"
    )

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, order_text, parse_mode="Markdown")
        except:
            pass

    await message.answer(
        "Спасибо, Твой заказ отправлен, скоро он напишет цену.",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.clear()

@dp.message(F.from_user.id.in_(ADMIN_IDS), F.reply_to_message)
async def set_price(message: types.Message):
    try:
        # Ищем ID пользователя в тексте сообщения, на которое ответил админ
        target_id = re.search(r"ID: `(\d+)`", message.reply_to_message.text).group(1)
        await bot.send_message(target_id, f"💰 Разработчик оценил ваш заказ!\n\n**Ответ:** {message.text}")
        await message.reply("Ответ отправлен заказчику ✅")
    except Exception as e:
        await message.reply(f"Ошибка: Не нашел ID пользователя в сообщении.")

async def main():
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
