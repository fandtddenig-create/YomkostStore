import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# 1. ВСТАВ СЮДИ ТОКЕН СВОГО БОТА ВІД @BotFather
BOT_TOKEN = "8836602667:AAHa7leP-hPAGhgw_VSDvpqHnmYIxUvaeys"

# 2. ВСТАВ СЮДИ СВІЙ ОСОБИСТИЙ ID (дізнайся його в боті @userinfobot)
MY_CHAT_ID = 5893932365  # Вкажи як число, без лапок

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

DEV_PASSWORD = "X79q2Zp9W1m5Kj8bRt4v"

# Тимчасові бази даних у пам'яті бота
support_tickets = []
payment_tickets = []
reviews = [
    {"username": "RobloxFan", "text": "Крутий скрипт на твіни, все працює!"},
    {"username": "Luau_Dev", "text": "Замовив гачу, зробив швидко і без багів."}
]

# Стани для введення тексту (FSM)
class BotStates(StatesGroup):
    awaiting_password = State()
    awaiting_support = State()
    awaiting_payment = State()
    awaiting_review = State()
    dev_typing_reply = State()

# --- КЛАВІАТУРИ ---

def get_main_menu():
    buttons = [
        [InlineKeyboardButton(text="💬 1. Підтримка", callback_data="menu_support")],
        [InlineKeyboardButton(text="💳 2. Оплата через підтримку", callback_data="menu_payment")],
        [InlineKeyboardButton(text="⭐️ 3. Відгуки", callback_data="menu_reviews")],
        [InlineKeyboardButton(text="🛠 4. Режим розробника", callback_data="menu_dev")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_dev_menu():
    buttons = [
        [InlineKeyboardButton(text="📖 Почитати відгуки", callback_data="dev_read_reviews")],
        [InlineKeyboardButton(text="💬 Запити підтримки", callback_data="dev_read_support")],
        [InlineKeyboardButton(text="💳 Запити на оплату", callback_data="dev_read_payment")],
        [InlineKeyboardButton(text="⬅️ Вийти", callback_data="exit_dev")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# --- ОБРОБКА КОМАНДИ /START ---

@dp.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Привіт! Вітаємо в DevStore. Обери потрібний розділ:", reply_markup=get_main_menu())

# --- ОБРОБКА КНОПОК ГОЛОВНОГО МЕНЮ ---

@dp.callback_query(F.data == "menu_support")
async def menu_support_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BotStates.awaiting_support)
    await callback.message.answer("Напиши своє питання або ТЗ для скрипта. Я передам його розробнику:")
    await callback.answer()

@dp.callback_query(F.data == "menu_payment")
async def menu_payment_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BotStates.awaiting_payment)
    await callback.message.answer("Опиши, який скрипт чи послугу ти хочеш оплатити, та вкажи зручний спосіб. Передаю адміну!")
    await callback.answer()

@dp.callback_query(F.data == "menu_reviews")
async def menu_reviews_handler(callback: CallbackQuery):
    review_menu = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📖 Читати відгуки", callback_data="user_read_reviews"),
         InlineKeyboardButton(text="✍️ Залишити відгук", callback_data="user_write_review")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main")]
    ])
    await callback.message.edit_text("Розділ відгуків. Що ти хочеш зробити?", reply_markup=review_menu)
    await callback.answer()

@dp.callback_query(F.data == "menu_dev")
async def menu_dev_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BotStates.awaiting_password)
    await callback.message.answer("Введіть 20-значний пароль розробника для входу в панель:")
    await callback.answer()

# --- НАВІГАЦІЯ НАЗАД ---

@dp.callback_query(F.data == "back_to_main")
async def back_to_main_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Обери потрібний розділ:", reply_markup=get_main_menu())
    await callback.answer()

@dp.callback_query(F.data == "exit_dev")
async def exit_dev_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Ви вийшли з режиму розробника. Головне меню:", reply_markup=get_main_menu())
    await callback.answer()

# --- ВІДГУКИ ДЛЯ КОРИСТУВАЧІВ ---

@dp.callback_query(F.data == "user_read_reviews")
async def user_read_reviews_handler(callback: CallbackQuery):
    text = "⭐️ **ВІДГУКИ НАШИХ КЛІЄНТІВ:**\n\n"
    for idx, r in enumerate(reviews):
        text += f"{idx + 1}. @{r['username']}: \"{r['text']}\"\n\n"
    back_btn = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_reviews")]])
    await callback.message.edit_text(text, reply_markup=back_btn, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "user_write_review")
async def user_write_review_handler(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BotStates.awaiting_review)
    await callback.message.answer("Напиши свій відгук одним повідомленням:")
    await callback.answer()

# --- РЕЖИМ РОЗРОБНИКА ---

@dp.callback_query(F.data == "dev_read_reviews")
async def dev_read_reviews_handler(callback: CallbackQuery):
    text = "📋 **СПИСОК ВІДГУКІВ (АДМІН):**\n\n"
    for idx, r in enumerate(reviews):
        text += f"🔹 [№{idx + 1}] Від @{r['username']}:\n\"{r['text']}\"\n\n"
    await callback.message.answer(text, reply_markup=get_dev_menu())
    await callback.answer()

