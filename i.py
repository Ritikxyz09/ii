import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import sqlite3
import re

# Bot Token (आपको @BotFather से मिलेगा)
BOT_TOKEN = "8565663576:AAFnaC-qxL2WC0ELRk8wJhDS_86BJm23gwM"

# Database setup
def init_db():
    conn = sqlite3.connect('facebook_accounts.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            email TEXT,
            password TEXT,
            name TEXT,
            age INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    welcome_text = """
    🤖 Facebook Account Creator Bot

    निर्देश:
    1. /create - नया अकाउंट बनाएं
    2. अपनी जानकारी दें:
       - नाम
       - उम्र  
       - Gmail
       - पासवर्ड

    ⚠️ नोट: यह सिर्फ एजुकेशनल पर्पस के लिए है
    """
    await update.message.reply_text(welcome_text)

# Create account command
async def create_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📝 नया Facebook अकाउंट बनाएं\n\n"
        "कृपया इस फॉर्मेट में जानकारी भेजें:\n"
        "नाम, उम्र, ईमेल, पासवर्ड\n\n"
        "उदाहरण:\n"
        "राहुल कुमार, 25, rahul@gmail.com, mypassword123"
    )

# Handle user information
async def handle_user_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text
    user_id = update.effective_user.id
    
    # Parse user input
    try:
        parts = [part.strip() for part in user_input.split(',')]
        if len(parts) == 4:
            name, age, email, password = parts
            
            # Validate email
            if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
                await update.message.reply_text("❌ अमान्य ईमेल फॉर्मेट")
                return
            
            # Save to database
            conn = sqlite3.connect('facebook_accounts.db')
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO accounts (user_id, email, password, name, age) VALUES (?, ?, ?, ?, ?)',
                (user_id, email, password, name, int(age))
            )
            conn.commit()
            conn.close()
            
            await update.message.reply_text(
                f"✅ जानकारी सेव हो गई!\n\n"
                f"नाम: {name}\n"
                f"उम्र: {age}\n"
                f"ईमेल: {email}\n\n"
                f"अब OTP वेरिफिकेशन की आवश्यकता होगी"
            )
            
        else:
            await update.message.reply_text("❌ कृपया सही फॉर्मेट में जानकारी दें")
            
    except Exception as e:
        await update.message.reply_text("❌ त्रुटि हो गई, कृपया फिर से कोशिश करें")

# OTP verification (Manual process)
async def verify_otp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    otp = update.message.text
    # यहाँ आप OTP verification लॉजिक add कर सकते हैं
    await update.message.reply_text(f"📱 OTP प्राप्त: {otp}\n\nअकाउंट क्रिएशन प्रोसेस जारी...")

# Main function
def main():
    # Initialize database
    init_db()
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("create", create_account))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_info))
    
    # Start bot
    application.run_polling()
    print("Bot started...")

if __name__ == "__main__":
    main()
