import pyautogui
import keyboard
import time

# Set your reconnect button coordinates here
RECONNECT_X = 960
RECONNECT_Y = 540

# The key used to open your CS2 console
CONSOLE_KEY = '`'


def setup_timer():
    print("CS2 Emergency Disconnect Script")

    # Get technical time status
    tech_input = input("1. Was technical time used already? (y/n): ").strip().lower()
    tech_used = (tech_input == 'y')

    # Get extra seconds
    try:
        extra_seconds = int(input("2. Add more seconds? (enter an integer): "))
    except ValueError:
        print("Invalid integer. Defaulting to 0 extra seconds.")
        extra_seconds = 0

    # Calculate total wait time
    # Base time is 3 minutes (180 seconds)
    total_wait_seconds = 3 * 60

    if not tech_used:
        # Add 2 minutes (120 seconds) if tech time is available
        total_wait_seconds += 2 * 60

    total_wait_seconds += extra_seconds

    minutes = total_wait_seconds // 60
    seconds = total_wait_seconds % 60

    print(f"Total reconnect delay set to: {minutes} minutes and {seconds} seconds.")
    print("Armed! Press F9 at any time to disconnect and run to the shelter.")

    return total_wait_seconds


def trigger_action(wait_time):
    print("\nEmergency triggered! Disconnecting now.")

    # Open console, type disconnect, and press enter
    pyautogui.press(CONSOLE_KEY)
    time.sleep(0.2)
    pyautogui.write('disconnect')
    pyautogui.press('enter')

    print(f"Waiting for {wait_time} seconds before reconnecting...")
    time.sleep(wait_time)

    print("Attempting to reconnect...")
    # Click the specified coordinates to rejoin the match
    pyautogui.click(x=RECONNECT_X, y=RECONNECT_Y)
    print("Action completed. Stay safe!")


def main():
    # Gather inputs before the match starts
    wait_time = setup_timer()

    # Wait indefinitely for the user to press F9
    keyboard.wait('f9')

    # Execute the disconnect and reconnect sequence
    trigger_action(wait_time)


if __name__ == "__main__":
    main()