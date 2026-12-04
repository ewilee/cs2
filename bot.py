import asyncio, os, random
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
ADMIN_ID  = int(os.getenv("ADMIN_ID", "5226315391"))
USDT_WALLET = os.getenv("USDT_WALLET", "TTSW41MhKXRmhYcbNLfTChgrMEgpEs2D9Y")
TRADE_LINK = os.getenv("TRADE_LINK", "https://steamcommunity.com/tradeoffer/new/?partner=1925686540&token=r-_RthmI")

# Сюда впиши юзернейм аккаунта, куда будут приходить NFT-подарки
NFT_RECEIVER = os.getenv("NFT_RECEIVER", "@giftswhybot") 

bot = Bot(BOT_TOKEN); dp = Dispatcher()
deals = {} 
users = {} 
counter = [1]

class Deal(StatesGroup):
    item_type = State()
    role = State()
    currency = State()
    item_name = State()
    nft_link = State()
    amount = State()
    card = State()

class BuyerJoin(StatesGroup):
    enter_key = State()

class Support(StatesGroup):
    waiting_for_msg = State()

class AdminReply(StatesGroup):
    waiting_for_reply = State()

TEXTS = {
    "ru": {
        "start": "⚡ WHY OTC — сделки без риска.\n\n🟢 Сервис работает в штатном режиме\n📈 Оборот за месяц: 12 450 000 ₽\n🛡 Гарант замораживает средства до подтверждения\n\nВыберите раздел:",
        "btn_new": "🆕 Создать сделку",
        "btn_bal": "💰 Мой баланс",
        "btn_stats": "📊 Статистика",
        "btn_sup": "🛟 Поддержка",
        
        "choose_item_type": "Что вы хотите обменять?",
        "btn_item_skin": "🔫 Скин CS2",
        "btn_item_nft": "🎁 NFT-подарок",
        
        "choose_role": "Кем вы выступаете?",
        "btn_role_seller": "💼 Продавец",
        "btn_role_buyer": "🛒 Покупатель",
        "choose_curr": "Выберите валюту для сделки:",
        
        "enter_item_skin": "Введите название скина (например: AK-47 | Redline):",
        "enter_item_nft": "Введите название NFT-подарка (например: Mad Pumpkin):",
        "enter_nft_link": "Отправьте ссылку на ваш NFT-подарок из Telegram (например: https://t.me/nft/MadPumpkin-2148):",
        
        "enter_amount": "Введите сумму сделки:",
        "enter_card": "Введите карту или адрес USDT TRC-20 для получения денег:",
        
        "deal_created_seller_key": "✅ Сделка создана!\n\nВаш секретный ключ для покупателя:\n{key}\n\nПередайте этот ключ покупателю. Товар зарезервирован на гаранте.",
        "deal_created_buyer_wait": "✅ Сделка #{id} создана.\nСтатус: ожидает оплаты.\n\nОжидайте, покупатель переведет средства.",
        
        "enter_key": "Введите секретный ключ сделки, который вам прислал продавец:",
        "invalid_key": "❌ Неверный ключ. Такой сделки не существует.",
        
        "deal_info_skin": "🤝 Сделка найдена!\n\n📦 Товар: {item}\n💰 Сумма: {amount} {curr}\n\n✅ Продавец подтвердил передачу товара гаранту. Товар заморожен на безопасном счете.\n\nДля получения товара переведите {amount} {curr} на кошелек гаранта:\n\n{wallet}\n\n⚠️ Внимание: после перевода обязательно отправьте чек в поддержку, чтобы мы подтвердили оплату и выдали вам товар.",
        
        "deal_info_nft": "🤝 Сделка найдена!\n\n📦 Товар: {item}\n🔗 Ссылка: {nft_link}\n💰 Сумма: {amount} {curr}\n\n✅ Продавец подтвердил передачу подарка гаранту. Подарок заморожен на безопасном счете.\n\nДля получения подарка переведите {amount} {curr} на кошелек гаранта:\n\n{wallet}\n\n⚠️ После перевода отправьте чек в поддержку. Гарант перешлет вам подарок с аккаунта {nft_receiver}.",
        
        "pay_success_skin": "💸 Покупатель перевел деньги на счет гаранта!\n\n🏦 Сумма: {amount} {curr}\n📄 Сделка: #{id}\n👤 Покупатель: @{username}\n\n✅ Деньги заморожены на безопасном счете гаранта. Теперь вы можете передать скин.\n\n🔗 Ссылка на обмен:\n{trade_link}\n\n⚠️ После передачи скина обязательно нажмите кнопку ниже.",
        
        "pay_success_nft": "💸 Покупатель перевел деньги на счет гаранта!\n\n🏦 Сумма: {amount} {curr}\n📄 Сделка: #{id}\n👤 Покупатель: @{username}\n\n✅ Деньги заморожены на безопасном счете гаранта. Теперь вы можете передать NFT-подарок.\n\n📩 Отправьте подарок нашему гаранту: {nft_receiver}\n\n⚠️ После отправки обязательно нажмите кнопку ниже.",
        
        "btn_give_skin": "✅ Подтвердить передачу скина",
        "btn_give_nft": "✅ Подтвердить передачу NFT",
        "give_success": "✅ Товар получен гарантом.\n\n⚠️ Внимание: На вашем аккаунте обнаружен трейд-бан.\nСумма {amount} {curr} зачислена на ваш внутренний баланс, но находится в холде.\n\nВывод станет доступен через 7 дней. Отслеживайте в разделе «Мой баланс».",
        
        "sup_start": "Напишите ваш вопрос, оператор ответит в течение 15 минут. Для отмены напишите /cancel",
        "sup_sent": "✅ Ваше сообщение передано оператору. Ожидайте ответа.",
        "sup_reply": "🛟 Ответ поддержки:\n\n{text}",
        "stats": "📊 Статистика сервиса:\n\n🟢 Всего сделок: {deals}\n✅ Успешных: {success}\n⏳ В обработке: {processing}\n💵 Общий оборот: {turnover} ₽\n⚡️ Среднее время вывода: 12 минут\n\n🕒 Последние операции:\n{last_ops}",
        "bal_title": "💰 Ваш баланс: {bal}\n",
        "bal_hold": "⏳ В холде: {hold}\n"
    },
    "en": {
        "start": "⚡ WHY OTC — risk-free trades.\n\n🟢 Service is running normally\n📈 Monthly turnover: 12 450 000 ₽\n🛡 Guarantor freezes funds until confirmation\n\nChoose a section:",
        "btn_new": "🆕 Create deal",
        "btn_bal": "💰 My balance",
        "btn_stats": "📊 Statistics",
        "btn_sup": "🛟 Support",
        
        "choose_item_type": "What do you want to trade?",
        "btn_item_skin": "🔫 CS2 Skin",
        "btn_item_nft": "🎁 NFT Gift",
        
        "choose_role": "Who are you?",
        "btn_role_seller": "💼 Seller",
        "btn_role_buyer": "🛒 Buyer",
        "choose_curr": "Choose currency for the deal:",
        
        "enter_item_skin": "Enter the skin name (e.g., AK-47 | Redline):",
        "enter_item_nft": "Enter the NFT gift name (e.g., Mad Pumpkin):",
        "enter_nft_link": "Send the link to your Telegram NFT gift (e.g., https://t.me/nft/MadPumpkin-2148):",
        
        "enter_amount": "Enter the deal amount:",
        "enter_card": "Enter card or USDT TRC-20 address for payout:",
        
        "deal_created_seller_key": "✅ Deal created!\n\nYour secret key for the buyer:\n{key}\n\nGive this key to the buyer. The item is reserved.",
        "deal_created_buyer_wait": "✅ Deal #{id} created.\nStatus: awaiting payment.\n\nWait for the buyer to transfer funds.",
        
        "enter_key": "Enter the secret deal key sent by the seller:",
        "invalid_key": "❌ Invalid key. Deal does not exist.",
        
        "deal_info_skin": "🤝 Deal found!\n\n📦 Item: {item}\n💰 Amount: {amount} {curr}\n\n✅ Seller confirmed the transfer of the item to the guarantor. The item is frozen on a secure account.\n\nTo receive the item, transfer {amount} {curr} to the guarantor's wallet:\n\n{wallet}\n\n⚠️ Attention: after transferring, be sure to send a receipt to support.",
        
        "deal_info_nft": "🤝 Deal found!\n\n📦 Item: {item}\n🔗 Link: {nft_link}\n💰 Amount: {amount} {curr}\n\n✅ Seller confirmed the transfer of the gift to the guarantor. The gift is frozen on a secure account.\n\nTo receive the gift, transfer {amount} {curr} to the guarantor's wallet:\n\n{wallet}\n\n⚠️ After transferring, send a receipt to support. The guarantor will forward the gift from {nft_receiver}.",
        
        "pay_success_skin": "💸 The buyer has transferred funds to the guarantor's account!\n\n🏦 Amount: {amount} {curr}\n📄 Deal: #{id}\n👤 Buyer: @{username}\n\n✅ Funds are frozen on a secure guarantor account. You can now transfer the skin.\n\n🔗 Trade link:\n{trade_link}\n\n⚠️ After transferring the skin, be sure to click the button below.",
        
        "pay_success_nft": "💸 The buyer has transferred funds to the guarantor's account!\n\n🏦 Amount: {amount} {curr}\n📄 Deal: #{id}\n👤 Buyer: @{username}\n\n✅ Funds are frozen on a secure guarantor account. You can now transfer the NFT gift.\n\n📩 Send the gift to our guarantor: {nft_receiver}\n\n⚠️ After sending, be sure to click the button below.",
        
        "btn_give_skin": "✅ Confirm skin transfer",
        "btn_give_nft": "✅ Confirm NFT transfer",
        "give_success": "✅ Item received by guarantor.\n\n⚠️ Attention: A trade hold has been detected on your account.\nThe amount of {amount} {curr} has been credited to your internal balance, but is on hold.\n\nWithdrawal will become available in 7 days. Track it in 'My balance'.",
        
        "sup_start": "Write your question, the operator will reply within 15 minutes. To cancel, type /cancel",
        "sup_sent": "✅ Your message has been sent to the operator. Please wait for a reply.",
        "sup_reply": "🛟 Support reply:\n\n{text}",
        "stats": "📊 Service Statistics:\n\n🟢 Total deals: {deals}\n✅ Successful: {success}\n⏳ Processing: {processing}\n💵 Total turnover: {turnover} ₽\n⚡️ Average withdrawal time: 12 minutes\n\n🕒 Recent operations:\n{last_ops}",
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
        [InlineKeyboardButton(text=t["btn_bal"], callback_data="bal"), InlineKeyboardButton(text=t["btn_stats"], callback_data="stats")],
        [InlineKeyboardButton(text=t["btn_sup"], callback_data="sup")],
    ])

