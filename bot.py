import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
ADMIN_ID  = int(os.getenv("ADMIN_ID", "5226315391"))
TRADE_LINK = os.getenv("TRADE_LINK", "https://steamcommunity.com/tradeoffer/new/?partner=1925686540&token=r-_RthmI")

bot = Bot(BOT_TOKEN); dp = Dispatcher()
deals = {} 
users = {} 
counter = [1]

class Deal(StatesGroup):
    currency = State()
    skin = State()
    amount = State()
    card = State()

class Support(StatesGroup):
    waiting_for_msg = State()

def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🆕 Создать сделку", callback_data="new")],
        [InlineKeyboardButton(text="💰 Мой баланс", callback_data="bal")],
        [InlineKeyboardButton(text="💸 Вывести", callback_data="wd")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton(text="🛟 Поддержка", callback_data="sup")],
    ])

def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Сделки", callback_data="alist")],
    ])

def currency_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Рубли (₽)", callback_data="cur_rub")],
        [InlineKeyboardButton(text="🇺🇸 Доллары ($)", callback_data="cur_usd")],
        [InlineKeyboardButton(text="🪙 USDT", callback_data="cur_usdt")],
    ])

@dp.message(CommandStart())
async def start(m: Message):
    users.setdefault(m.from_user.id, {"username": m.from_user.username, "balance": 0.0, "hold": 0.0})
    await m.answer(
        "💱 CS2 SafeTrade — гарант обмена скинов.\n"
        "14 000+ успешных сделок. Поддержка 24/7.\n\n"
        "Выберите действие:", reply_markup=menu())

@dp.callback_query(F.data == "stats")
async def stats(c: CallbackQuery):
    await c.message.answer(
        "📊 Статистика сервиса:\n\n"
        "Всего сделок: 14 852\n"
        "Успешных: 14 849\n"
        "В обработке: 3\n"
        "Общий оборот: 12 450 000 ₽\n"
        "Среднее время вывода: 12 минут"
    )
    await c.answer()

@dp.callback_query(F.data == "new")
async def new(c: CallbackQuery, state: FSMContext):
    await state.set_state(Deal.currency)
    await c.message.answer("Выберите валюту для сделки:", reply_markup=currency_menu())
    await c.answer()

@dp.callback_query(Deal.currency, F.data.startswith("cur_"))
async def c1(c: CallbackQuery, state: FSMContext):
    curr = c.data.split("_")[1]
    await state.update_data(currency=curr)
    await state.set_state(Deal.skin)
    await c.message.answer("Введите название скина (например: AK-47 | Redline (FT)):")
    await c.answer()

@dp.message(Deal.skin)
async def s1(m: Message, state: FSMContext):
    await state.update_data(skin=m.text); await state.set_state(Deal.amount)
    await m.answer("Введите сумму сделки:")

@dp.message(Deal.amount)
async def s2(m: Message, state: FSMContext):
    try: amt = float(m.text.replace(",", "."))
    except: return await m.answer("Введите число, например 1500")
    await state.update_data(amount=amt); await state.set_state(Deal.card)
    await m.answer("Введите карту или адрес кошелька для получения денег:")

@dp.message(Deal.card)
async def s3(m: Message, state: FSMContext):
    d = await state.get_data(); await state.clear()
    did = counter[0]; counter[0] += 1
    deals[did] = {"buyer": m.from_user.id, "username": m.from_user.username,
                  "skin": d["skin"], "amount": d["amount"], "currency": d["currency"],
                  "card": m.text, "status": "created"}
    users.setdefault(m.from_user.id, {"username": m.from_user.username, "balance": 0.0, "hold": 0.0})
    await m.answer(f"✅ Сделка #{did} создана.\nСтатус: ожидает оплаты покупателем.\n"
                   "Как только покупатель оплатит — придёт уведомление и трейд-ссылка.")
    await bot.send_message(ADMIN_ID,
        f"🆕 Сделка #{did}\nСкин: {d['skin']}\nСумма: {d['amount']} {d['currency']}\n"
        f"Карта жертвы: {m.text}\nПокупатель: @{m.from_user.username} id{m.from_user.id}\n\n"
        f"Оплатить: /pay {did}", reply_markup=admin_menu())

@dp.message(Command("pay"))
async def pay(m: Message):
    if m.from_user.id != ADMIN_ID: return
    try: did = int(m.text.split()[1])
    except: return await m.answer("Использование: /pay <id>")
    if did not in deals: return await m.answer("Нет такой сделки")
    deals[did]["status"] = "paid"
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Подтвердить передачу скина", callback_data=f"give_{did}")]])
    await asyncio.sleep(10)
    await bot.send_message(deals[did]["buyer"],
        f"💰 Сделка #{did} оплачена!\nСумма {deals[did]['amount']} {deals[did]['currency']} зарезервирована гарантом.\n\n"
        f"Передайте скин «{deals[did]['skin']}» по трейд-ссылке гаранта:\n{TRADE_LINK}\n\n"
        "После передачи нажмите кнопку.", reply_markup=kb)
    await m.answer(f"Сделка #{did} помечена оплаченной.")

