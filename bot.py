
import os
import urllib.parse
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

# Environment Variable for Cloud, token.txt for Local
TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    try:
        with open("token.txt", "r") as f:
            TOKEN = f.read().strip()
    except:
        pass

# Web Server for Render/Cloud
class WebServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_server():
    server = HTTPServer(('0.0.0.0', 8080), WebServer)
    server.serve_forever()

# Bot Functions
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Username To Link", callback_data='mode_user')],
        [InlineKeyboardButton("UID To Link", callback_data='mode_uid')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Hello! I can help you generate Telegram links.\nWould you like to create a link using a Username or a UID?",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'mode_user':
        context.user_data['mode'] = 'username'
        context.user_data.pop('step', None)
        await query.edit_message_text("Please send the user's Username (without @):")

    elif query.data == 'mode_uid':
        context.user_data['mode'] = 'uid'
        context.user_data.pop('step', None)
        await query.edit_message_text("Please send the user's UID (numbers only):")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get('mode')
    text = update.message.text.strip()

    if not mode:
        await update.message.reply_text("Please press /start or send /link to begin.")
        return

    if mode == 'username':
        if 'step' not in context.user_data:
            context.user_data['username'] = text.replace("@", "")
            context.user_data['step'] = 'waiting_msg'
            await update.message.reply_text("Great! Now send the message you want to include:")
        else:
            username = context.user_data['username']
            message = text
            encoded = urllib.parse.quote(message)
            link = f"https://t.me/{username}?text={encoded}"
            await update.message.reply_text(f"Here is your link:\n\n{link}")
            context.user_data.clear()

    elif mode == 'uid':
        if not text.isdigit():
            await update.message.reply_text("The UID must contain numbers only. Please try again:")
            return
        link = f"tg://openmessage?user_id={text}"
        await update.message.reply_text(f"Here is your link:\n\n{link}")
        context.user_data.clear()

if __name__ == "__main__":
    # Start Web Server (Required for Cloud Hosting)
    threading.Thread(target=run_server, daemon=True).start()
    
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("link", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Bot is running...")
    app.run_polling()