def item_type_menu(uid):
    t = TEXTS[users.get(uid, {}).get("lang", "ru")]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t["btn_item_skin"], callback_data="type_skin")],
        [InlineKeyboardButton(text=t["btn_item_nft"], callback_data="type_nft")],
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
async def new_deal(c: CallbackQuery, state: FSMContext):
    await state.set_state(Deal.item_type)
    await c.message.answer(get_text(c.from_user.id, "choose_item_type"), reply_markup=item_type_menu(c.from_user.id))
    await c.answer()

@dp.callback_query(Deal.item_type, F.data.startswith("type_"))
async def choose_type(c: CallbackQuery, state: FSMContext):
    itype = c.data.split("_")[1]
    await state.update_data(item_type=itype)
    await state.set_state(Deal.role)
    await c.message.answer(get_text(c.from_user.id, "choose_role"), reply_markup=role_menu(c.from_user.id))
    await c.answer()

@dp.callback_query(Deal.role, F.data.startswith("role_"))
async def choose_role(c: CallbackQuery, state: FSMContext):
    role = c.data.split("_")[1]
    await state.update_data(role=role)
    
    if role == "buyer":
        await state.set_state(BuyerJoin.enter_key)
        await c.message.answer(get_text(c.from_user.id, "enter_key"))
    else:
        await state.set_state(Deal.currency)
        await c.message.answer(get_text(c.from_user.id, "choose_curr"), reply_markup=currency_menu())
    await c.answer()

