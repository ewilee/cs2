import asyncio, os, random
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
ADMIN_ID  = int(os.getenv("ADMIN_ID", "5226315391"))
USDT_WALLET = os.getenv("USDT_WALLET", "TTSW41MhKXRmhYcbNLfTChgrMEgpEs2D9Y")

bot = Bot(BOT_TOKEN); dp = Dispatcher()
deals = {} 
users = {} 

# Состояния для создания сделки (Продавец)
class Deal(StatesGroup):
    role = State()
    currency = State()
    item_name = State()
    amount = State()

# Состояния для покупателя
class BuyerJoin(StatesGroup):
    enter_key = State()

# Поддержка
class Support(StatesGroup):
    waiting_for_msg = State()

class AdminReply(StatesGroup):
    waiting_for_reply = State()

TEXTS = {
    "ru": {
        "start": "💱 WHY OTC — гарант обмена.\n14 852 успешных сделок. Поддержка 24/7.\n\nВыберите действие:",
        "btn_new": "🆕 Создать сделку",
        "btn_buy": "🛒 Я покупатель (Ввести ключ)",
        "btn_bal": "💰 Мой баланс",
        "btn_stats": "📊 Статистика",
        "btn_sup": "🛟 Поддержка",
        "choose_role": "Кем вы выступаете?",
        "btn_role_seller": "💼 Продавец",
        "btn_role_buyer": "🛒 Покупатель",
        "choose_curr": "Выберите валюту для сделки:",
        "enter_item": "Введите название товара/аккаунта, который вы продаете:",
        "enter_amount": "Введите сумму сделки:",
        "deal_created": "✅ Сделка создана!\n\nВаш секретный ключ для покупателя:\n`{key}`\n\nПередайте этот ключ покупателю. Товар зарезервирован на гаранте.",
        "enter_key": "Введите секретный ключ сделки, который вам прислал продавец:",
        "invalid_key": "❌ Неверный ключ. Такой сделки не существует.",
        "deal_info": "🤝 **Сделка найдена!**\n\n📦 Товар: {item}\n💰 Сумма: {amount} {curr}\n\n✅ Продавец подтвердил передачу товара гаранту. Товар заморожен на безопасном счете.\n\nДля получения товара переведите {amount} {curr} на кошелек гаранта:\n\n`{wallet}`\n\n⚠️ *Внимание: после перевода обязательно отправьте чек в поддержку, чтобы мы подтвердили оплату и выдали вам товар.*",
        "sup_start": "Напишите ваш вопрос, оператор ответит в течение 15 минут. Для отмены напишите /cancel",
        "sup_sent": "✅ Ваше сообщение передано оператору. Ожидайте ответа.",
        "sup_reply": "🛟 Ответ поддержки:\n\n{text}",
        "stats": "📊 **Статистика сервиса:**\n\n🟢 Всего сделок: {deals}\n✅ Успешных: {success}\n⏳ В обработке: {processing}\n💵 Общий оборот: {turnover} ₽\n⚡️ Среднее время вывода: 12 минут\n\n🕒 **Последние операции:**\n{last_ops}",
        "bal_title": "💰 Ваш баланс: {bal}\n",
        "bal_hold": "⏳ В холде: {hold}\n"
    },
    "en": {
        "start": "💱 WHY OTC — trade guarantor.\n14 852 successful deals. Support 24/7.\n\nChoose an action:",
        "btn_new": "🆕 Create deal",
        "btn_buy": "🛒 I am a buyer (Enter key)",
        "btn_bal": "💰 My balance",
        "btn_stats": "📊 Statistics",
        "btn_sup": "🛟 Support",
        "choose_role": "Who are you?",
        "btn_role_seller": "💼 Seller",
        "btn_role_buyer": "🛒 Buyer",
        "choose_curr": "Choose currency for the deal:",
        "enter_item": "Enter the name of the item you are selling:",
        "enter_amount": "Enter the deal amount:",
        "deal_created": "✅ Deal created!\n\nYour secret key for the buyer:\n`{key}`\n\nGive this key to the buyer. The item is reserved.",
        "enter_key": "Enter the secret deal key sent by the seller:",
        "invalid_key": "❌ Invalid key. Deal does not exist.",
        "deal_info": "🤝 **Deal found!**\n\n📦 Item: {item}\n💰 Amount: {amount} {curr}\n\n✅ Seller confirmed the transfer of the item to the guarantor. The item is frozen on a secure account.\n\nTo receive the item, transfer {amount} {curr} to the guarantor's wallet:\n\n`{wallet}`\n\n⚠️ *Attention: after transferring, be sure to send a receipt to support.*",
        "sup_start": "Write your question, the operator will reply within 15 minutes. To cancel, type /cancel",
        "sup_sent": "✅ Your message has been sent to the operator. Please wait for a reply.",
        "sup_reply": "🛟 Support reply:\n\n{text}",
        "stats": "📊 **Service Statistics:**\n\n🟢 Total deals: {deals}\n✅ Successful: {success}\n⏳ Processing: {processing}\n💵 Total turnover: {turnover} ₽\n⚡️ Average withdrawal time: 12 minutes\n\n🕒 **Recent operations:**\n{last_ops}",
        "bal_title": "💰 Your balance: {bal}\n",
        "bal_hold": "⏳ On hold: {hold}\n"
    }
}

