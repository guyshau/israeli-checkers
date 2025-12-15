from piece import Piece
from player import Player
from constants import FULL_BOARD, DIRECTIONS, NEUTRAL_ZONE, COLORAMA_F, PORTAL_ZONE
import helper as h
from collections import deque
from colorama import Fore, Style
from typing import Optional
import random

Cell = tuple[int, int]


class Board:
    """ A class representing the game board """

    def __init__(self, portals_mode=False) -> None:
        """
        Creates a new empty board
        self.__board = a dictionary where keys are cells and values are Piece or None
        self.__portals = True if the game mode is Portals
        """
        self.__board: dict = {cell: None for cell in FULL_BOARD}
        self.__portals_mode = portals_mode
        self.__portals = None

    def __str__(self) -> str:
        """ Returns a string representation of the board """
        board_str = ''
        for y in range(9, -9, -1):
            board_line = ' ' * (y + 9) if y == 9 else f"{y + 9}" + ' ' * (
                        y + 9) if 0 < y < 9 else f"{y + 9}" + ' ' + ' ' * (y + 9)
            for x in range(-9, 9):
                cell = (x, y)
                if cell in self.__board:
                    content = self.__board[cell]
                    if content is None:
                        if cell in NEUTRAL_ZONE:
                            if self.__portals_mode and cell in self.__portals:
                                board_line += Fore.LIGHTCYAN_EX + Style.BRIGHT + '@@' + Style.RESET_ALL
                            else:
                                board_line += Fore.LIGHTWHITE_EX + '[]' + Style.RESET_ALL
                        else:
                            board_line += Fore.CYAN + '[]' + Style.RESET_ALL
                    elif isinstance(content, Piece):
                        player_color = content.get_color()
                        board_line += COLORAMA_F[player_color] + Style.BRIGHT + '()' + Style.RESET_ALL
                    else:
                        board_line += content
                else:
                    board_line += '  '
            board_str += board_line + '\n'
        letters = ' ' * 17 + Fore.CYAN + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + Style.RESET_ALL
        return letters + board_str + letters

    # API

    def generate_portals(self) -> None:
        """ Generates the portals """
        num_portals = random.randint(3, 6)
        self.__portals = random.sample(list(PORTAL_ZONE), num_portals)

    def set_portals(self, portals: list[Cell]) -> None:
        """ Sets the portals """
        self.__portals = portals

    def get_portals(self) -> list[Cell]:
        """ Returns the portals """
        return self.__portals

    def add_pieces_to_board(self, player: Player) -> None:
        """ Adds player's pieces (by color) to the board """
        for piece in player.get_pieces():
            piece_location = piece.get_current_location()
            self.__board[piece_location] = piece

    def get_board(self) -> dict:
        """ Returns the board """
        return self.__board

    def reset_board(self) -> None:
        """ Resets the board """
        self.__board = {cell: None for cell in FULL_BOARD}

    def legal_moves_from_cell(self, start_cell: Cell, game_mode: int) -> set[Optional[Cell]]:
        """ Returns a set of all legal moves of a single piece on the board.
            If fast_mode is True, the function checks for long jumps. """
        if game_mode == 2:
            return self._legal_fast_moves(start_cell)
        if game_mode == 4:
            return self._legal_push_moves(start_cell)
        else:
            return self._legal_regular_moves(start_cell)

    def path_to_cell(self, start_cell: Cell, end_cell: Cell) -> int:
        """ Returns the distance from the start cell to the end cell.
            It uses BFS to find the shortest path. """
        queue = deque([(start_cell, 0)])  # The queue stores tuples of (cell, distance)
        visited = set()
        while queue:
            current_cell, dist = queue.popleft()
            if current_cell == end_cell:  # If the goal is reached
                return dist
            if current_cell not in visited:  # If the cell has not been visited
                visited.add(current_cell)
                for direction in DIRECTIONS:
                    destination = self._check_single_step(current_cell, direction)
                    if destination and destination not in visited:
                        queue.append((destination, dist + 1))

        return 10 ** 6  # Return a large number if there is no path to the goal

    def move_piece(self, piece: Piece, target_cell: Cell) -> None:
        """ Moves a piece on the board """
        piece_location = piece.get_current_location()
        self.__board[target_cell] = self._cell_content(piece_location)
        self.__board[piece_location] = None
        piece.set_current_location(target_cell)

    def all_free_cells(self) -> list[Cell]:
        """ Returns a list of all free cells on the board that are not portals """
        return [cell for cell, content in self.__board.items() if
                content is None and cell not in self.__portals]

    # FUNCTIONS FOR GETTING PIECES ON BOARD

    def _cell_content(self, cell: Cell) -> Optional[Piece]:
        """ Returns the cell's content: a Piece or None if empty """
        return self.__board[cell]

    # FUNCTIONS FOR MOVING PIECES ON BOARD

    def _check_single_step(self, start_cell: Cell, direction: Cell) -> Optional[Cell]:
        """ Returns the destination if a move is possible in the given direction """
        destination = h.add_cells(start_cell, direction)
        if destination in self.__board and self._cell_content(destination) is None:
            return destination

    def _check_single_jump(self, start_cell: Cell, direction: Cell) -> Optional[Cell]:
        """ Returns the destination if the jump is possible in the given direction """
        neighbor = h.add_cells(start_cell, direction)
        jump_cell = h.add_cells(neighbor, direction)
        if (neighbor in self.__board and self._cell_content(neighbor) is not None
                and jump_cell in self.__board and self._cell_content(jump_cell) is None):
            return jump_cell

    def _check_long_jump(self, start_cell: Cell, direction: Cell) -> Optional[Cell]:
        """ Recursively checks if a long jump is possible in the given direction """
        neighbor = h.add_cells(start_cell, direction)
        if neighbor in self.__board and self._cell_content(neighbor) is not None:
            jump_cell = h.add_cells(neighbor, direction)
            if jump_cell not in self.__board:
                return None
            elif self._cell_content(jump_cell) is None:
                return jump_cell
            else:
                return self._check_long_jump(neighbor, direction)

    def _search_jumps(self, start_cell: Cell, fast_mode: bool, jumps=None) -> list[Optional[Cell]]:
        """ Recursively checks all possible jumps from the given cell """
        if jumps is None:  # The first call
            jumps = set()
        for direction in DIRECTIONS:  # Check all directions
            if fast_mode:  # Check for long jumps
                jump_destination = self._check_long_jump(start_cell, direction)
            else:  # Check for single jumps
                jump_destination = self._check_single_jump(start_cell, direction)
            if jump_destination and jump_destination not in jumps:
                jumps.add(jump_destination)
                self._search_jumps(jump_destination, fast_mode, jumps)  # Recursion
        return jumps

    def _check_pushers(self, start_cell: Cell, push_direction: Cell) -> int:
        """ Returns the number of pushers to a given direction, Pushers are pieces in
            a row that can push the piece in the start cell in the given direction. """
        pushers = 0
        push_from = h.mult_cell(push_direction, -1)  # The direction to push from
        while True:
            pusher = h.add_cells(start_cell, push_from)
            if pusher in self.__board and self._cell_content(pusher) is not None:
                pushers += 1
                start_cell = pusher
            else:
                return pushers

    def _legal_push_moves(self, start_cell: Cell) -> set[Optional[Cell]]:
        """ Returns a set of all legal push moves of a single piece on the board. """
        moves = set()
        for direction in DIRECTIONS:
            destination = self._check_single_step(start_cell, direction)
            if destination:
                moves.add(destination)
            pushers = self._check_pushers(start_cell, direction)  # Check how many pushers
            current_cell = start_cell
            for distance in range(1, pushers + 2):
                destination = h.add_cells(current_cell, direction)
                if destination in self.__board and self._cell_content(destination) is None:
                    moves.add(destination)
                    current_cell = destination
                else:
                    break
        return moves

    def _legal_regular_moves(self, start_cell: Cell) -> set[Optional[Cell]]:
        """ Returns a set of all legal regular moves of a single piece on the board. """
        moves = set()
        for direction in DIRECTIONS:
            destination = self._check_single_step(start_cell, direction)
            if destination:
                moves.add(destination)
            else:
                jump_destination = self._check_single_jump(start_cell, direction)
                if jump_destination:
                    moves.add(jump_destination)
                    moves.update(self._search_jumps(jump_destination, False, moves))
        return moves

    def _legal_fast_moves(self, start_cell: Cell) -> set[Optional[Cell]]:
        """ Returns a set of all legal fast moves of a single piece on the board. """
        moves = set()
        for direction in DIRECTIONS:
            destination = self._check_single_step(start_cell, direction)
            if destination:
                moves.add(destination)
            else:
                jump_destination = self._check_long_jump(start_cell, direction)
                if jump_destination:
                    moves.add(jump_destination)
                    moves.update(self._search_jumps(jump_destination, True, moves))
        return moves