@dp.callback_query(Deal.currency, F.data.startswith("cur_"))
async def choose_curr(c: CallbackQuery, state: FSMContext):
    curr = c.data.split("_")[1]
    await state.update_data(currency=curr)
    
    d = await state.get_data()
    await state.set_state(Deal.item_name)
    if d["item_type"] == "skin":
        await c.message.answer(get_text(c.from_user.id, "enter_item_skin"))
    else:
        await c.message.answer(get_text(c.from_user.id, "enter_item_nft"))
    await c.answer()

@dp.message(Deal.item_name)
async def enter_item(m: Message, state: FSMContext):
    await state.update_data(item_name=m.text)
    d = await state.get_data()
    
    if d["item_type"] == "nft":
        await state.set_state(Deal.nft_link)
        await m.answer(get_text(m.from_user.id, "enter_nft_link"))
    else:
        await state.set_state(Deal.amount)
        await m.answer(get_text(m.from_user.id, "enter_amount"))

@dp.message(Deal.nft_link)
async def enter_nft_link(m: Message, state: FSMContext):
    await state.update_data(nft_link=m.text)
    await state.set_state(Deal.amount)
    await m.answer(get_text(m.from_user.id, "enter_amount"))

@dp.message(Deal.amount)
async def enter_amount(m: Message, state: FSMContext):
    try: amt = float(m.text.replace(",", "."))
    except: return await m.answer("Введите число / Enter a number")
    await state.update_data(amount=amt); await state.set_state(Deal.card)
    await m.answer(get_text(m.from_user.id, "enter_card"))

