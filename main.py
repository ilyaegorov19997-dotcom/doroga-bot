import asyncio
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)

# =========================
# НАСТРОЙКИ
# =========================

TOKEN = "8877984344:AAEmW0OZHCVOpVBiCLfW1tQyQDRY4HZ0ZRw"
ADMIN_ID = 753019086

bot = Bot(token=TOKEN)
dp = Dispatcher()

# =========================
# БАЗА ДАННЫХ
# =========================

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    fio TEXT,
    branch TEXT,
    score INTEGER DEFAULT 0
)
""")

conn.commit()

# =========================
# ВОПРОСЫ
# =========================

questions = [
    {
        "question": "Для чего клиент вносит 10%?",
        "options": [
            "A — Чтобы забронировать место в очереди",
            "B — Это старт работы компании и фиксация намерений клиента",
            "C — Это невозвратная комиссия",
            "D — Для оплаты доставки"
        ],
        "answer": "B"
    },
    {
        "question": "До какого момента 10% являются возвратными?",
        "options": [
            "A — До прибытия автомобиля в РФ",
            "B — До выдачи автомобиля",
            "C — До момента бронирования автомобиля",
            "D — До оплаты пошлины"
        ],
        "answer": "C"
    },
    {
        "question": "Почему клиенту отправляют только 2–3 варианта?",
        "options": [
            "A — Чтобы быстрее закрыть клиента",
            "B — Потому что больше вариантов нет",
            "C — Чтобы клиент не терялся, и менеджер управлял выбором",
            "D — Чтобы скрыть рынок"
        ],
        "answer": "C"
    },
    {
        "question": "Что обязательно делается перед выездом на платный осмотр?",
        "options": [
            "A — Сразу бронируется автомобиль",
            "B — Проверяется только пробег",
            "C — Созваниваемся с дилером и проверяем автомобиль по базам",
            "D — Клиент переводит полную стоимость автомобиля"
        ],
        "answer": "C"
    },
    {
        "question": "Что проверяется по платным базам?",
        "options": [
            "A — Только фотографии",
            "B — Только цену",
            "C — ДТП, окрасы, пробег, ограничения, история автомобиля",
            "D — Только комплектация"
        ],
        "answer": "C"
    },
    {
        "question": "Почему нельзя сразу отправлять автомобиль на осмотр?",
        "options": [
            "A — Это запрещено законом",
            "B — Компания экономит бензин",
            "C — Нужно сначала проверить риски и актуальность автомобиля",
            "D — Потому что дилеры против"
        ],
        "answer": "C"
    },
    {
        "question": "Что фиксируется во время качественного осмотра автомобиля?",
        "options": [
            "A — Только крупные дефекты",
            "B — Только состояние двигателя",
            "C — Все дефекты, включая микроцарапины и сколы",
            "D — Только то, что видно клиенту"
        ],
        "answer": "C"
    },
    {
        "question": "Когда оплачивается комиссия компании?",
        "options": [
            "A — Сразу после договора",
            "B — После осмотра в Корее/Китае",
            "C — После прибытия автомобиля и проверки клиентом",
            "D — После бронирования"
        ],
        "answer": "C"
    },
    {
        "question": "Почему пошлина оплачивается лично клиентом?",
        "options": [
            "A — Так удобнее бухгалтерии",
            "B — Автомобиль оформляется официально на клиента",
            "C — Компания не хочет платить налоги",
            "D — Это требование дилера"
        ],
        "answer": "B"
    },
    {
        "question": "Для чего нужны СБКТС и ЭПТС?",
        "options": [
            "A — Для страхования автомобиля",
            "B — Для доставки по РФ",
            "C — Для постановки автомобиля на учёт в РФ",
            "D — Для оплаты комиссии"
        ],
        "answer": "C"
    },
    {
        "question": "Почему компания проводит повторный осмотр автомобиля в РФ?",
        "options": [
            "A — Для рекламы",
            "B — Чтобы убедиться, что автомобиль доехал без повреждений",
            "C — Потому что клиент требует",
            "D — Для увеличения стоимости автомобиля"
        ],
        "answer": "B"
    },
    {
        "question": "Главная задача менеджера компании «Дорога»?",
        "options": [
            "A — Продать любой автомобиль",
            "B — Быстро получить деньги",
            "C — Провести клиента через безопасный и прозрачный импорт",
            "D — Найти самый дешёвый автомобиль"
        ],
        "answer": "C"
    }
]

# =========================
# СОСТОЯНИЯ
# =========================

user_states = {}
user_answers = {}

# =========================
# КЛАВИАТУРЫ
# =========================

register_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👤 Ввести ФИО и филиал")]
    ],
    resize_keyboard=True
)

test_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📚 Пройти тест")]
    ],
    resize_keyboard=True
)

# =========================
# START
# =========================

@dp.message(CommandStart())
async def start(message: Message):

    user_id = message.from_user.id

    cursor.execute(
        "SELECT fio FROM users WHERE user_id = ?",
        (user_id,)
    )

    user = cursor.fetchone()

    # Если уже зарегистрирован
    if user:
        await message.answer(
            "🚗 Добро пожаловать обратно!",
            reply_markup=test_keyboard
        )
    else:
        await message.answer(
            "🚗 Добро пожаловать в систему обучения!\n\n"
            "Для начала зарегистрируйтесь 👇",
            reply_markup=register_keyboard
        )

# =========================
# НАЧАЛО РЕГИСТРАЦИИ
# =========================

@dp.message(F.text == "👤 Ввести ФИО и филиал")
async def registration_start(message: Message):

    user_states[message.from_user.id] = "waiting_registration"

    await message.answer(
        "Введите ФИО и филиал одним сообщением.\n\n"
        "Пример:\n"
        "Иванов Иван — Казань"
    )

# =========================
# ОСНОВНОЙ ОБРАБОТЧИК
# =========================

@dp.message()
async def all_messages(message: Message):

    user_id = message.from_user.id
    text = message.text.strip()

    # =========================
    # СОХРАНЕНИЕ РЕГИСТРАЦИИ
    # =========================

    if user_states.get(user_id) == "waiting_registration":

        parts = text.split("—")

        fio = parts[0].strip()

        branch = "Не указан"

        if len(parts) > 1:
            branch = parts[1].strip()

        cursor.execute(
            """
            INSERT OR REPLACE INTO users
            (user_id, fio, branch)
            VALUES (?, ?, ?)
            """,
            (user_id, fio, branch)
        )

        conn.commit()

        user_states[user_id] = None

        await message.answer(
            f"✅ Регистрация завершена\n\n"
            f"👤 {fio}\n"
            f"🏢 Филиал: {branch}",
            reply_markup=test_keyboard
        )

        return

    # =========================
    # ПРОВЕРКА РЕГИСТРАЦИИ
    # =========================

    cursor.execute(
        "SELECT fio FROM users WHERE user_id = ?",
        (user_id,)
    )

    registered_user = cursor.fetchone()

    if not registered_user:
        await message.answer(
            "❌ Сначала зарегистрируйтесь",
            reply_markup=register_keyboard
        )
        return

    # =========================
    # СТАРТ ТЕСТА
    # =========================

    if text == "📚 Пройти тест":

        if user_id in user_answers:
            await message.answer(
                "⚠️ Вы уже проходите тест"
            )
            return

        user_answers[user_id] = {
            "current": 0,
            "score": 0
        }

        await send_question(message, user_id)
        return

    # =========================
    # ОТВЕТЫ НА ТЕСТ
    # =========================

    if user_id in user_answers:

        current = user_answers[user_id]["current"]

        if current >= len(questions):
            return

        answer = text.upper()

        correct_answer = questions[current]["answer"]

        if answer == correct_answer:
            user_answers[user_id]["score"] += 1

        user_answers[user_id]["current"] += 1

        # =========================
        # ТЕСТ ЗАВЕРШЕН
        # =========================

        if user_answers[user_id]["current"] >= len(questions):

            score = user_answers[user_id]["score"]

            cursor.execute(
                "UPDATE users SET score = ? WHERE user_id = ?",
                (score, user_id)
            )

            conn.commit()

            cursor.execute(
                """
                SELECT fio, branch
                FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            )

            user_data = cursor.fetchone()

            fio = user_data[0]
            branch = user_data[1]

            result_text = (
                f"🏁 Тест завершён!\n\n"
                f"👤 ФИО: {fio}\n"
                f"🏢 Филиал: {branch}\n"
                f"📊 Результат: {score}/{len(questions)}"
            )

            # Автоматический результат пользователю
            await message.answer(result_text)

            # Отправка тебе в Telegram
            try:
                await bot.send_message(
                    ADMIN_ID,
                    result_text
                )
            except Exception as error:
                print(error)

            # Очистка теста
            del user_answers[user_id]

            return

        await send_question(message, user_id)

# =========================
# ОТПРАВКА ВОПРОСА
# =========================

async def send_question(message, user_id):

    current = user_answers[user_id]["current"]

    q = questions[current]

    text = (
        f"Вопрос {current + 1}/{len(questions)}\n\n"
        f"{q['question']}\n\n"
        + "\n".join(q["options"])
    )

    await message.answer(text)

# =========================
# MAIN
# =========================

async def main():

    print("Bot started...")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