@dp.callback_query(F.data == "dev_read_support")
async def dev_read_support_handler(callback: CallbackQuery):
    if not support_tickets:
        await callback.message.answer("Нових запитів у підтримку немає.", reply_markup=get_dev_menu())
        return await callback.answer()
    
    await callback.message.answer("📥 **ЗАПИТИ В ПІДТРИМКУ:**")
    for ticket in support_tickets:
        reply_btn = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=f"✉️ Відповісти @{ticket['username']}", callback_data=f"reply_user_{ticket['user_id']}")
        ]])
        await callback.message.answer(f"👤 Від: @{ticket['username']} (ID: {ticket['user_id']})\n📝 Текст: \"{ticket['text']}\"", reply_markup=reply_btn)
    await callback.answer()

@dp.callback_query(F.data == "dev_read_payment")
async def dev_read_payment_handler(callback: CallbackQuery):
    if not payment_tickets:
        await callback.message.answer("Нових запитів на оплату немає.", reply_markup=get_dev_menu())
        return await callback.answer()
        
    await callback.message.answer("💳 **ЗАПИТИ НА ОПЛАТУ:**")
    for ticket in payment_tickets:
        reply_btn = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=f"✉️ Зв'язатися з @{ticket['username']}", callback_data=f"reply_user_{ticket['user_id']}")
        ]])
        await callback.message.answer(f"👤 Від: @{ticket['username']} (ID: {ticket['user_id']})\n📝 Інфо про оплату: \"{ticket['text']}\"", reply_markup=reply_btn)
    await callback.answer()

@dp.callback_query(F.data.startswith("reply_user_"))
async def handle_dev_reply_button(callback: CallbackQuery, state: FSMContext):
    target_id = callback.data.split("_")[2]
    await state.update_data(target_user_id=target_id)
    await state.set_state(BotStates.dev_typing_reply)
    await callback.message.answer(f"Введіть текст відповіді для користувача (ID: {target_id}):")
    await callback.answer()

# --- ОБРОБКА ТЕКСТОВИХ ПОВІДОМЛЕНЬ ---

@dp.message()
async def handle_text_inputs(message: Message, state: FSMContext):
    global support_tickets, payment_tickets
    
    current_state = await state.get_state()
    user_id = message.from_user.id
    username = message.from_user.username or f"User_{user_id}"

    if current_state == BotStates.awaiting_password.state:
        if message.text == DEV_PASSWORD:
            await state.set_state(BotStates.dev_typing_reply)
            await state.update_data(stage="dev_mode")
            await message.answer("🔑 Пароль вірний! Панель Розробника:", reply_markup=get_dev_menu())
        else:
            await state.clear()
            await message.answer("❌ Невірний пароль. Доступ відхилено!", reply_markup=get_main_menu())
        return

    if current_state == BotStates.awaiting_support.state:
        support_tickets.append({"user_id": user_id, "username": username, "text": message.text})
        await state.clear()
        await message.answer("✅ Твій запит надіслано розробнику!", reply_markup=get_main_menu())
        await bot.send_message(MY_CHAT_ID, f"🔔 **Новий запит в підтримку!**\nВід: @{username}\nТекст: {message.text}")
        return

    if current_state == BotStates.awaiting_payment.state:
        payment_tickets.append({"user_id": user_id, "username": username, "text": message.text})
        await state.clear()
        await message.answer("✅ Повідомлення про оплату передано.", reply_markup=get_main_menu())
        await bot.send_message(MY_CHAT_ID, f"💳 **Нова заявка на ОПЛАТУ!**\nВід: @{username}\nДеталі: {message.text}")
        return

    if current_state == BotStates.awaiting_review.state:
        reviews.append({"username": username, "text": message.text})
        await state.clear()
        await message.answer("⭐️ Дякуємо! Твій відгук опубліковано.", reply_markup=get_main_menu())
        return

    data = await state.get_data()
    if current_state == BotStates.dev_typing_reply.state and "target_user_id" in data:
        target_id = data["target_user_id"]
        try:
            await bot.send_message(chat_id=target_id, text=f"✉️ **Відповідь від розробника:**\n\n\"{message.text}\"")
            await message.answer("✅ Повідомлення успішно доставлено користувачу!")
            support_tickets = [t for t in support_tickets if str(t["user_id"]) != str(target_id)]
            payment_tickets = [t for t in payment_tickets if str(t["user_id"]) != str(target_id)]
        except Exception:
            await message.answer("❌ Не вдалося надіслати повідомлення.")
        
        await state.set_state(BotStates.dev_typing_reply)
        await state.update_data(stage="dev_mode")
        await message.answer("Панель дій:", reply_markup=get_dev_menu())
        return

    await message.answer("Будь ласка, використовуйте кнопки меню або команду /start", reply_markup=get_main_menu())

# --- ЗАПУСК ---

async def main():
    print("🚀 НАМАГАЄМОСЯ ЗАПУСТИТИ БОТА...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("🛑 Бот зупинений!")
    except Exception as e:
        print(f"❌ ПОМИЛКА: {e}")