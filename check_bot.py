import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.types import BufferedInputFile  # Для aiogram 3.x

CURRENT_PHOTO_ID = None

# 🔧 Включаем подробные логи
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

API_TOKEN = ''
CHANNEL_ID = ''  # или числовой ID канала (-100...)

print("🔹 1. Инициализация бота...")
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

print("🔹 2. Проверяем соединение с Telegram...")


async def test_connection():
    try:
        me = await bot.me()
        print(f"✅ Бот авторизован: @{me.username} (ID: {me.id})")
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return False
    return True


# 🎹 Простая клавиатура
def get_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=" 🕶️ ", callback_data="alert_1"), InlineKeyboardButton(text=" 🔮 ", callback_data="alert_2")],
        [InlineKeyboardButton(text=" 🧩 ", callback_data="alert_3"), InlineKeyboardButton(text=" 🪄 ", callback_data="alert_4")],
        [InlineKeyboardButton(text=" 🎭 ", callback_data="alert_5")]
    ])
@dp.message(lambda m: m.photo)
async def handle_photo(message: Message):
    global CURRENT_PHOTO_ID
    # Сохраняем ID фото лучшего качества
    CURRENT_PHOTO_ID = message.photo[-1].file_id
    await message.answer("✅ Фото принято! Теперь команда `/post` отправит его в канал.")
    print(f"📸 Photo ID сохранён в памяти: {CURRENT_PHOTO_ID}")

# 📤 Команда /post
@dp.message(Command("post"))
async def cmd_publish(message: Message):
    global CURRENT_PHOTO_ID

    if not CURRENT_PHOTO_ID:
        await message.answer("❌ Сначала отправь мне любую фотографию в ЛС, чтобы я её запомнил!")
        return

    print("🔹 3. Получена команда /post, отправляю пост...")
    try:
        await bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=CURRENT_PHOTO_ID,  # ← берём из памяти, без копирования!
            caption=""" #интерактив_с_Бусей

        Устали от подготовки к ЕГЭ? 📚
        Выбирайте кнопку ниже — получите свой идеальный способ перезагрузиться! 👇""",
            reply_markup=get_keyboard()
        )
        await message.answer("✅ Пост отправлен!")
        print("✅ Пост успешно опубликован")
    except Exception as e:
        print(f"❌ Ошибка при публикации: {e}")
        await message.answer(f"❌ Ошибка: {e}")


# ⚡ Обработка кнопки
@dp.callback_query(lambda c: c.data and c.data.startswith("alert_"))
async def handle_alert(callback):
    # Извлекаем номер кнопки: alert_3 → "3"
    num = callback.data.split("_")[1]

    # 📋 Тексты для всплывающих окон (<200 символов!)
    texts = {
        "1": "🚶‍ Смена локации:\nВыйди на прогулку без цели и маршрута. 20 мин на свежем воздухе в тишине = +30% концентрации!",
        "2": "🧠 Логический детокс:\nСудоку или нанграмм — 10 мин лёгкой логики. Мозг переключится, а стресс от ЕГЭ уйдёт.",
        "3": "🎨 Цветотерапия:\nВозьми раскраску-антистресс или просто бумагу с карандашами. 10-15 минут творчества = тишина в мыслях и тепло на душе.",
        "4": "🍳 Кулинарный эксперимент:\nПопробуй приготовить что-то новое из 3-4 ингредиентов. Процесс успокаивает, а результат — вкусный!",
        "5": "🎬 Кино-пауза:\nВключи лёгкий фильм на 1,5 часа. Новые сюжеты = новые нейронные связи)"
    }

    # Получаем текст или дефолтный
    alert_text = texts.get(num, "✨ Отличный выбор! Перезагрузка активирована.")

    # 🪟 Показываем модальное окно с кнопкой ОК
    await callback.answer(text=alert_text, show_alert=True)


# 🏁 Запуск
async def main():
    print("🔹 3. Удаляю вебхук (на всякий случай)...")
    await bot.delete_webhook(drop_pending_updates=True)

    print("🔹 4. Запускаю polling...")
    print("🟢 Бот запущен! Напишите ему /post в ЛС.")

    await dp.start_polling(bot)


if __name__ == "__main__":
    print("🚀 Запуск тестового скрипта...\n")

    # Сначала тест соединения
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    success = loop.run_until_complete(test_connection())

    if success:
        print("\n🔹 5. Запускаю основной цикл...\n")
        try:
            loop.run_until_complete(main())
        except KeyboardInterrupt:
            print("\n🛑 Бот остановлен пользователем")
    else:
        print("\n❌ Не удалось подключиться к Telegram. Проверьте:")
        print("   • Токен бота")
        print("   • Интернет-соединение")
        print("   • Нужен ли прокси/VPN")

    loop.close()