def get_text(uid, key):
    lang = users.get(uid, {}).get("lang", "ru")
    return TEXTS[lang].get(key, TEXTS["ru"].get(key, ""))

def menu(uid):
    lang = users.get(uid, {}).get("lang", "ru")
    t = TEXTS[lang]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_new"], callback_data="new")],
        [InlineKeyboardButton(text=t["btn_buy"], callback_data="new_buy")],
        [InlineKeyboardButton(text=t["btn_bal"], callback_data="bal"), InlineKeyboardButton(text=t["btn_stats"], callback_data="stats")],
        [InlineKeyboardButton(text=t["btn_sup"], callback_data="sup")],
    ])

def role_menu(uid):
    t = TEXTS[users.get(uid, {}).get("lang", "ru")]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_role_seller"], callback_data="role_seller")],
        [InlineKeyboardButton(text=t["btn_role_buyer"], callback_data="role_buyer")],
    ])

def currency_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Рубли (₽)", callback_data="cur_₽")],
        [InlineKeyboardButton(text="🇺🇸 Доллары ($)", callback_data="cur_$")],
        [InlineKeyboardButton(text="🪙 USDT", callback_data="cur_USDT")],
    ])

def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Сделки", callback_data="alist")],
    ])

# --- СТАРТ И ЯЗЫК ---
@dp.message(CommandStart())
async def start(m: Message):
    if m.from_user.id not in users:
        users[m.from_user.id] = {"username": m.from_user.username, "balance": 0.0, "lang": "ru"}
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")],
    ])
    await m.answer("Выберите язык / Choose language:", reply_markup=kb)

@dp.callback_query(F.data.startswith("lang_"))
async def set_lang(c: CallbackQuery):
    lang = c.data.split("_")[1]
    users[c.from_user.id]["lang"] = lang
    await c.message.delete()
    await c.message.answer(get_text(c.from_user.id, "start"), reply_markup=menu(c.from_user.id))
    await c.answer()

# --- СОЗДАНИЕ СДЕЛКИ (РОЛЬ) ---
@dp.callback_query(F.data == "new")
async def new_deal(c: CallbackQuery, state: FSMContext):
    await state.set_state(Deal.role)
    await c.message.answer(get_text(c.from_user.id, "choose_role"), reply_markup=role_menu(c.from_user.id))
    await c.answer()

@dp.callback_query(Deal.role, F.data.startswith("role_"))
async def choose_role(c: CallbackQuery, state: FSMContext):
    role = c.data.split("_")[1]
    await state.update_data(role=role)
    await state.set_state(Deal.currency)
    await c.message.answer(get_text(c.from_user.id, "choose_curr"), reply_markup=currency_menu())
    await c.answer()

@dp.callback_query(Deal.currency, F.data.startswith("cur_"))
async def choose_curr(c: CallbackQuery, state: FSMContext):
    curr = c.data.split("_")[1]
    await state.update_data(currency=curr)
    await state.set_state(Deal.item_name)
    await c.message.answer(get_text(c.from_user.id, "enter_item"))
    await c.answer()

@dp.message(Deal.item_name)
async def enter_item(m: Message, state: FSMContext):
    await state.update_data(item_name=m.text); await state.set_state(Deal.amount)
    await m.answer(get_text(m.from_user.id, "enter_amount"))

@dp.message(Deal.amount)
async def enter_amount(m: Message, state: FSMContext):
    try: amt = float(m.text.replace(",", "."))
    except: return await m.answer("Введите число / Enter a number")
    d = await state.get_data(); await state.clear()
    
    key = str(random.randint(100000, 999999))
    deals[key] = {
        "seller": m.from_user.id, "seller_username": m.from_user.username,
        "item": d["item_name"], "amount": amt, "currency": d["currency"], "status": "waiting_buyer"
    }
    
    await m.answer(get_text(m.from_user.id, "deal_created").format(key=key), parse_mode="Markdown")
    await bot.send_message(ADMIN_ID, f"🆕 Вы создали сделку.\nКлюч: `{key}`\nТовар: {d['item_name']}\nСумма: {amt} {d['currency']}", parse_mode="Markdown")

# --- ВХОД В СДЕЛКУ (ПОКУПАТЕЛЬ) ---
@dp.callback_query(F.data == "new_buy")
async def new_buy(c: CallbackQuery, state: FSMContext):
    await state.set_state(BuyerJoin.enter_key)
    await c.message.answer(get_text(c.from_user.id, "enter_key"))
    await c.answer()

