import logging, json, os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from datetime import datetime

# ------------------------------
TOKEN = "8431487779:AAF0KFiZjxMiCwveBnXDGuVCeaESUntog0k"
ADMIN_ID = 7316706820  # معرفك
BOT_FOLDER = "bot_files"
SCREEN_FOLDER = os.path.join(BOT_FOLDER, "screenshots")
ORDERS_FILE = os.path.join(BOT_FOLDER, "orders.json")

logging.basicConfig(level=logging.INFO)

# ------------------------------
if not os.path.exists(BOT_FOLDER):
    os.makedirs(BOT_FOLDER)
if not os.path.exists(SCREEN_FOLDER):
    os.makedirs(SCREEN_FOLDER)

offers = [
    ("130 كوينز", "90 💸"),
    ("300 كوينز", "180 💸"),
    ("550 كوينز", "270 💸"),
    ("750 كوينز", "370 💸"),
    ("1040 كوينز", "480 💸"),
    ("1500 كوينز", "780 💸"),
    ("2130 كوينز", "970 💸"),
    ("3250 كوينز", "1370 💸"),
    ("5700 كوينز", "2400 💸"),
    ("12800 كوينز", "4700 💸"),
]

# ------------------------------
user_data = {}
orders = {}

# ------------------------------
def load_orders():
    global orders
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            orders = json.load(f)
    else:
        orders = {}

def save_orders():
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

# ------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("💰 شحن", callback_data="section_shopping")],
        [InlineKeyboardButton("🛠️ الدعم الفني", callback_data="support")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"🎉 أهلا وسهلا {update.message.from_user.first_name}!\n\n"
        "🎮 بوت شحن eFootball: شحن كوينز بأسرع طريقة.\n"
        "اختر العرض، طريقة الدفع، ثم أدخل بيانات حسابك بدقة.\n\n"
        "⚠️ تأكد أن معلومات الحساب صحيحة 100%، أي خطأ سيؤدي لفقدان الكوينز أو الفلوس.\n\n"
        "اختر القسم الذي تريد استخدامه:",
        reply_markup=reply_markup
    )

# ------------------------------
async def section_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "section_shopping":
        keyboard = [[InlineKeyboardButton(f"{offer[0]} ↔️ {offer[1]}", callback_data=str(i))] for i, offer in enumerate(offers)]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            text="🎮 قسم الشحن:\nاختر كمية الكوينز التي تريد شحنها:",
            reply_markup=reply_markup
        )
    elif query.data == "support":
        await query.edit_message_text(
            "🛠️ **الدعم الفني**:\n\n"
            "للاستفسار أو حل أي مشكلة:\n"
            "- تواصل عبر Telegram: @SASASA2841\n"
            "- الوقت المتاح للدعم: 9 صباحًا – 10 مساءً\n"
            "- يرجى تزويدنا برقم الطلب أو اسم المستخدم عند التواصل."
        )

