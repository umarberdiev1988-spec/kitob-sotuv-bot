import os
import threading
from flask import Flask
import telebot
from telebot import types

# Environment Variables (Render'дан олинади)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
CARD_NUMBER = os.environ.get("CARD_NUMBER", "8600 0000 0000 0000")
CARD_HOLDER = os.environ.get("CARD_HOLDER", "UMAR BERDIYEV")

# Китоб PDF файллари ва бонус материаллар
BOOK1_PDF_PATH = "Qogozbozlikdan_raqamli_tizimga_KITOB_2.pdf"
BOOK1_BONUS_URL = "https://docs.google.com/spreadsheets/d/12t7vV5iAvazFr2n4-rg9wIOUMFkXEp8sVaVXJEw2VVw/edit?usp=drivesdk"

BOOK2_PDF_PATH = "Sotuvni_2_barobar_oshirish_KITOB.pdf"
BOOK2_BONUS_XLSX = "Sotuv_voronkasi_BONUS_jadval.xlsx"

# Тарифлар рўйхати
PRODUCTS = {
    "book1": {
        "short_name": "1-китоб: Қоғозбозликдан рақамли тизимга",
        "price": "29 000 сўм",
        "about": (
            "📘 <b>1-китоб: «Қоғозбозликдан рақамли тизимга»</b>\n\n"
            "• 7 та амалий боб ва Ўзбекистон бозоридаги реал кейслар;\n"
            "• «Ақлли касса», Mini-CRM, Омбор ва KPI жадвал формулалари;\n"
            "• Соат 21:00 да Telegram'га автоматик ҳисобот юборувчи скрипт;\n"
            "• 30 кунлик трансформация харитаси + <b>Google Sheets бонус шаблон</b>.\n\n"
            "💰 <b>Нархи:</b> 29 000 сўм"
        )
    },
    "book2": {
        "short_name": "2-китоб: Сотувни 2 баробар ошириш",
        "price": "39 000 сўм",
        "about": (
            "📕 <b>2-китоб: «СОТУВНИ 2 БАРОБАР ОШИРИШ» (40+ саҳифа)</b>\n\n"
            "• 9 та чуқур боб ва кичик бизнес учун реал кейслар;\n"
            "• Кучли таклиф (4U оффер) тузиш формулалари;\n"
            "• «Нархи қанча?» ва эътирозларга 12+ тайёр мулоқот скрипти;\n"
            "• Ўртача чекни ошириш, қайта сотувлар ва 30 кунлик режа;\n"
            "• 🎁 <b>Бонус:</b> Тайёр <i>«Сотув Воронкаси ва Скриптлар»</i> Excel жадвали.\n\n"
            "💰 <b>Нархи:</b> 39 000 сўм"
        )
    },
    "bundle": {
        "short_name": "Тўплам (1 + 2-китоб чегирмали)",
        "price": "50 000 сўм",
        "about": (
            "🔥 <b>МАХСУС ТЎПЛАМ (1-китоб + 2-китоб)</b>\n\n"
            "Иккала амалий қўлланма ва барча бонус жадваллар битта тўпламда:\n"
            "1️⃣ <b>«Қоғозбозликдан рақамли тизимга»</b> (29 000 сўм) + Google Sheets бонус;\n"
            "2️⃣ <b>«Сотувни 2 баробар ошириш»</b> (39 000 сўм) + Excel бонус жадвал.\n\n"
            "💰 <b>Тўплам нархи:</b> <s>68 000 сўм</s> ўрнига <b>50 000 сўм</b> (18 000 сўм тежаш!)"
        )
    }
}

# Ҳар бир мижоз танлаган охирги тарифни сақлаш (default: bundle)
user_selected_product = {}

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)


# Render ва UptimeRobot учун веб-сервер (200 OK)
@app.route("/", defaults={"path": ""}, methods=["GET", "HEAD", "POST"])
@app.route("/<path:path>", methods=["GET", "HEAD", "POST"])
def catch_all(path):
    return "Bot is running!", 200


def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


def main_menu_markup():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("📘 1-китоб: Рақамли тизим — 29 000 сўм", callback_data="info_book1"),
        types.InlineKeyboardButton("📕 2-китоб: Сотувни 2x ошириш — 39 000 сўм", callback_data="info_book2"),
        types.InlineKeyboardButton("🔥 Тўплам (1 + 2-китоб) — 50 000 сўм", callback_data="info_bundle"),
    )
    return markup


