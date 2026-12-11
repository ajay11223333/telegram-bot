import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from google import genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Keys Render ke Environment Variables se aayengi
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Gemini Setup (Naya SDK)
client = genai.Client(api_key=GEMINI_API_KEY)

# --- Render ke liye chhota Web Server (Port ke liye) ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

# --- AI Bot Functions ---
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

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    
    try:
        # Model ka naam update kiya hai (Latest free model)
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=user_message,
        )
        await update.message.reply_text(response.text)
    except Exception as e:
        # Asli error Render ke logs mein dikhega
        print(f"REAL ERROR: {e}") 
        await update.message.reply_text("Thoda problem aa gaya, dobara try karo.")

if __name__ == "__main__":
    # 1. Web server start karo (Render ke port ke liye)
    threading.Thread(target=run_health_server, daemon=True).start()
    
    # 2. Phir AI bot start karo
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("AI Bot aur Health Server chalu hai...")
    app.run_polling()
