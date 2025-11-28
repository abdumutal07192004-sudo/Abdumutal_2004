import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# 1. ATROF-MUHIT O'ZGARUVCHILARI (RAILWAY'DAN OLINADI)
# Railway'da sozlagan token va kalitlarni olamiz
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Agar kalitlar topilmasa, dasturni to'xtatamiz
if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    print("XATO: TELEGRAM_TOKEN yoki OPENAI_API_KEY topilmadi. Iltimos, Railway Variables'ga qo'shing.")
    exit()

# OpenAI klientini ishga tushirish
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# 2. TELEGRAM FUNKSIYALARI

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/start buyrug'iga javob beradi."""
    await update.message.reply_text(
        "Assalomu alaykum! Men AI yordamchisiman. Savolingizni yuboring, men javob beraman."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/help buyrug'iga javob beradi."""
    await update.message.reply_text(
        "Menga shunchaki matn yozing. Men uni sun'iy intellekt orqali qayta ishlayman va sizga javob beraman!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchining matn xabarini qabul qiladi va AI'ga yuboradi."""
    user_text = update.message.text
    
    # Foydalanuvchiga AI ishlayotganini bildiruvchi xabar yuborish
    thinking_message = await update.message.reply_text("Javob tayyorlanmoqda... 🧠")

    try:
        # AI (OpenAI) bilan bog'lanish
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",  # Yoki boshqa model (masalan, gpt-4)
            messages=[
                {"role": "system", "content": "Sen yordamchi AI botsan va barcha savollarga o'zbek tilida javob berasan."},
                {"role": "user", "content": user_text}
            ],
            max_tokens=500
        )
        
        # AI javobini olish
        ai_response = response.choices[0].message.content.strip()
        
        # Original 'Javob tayyorlanmoqda...' xabarini o'chirish
        await thinking_message.delete()
        
        # AI javobini foydalanuvchiga yuborish
        await update.message.reply_text(ai_response)

    except Exception as e:
        print(f"Xato yuz berdi: {e}")
        # Xatolikni foydalanuvchiga bildirish
        await thinking_message.delete()
        await update.message.reply_text(
            "Kechirasiz, javobni tayyorlashda xatolik yuz berdi. Iltimos, birozdan keyin qayta urinib ko'ring."
        )

# 3. BOTNI ISHGA TUSHIRISH

def main():
    """Botni ishga tushirish uchun asosiy funksiya."""
    print("Bot ishga tushirilmoqda...")

    # Application klassini yaratish
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Buyruqlar uchun ishlovchilarni qo'shish
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))

    # Matn xabarlari uchun ishlovchini qo'shish
    # Bu /start yoki /help bo'lmagan barcha matn xabarlarini AI'ga yuboradi
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Botni polling rejimida ishga tushirish (Railway uchun mos keladi)
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