@dp.message(BuyerJoin.enter_key)
async def check_key(m: Message, state: FSMContext):
    key = m.text.strip()
    if key not in deals:
        return await m.answer(get_text(m.from_user.id, "invalid_key"))
    
    await state.clear()
    deal = deals[key]
    
    txt = get_text(m.from_user.id, "deal_info").format(
        item=deal["item"], amount=deal["amount"], curr=deal["currency"], wallet=USDT_WALLET
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛟 Отправить чек в поддержку", callback_data="sup")]
    ])
    
    await m.answer(txt, reply_markup=kb, parse_mode="Markdown")
    await bot.send_message(ADMIN_ID, 
        f"🎯 **ЖЕРТВА ВОШЛА В СДЕЛКУ!**\n\nКлюч: `{key}`\nТовар: {deal['item']}\nСумма: {deal['amount']} {deal['currency']}\n\nЖертва: @{m.from_user.username} (id{m.from_user.id})", 
        parse_mode="Markdown"
    )

# --- ОСТАЛЬНОЕ ---
@dp.callback_query(F.data == "bal")
async def bal(c: CallbackQuery):
    u = users.get(c.from_user.id, {"balance": 0.0})
    await c.message.answer(get_text(c.from_user.id, "bal_title").format(bal=u['balance']))
    await c.answer()

@dp.callback_query(F.data == "stats")
async def stats(c: CallbackQuery):
    fake_deals = 14852 + random.randint(1, 5)
    fake_success = 14849 + random.randint(1, 5)
    fake_turnover = f"{random.randint(12, 15)} {random.randint(100, 999)} {random.randint(100, 999)}"
    
    skins = ["Аккаунт Steam (Prime)", "Аккаунт Faceit Lvl 10", "AK-47 | Redline", "AWP | Asiimov", "Инвентарь Dota 2"]
    statuses = ["✅ Выплачено", "✅ Завершено", "✅ Выплачено"]
    ops = []
    for _ in range(3):
        sk = random.choice(skins)
        st = random.choice(statuses)
        amt = random.randint(1500, 9500)
        ops.append(f"{st} | {sk} ({amt} ₽)")
    
    last_ops = "\n".join(ops)
    
    txt = get_text(c.from_user.id, "stats").format(
        deals=fake_deals, success=fake_success, processing=random.randint(2, 6), 
        turnover=fake_turnover, last_ops=last_ops
    )
    await c.message.answer(txt, parse_mode="Markdown")
    await c.answer()

@dp.callback_query(F.data == "sup")
async def sup_start(c: CallbackQuery, state: FSMContext):
    await state.set_state(Support.waiting_for_msg)
    await c.message.answer(get_text(c.from_user.id, "sup_start"))
    await c.answer()

@dp.message(Command("cancel"), Support.waiting_for_msg)
async def sup_cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Отменено / Cancelled", reply_markup=menu(m.from_user.id))

@dp.callback_query(F.data.startswith("reply_"))
async def admin_reply_start(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return await c.answer()
    user_id = int(c.data.split("_")[1])
    await state.update_data(reply_to=user_id)
    await state.set_state(AdminReply.waiting_for_reply)
    await c.message.answer(f"Введите текст ответа для пользователя (id{user_id}):")
    await c.answer()

@dp.message(Support.waiting_for_msg)
async def handle_support_msg(m: Message, state: FSMContext):
    await state.clear()
    await m.answer(get_text(m.from_user.id, "sup_sent"), reply_markup=menu(m.from_user.id))
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="↩️ Ответить", callback_data=f"reply_{m.from_user.id}")
    ]])
    await bot.send_message(ADMIN_ID, 
        f"📩 Сообщение в поддержку от @{m.from_user.username} (id{m.from_user.id}):\n\n{m.text}",
        reply_markup=kb)

@dp.message(AdminReply.waiting_for_reply)
async def handle_admin_reply(m: Message, state: FSMContext):
    data = await state.get_data()
    reply_to = data.get("reply_to")
    await state.clear()
    
    lang = users.get(reply_to, {}).get("lang", "ru")
    txt = get_text(reply_to, "sup_reply").format(text=m.text)
    await bot.send_message(reply_to, txt)
    await m.answer("✅ Ответ отправлен.", reply_markup=menu(m.from_user.id))

@dp.callback_query(F.data == "alist")
async def alist(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer()
    if not deals: return await c.message.answer("Сделок нет")
    txt = "\n\n".join(f"Ключ: `{k}` | {v['item']} — {v['amount']} {v['currency']} — {v['status']}" for k, v in deals.items())
    await c.message.answer(txt, parse_mode="Markdown")
    await c.answer()

async def main():
    print("Бот запущен"); await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())