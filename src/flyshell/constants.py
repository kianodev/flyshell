# src/flyshell/constants.py

BUILD = 309
VERFULL = "1.7.11a"
VERSION = "1.7.11"

SUPPORTED_OS = frozenset({"Windows", "Darwin", "Linux"})
SUPPORTED_PYTHON = (3, 10)  # (3, 11) from v1.8.0

CLEAR_SCREEN = "\033[H\033[2J"

GREETINGS = [
    "Hi {username}, what's it going to be today?",
    "The mic is yours, {username}, go and blow me away!",
    "Hey {username}, let's get this party started!",
    "What's up, {username}? Let's go!",
    "I'm awaiting your first command, {username}!",
    "How's it going {username}? I'm here to help.",
    "{username}, it's your call! Show me what you've got, what are we doing today?",
    "My wish is your command, {username}! (unless it's not on my command list)",
    "I have goods for you {username}, it's called a Command Interface.",
    "I'm your boss! Wait, no... sorry... you, {username}, are my boss!",
]
