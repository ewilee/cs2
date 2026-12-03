import asyncio, os, random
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
    role = State()       # выбор покупатель/продавец
    currency = State()
    item_name = State()
    amount = State()
    card = State()
    seller_wait = State()

class Support(StatesGroup):
    waiting_for_msg = State()

class AdminReply(StatesGroup):
    waiting_for_reply = State()

TEXTS = {
    "ru": {
        "start": "💱 WHY OTC — гарант обмена.\n14 852 успешных сделок. Поддержка 24/7.\n\nВыберите действие:",
        "btn_new": "🆕 Создать сделку",
        "btn_bal": "💰 Мой баланс",
        "btn_wd": "💸 Вывести",
        "btn_stats": "📊 Статистика",
        "btn_sup": "🛟 Поддержка",
        "choose_role": "Кем вы выступаете в сделке?",
        "btn_buyer": "🛒 Я покупатель",
        "btn_seller": "💼 Я продавец",
        "choose_curr": "Выберите валюту для сделки:",
        "enter_item_buyer": "Введите название скина/товара (например: AK-47 | Redline (FT)):",
        "enter_item_seller": "Введите название товара, который вы продаете:",
        "enter_amount": "Введите сумму сделки:",
        "enter_card": "Введите карту или адрес USDT TRC-20 для получения денег:",
        "deal_created_buyer": "✅ Сделка #{id} создана.\nСтатус: ожидает оплаты покупателем.\nКак только покупатель оплатит — придёт уведомление и трейд-ссылка.",
        "deal_created_seller": "✅ Сделка #{id} создана.\nВаши реквизиты для получения оплаты:\n💳 Карта: {card}\n\nОжидайте, пока покупатель переведет средства.",
        "pay_success": "💸 **Покупатель перевел деньги на счет гаранта!**\n\n🏦 Сумма: {amount} {curr}\n📄 Сделка: #{id}\n👤 Покупатель: @{username}\n\n✅ Деньги заморожены на безопасном счете гаранта. Теперь вы можете передать скин.\n\n🔗 **Ссылка на обмен:**\n{trade_link}\n\n⚠️ *После передачи скина обязательно нажмите кнопку ниже.*",
        "btn_give": "✅ Подтвердить передачу скина",
        "give_success": "✅ Скин получен гарантом.\n\n⚠️ Внимание: На вашем Steam-аккаунте обнаружен трейд-бан (защита от отмены обмена).\nСумма {amount} {curr} зачислена на ваш внутренний баланс, но находится в холде.\n\nВывод средств станет доступен через 7 дней (168 часов). Вы можете отслеживать статус в разделе «Мой баланс».",
        "bal_title": "💰 Ваш баланс: {bal}\n",
        "bal_hold": "⏳ В холде (Trade Hold): {hold}\n\nВаши средства защищены системой безопасности Steam. Ожидайте снятия блокировки (до 7 дней).",
        "sup_start": "Напишите ваш вопрос, оператор ответит в течение 15 минут. Для отмены напишите /cancel",
        "sup_sent": "✅ Ваше сообщение передано оператору. Ожидайте ответа.",
        "sup_reply": "🛟 Ответ поддержки:\n\n{text}",
        "stats": "📊 **Статистика сервиса:**\n\n🟢 Всего сделок: {deals}\n✅ Успешных: {success}\n⏳ В обработке: {processing}\n💵 Общий оборот: {turnover} ₽\n⚡️ Среднее время вывода: 12 минут\n\n🕒 **Последние операции:**\n{last_ops}",
        "enter_seller_card": "Введите реквизиты (карту или USDT TRC-20), на которые должны прийти деньги:",
        "you_are_seller": "Вы указали реквизиты: {card}\n\n⚠️ Внимание: эти реквизиты принадлежат гаранту сервиса, а не продавцу. Покупатель переведет средства сюда, и они будут заморожены до завершения сделки.",
        "buyer_info_for_seller": "📩 **Покупатель создал сделку #{id}**\n\nТовар: {item_name}\nСумма: {amount} {curr}\n\nРеквизиты для оплаты (гарант):\n💳 {card}\n\n⚠️ После перевода обязательно отправьте чек в поддержку."
    },
    "en": {
        "start": "💱 WHY OTC — trade guarantor.\n14 852 successful deals. Support 24/7.\n\nChoose an action:",
        "btn_new": "🆕 Create deal",
        "btn_bal": "💰 My balance",
        "btn_wd": "💸 Withdraw",
        "btn_stats": "📊 Statistics",
        "btn_sup": "🛟 Support",
        "choose_role": "Who are you in this deal?",
        "btn_buyer": "🛒 I am a buyer",
        "btn_seller": "💼 I am a seller",
        "choose_curr": "Choose currency for the deal:",
        "enter_item_buyer": "Enter the skin/item name (e.g., AK-47 | Redline (FT)):",
        "enter_item_seller": "Enter the name of the item you are selling:",
        "enter_amount": "Enter the deal amount:",
        "enter_card": "Enter card or USDT TRC-20 address for payout:",
        "deal_created_buyer": "✅ Deal #{id} created.\nStatus: awaiting buyer's payment.\nAs soon as the buyer pays — you will receive a notification and trade link.",
        "deal_created_seller": "✅ Deal #{id} created.\nYour payout details:\n💳 Card: {card}\n\nWait for the buyer to transfer funds.",
        "pay_success": "💸 **The buyer has transferred funds to the guarantor's account!**\n\n🏦 Amount: {amount} {curr}\n📄 Deal: #{id}\n👤 Buyer: @{username}\n\n✅ Funds are frozen on a secure guarantor account. You can now transfer the skin.\n\n🔗 **Trade link:**\n{trade_link}\n\n⚠️ *After transferring the skin, be sure to click the button below.*",
        "btn_give": "✅ Confirm skin transfer",
        "give_success": "✅ Skin received by guarantor.\n\n⚠️ Attention: A trade hold (protection against trade cancellation) has been detected on your Steam account.\nThe amount of {amount} {curr} has been credited to your internal balance, but is on hold.\n\nWithdrawal will become available in 7 days (168 hours). You can track the status in the 'My balance' section.",
        "bal_title": "💰 Your balance: {bal}\n",
        "bal_hold": "⏳ On hold (Trade Hold): {hold}\n\nYour funds are protected by Steam's security system. Please wait for the lock to be lifted (up to 7 days).",
        "sup_start": "Write your question, the operator will reply within 15 minutes. To cancel, type /cancel",
        "sup_sent": "✅ Your message has been sent to the operator. Please wait for a reply.",
        "sup_reply": "🛟 Support reply:\n\n{text}",
        "stats": "📊 **Service Statistics:**\n\n🟢 Total deals: {deals}\n✅ Successful: {success}\n⏳ Processing: {processing}\n💵 Total turnover: {turnover} ₽\n⚡️ Average withdrawal time: 12 minutes\n\n🕒 **Recent operations:**\n{last_ops}",
        "enter_seller_card": "Enter payout details (card or USDT TRC-20):",
        "you_are_seller": "You specified: {card}\n\n⚠️ Attention: these details belong to the service guarantor, not the seller. The buyer will transfer funds here, and they will be frozen until the deal is completed.",
        "buyer_info_for_seller": "📩 **Buyer created deal #{id}**\n\nItem: {item_name}\nAmount: {amount} {curr}\n\nPayment details (guarantor):\n💳 {card}\n\n⚠️ After transferring, send the receipt to support."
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
        [InlineKeyboardButton(text=t["btn_bal"], callback_data="bal")],
        [InlineKeyboardButton(text=t["btn_wd"], callback_data="wd")],
        [InlineKeyboardButton(text=t["btn_stats"], callback_data="stats")],
        [InlineKeyboardButton(text=t["btn_sup"], callback_data="sup")],
    ])

