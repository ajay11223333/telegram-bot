import os
import threading
import requests
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    server.serve_forever()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Namaste! Main ek AI bot hoon. Mujhse kuch bhi poochoi.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    chat_type = update.message.chat.type
    
    if chat_type in ['group', 'supergroup']:
        bot_username = context.bot.username
        if f"@{bot_username}" not in user_message:
            return 
        user_message = user_message.replace(f"@{bot_username}", "").strip()
    
    if not user_message:
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    
    try:
        # Naya OpenAI-compatible endpoint use kar rahe hain
        response = requests.post(
            "https://text.pollinations.ai/openai",
            json={
                "model": "openai",
                "messages": [{"role": "user", "content": user_message}]
            },
            timeout=30
        )
        
        if response.status_code == 429:
            await update.message.reply_text("Thoda ruk kar message karo (30 second ka gap).")
            return
            
        data = response.json()
        reply = data['choices'][0]['message']['content']
        await update.message.reply_text(reply)
        
    except Exception as e:
        print(f"Error: {e}")
        await update.message.reply_text("Connection problem aagayi, dobara try karo.")

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("AI Bot chalu hai...")
    app.run_polling()
