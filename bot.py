import pandas as pd
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8412170756:AAFutK7f0cr9BySs8y35hmxfewhK3lAg27s"
CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTecnSc1Yab2AXrCx-aL2NBZ9OWK_GlH6ENvQtYFjlLrQBrdQcESS4vhC4g3PHwUKccjQIc7s2pWI1V/pub?gid=130698335&single=true&output=csv"

def get_city_data(city_name):
    df = pd.read_csv(CSV_URL)
    # создадим вспомогательный столбец с нижним регистром для сравнения
    df["Город_lower"] = df["Город"].str.lower()
    mask = df["Город_lower"] == city_name.strip().lower()
    if mask.any():
        row = df[mask].iloc[0]
        return row.to_dict()
    else:
        return None

def format_response(data, city):
    def safe(v):
        try:
            if pd.isna(v):
                return "-"
        except:
            pass
        if v is None or str(v).strip() == "":
            return "-"
        return str(v)

    text = (
        f"Потребность в {city}:\n\n"
        f"🚗 Водитель ПД\n"
        f"План: {safe(data.get('Водитель (плановая) ПЛАН'))}\n"
        f"Факт: {safe(data.get('Водитель (плановая) ФАКТ'))}\n"
        f"Кэф: -\n\n"
        f"🚕 Водитель БД\n"
        f"План: {safe(data.get('Водитель (быстрая) ПЛАН'))}\n"
        f"Найм: {safe(data.get('Водитель (быстрая) ФАКТ'))}\n"
        f"Кэф: {safe(data.get('Водитель (быстрая) X'))}\n\n"
        f"🚲 Пеш/Вело\n"
        f"План: {safe(data.get('Пеш/Вело ПЛАН'))}\n"
        f"Найм: {safe(data.get('Пеш/Вело ФАКТ'))}\n"
        f"Кэф: {safe(data.get('Пеш/Вело X'))}\n\n"
        f"🧰 Сборщики\n"
        f"План: {safe(data.get('Сборка ПЛАН'))}\n"
        f"Найм: {safe(data.get('Сборка ФАКТ'))}\n"
        f"Кэф: {safe(data.get('Сборка X'))}"
    )
    return text

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    data = get_city_data(city)
    if data:
        resp = format_response(data, city)
    else:
        resp = f"Данных по городу '{city}' не найдено."
    await update.message.reply_text(resp)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ Бот запущен и готов к работе.")
    app.run_polling()

if __name__ == "__main__":
    main()
