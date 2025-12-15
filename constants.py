from colorama import Fore, Back, Style

HUMAN = 0
EASY_BOT = 1
MEDIUM_BOT = 2
HARD_BOT = 3
EXPERT_BOT = 4

NUM_PLAYERS = {2, 3, 4, 6}
COLORS = {1: 'RED', 2: 'GREEN', 3: 'BLUE', 4: 'YELLOW', 5: 'PINK', 6: 'GRAY'}
COLORAMA_F = {1: Fore.RED, 2: Fore.GREEN, 3: Fore.BLUE, 4: Fore.YELLOW, 5: Fore.MAGENTA, 6: Fore.WHITE}
COLORAMA_B = {1: Back.LIGHTRED_EX, 2: Back.LIGHTGREEN_EX, 3: Back.LIGHTBLUE_EX,
              4: Back.LIGHTYELLOW_EX, 5: Back.LIGHTMAGENTA_EX, 6: Back.WHITE}
NUM_PIECES = 10
BOT_NAMES = {1: "Shuli Random", 2: "Greedy Gov", 3: "Shlomo Hardtsi", 4: "AI Golan"}

GAME_MODES = {1: "Regular", 2: "Fast-Paced", 3: "Portals", 4: "Push"}
DIRECTIONS = {(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)}

HOUSE_A = {(x, y) for x in range(1, 5) for y in range(-8, -4) if x + y > -5}
HOUSE_B = {(x, y) for x in range(-4, 0) for y in range(-4, 0) if x + y < -4}
HOUSE_C = {(x, y) for x in range(-8, -4) for y in range(1, 5) if x + y > -5}
HOUSE_D = {(x, y) for x in range(-4, 0) for y in range(5, 9) if x + y < 5}
HOUSE_E = {(x, y) for x in range(1, 5) for y in range(1, 5) if x + y > 4}
HOUSE_F = {(x, y) for x in range(5, 9) for y in range(-4, 0) if x + y < 5}
NEUTRAL_ZONE = {(x, y) for x in range(-4, 5) for y in range(-4, 5) if -5 < x + y < 5}

PORTAL_ZONE = {(x, y) for x in range(-3, 4) for y in range(-3, 4) if -4 < x + y < 4}

ALL_HOUSES = HOUSE_A | HOUSE_B | HOUSE_C | HOUSE_D | HOUSE_E | HOUSE_F
FULL_BOARD = ALL_HOUSES | NEUTRAL_ZONE

TWO_PLAYER_HOUSES = {1: HOUSE_A, 2: HOUSE_D}
THREE_PLAYER_HOUSES = {1: HOUSE_A, 2: HOUSE_C, 3: HOUSE_E}
FOUR_PLAYER_HOUSES = {1: HOUSE_A, 2: HOUSE_B, 3: HOUSE_D, 4: HOUSE_E}
SIX_PLAYER_HOUSES = {1: HOUSE_A, 2: HOUSE_B, 3: HOUSE_C, 4: HOUSE_D, 5: HOUSE_E, 6: HOUSE_F}

HEADLINE1 = Fore.LIGHTCYAN_EX + "Instructions:\n" + Style.RESET_ALL
RULES = "1. Choose a new game or load a saved game.\n"\
        "1a. If you choose to load a game, enter the file name of the saved game.\n"\
        "2. Choose the game mode (Normal, Fast-Paced, Portals).\n"\
        "3. Choose the number of players (2, 3, 4, 6).\n"\
        "4. Choose the player kind (Human or Bot).\n"\
        "4a. Choose the player name if human or choose the bot difficulty if bot.\n"\
        "5. Play the game :)\n"\
        "** To quit the game, type 'quit' at any time. **\n"

HEADLINE2 = Fore.LIGHTCYAN_EX + "\nGame Modes:\n" + Style.RESET_ALL
MODES = "1. Regular: Standard Chinese Checkers rules. Each player has 10 pieces and the goal is to move all "\
        "pieces to the opposite side of the board.\nEach turn, a player can move one piece to an adjacent "\
        "cell or jump over an adjacent piece.\nThe player can also jump over multiple pieces in one turn.\n\n"\
        "2. Fast-Paced: In this mode, the player can jump over multiple pieces in one jump "\
        "in any direction.\nOther rules are the same as in the Regular mode.\n\n"\
        "3. Portals: In this mode, there are portals in the neutral zone. If a piece lands in "\
        "a portal, it will be teleported to another random cell in the neutral zone.\n"\
        "Other rules are the same as in the Regular mode.\n\n"\
         "4. Push: In this mode, the player can move to an adjacent cell or be pushed a number of steps\n"\
        "according to the number of pieces in the same row or column.\n"

INSTRUCTIONS = HEADLINE1 + RULES + HEADLINE2 + MODES