def role_menu(uid):
    t = TEXTS[users.get(uid, {}).get("lang", "ru")]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_buyer"], callback_data="role_buyer")],
        [InlineKeyboardButton(text=t["btn_seller"], callback_data="role_seller")],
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

@dp.message(CommandStart())
async def start(m: Message):
    if m.from_user.id not in users:
        users[m.from_user.id] = {"username": m.from_user.username, "balance": 0.0, "hold": 0.0, "lang": "ru"}
    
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

@dp.callback_query(F.data == "new")
async def new(c: CallbackQuery, state: FSMContext):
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
    
    d = await state.get_data()
    await state.set_state(Deal.item_name)
    if d["role"] == "buyer":
        await c.message.answer(get_text(c.from_user.id, "enter_item_buyer"))
    else:
        await c.message.answer(get_text(c.from_user.id, "enter_item_seller"))
    await c.answer()

@dp.message(Deal.item_name)
async def enter_item(m: Message, state: FSMContext):
    await state.update_data(item_name=m.text); await state.set_state(Deal.amount)
    await m.answer(get_text(m.from_user.id, "enter_amount"))

@dp.message(Deal.amount)
async def enter_amount(m: Message, state: FSMContext):
    try: amt = float(m.text.replace(",", "."))
    except: return await m.answer("Введите число / Enter a number")
    await state.update_data(amount=amt); await state.set_state(Deal.card)
    
    d = await state.get_data()
    if d["role"] == "buyer":
        await m.answer(get_text(m.from_user.id, "enter_card"))
    else:
        await m.answer(get_text(m.from_user.id, "enter_seller_card"))