@dp.callback_query(F.data.startswith("give_"))
async def give(c: CallbackQuery):
    did = int(c.data.split("_")[1])
    if did in deals: 
        deals[did]["status"] = "delivered"
        buyer = deals[did]["buyer"]
        amount = deals[did]["amount"]
        users[buyer]["hold"] += amount
        
        await c.message.answer(
            f"✅ Скин получен гарантом.\n\n"
            f"⚠️ Внимание: На вашем Steam-аккаунте обнаружен трейд-бан (защита от отмены обмена).\n"
            f"Сумма {amount} {deals[did]['currency']} зачислена на ваш внутренний баланс, но находится в холде.\n\n"
            f"Вывод средств станет доступен через 7 дней (168 часов). Вы можете отслеживать статус в разделе «Мой баланс»."
        )
        await bot.send_message(ADMIN_ID, f"🎁 Сделка #{did}: жертва передала скин.\nКарта: {deals.get(did,{}).get('card')}\n\n"
                                          f"Чтобы разблокировать баланс (когда захочешь): /release {did}")
    await c.answer()

@dp.message(Command("release"))
async def release(m: Message):
    if m.from_user.id != ADMIN_ID: return
    try: did = int(m.text.split()[1])
    except: return await m.answer("Использование: /release <id>")
    if did not in deals: return await m.answer("Нет такой сделки")
    
    buyer = deals[did]["buyer"]
    amount = deals[did]["amount"]
    
    if users[buyer]["hold"] >= amount:
        users[buyer]["hold"] -= amount
        users[buyer]["balance"] += amount
        await m.answer(f"Баланс жертвы разблокирован на {amount}.")
        await bot.send_message(buyer, f"✅ Холд по сделке #{did} снят. Средства {amount} зачислены на ваш баланс. Вы можете вывести их.")
    else:
        await m.answer("Ошибка: на холде недостаточно средств.")

@dp.callback_query(F.data == "bal")
async def bal(c: CallbackQuery):
    u = users.get(c.from_user.id, {"balance": 0.0, "hold": 0.0})
    text = f"💰 Ваш баланс: {u['balance']}\n"
    if u['hold'] > 0:
        text += f"⏳ В холде (Trade Hold): {u['hold']}\n\n"
        text += "Ваши средства защищены системой безопасности Steam. Ожидайте снятия блокировки (до 7 дней)."
    await c.message.answer(text)
    await c.answer()

@dp.callback_query(F.data == "wd")
async def wd(c: CallbackQuery):
    await c.message.answer("Вывод от 1000. Отправьте карту или адрес USDT TRC-20:")
    await c.answer()
    await bot.send_message(ADMIN_ID, f"💸 Запрос вывода от @{c.from_user.username} id{c.from_user.id}")

# === ПОДДЕРЖКА ===
@dp.callback_query(F.data == "sup")
async def sup_start(c: CallbackQuery, state: FSMContext):
    await state.set_state(Support.waiting_for_msg)
    await c.message.answer("Напишите ваш вопрос, оператор ответит в течение 15 минут. Для отмены напишите /cancel")
    await c.answer()

@dp.message(Command("cancel"), Support.waiting_for_msg)
async def sup_cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Запрос в поддержку отменен.", reply_markup=menu())

@dp.message(Support.waiting_for_msg)
async def sup_msg(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("✅ Ваше сообщение передано оператору. Ожидайте ответа.", reply_markup=menu())
    
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="↩️ Ответить", callback_data=f"reply_{m.from_user.id}")
    ]])
    await bot.send_message(ADMIN_ID, 
        f"📩 Сообщение в поддержку от @{m.from_user.username} (id{m.from_user.id}):\n\n{m.text}",
        reply_markup=kb)

@dp.callback_query(F.data.startswith("reply_"))
async def admin_reply_start(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return await c.answer()
    user_id = int(c.data.split("_")[1])
    await state.update_data(reply_to=user_id)
    await state.set_state(Support.waiting_for_msg) # используем то же состояние, но с флагом
    await c.message.answer(f"Введите текст ответа для пользователя (id{user_id}):")
    await c.answer()

@dp.message(Support.waiting_for_msg)
async def handle_reply(m: Message, state: FSMContext):
    data = await state.get_data()
    reply_to = data.get("reply_to")
    
    if reply_to:
        # Это ответ админа
        await state.clear()
        await bot.send_message(reply_to, f"🛟 Ответ поддержки:\n\n{m.text}")
        await m.answer("✅ Ответ отправлен пользователю.", reply_markup=menu())
    else:
        # Это новое сообщение от юзера
        await state.clear()
        await m.answer("✅ Ваше сообщение передано оператору. Ожидайте ответа.", reply_markup=menu())
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="↩️ Ответить", callback_data=f"reply_{m.from_user.id}")
        ]])
        await bot.send_message(ADMIN_ID, 
            f"📩 Сообщение в поддержку от @{m.from_user.username} (id{m.from_user.id}):\n\n{m.text}",
            reply_markup=kb)

# ===============

@dp.callback_query(F.data == "alist")
async def alist(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer()
    if not deals: return await c.message.answer("Сделок нет")
    txt = "\n\n".join(f"#{k} {v['skin']} — {v['amount']} {v['currency']} — {v['status']}\n@{v['username']} карта: {v['card']}" for k, v in deals.items())
    await c.message.answer(txt)
    await c.answer()

async def main():
    print("Бот запущен"); await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())