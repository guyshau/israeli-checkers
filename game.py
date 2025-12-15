from piece import Piece
from player import Player
import copy
import helper as h
from constants import *
import random
import json
import time
from board import Board
import datetime
from colorama import Style, Fore
from typing import Optional
import re

Cell = tuple[int, int]


class Game:
    """ A class representing the game logic, rules and gameplay """

    def __init__(self, board: Board, num_players: int, game_mode: int) -> None:
        """ Creates a new game """
        self.__board: Board = board
        self.__num_players: int = num_players
        self.__game_mode: int = game_mode
        self.__players: dict = {}
        self.__current_player: int = 1
        self.__game_over: bool = False
        self.__houses: dict = \
            (TWO_PLAYER_HOUSES if num_players == 2 else THREE_PLAYER_HOUSES if
            num_players == 3 else FOUR_PLAYER_HOUSES if num_players == 4 else SIX_PLAYER_HOUSES)
        self.__games_played: int = 0
        self.__moves_played: int = 1
        self.__game_log: list = []
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        self.__game_log_file: str = f"game_log_{timestamp}.txt"

    # API FUNCTIONS
    def generate_players(self, num_players: int) -> None:
        """ Generates the players """
        for player_num in range(1, num_players + 1):
            player_kind = self._choose_player_kind(player_num)
            player_name = self._choose_player_name(player_kind, player_num)
            current_player = Player(player_kind, player_name)
            self._add_new_player(player_num, current_player)

    def get_num_players(self) -> int:
        """ Returns the number of players """
        return self.__num_players

    def get_score(self) -> dict:
        """ Returns the score of all the players """
        return {player.get_name(): player.get_score() for player in self.__players.values()}

    def get_num_moves(self) -> int:
        """ Returns the number of moves played """
        return self.__moves_played

    def _single_turn(self, player_num) -> None:
        """ Executes a single turn for the player """
        current_player = self.__current_player
        if self.__moves_played == 1 and current_player == 1:
            print(self.__board)  # print the board only at the beginning of the game
        self._get_move(player_num)
        # check if the game is over
        if self._check_winner(current_player):
            self.__players[current_player].add_win()
            print(COLORAMA_F[current_player] + f"{self.__players[current_player].get_name()} wins!" +
                  Style.RESET_ALL)
            print(self.__board)
            self.__game_over = True
        # switch to the next player
        else:
            self.__current_player = current_player % self.__num_players + 1
        self.__moves_played += self.__current_player // self.__num_players

    def play_game(self) -> None:
        """ The main function that runs the game """
        game_on = True
        while game_on:
            while not self.game_over():
                self._single_turn(self.__current_player)
                if self.get_num_moves() == 200:
                    print("Too many moves made! The game is a draw.")
                    break
            print(f"\nThe score is: {self.get_score()}")
            game_on = self.rematch()
        self.save_or_not()
        print(Fore.LIGHTCYAN_EX + "\nThanks for playing!\n" + Style.RESET_ALL)

    def rematch(self) -> bool:
        """ Asks if the players want to play again """
        while True:
            try:
                play_again = input("\nDo you want to play again? (yes/no): ")
            except ValueError:
                print("Invalid input.")
                continue
            if play_again.lower() not in ['yes', 'no']:
                print("Invalid input.")
                continue
            else:
                if play_again.lower() == 'yes':
                    self._reset_game()
                    if self.__game_mode == 3:
                        self.__board.generate_portals()
                    self.__game_over = False
                    self.__games_played += 1
                    return True
                else:
                    self.__games_played += 1
                    return False

    def save_or_not(self) -> None:
        """ Asks if the players want to save the game """
        while True:
            save_game = input("\nDo you want to save the game?  yes / no: ")
            if save_game.lower() not in ['yes', 'no']:
                print("Invalid input.")
                continue
            else:
                if save_game.lower() == 'yes':
                    self.save_game()
                    print(f"\nthe game is saved as {self._get_file_name()}\n")
                    return
                else:
                    return

    def game_over(self) -> bool:
        """ Returns True if the game is over """
        return self.__game_over

    def save_game(self) -> None:
        """ Saves the game """
        game_log = \
            {"num_players": self.__num_players,
             "game_mode": self.__game_mode,
             "current_player": self.__current_player,
             "games_played": self.__games_played,
             "moves_played": self.__moves_played,
             "board": {str(cell): COLORS[piece.get_color()] if piece else None
                       for cell, piece in self.__board.get_board().items()},
             "players": {player_num: {'name': player.get_name(),
                                      'score': player.get_score(),
                                      'kind': player.get_player_kind(),
                                      'pieces_locations': [str(cell) for cell in player.get_pieces_locations()]}
                         for player_num, player in self.__players.items()}, "game_log": self.__game_log,
             "new_game": self._check_winner(self.__current_player)}

        if self._is_portals_mode():  # save portals if the game is in portals mode
            game_log["portals"] = [str(portal) for portal in self.__board.get_portals()]

        with open(self.__game_log_file, 'w') as file:
            json.dump(game_log, file, indent=4)

    def load_game_state(self, game_state: dict) -> None:
        """ Loads a saved game """
        # Load board information
        self.__current_player = (game_state["current_player"] - 1) % self.__num_players
        self.__games_played = game_state["games_played"]
        self.__game_log = game_state["game_log"]
        self.__moves_played = game_state["moves_played"]
        players = {
            int(player_num): Player(int(player['kind']), player['name'], int(player['score']))
            for player_num, player in game_state["players"].items()}
        # Load players information
        for player_num, player in players.items():
            player_pieces = self._generate_pieces(player_num)
            for piece in player_pieces:
                (piece.set_current_location
                 (h.str_to_cell(game_state["players"][str(player_num)]["pieces_locations"].pop(0))))
                player.add_single_piece(piece)
            self._add_old_player(player_num, player)
        # If a game has ended, start a new one
        if game_state["new_game"]:
            self._reset_game()
            self.__game_over = False

    def print_board(self) -> None:
        """ Prints the board """
        print(self.__board)

    # GENERAL FUNCTIONS

    def _is_fast_mode(self) -> bool:
        """ Returns True if the game mode is fast-paced """
        return self.__game_mode == 2

    def _is_portals_mode(self) -> bool:
        """ Returns True if the game mode is Portals """
        return self.__game_mode == 3

    def _is_push_mode(self) -> bool:
        """ Returns True if the game mode is Push """
        return self.__game_mode == 4

    # FUNCTIONS FOR INITIATING GAME

    @staticmethod
    def _choose_player_kind(player_num: int) -> int:
        """ Choose if the player is human or computer """
        while True:
            try:
                player_kind = \
                    int(input(COLORAMA_F[player_num]
                              + f"\nChoose Player {player_num}'s kind (0-4):\n" + Style.RESET_ALL +
                              f"0 -> Human Player\n1 -> Shuli Random (Easy)\n2 -> Greedy Gov (Medium)\n"
                              f"3 -> Shlomo Hardtsi (Hard)\n4 -> AI Golan (Expert)  * Recommended for "
                              f"2 player max *\n"))
            except ValueError:
                print("Invalid input.")
                continue
            if player_kind not in [HUMAN, EASY_BOT, MEDIUM_BOT, HARD_BOT, EXPERT_BOT]:
                print("Invalid input.")
                continue
            else:
                return player_kind

    @staticmethod
    def _choose_player_name(player_kind: int, player_num: int) -> str:
        """ Chooses a name for the player """
        if player_kind == HUMAN:
            player_name = input(f"\nEnter the name of Player {player_num} (up to 6 chars): ")
            while len(player_name) > 6:
                print("Invalid input. Please enter a name with 6 characters or less.")
                player_name = input("Enter the Player's name (up to 6 chars): ")
            return player_name
        else:
            player_name = f"{BOT_NAMES[player_kind]} Bot {player_num}"
        return player_name

    def _generate_pieces(self, player_num: int) -> list[Piece]:
        """ Generates the player's start pieces """
        return [Piece(player_num, cell) for cell in self.__houses[player_num]]

    def _add_start_pieces(self, player_num: int) -> None:
        """ Appends starting pieces to the player """
        current_player = self.__players[player_num]
        player_pieces = self._generate_pieces(player_num)
        current_player.add_pieces(player_pieces)

    def _set_player_target(self, player_num: int) -> None:
        """ Sets the player's current target """
        current_player = self.__players[player_num]
        for cell in self._sort_goals(self.__houses[player_num]):
            if cell not in current_player.pieces_in_goal():
                current_player.set_target(cell)
                return

    def _add_new_player(self, player_num: int, player: Player) -> None:
        """ Adds a new player to the board """
        self.__players[player_num] = player
        self._add_start_pieces(player_num)
        self.__board.add_pieces_to_board(player)
        self._set_player_target(player_num)

    def _add_old_player(self, player_num: int, player: Player) -> None:
        """ Adds a player to the board after loading a game """
        self.__players[player_num] = player
        self.__board.add_pieces_to_board(player)
        self._set_player_target(player_num)

    # FUNCTIONS FOR MOVES

    def _get_movable_pieces(self, player_num: int) -> list[Cell]:
        """ Returns a list of all the player's pieces that can be moved """
        movable_pieces = []
        for cell in self.__players[player_num].get_pieces_locations():
            if (self.__board.legal_moves_from_cell(cell, self.__game_mode)
                    and not self._dont_move_piece(cell)):
                movable_pieces.append(cell)
        return movable_pieces

    def _dont_move_piece(self, cell: Cell) -> bool:
        """ Returns True if the piece is already in its goal """
        current_player = self.__players[self.__current_player]
        return cell in current_player.pieces_in_goal()

    @staticmethod
    def _validate_coordinate(input_str: str) -> bool:
        """ Validates if the user input can be converted to a coordinate """
        pattern = r'^[a-zA-Z][1-9]$|^[a-zA-Z]1[0-9]$|^[a-zA-Z]2[0-4]$'
        match = re.match(pattern, input_str)
        return match is not None

    def _validate_start_cell(self, start_cell: Cell) -> bool:
        """ Validates if the start cell is a legal move """
        if start_cell not in self.__board.get_board():
            print("Cell not in board. Please enter a valid cell.")
            return False
        if self.__board.get_board()[start_cell] is None:
            print("This is an empty cell. Please enter a valid one.")
            return False
        if start_cell not in self.__players[self.__current_player].get_pieces_locations():
            print("This is not your piece. Please enter a valid cell.")
            return False
        if start_cell not in self._get_movable_pieces(self.__current_player):
            print("This piece cannot move. Please enter a valid cell.")
            return False
        return True

    def _validate_end_cell_input(self, end_cell: Cell, legal_moves: set[Cell]) -> bool:
        """ Validates if the end cell is a legal move """
        if end_cell not in self.__board.get_board():
            print("Cell not in board. Please enter a valid cell.")
            return False
        if end_cell not in legal_moves:
            print("This is not a legal move. Please enter a valid cell.")
            return False
        return True

    def _get_start_cell(self) -> Optional[Cell]:
        """ Gets the start cell for the move """
        pieces_to_move = self._get_movable_pieces(self.__current_player)
        player_name = self.__players[self.__current_player].get_name()
        player_index_cells = [h.game_to_player_coord(cell) for cell in pieces_to_move]

        start_cell = input(COLORAMA_F[self.__current_player] +
                           f"{player_name}, choose piece to move from {sorted(player_index_cells)}: " +
                           Style.RESET_ALL).upper()
        if self._check_quit(start_cell):  # check if the player wants to quit
            self.__game_over = True
            return
        if self._validate_coordinate(start_cell):  # validate the input
            start_cell = h.player_to_game_coord(start_cell)
            if not self._validate_start_cell(start_cell):
                return self._get_start_cell()
            return start_cell
        else:  # if the input is invalid
            print("Invalid input. Please enter a valid cell.")
            return self._get_start_cell()

    def _highlight_legal_moves(self, start_cell: Cell) -> None:
        """ Prints the board with the legal moves from the start cell """
        legal_moves = self.__board.legal_moves_from_cell(start_cell, self.__game_mode)
        board_copy = copy.deepcopy(self.__board)
        for cell in legal_moves:
            if self._is_portals_mode() and cell in self.__board.get_portals():  # highlight portals
                board_copy.get_board()[cell] = (COLORAMA_B[self.__current_player] + Fore.LIGHTCYAN_EX
                                                + Style.BRIGHT + '@@' + Style.RESET_ALL)
            else:  # highlight legal moves
                board_copy.get_board()[cell] = COLORAMA_B[self.__current_player] + "[]" + Style.RESET_ALL
        print(board_copy)

    def _highlight_move_made(self, end_cell: Cell) -> None:
        """ Prints the board with the move made highlighted """
        board_copy = copy.deepcopy(self.__board)
        board_copy.get_board()[end_cell] = (COLORAMA_B[self.__current_player] +
                                            COLORAMA_F[self.__current_player] + "()" + Style.RESET_ALL)
        print(COLORAMA_F[self.__current_player] +
              f"{self.__players[self.__current_player].get_name()}'s move:" + Style.RESET_ALL)
        print(board_copy)

    def _get_end_cell(self, start_cell: Cell) -> Optional[Cell]:
        """ Gets the end cell for the move """
        self._highlight_legal_moves(start_cell)
        legal_moves = self.__board.legal_moves_from_cell(start_cell, self.__game_mode)
        player_index_cells = [h.game_to_player_coord(cell) for cell in legal_moves]
        end_cell = input(COLORAMA_F[self.__current_player] +
                         f"choose from legal moves: {sorted(player_index_cells)}: "
                         + Style.RESET_ALL).upper()
        if self._check_quit(end_cell):  # check if the player wants to quit
            self.__game_over = True
            return None
        if self._validate_coordinate(end_cell):  # validate the input
            end_cell = h.player_to_game_coord(end_cell)
            if not self._validate_end_cell_input(end_cell, legal_moves):
                return self._get_end_cell(start_cell)
            return end_cell
        else:  # if the input is invalid
            print("Invalid input. Please enter a valid cell.")
            return self._get_end_cell(start_cell)

    def _check_target_acquired(self, player_num: int) -> None:
        """ Replaces player's target to the next one if he has filled his current target """
        player_target = self.__players[player_num].get_target()
        if self.__board.get_board()[player_target] in self.__players[player_num].get_pieces():
            self.__players[player_num].add_cell_to_goal(player_target)
            self._set_player_target(player_num)

    def _save_move(self, start_cell: Cell, end_cell: Cell) -> None:
        """ Saves the move to the game log """
        move_log = (f"{self.__players[self.__current_player].get_name()} "
                    f"moved {start_cell} to {end_cell} at {time.strftime('%X')}")
        self.__game_log.append(move_log)

    def _get_move(self, player_num: int) -> None:
        """ Gets the move for the player depending on the player's kind """
        if self.__players[player_num].get_player_kind() == HUMAN:
            self._human_move()

        else:
            time.sleep(1)  # delay to make the computer's move visible
            if self.__players[player_num].get_player_kind() == EASY_BOT:
                self._random_computer_move()
            if self.__players[player_num].get_player_kind() == MEDIUM_BOT:
                self._greedy_computer_move()
            if self.__players[player_num].get_player_kind() == HARD_BOT:
                self._hard_computer_move()
            if self.__players[player_num].get_player_kind() == EXPERT_BOT:
                self._alpha_beta_move()

        board_state = {h.game_to_player_coord(cell): None if not piece else piece.get_color()
                       for cell, piece in self.__board.get_board().items()}
        self.__game_log.append(f"Current board state: {board_state}")

    def _make_move(self, start_cell: Cell, end_cell: Cell) -> None:
        """ Makes the move on the board. If the game is in portals mode
        and the end goal is a portal, the end cell is chosen randomly."""
        if self._is_portals_mode() and end_cell in self.__board.get_portals():
            end_cell = random.choice(self.__board.all_free_cells())
        start_piece = self.__board.get_board()[start_cell]
        self.__board.move_piece(start_piece, end_cell)
        self._check_target_acquired(self.__current_player)
        self._save_move(start_cell, end_cell)
        self._highlight_move_made(end_cell)

    def _human_move(self) -> None:
        """ Gets the human player's move and makes it ob the board"""
        start_cell = self._get_start_cell()
        if start_cell is None:
            return
        end_cell = self._get_end_cell(start_cell)
        if end_cell is None:
            return
        self._make_move(start_cell, end_cell)

    # FUNCTIONS FOR COMPUTER MOVES

    def _random_computer_move(self) -> None:
        """ Makes a random move for the easy computer player.
            If the piece is in the goal, it will not move. """
        cell_choices = [cell for cell in self._get_movable_pieces(self.__current_player)]
        if len(cell_choices) == 0:  # if there are no moves to make
            return
        start_cell = random.choice(cell_choices)
        legal_moves = list(self.__board.legal_moves_from_cell(start_cell, self.__game_mode))
        end_cell = random.choice(legal_moves)
        self._make_move(start_cell, end_cell)

    def _greedy_computer_move(self) -> None:
        """ Makes the immediate best move that minimizes the distance to the goal. """
        cell_choices = [cell for cell in self._get_movable_pieces(self.__current_player)]
        if len(cell_choices) == 0:  # if there are no moves to make
            return
        if self.__moves_played == 1:  # first move is always random
            return self._random_computer_move()
        else:
            min_score = float('inf')
            start_cell, end_cell = None, None
            current_goal = self.__players[self.__current_player].get_target()
            for start in cell_choices:
                for end in self.__board.legal_moves_from_cell(start, self.__game_mode):
                    score = self.__board.path_to_cell(end, current_goal)
                    if score > 100:  # if there is no path to the goal
                        score = h.distance(end, current_goal)
                    if score < min_score:
                        min_score = score
                        start_cell, end_cell = start, end

        self._make_move(start_cell, end_cell)

    def _hard_computer_move(self) -> None:
        """ At the early stages of the game, makes a move that minimizes the distance to the goal.
        Later, makes a move that minimizes the distance to the goal and layer goes to the path."""
        cell_choices = [cell for cell in self._get_movable_pieces(self.__current_player)]
        if len(cell_choices) == 0:  # if there are no moves to make
            return
        if self.__moves_played == 1:  # first move is always random
            return self._random_computer_move()
        elif self.__moves_played < 40:  # if the game is in the early stages
            max_score = -float('inf')
            start_cell, end_cell = None, None
            current_goal = self.__players[self.__current_player].get_target()
            for start in cell_choices:
                for end in self.__board.legal_moves_from_cell(start, self.__game_mode):
                    start_to_goal = h.distance(start, current_goal)
                    end_to_goal = h.distance(end, current_goal)
                    score = start_to_goal - end_to_goal
                    if end == current_goal:
                        score += 10
                    if score > max_score:
                        max_score = score
                        start_cell, end_cell = start, end

        else:  # if the game is in the late stages
            return self._greedy_computer_move()

        self._make_move(start_cell, end_cell)

    def _alpha_beta_move(self) -> None:
        """ Uses the alpha-beta algorithm to make the best move
            for the expert computer player """
        cell_choices = [cell for cell in self._get_movable_pieces(self.__current_player)]
        if len(cell_choices) == 0:  # if there are no moves to make
            return
        best_score, best_move = self._alpha_beta(
            self.__board, self.__current_player, self.__current_player,
            2, -float('inf'), float('inf'))
        if best_move is None:
            return
        start_cell, end_cell = best_move
        self._make_move(start_cell, end_cell)

    # FUNCTIONS FOR ALPHA-BETA ALGORITHM

    def _calculate_board_score(self, player: int, board: Board) -> float:
        """ Returns the score of the board according to current player. To be used in the alpha-beta algorithm """
        cur_player_cells = [cell for cell in board.get_board()
                            if board.get_board()[cell] and
                            board.get_board()[cell].get_color() ==
                            self.__players[player].get_player_color()]
        cur_player_dist = h.avg_distance(cur_player_cells, self.__players[player].get_target())
        score = 0
        for other_player in self.__players:
            if other_player != player:
                other_player_cells = [cell for cell in board.get_board()
                                      if board.get_board()[cell] and
                                      board.get_board()[cell].get_color() ==
                                      self.__players[other_player].get_player_color()]
                other_player_dist = h.avg_distance(other_player_cells, self.__players[other_player].get_target())
                score += other_player_dist - cur_player_dist
        return score

    def _is_game_over_for_alpha_beta(self, board: Board, current_player: int) -> bool:
        """ Returns True if the game is over for the alpha-beta algorithm """
        for cell in h.mult_cells(self.__houses[current_player], -1):
            if board.get_board()[cell]:
                if (board.get_board()[cell].get_color() !=
                        self.__players[current_player].get_player_color()):
                    return False
            return False
        return True

    @staticmethod
    def _sort_goals(house: set[Cell]) -> list[Cell]:
        """ Sorts the goals by distance from the house so that
            the computer can prioritize the furthest goal """
        distances = {h.mult_cell(cell, -1):
                     h.distance(cell, h.mult_cell(cell, -1))
                     for cell in house}
        return sorted(distances, key=distances.get, reverse=True)

    @staticmethod
    def _fake_move(fake_board: dict, start_cell: Cell, target_cell: Cell) -> None:
        """ Fake move to test if a move is valid """
        fake_board[target_cell] = fake_board[start_cell]
        fake_board[start_cell] = None

    @staticmethod
    def _fake_return(fake_board: dict, start_cell: Cell, target_cell: Cell) -> None:
        """ Fake move to test if a move is valid """
        fake_board[start_cell] = fake_board[target_cell]
        fake_board[target_cell] = None

    def _alpha_beta(self, board: Board, main_player: int, current_player: int,
                    depth: int, alpha: float, beta: float) -> (float, Optional[Cell]):
        """ Returns the best score for the player using the minimax algorithm """
        board_copy = copy.deepcopy(board)
        best_move = None
        all_moves = [(start, end) for start in self._get_movable_pieces(current_player)
                     for end in self.__board.legal_moves_from_cell(start, self.__game_mode)]
        is_over = self._is_game_over_for_alpha_beta(board_copy, main_player)

        if depth == 0 or is_over:
            score = self._calculate_board_score(main_player, board_copy)
            return score, None

        if main_player == current_player:  # maximizing player
            max_value = -float('inf')
            for start, end in all_moves:
                self._fake_move(board_copy.get_board(), start, end)
                next_player = current_player % self.__num_players + 1
                value, move = self._alpha_beta(board_copy, main_player,
                                               next_player, depth - 1,
                                               alpha, beta)
                if value > max_value:
                    max_value = value
                    best_move = start, end
                alpha = max(alpha, value)
                self._fake_return(board_copy.get_board(), start, end)
                if beta <= alpha:
                    break
            return max_value, best_move

        else:  # minimizing player
            min_value = float('inf')
            for start, end in all_moves:
                self._fake_move(board_copy.get_board(), start, end)
                next_player = current_player % self.__num_players + 1
                value, move = self._alpha_beta(board_copy, main_player,
                                               next_player, depth - 1,
                                               alpha, beta)
                if value < min_value:
                    min_value = value
                    best_move = start, end
                beta = min(beta, value)
                self._fake_return(board_copy.get_board(), start, end)
                if beta <= alpha:
                    break
            return min_value, best_move

    # FUNCTIONS FOR GAME ENDING

    def _no_moves_for_other_players(self, player_num: int) -> bool:
        """ Returns True if all other players have no moves to make """
        for player in self.__players:
            if player != player_num:
                if self._get_movable_pieces(player):
                    return False
        return True

    def _check_winner(self, player_num: int) -> bool:
        """ Checks if the player has won the game. The player wins if all his
            pieces are in the goal or if all other players have no moves to make. """
        return ((set(self.__players[player_num].pieces_in_goal())
                 == set(h.mult_cells(self.__houses[player_num], -1)))
                or self._no_moves_for_other_players(player_num))

    @staticmethod
    def _check_quit(user_input) -> bool:
        """ Quits the match """
        quit_game = user_input.lower()
        return quit_game == "quit"

    def _reset_game(self):
        """ Resets the game """
        self.__board.reset_board()
        self._reset_players_pieces()
        self.__current_player = 1
        self.__moves_played = 1

    def _reset_players_pieces(self) -> None:
        """ Moves the players' pieces back to their houses """
        for player_num in self.__players:
            self.__players[player_num].remove_all_pieces()
            player_pieces = self._generate_pieces(player_num)
            self.__players[player_num].add_pieces(player_pieces)
            self.__players[player_num].remove_pieces_in_goal()
            self.__board.add_pieces_to_board(self.__players[player_num])

    # FUNCTIONS FOR SAVING AND LOADING GAMES

    def _get_file_name(self) -> str:
        """ Returns the game log file name """
        return self.__game_log_file