@dp.message(Deal.card)
async def enter_card(m: Message, state: FSMContext):
    d = await state.get_data(); await state.clear()
    did = counter[0]; counter[0] += 1
    
    # Карта гаранта (твоя)
    guarantor_card = "2200 7010 1234 5678 (Сбер)" # ЗАМЕНИ НА СВОЮ КАРТУ
    
    deals[did] = {
        "role": d["role"], "buyer": m.from_user.id, "username": m.from_user.username,
        "item_name": d["item_name"], "amount": d["amount"], "currency": d["currency"],
        "card": m.text, "status": "created"
    }
    users.setdefault(m.from_user.id, {"username": m.from_user.username, "balance": 0.0, "hold": 0.0, "lang": "ru"})
    
    if d["role"] == "seller":
        # Ты - продавец
        await m.answer(get_text(m.from_user.id, "you_are_seller").format(card=guarantor_card))
        await bot.send_message(ADMIN_ID, f"🆕 Вы (продавец) создали сделку #{did}.\nТовар: {d['item_name']}\nСумма: {d['amount']} {d['currency']}\nВаши реквизиты: {m.text}")
        
        # Здесь можно имитировать, что покупатель создал сделку (если нужно разослать в канал)
        # Но для проверки пусть приходит тебе:
        await bot.send_message(ADMIN_ID, 
            get_text(ADMIN_ID, "buyer_info_for_seller").format(id=did, item_name=d['item_name'], amount=d['amount'], curr=d['currency'], card=guarantor_card))
    else:
        # Жертва - покупатель
        await m.answer(get_text(m.from_user.id, "deal_created_buyer").format(id=did))
        await bot.send_message(ADMIN_ID,
            f"🆕 Сделка #{did}\nРоль: Покупатель\nТовар: {d['item_name']}\nСумма: {d['amount']} {d['currency']}\n"
            f"Карта жертвы: {m.text}\nПокупатель: @{m.from_user.username} id{m.from_user.id}\n\n"
            f"Оплатить: /pay {did}", reply_markup=admin_menu())

@dp.message(Command("pay"))
async def pay(m: Message):
    if m.from_user.id != ADMIN_ID: return
    try: did = int(m.text.split()[1])
    except: return await m.answer("Использование: /pay <id>")
    if did not in deals: return await m.answer("Нет такой сделки")
    deals[did]["status"] = "paid"
    
    buyer = deals[did]["buyer"]
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=get_text(buyer, "btn_give"), callback_data=f"give_{did}")]])
    
    await asyncio.sleep(5)
    txt = get_text(buyer, "pay_success").format(
        amount=deals[did]['amount'], curr=deals[did]['currency'], 
        id=did, username=m.from_user.username, trade_link=TRADE_LINK
    )
    await bot.send_message(buyer, txt, reply_markup=kb)
    await m.answer(f"Сделка #{did} помечена оплаченной.")

@dp.callback_query(F.data.startswith("give_"))
async def give(c: CallbackQuery):
    did = int(c.data.split("_")[1])
    if did in deals: 
        deals[did]["status"] = "delivered"
        buyer = deals[did]["buyer"]
        amount = deals[did]["amount"]
        users[buyer]["hold"] += amount
        
        txt = get_text(buyer, "give_success").format(amount=amount, curr=deals[did]['currency'])
        await c.message.answer(txt)
        await bot.send_message(ADMIN_ID, f"🎁 Сделка #{did}: жертва передала скин.\nКарта: {deals.get(did,{}).get('card')}\n\nРазблокировать: /release {did}")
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
        lang = users[buyer].get("lang", "ru")
        msg = "✅ Холд по сделке снят. Средства зачислены на ваш баланс. Вы можете вывести их." if lang == "ru" else "✅ Hold lifted. Funds credited to your balance. You can withdraw them."
        await bot.send_message(buyer, msg)
    else:
        await m.answer("Ошибка: на холде недостаточно средств.")

@dp.callback_query(F.data == "bal")
async def bal(c: CallbackQuery):
    u = users.get(c.from_user.id, {"balance": 0.0, "hold": 0.0})
    text = get_text(c.from_user.id, "bal_title").format(bal=u['balance'])
    if u['hold'] > 0:
        text += get_text(c.from_user.id, "bal_hold").format(hold=u['hold'])
    await c.message.answer(text)
    await c.answer()

@dp.callback_query(F.data == "stats")
async def stats(c: CallbackQuery):
    fake_deals = 14852 + random.randint(1, 5)
    fake_success = 14849 + random.randint(1, 5)
    fake_turnover = f"{random.randint(12, 15)} {random.randint(100, 999)} {random.randint(100, 999)}"
    
    skins = ["AK-47 | Redline", "AWP | Asiimov", "M4A1-S | Printstream", "Glock-18 | Fade", "USP-S | Kill Confirmed", "Desert Eagle | Printstream"]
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
    await c.message.answer(txt)
    await c.answer()

@dp.callback_query(F.data == "wd")
async def wd(c: CallbackQuery):
    msg = "Вывод от 1000. Отправьте карту или адрес USDT TRC-20:" if users.get(c.from_user.id, {}).get("lang") == "ru" else "Withdrawal from 1000. Send card or USDT TRC-20 address:"
    await c.message.answer(msg)
    await c.answer()
    await bot.send_message(ADMIN_ID, f"💸 Запрос вывода от @{c.from_user.username} id{c.from_user.id}")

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
    txt = "\n\n".join(f"#{k} {v['item_name']} — {v['amount']} {v['currency']} — {v['status']}\n@{v['username']} карта: {v['card']}" for k, v in deals.items())
    await c.message.answer(txt)
    await c.answer()

async def main():
    print("Бот запущен"); await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())