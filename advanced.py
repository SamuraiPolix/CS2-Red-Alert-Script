import os
import pyautogui
import keyboard
import time
import threading
import telebot
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# Configuration - TODO: need to check real cords
# can be better done by lookings for the green pixel of the box but I am being cautious with accessing the data on screen, so it's not accidently seen as a cheat.
RECONNECT_X = 960
RECONNECT_Y = 540
CONSOLE_KEY = '`'

# Retrieve the token securely
BOT_TOKEN = os.getenv('BOT_TOKEN')

if not BOT_TOKEN:
    raise ValueError("No BOT_TOKEN found. Please check your .env file.")

bot = telebot.TeleBot(BOT_TOKEN)

# Get the comma-separated string from the .env file
ALLOWED_IDS_STRING = os.getenv('ALLOWED_CHAT_IDS', '')
ALLOWED_CHAT_IDS = [chat_id.strip() for chat_id in ALLOWED_IDS_STRING.split(',')]

# Global state variables shared between threads
STATE_IDLE = 0
STATE_Q1 = 1
STATE_Q2 = 2
STATE_TIMER = 3
STATE_AFK = 4

current_state = STATE_IDLE
tech_used = False
total_wait_seconds = 0
bot_override = False
force_reconnect = False

# An event to tell the main loop to wait until Telegram questions are answered
timer_ready_event = threading.Event()


def broadcast_log(msg):
    """Prints locally and sends a message to all allowed Telegram chats."""
    print(msg)
    for chat_id in ALLOWED_CHAT_IDS:
        if chat_id:
            try:
                bot.send_message(chat_id, msg)
            except Exception as e:
                print(f"Failed to send message to {chat_id}. Error: {e}")


def send_console_command(cmd):
    """Opens console, types command, and closes console."""
    pyautogui.press(CONSOLE_KEY)
    time.sleep(1)
    pyautogui.write(cmd)
    pyautogui.press('enter')
    time.sleep(1)
    pyautogui.press(CONSOLE_KEY)  # Close console so it does not block the screen


def wait_and_check_stop(seconds):
    """Waits for the specified seconds while checking for stop signals."""
    global current_state

    # Check 10 times per second for a fast response
    iterations = int(seconds * 10)
    for _ in range(iterations):
        if current_state != STATE_AFK or keyboard.is_pressed('f10'):
            current_state = STATE_IDLE
            return True
        time.sleep(0.1)
    return False


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    global current_state, tech_used, total_wait_seconds
    global bot_override, force_reconnect

    if str(message.chat.id) not in ALLOWED_CHAT_IDS:
        print(f"Blocked unauthorized message from ID: {message.chat.id}")
        return

    text = message.text.lower().strip()

    # Handle Question 1
    if current_state == STATE_Q1:
        if text in ['y', 'yes', 'n', 'no']:
            tech_used = text.startswith('y')
            answer_str = "Yes" if tech_used else "No"
            broadcast_log(f"[Answered] Technical time used: {answer_str}")

            # Move to Question 2
            current_state = STATE_Q2
            broadcast_log("2. Add more seconds? (enter an integer):")
        else:
            bot.reply_to(message, "Please answer 'y' or 'n'.")

    # Handle Question 2
    elif current_state == STATE_Q2:
        try:
            extra_seconds = int(text)
            broadcast_log(f"[Answered] Extra seconds: {extra_seconds}")

            # Calculate total time
            total_wait_seconds = 3 * 60
            if not tech_used:
                total_wait_seconds += 2 * 60

            total_wait_seconds += extra_seconds
            minutes = total_wait_seconds // 60
            seconds = total_wait_seconds % 60

            broadcast_log(f"Total reconnect delay set to: {minutes} minutes and {seconds} seconds.")

            # Setup for timer loop and signal the main thread to continue
            current_state = STATE_TIMER
            bot_override = False
            force_reconnect = False
            timer_ready_event.set()

        except ValueError:
            bot.reply_to(message, "Please enter a valid integer.")

    # Handle Commands during the Timer
    elif current_state == STATE_TIMER:
        if text == "here":
            bot_override = True
            broadcast_log("[Telegram] 'here' received. Timeout paused. Waiting for 'reconnect'...")
        elif text == "reconnect":
            force_reconnect = True
            broadcast_log("[Telegram] 'reconnect' received. Executing reconnect.")

    # Handle Commands during AFK Loop
    elif current_state == STATE_AFK:
        if text == "back":
            current_state = STATE_IDLE
            broadcast_log("[Telegram] 'back' received. Stopping anti-AFK loop.")


def start_telegram_polling():
    bot.infinity_polling()


def trigger_action():
    global current_state, bot_override, force_reconnect, total_wait_seconds

    print("\nEmergency triggered! Disconnecting now.")

    # Execute CS2 disconnect sequence immediately
    time.sleep(1)
    pyautogui.press(CONSOLE_KEY)
    time.sleep(1)
    pyautogui.write('disconnect')
    time.sleep(1)
    pyautogui.press('enter')

    # Record the exact time we disconnected
    disconnect_time = time.time()

    # Start the Telegram questionnaire
    current_state = STATE_Q1
    timer_ready_event.clear()

    broadcast_log("Emergency triggered. You are disconnected.\n\n1. Was technical time used already? (y/n):")

    # Pause the main script here for a maximum of 120 seconds
    print("Waiting for Telegram input (up to 2 minutes)...")
    answered_in_time = timer_ready_event.wait(timeout=120)

    if not answered_in_time:
        broadcast_log("No response received within 2 minutes. Assuming default 2-minute wait. Reconnecting now...")
    else:
        broadcast_log(f"Timer set for {total_wait_seconds} seconds total. Message 'here' on Telegram to pause.")

        # The Timer Loop
        while True:
            if force_reconnect:
                break

            if bot_override:
                time.sleep(1)
                continue

            # Calculate elapsed time since the moment we disconnected
            elapsed = time.time() - disconnect_time
            if elapsed >= total_wait_seconds:
                broadcast_log("Timeout reached normally.")
                break

            time.sleep(1)

    broadcast_log("Attempting to reconnect...")
    pyautogui.click(x=RECONNECT_X, y=RECONNECT_Y)

    # Start the post-reconnect AFK sequence
    current_state = STATE_AFK
    broadcast_log("Reconnected. Waiting 60 seconds before starting anti-AFK...")

    # Wait 60 seconds, but allow user to cancel early if they returned
    if not wait_and_check_stop(60):
        broadcast_log("Starting anti-AFK loop. Reply 'back' on Telegram or hold F10 to stop.")

        while current_state == STATE_AFK:
            # 1. Type +right and wait 2s
            send_console_command("+right")
            if wait_and_check_stop(2): break

            # 2. Type -right and wait 30s
            send_console_command("-right")
            if wait_and_check_stop(30): break

            # 3. Type +left and wait 2s
            send_console_command("+left")
            if wait_and_check_stop(2): break

            # 4. Type -left and wait 30s
            send_console_command("-left")
            if wait_and_check_stop(30): break

    # Clean up movement variables in case the loop was broken mid-turn
    send_console_command("-right")
    send_console_command("-left")

    current_state = STATE_IDLE
    broadcast_log("Anti-AFK stopped. Welcome back and stay safe!")


def main():
    bot_thread = threading.Thread(target=start_telegram_polling, daemon=True)
    bot_thread.start()

    print("CS2 Emergency Disconnect Script with Telegram Integration")
    print("Armed! Press F9 at any time to disconnect.")

    while True:
        keyboard.wait('f9')
        trigger_action()
        print("\nArmed again! Press F9 for the next alert.")


if __name__ == "__main__":
    main()