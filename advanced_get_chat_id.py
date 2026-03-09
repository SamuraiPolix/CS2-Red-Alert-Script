import os
import telebot
from dotenv import load_dotenv

# Load your token from the .env file
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')

bot = telebot.TeleBot(BOT_TOKEN)

print("Bot is running. Send any message to your bot on Telegram...")


@bot.message_handler(func=lambda message: True)
def echo_all(message):
    chat_id = message.chat.id
    print(f"\nYour Chat ID is: {chat_id}")
    bot.reply_to(message, f"Your Chat ID is: {chat_id}")

    # Stop the bot after getting the ID
    bot.stop_polling()


bot.infinity_polling()