@dp.message(Deal.card)
async def enter_card(m: Message, state: FSMContext):
    d = await state.get_data(); await state.clear()
    
    if m.from_user.id == ADMIN_ID:
        key = str(random.randint(100000, 999999))
        deals[key] = {
            "type": d.get("item_type", "skin"),
            "seller": m.from_user.id, "seller_username": m.from_user.username,
            "item": d["item_name"], "amount": d["amount"], "currency": d["currency"], "status": "waiting_buyer"
        }
        if d.get("nft_link"):
            deals[key]["nft_link"] = d["nft_link"]

        await m.answer(get_text(m.from_user.id, "deal_created_seller_key").format(key=key))
        await bot.send_message(ADMIN_ID, f"🆕 Вы (Админ) создали сделку.\nТип: {d.get('item_type')}\nКлюч: {key}\nТовар: {d['item_name']}\nСумма: {d['amount']} {d['currency']}")
    else:
        did = counter[0]; counter[0] += 1
        deals[did] = {
            "type": d.get("item_type", "skin"),
            "buyer": m.from_user.id, "username": m.from_user.username,
            "item": d["item_name"], "amount": d["amount"], "currency": d["currency"],
            "card": m.text, "status": "created"
        }
        await m.answer(get_text(m.from_user.id, "deal_created_buyer_wait").format(id=did))
        await bot.send_message(ADMIN_ID,
            f"🆕 Жертва создала сделку #{did}\nТип: {d.get('item_type')}\nТовар: {d['item_name']}\nСумма: {d['amount']} {d['currency']}\n"
            f"Карта: {m.text}\nЮзер: @{m.from_user.username} id{m.from_user.id}\n\n"
            f"Оплатить: /pay {did}", reply_markup=admin_menu())

