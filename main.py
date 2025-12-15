from board import Board
from game import Game
from colorama import Fore, init
from constants import NUM_PLAYERS, GAME_MODES, INSTRUCTIONS
from helper import str_to_cell
import json
import argparse


def choose_num_players() -> int:
    """ Choose the number of players """
    while True:
        try:
            num_players = int(input("\nChoose the number of "
                                    "players 2 / 3 / 4 / 6 : "))
        except ValueError:
            print("Invalid input.")
            continue
        if num_players not in NUM_PLAYERS:
            print("Invalid input.")
            continue
        else:
            return num_players


def choose_game_mode() -> int:
    """ Choose the game mode """
    while True:
        try:
            game_mode = int(input("\nChoose game mode:\n"
                                  "1 -> Normal\n"
                                  "2 -> Fast-Paced\n"
                                  "3 -> Portals\n"
                                  "4 -> Push\n"))
        except ValueError:
            print("Invalid input.")
            continue
        if game_mode not in GAME_MODES:
            print("Invalid input.")
            continue
        else:
            return int(game_mode)


def choose_new_or_load() -> str:
    """ Choose if to start a new game or load a saved game """
    while True:
        new_or_load = input("Do you want to start a new game (n) "
                            "or load a game (l) ? ").lower()
        if new_or_load not in ["n", "l"]:
            print("Invalid input.")
            continue
        else:
            return new_or_load


def welcome() -> None:
    """ Prints the welcome message """
    init(autoreset=True)  # Automatically reset color after each print
    print(Fore.WHITE + "-----------------------------------------")
    welcome = "Welcome "
    to = "to"
    rest_message = " Israeli Checkers!    ###\n"
    color_switch = False
    for char in "###    ":
        if color_switch:
            print(Fore.LIGHTCYAN_EX + char, end="")
        else:
            print(Fore.LIGHTWHITE_EX + char, end="")
        color_switch = not color_switch
    print(Fore.LIGHTCYAN_EX + welcome + Fore.LIGHTWHITE_EX + to, end="")
    for char in rest_message:
        if color_switch:
            print(Fore.LIGHTWHITE_EX + char, end="")
        else:
            print(Fore.LIGHTCYAN_EX + char, end="")
        color_switch = not color_switch
    print(Fore.WHITE + "-----------------------------------------\n")


def play_new_game() -> None:
    """ Generates a new game """
    game_mode = choose_game_mode()
    game_board = Board(game_mode == 3)
    if game_mode == 3:
        game_board.generate_portals()
    game = Game(game_board, choose_num_players(), game_mode)
    game.generate_players(game.get_num_players())
    game.play_game()


def load_game_file(file_name: str) -> dict:
    """ Loads a saved game file """
    try:
        with open(file_name, 'r') as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        print("The file does not exist or is not a valid game file.")


def load_game(game_data: dict) -> Game:
    """ Loads a saved game """
    game_mode = game_data["game_mode"]
    game_board = Board(game_mode == 3)
    if game_mode == 3:
        portals = [str_to_cell(portal) for portal in game_data["portals"]]
        game_board.set_portals(portals)
    game = Game(game_board, game_data["num_players"], game_data["game_mode"])
    game.load_game_state(game_data)
    return game


def play_load_game() -> None:
    """ Generates a loaded game """
    while True:
        file_name = input("Enter the file name: ")
        if file_name.lower() == "quit":
            break
        game_data = load_game_file(file_name)
        if game_data:
            game = load_game(game_data)
            game.print_board()
            game.play_game()
            break
    print("Goodbye! ")


def start_game() -> None:
    """ Starts a new game or loads a saved game """
    welcome()
    print(INSTRUCTIONS)
    if choose_new_or_load() == "n":
        play_new_game()
    else:
        play_load_game()


def main():
    parser = argparse.ArgumentParser(
        description="To run the game, type python3 main.py"
                    "in the command line "
                    "and follow the instructions. "
                    "To quit at any point (after a game has started), "
                    "type 'quit'.")
    parser.parse_args()
    start_game()


if __name__ == '__main__':
    main()