# ------------------------------
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    offer_index = int(query.data)
    offer = offers[offer_index]
    user_data[query.from_user.id] = {"offer": offer}
    keyboard = [
        [InlineKeyboardButton("✅ تأكيد الاختيار", callback_data="confirm")],
        [InlineKeyboardButton("❌ الغاء", callback_data="cancel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        text=f"لقد اخترت: {offer[0]} ↔️ {offer[1]}\n\nهل تريد تأكيد هذا الاختيار؟",
        reply_markup=reply_markup
    )

# ------------------------------
async def confirm_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if query.data == "confirm":
        keyboard = [
            [InlineKeyboardButton("💸 اتصالات كاش", callback_data="pay_etisalat")],
            [InlineKeyboardButton("💸 فودافون كاش", callback_data="pay_vodafone")],
            [InlineKeyboardButton("⭐ نجوم تليجرام", callback_data="pay_telegram")],
            [InlineKeyboardButton("❌ الغاء", callback_data="cancel")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            text=f"✅ تم تأكيد اختيارك: {user_data[user_id]['offer'][0]} ↔️ {user_data[user_id]['offer'][1]}\n\n"
                 "الرجاء اختيار طريقة الدفع:",
            reply_markup=reply_markup
        )
    else:
        await query.edit_message_text("❌ تم إلغاء الاختيار. ارسل /start لاختيار عرض جديد.")
        user_data.pop(user_id, None)

# ------------------------------
async def choose_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    payment_names = {
        "pay_etisalat": "💸 اتصالات كاش",
        "pay_vodafone": "💸 فودافون كاش",
        "pay_telegram": "⭐ نجوم تليجرام"
    }
    payment_accounts = {
        "pay_etisalat": "01151770401",
        "pay_vodafone": "01060171737",
        "pay_telegram": "@SASASA2841"
    }
    user_data[user_id]["payment"] = f"{payment_names[query.data]} - {payment_accounts[query.data]}"

    if query.data in ["pay_etisalat", "pay_vodafone"]:
        amount = user_data[user_id]["offer"][1]
        await query.edit_message_text(
            f"💸 حول مبلغ {amount} إلى {payment_accounts[query.data]}\n"
            "📌 بعد التحويل، أرسل **سكرين شوت التحويل** هنا."
        )
        user_data[user_id]["awaiting_screenshot"] = True

    elif query.data == "pay_telegram":
        await query.edit_message_text(
            f"🖼️ معاينة التحويل (نجوم تليجرام):\n"
            f"💸 الحساب: {payment_accounts[query.data]}\n"
            f"🎮 العرض: {user_data[user_id]['offer'][0]} ↔️ {user_data[user_id]['offer'][1]}\n"
            "📌 بعد التأكد، أرسل الإيميل."
        )
        user_data[user_id]["awaiting_email"] = True

    elif query.data == "cancel":
        await query.edit_message_text("❌ تم إلغاء الطلب. ارسل /start لاختيار عرض جديد.")
        user_data.pop(user_id, None)

# ------------------------------
async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_data.get(user_id, {}).get("awaiting_email"):
        user_data[user_id]["email"] = update.message.text
        user_data[user_id]["awaiting_email"] = False
        user_data[user_id]["awaiting_password"] = True
        await update.message.reply_text("🔹 تم استلام الإيميل. الآن أدخل **الباسورد**.")
        return
    
    if user_data.get(user_id, {}).get("awaiting_password"):
        user_data[user_id]["password"] = update.message.text
        user_data[user_id]["awaiting_password"] = False
        
        orders[str(user_id)] = user_data[user_id]
        save_orders()
        
        keyboard = [
            [InlineKeyboardButton("✅ تم الشحن", callback_data=f"shipped_{user_id}")],
            [InlineKeyboardButton("❌ إلغاء الطلب", callback_data=f"cancel_{user_id}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        order = user_data[user_id]
        await context.bot.send_message(
            ADMIN_ID,
            f"📌 طلب جديد من {update.message.from_user.full_name}:\n"
            f"العرض: {order['offer'][0]} ↔️ {order['offer'][1]}\n"
            f"طريقة الدفع: {order['payment']}\n"
            f"الإيميل: {order['email']}\n"
            f"الباسورد: {order['password']}",
            reply_markup=reply_markup
        )
        await update.message.reply_text("🔹 تم إرسال بياناتك للأدمن. سيتم الشحن قريباً.")
        user_data.pop(user_id, None)
        return
    
    await update.message.reply_text("⚠️ الرجاء اختيار عرض أولاً عبر /start")

# ------------------------------
async def receive_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_data.get(user_id, {}).get("awaiting_screenshot"):
        if update.message.photo:
            photo_file = await update.message.photo[-1].get_file()
            file_path = os.path.join(SCREEN_FOLDER, f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg")
            await photo_file.download_to_drive(file_path)
            await context.bot.send_photo(
                ADMIN_ID,
                photo=file_path,
                caption=f"📌 طلب جديد من {update.message.from_user.full_name}:\n"
                        f"العرض: {user_data[user_id]['offer'][0]} ↔️ {user_data[user_id]['offer'][1]}\n"
                        f"طريقة الدفع: {user_data[user_id]['payment']}"
            )
            await update.message.reply_text(
                "✅ تم إرسال سكرين شوت التحويل للأدمن.\n"
                "الآن من فضلك أدخل **الإيميل** لحسابك."
            )
            user_data[user_id]["awaiting_screenshot"] = False
            user_data[user_id]["awaiting_email"] = True
        else:
            await update.message.reply_text("⚠️ الرجاء إرسال صورة فقط (سكرين شوت).")

# ------------------------------
async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ أنت لست الأدمن", show_alert=True)
        return
    data = query.data
    uid = str(data.split("_")[1])
    if uid not in orders:
        await query.edit_message_text("⚠️ هذا الطلب غير موجود أو تم التعامل معه مسبقاً.")
        return
    order = orders.pop(uid)
    save_orders()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if data.startswith("shipped_"):
        await context.bot.send_message(int(uid), "✅ تم شحن الكوينز بنجاح! استمتع باللعب 🎮")
        await query.edit_message_text(f"✅ تم شحن الطلب للمستخدم {uid}.")
    elif data.startswith("cancel_"):
        await context.bot.send_message(int(uid), "❌ تم إلغاء طلبك من قبل الأدمن.")
        await query.edit_message_text(f"❌ تم إلغاء الطلب للمستخدم {uid}.")

# ------------------------------
def main():
    load_orders()
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(section_choice, pattern="^(section_shopping|support)$"))
    app.add_handler(CallbackQueryHandler(button, pattern="^[0-9]+$"))
    app.add_handler(CallbackQueryHandler(confirm_cancel, pattern="^(confirm|cancel)$"))
    app.add_handler(CallbackQueryHandler(choose_payment, pattern="^pay_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_message))
    app.add_handler(MessageHandler(filters.PHOTO, receive_screenshot))
    app.add_handler(CallbackQueryHandler(admin_action, pattern="^(shipped_|cancel_)"))
    
    app.run_polling()

if __name__ == "__main__":
    main()