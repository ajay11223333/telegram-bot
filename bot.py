import os
from google import genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Render ke Environment Variables se keys aayengi
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Gemini Setup (Naya SDK)
client = genai.Client(api_key=GEMINI_API_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Namaste! Main ek AI bot hoon. Mujhse kuch bhi poocho.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    chat_type = update.message.chat.type
    
    # Group mein sirf tab reply karega jab @mention kiya jaye
    if chat_type in ['group', 'supergroup']:
        bot_username = context.bot.username
        if f"@{bot_username}" not in user_message:
            return 
        user_message = user_message.replace(f"@{bot_username}", "").strip()
    
    if not user_message:
        return

    # Typing dikhao
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    
    try:
        # Naye SDK se response generate karo
        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=user_message,
        )
        await update.message.reply_text(response.text)
    except Exception as e:
        print(f"Error aaya: {e}") # Render ke logs mein error dikhega
        await update.message.reply_text("Thoda problem aa gaya, dobara try karo.")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("AI Bot chalu hai...")
    app.run_polling()
