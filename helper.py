from constants import DIRECTIONS
from collections import deque
from typing import Optional

Cell = tuple[int, int]


def add_cells(cell_1: Cell, cell_2: Cell) -> Cell:
    """ Sums two cells """
    return cell_1[0] + cell_2[0], cell_1[1] + cell_2[1]


def mult_cell(cell: Cell, scalar: int) -> Cell:
    """ Multiplies a cell by a scalar """
    return cell[0] * scalar, cell[1] * scalar


def mult_cells(cells: list[Cell], scalar: int) -> list[Cell]:
    """ Multiplies a list of cells by a scalar """
    return [mult_cell(cell, scalar) for cell in cells]


def distance(cell1: Cell, cell2: Cell) -> float:
    """
    Returns the real distance from the start cell to the goal.
    It uses BFS to find the shortest path.
    """
    queue = deque([(cell1, 0)])  # The queue stores tuples of (cell, distance)
    visited = set()
    while queue:
        current_cell, dist = queue.popleft()
        if current_cell == cell2:  # If the goal is reached
            return dist
        if current_cell not in visited:  # If the cell has not been visited
            visited.add(current_cell)
            for direction in DIRECTIONS:
                destination = add_cells(current_cell, direction)
                if destination and destination not in visited:
                    queue.append((destination, dist + 1))


def avg_distance(cells: list[Cell], goal: Cell) -> float:
    """ Returns the average distance from all cells to the goal """
    return sum([distance(cell, goal) for cell in cells]) / len(cells)


def str_to_cell(cell_str: str) -> Optional[Cell]:
    """ Converts a string to a cell """
    try:
        cell_str = cell_str.replace('(', '').replace(')', '')
        x, y = cell_str.split(',')
        return int(x), int(y)
    except ValueError:
        print("Invalid input. Please enter a valid cell.")
        return None


def axial_to_offset(x: int, y: int) -> Cell:
    """ Converts axial coordinates to offset coordinates """
    return 2 * x + y, y


def offset_to_axial(col: int, row: int) -> Cell:
    """ Converts offset coordinates to axial coordinates """
    return (col - row) // 2, row


def coord_to_xn(coord: Cell) -> str:
    """ Converts a coordinate to a XN coordinate """
    x, y = coord
    letter = chr(77 + x)
    number = str(y + 9)
    return letter + number


def xn_to_coord(xn: str) -> Cell:
    """ Converts a XN coordinate to a coordinate """
    letter, number = xn[0], int(xn[1:])
    x = ord(letter) - 77
    y = number - 9
    return x, y


def player_to_game_coord(player_input: str) -> Cell:
    """ Converts a player's input to a game coordinate """
    return offset_to_axial(*xn_to_coord(player_input))


def game_to_player_coord(cell: Cell) -> str:
    """ Converts a game coordinate to a player's input """
    return coord_to_xn(axial_to_offset(*cell))