# 1. /start буйруғи
@bot.message_handler(commands=["start"])
def send_welcome(message):
    text = (
        f"Ассалому алайкум, {message.from_user.first_name}! 👋\n\n"
        "Кичик савдо ва хизмат кўрсатиш бизнеси учун амалий электрон китоблар дўконига хуш келибсиз!\n\n"
        "📘 <b>1-китоб: «Қоғозбозликдан рақамли тизимга»</b> — 29 000 сўм\n"
        "📕 <b>2-китоб: «Сотувни 2 баробар ошириш»</b> (+ бонус жадвал) — 39 000 сўм\n"
        "🔥 <b>Иккала китоб тўплами (Чегирма!)</b> — <b>50 000 сўм</b>\n\n"
        "Батафсил маълумот олиш ва харид қилиш учун қуйидагилардан бирини танланг:"
    )
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=main_menu_markup())


# 2. Китоб ҳақида маълумот ва тўлов реквизитлари
@bot.callback_query_handler(func=lambda call: call.data.startswith(("info_", "buy_", "back_menu")))
def handle_info_and_buy(call):
    bot.answer_callback_query(call.id)

    if call.data == "back_menu":
        send_welcome(call.message)
        return

    if call.data.startswith("info_"):
        prod_key = call.data.split("_", 1)[1]
        product = PRODUCTS[prod_key]
        user_selected_product[call.from_user.id] = prod_key

        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton(f"💳 Харид қилиш ({product['price']})", callback_data=f"buy_{prod_key}"),
            types.InlineKeyboardButton("⬅️ Барча китобларга қайтиш", callback_data="back_menu")
        )
        bot.send_message(call.message.chat.id, product["about"], parse_mode="HTML", reply_markup=markup)

    elif call.data.startswith("buy_"):
        prod_key = call.data.split("_", 1)[1]
        product = PRODUCTS[prod_key]
        user_selected_product[call.from_user.id] = prod_key

        pay_text = (
            "💳 <b>Тўлов маълумотлари:</b>\n\n"
            f"📦 Танланган маҳсулот: <b>{product['short_name']}</b>\n"
            f"💰 Тўлов суммаси: <b>{product['price']}</b>\n\n"
            f"Карта рақами: <code>{CARD_NUMBER}</code>\n"
            f"Карта эгаси: <b>{CARD_HOLDER}</b>\n\n"
            "📸 Тўловни амалга оширгач, <b>чек расмини ёки PDF-квитанциясини</b> "
            "шу ботга юборинг. Админ тасдиқлаши билан китоб ва бонус материаллар автоматик юборилади."
        )
        bot.send_message(call.message.chat.id, pay_text, parse_mode="HTML")


# 3. Мижоздан чек қабул қилиш (расм ёки PDF/ҳужжат)
@bot.message_handler(content_types=["photo", "document"])
def handle_receipt(message):
    user = message.from_user
    username = f"@{user.username}" if user.username else "Йўқ"
    prod_key = user_selected_product.get(user.id, "bundle")
    product = PRODUCTS[prod_key]

    caption = (
        "🧾 <b>Янги тўлов чеки келди!</b>\n\n"
        f"👤 Мижоз: {user.first_name} (ID: <code>{user.id}</code>)\n"
        f"🔗 Username: {username}\n"
        f"📦 Маҳсулот: <b>{product['short_name']}</b>\n"
        f"💰 Сумма: <b>{product['price']}</b>"
    )

    admin_markup = types.InlineKeyboardMarkup(row_width=2)
    btn_approve = types.InlineKeyboardButton("✅ Тасдиқлаш", callback_data=f"approve_{user.id}_{prod_key}")
    btn_reject = types.InlineKeyboardButton("❌ Рад этиш", callback_data=f"reject_{user.id}_{prod_key}")
    admin_markup.add(btn_approve, btn_reject)

    if message.content_type == "photo":
        file_id = message.photo[-1].file_id
        bot.send_photo(ADMIN_ID, file_id, caption=caption, parse_mode="HTML", reply_markup=admin_markup)
    else:
        file_id = message.document.file_id
        bot.send_document(ADMIN_ID, file_id, caption=caption, parse_mode="HTML", reply_markup=admin_markup)

    bot.reply_to(
        message,
        "✅ Чекингиз қабул қилинди ва текшириш учун админга юборилди.\n"
        "Тасдиқлангач, китобингиз шу ерга юборилади. Илтимос, бироз кутинг."
    )