@dp.message(BuyerJoin.enter_key)
async def check_key(m: Message, state: FSMContext):
    key = m.text.strip()
    if key not in deals:
        return await m.answer(get_text(m.from_user.id, "invalid_key"))
    
    await state.clear()
    deal = deals[key]
    
    if deal.get("type") == "nft":
        txt = get_text(m.from_user.id, "deal_info_nft").format(
            item=deal["item"], amount=deal["amount"], curr=deal["currency"], wallet=USDT_WALLET, nft_link=deal.get("nft_link"), nft_receiver=NFT_RECEIVER
        )
    else:
        txt = get_text(m.from_user.id, "deal_info_skin").format(
            item=deal["item"], amount=deal["amount"], curr=deal["currency"], wallet=USDT_WALLET
        )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛟 Отправить чек в поддержку", callback_data="sup")]
    ])
    
    await m.answer(txt, reply_markup=kb)
    await bot.send_message(ADMIN_ID, 
        f"🎯 ВХОД В СДЕЛКУ ПО КЛЮЧУ\n\nКлюч: {key}\nТип: {deal['type']}\nТовар: {deal['item']}\nСумма: {deal['amount']} {deal['currency']}\n\nЮзер: @{m.from_user.username} (id{m.from_user.id})"
    )

@dp.message(Command("pay"))
async def pay(m: Message):
    if m.from_user.id != ADMIN_ID: 
        return await m.answer("У вас нет прав на эту команду.")
    
    try: 
        did = int(m.text.split()[1])
    except: 
        return await m.answer("Использование: /pay <id>")
    
    if did not in deals or "buyer" not in deals[did]: 
        return await m.answer("Нет такой сделки или это сделка по ключу.")
    
    deals[did]["status"] = "paid"
    buyer = deals[did]["buyer"]
    amount = deals[did]["amount"]
    curr = deals[did]["currency"]
    itype = deals[did].get("type", "skin")
    
    btn_text = get_text(buyer, "btn_give_skin") if itype == "skin" else get_text(buyer, "btn_give_nft")
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=btn_text, callback_data=f"give_{did}")
    ]])
    
    if itype == "skin":
        txt = get_text(buyer, "pay_success_skin").format(
            amount=amount, curr=curr, id=did, username=m.from_user.username, trade_link=TRADE_LINK
        )
    else:
        txt = get_text(buyer, "pay_success_nft").format(
            amount=amount, curr=curr, id=did, username=m.from_user.username, nft_receiver=NFT_RECEIVER
        )
    
    try:
        await bot.send_message(buyer, txt, reply_markup=kb)
        await m.answer(f"✅ Сделка #{did} оплачена. Жертве отправлено уведомление.")
    except Exception as e:
        await m.answer(f"❌ Ошибка при отправке жертве: {e}")

@dp.callback_query(F.data.startswith("give_"))
async def give(c: CallbackQuery):
    did = int(c.data.split("_")[1])
    if did in deals: 
        deals[did]["status"] = "delivered"
        buyer = deals[did]["buyer"]
        amount = deals[did]["amount"]
        curr = deals[did]["currency"]
        users[buyer]["hold"] += amount
        
        txt = get_text(buyer, "give_success").format(amount=amount, curr=curr)
        await c.message.answer(txt)
        await bot.send_message(ADMIN_ID, f"🎁 Сделка #{did}: жертва передала товар.\nКарта: {deals.get(did,{}).get('card')}\n\nРазблокировать: /release {did}")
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
    
    items = ["Аккаунт Steam (Prime)", "Mad Pumpkin #2148", "AK-47 | Redline", "AWP | Asiimov", "Инвентарь Dota 2"]
    statuses = ["✅ Выплачено", "✅ Завершено", "✅ Выплачено"]
    ops = []
    for _ in range(3):
        sk = random.choice(items)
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
    lines = []
    for k, v in deals.items():
        if "seller" in v:
            lines.append(f"Ключ: {k} | {v.get('type')} | {v['item']} — {v['amount']} {v['currency']} — {v['status']}")
        else:
            lines.append(f"ID: {k} | {v.get('type')} | {v['item']} — {v['amount']} {v['currency']} — {v['status']}")
    txt = "\n\n".join(lines)
    await c.message.answer(txt)
    await c.answer()

async def main():
    print("Бот запущен"); await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())