# 4. Админ томонидан тасдиқлаш ёки рад этиш
@bot.callback_query_handler(func=lambda call: call.data.startswith(("approve_", "reject_")))
def handle_admin_decision(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "⛔ Бу тугма фақат админ учун!", show_alert=True)
        return

    parts = call.data.split("_")
    action = parts[0]
    target_user_id = int(parts[1])
    prod_key = parts[2] if len(parts) > 2 else "bundle"

    if action == "approve":
        # Керакли файллар борлигини текшириш
        required_files = []
        if prod_key in ("book1", "bundle"):
            required_files.append(BOOK1_PDF_PATH)
        if prod_key in ("book2", "bundle"):
            required_files.append(BOOK2_PDF_PATH)

        for f_path in required_files:
            if not os.path.exists(f_path):
                bot.answer_callback_query(call.id, "⚠️ PDF файл топилмади!", show_alert=True)
                bot.send_message(
                    ADMIN_ID,
                    f"❌ Хатолик: <code>{f_path}</code> файли GitHub репозиторияда топилмади.",
                    parse_mode="HTML"
                )
                return

        bot.send_message(
            target_user_id,
            "🎉 <b>Тўловингиз тасдиқланди! Харидингиз учун раҳмат!</b>\n"
            "Қуйида сиз танлаган китоб ва бонус материаллар юборилмоқда:",
            parse_mode="HTML"
        )

        # 1-китобни юбориш
        if prod_key in ("book1", "bundle"):
            bonus1_markup = types.InlineKeyboardMarkup()
            bonus1_markup.add(
                types.InlineKeyboardButton("📊 Молиявий Назорат Жадвали (1-бонус)", url=BOOK1_BONUS_URL)
            )
            with open(BOOK1_PDF_PATH, "rb") as pdf1:
                bot.send_document(
                    target_user_id,
                    pdf1,
                    caption=(
                        "📘 <b>1-китоб: «Қоғозбозликдан рақамли тизимга»</b>\n"
                        "🎁 Қуйидаги тугма орқали <b>Google Sheets бонус жадвалини</b> очиб, "
                        "<i>Файл → Нусха яратиш</i> орқали ўзингизга сақлаб олинг:"
                    ),
                    parse_mode="HTML",
                    reply_markup=bonus1_markup
                )

        # 2-китоб ва Excel бонусни юбориш
        if prod_key in ("book2", "bundle"):
            with open(BOOK2_PDF_PATH, "rb") as pdf2:
                bot.send_document(
                    target_user_id,
                    pdf2,
                    caption=(
                        "📕 <b>2-китоб: «СОТУВНИ 2 БАРОБАР ОШИРИШ»</b> (40+ саҳифа)\n"
                        "Кичик савдо ва хизмат кўрсатиш бизнеси учун 30 кунлик амалий қўлланма."
                    ),
                    parse_mode="HTML"
                )
            if os.path.exists(BOOK2_BONUS_XLSX):
                with open(BOOK2_BONUS_XLSX, "rb") as xlsx_file:
                    bot.send_document(
                        target_user_id,
                        xlsx_file,
                        caption="🎁 <b>Бонус:</b> «Сотув Воронкаси ва Мижозлар Скриптлари» тайёр Excel жадвали!",
                        parse_mode="HTML"
                    )

        bot.answer_callback_query(call.id, "✅ Маҳсулот мижозга юборилди!")
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=call.message.caption + "\n\n✅ <b>ТАСДИҚЛАНДИ (Маҳсулот юборилди)</b>",
            parse_mode="HTML"
        )

    elif action == "reject":
        bot.send_message(
            target_user_id,
            "❌ Юборилган чек тасдиқланмади. Илтимос, тўлов маълумотларини текшириб, "
            "чекни қайта юборинг ёки админ билан боғланинг."
        )
        bot.answer_callback_query(call.id, "❌ Рад этилди!")
        bot.edit_message_caption(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            caption=call.message.caption + "\n\n❌ <b>РАД ЭТИЛДИ</b>",
            parse_mode="HTML"
        )


if __name__ == "__main__":
    print("Бот ва веб-сервер ишга тушди...")
    threading.Thread(target=run_web, daemon=True).start()
    bot.infinity_polling(skip_pending=True)
