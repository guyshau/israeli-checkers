import pytest
from piece import Piece
from player import Player
from board import Board
from helper import *


# Test Piece class #

@pytest.fixture
def piece() -> Piece:
    return Piece(1, (0, 0))


def test_get_color_returns_correct_color(piece: Piece) -> None:
    assert piece.get_color() == 1
    assert Piece(2, (0, 0)).get_color() == 2
    assert Piece(59, (0, 0)).get_color() == 59


def test_get_current_location_returns_correct_location(piece: Piece) -> None:
    assert piece.get_current_location() == (0, 0)
    assert Piece(2, (1, 1)).get_current_location() == (1, 1)
    assert Piece(59, (2, 2)).get_current_location() == (2, 2)


def test_set_current_location_updates_location(piece: Piece) -> None:
    piece.set_current_location((1, 1))
    assert piece.get_current_location() == (1, 1)
    piece.set_current_location((2, 2))
    assert piece.get_current_location() == (2, 2)


# Test Player class #

@pytest.fixture
def player() -> Player:
    return Player(1, "Player1")


def test_get_name_returns_correct_name(player: Player) -> None:
    assert player.get_name() == "Player1"
    assert Player(1, "Player2").get_name() == "Player2"
    assert Player(1, "1").get_name() == "1"


def test_add_pieces_adds_correct_pieces(player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    assert player.get_pieces() == pieces


def test_get_player_color_returns_correct_color(player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    assert player.get_player_color() == 1


def test_remove_all_pieces_removes_all_pieces(player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    player.remove_all_pieces()
    assert player.get_pieces() == []


def test_get_pieces_returns_correct_pieces(player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    assert player.get_pieces() == pieces


def test_get_pieces_locations_returns_correct_locations(player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    assert player.get_pieces_locations() == [(0, 0), (1, 1)]


def test_add_single_piece_adds_correct_piece(player: Player) -> None:
    piece = Piece(1, (0, 0))
    player.add_single_piece(piece)
    assert player.get_pieces() == [piece]


def test_add_cell_to_goal_adds_correct_cell(player: Player) -> None:
    cell = (0, 0)
    player.add_cell_to_goal(cell)
    assert player.pieces_in_goal() == [cell]


def test_remove_pieces_in_goal_removes_all_pieces_in_goal(player: Player) -> None:
    cell = (0, 0)
    player.add_cell_to_goal(cell)
    player.remove_pieces_in_goal()
    assert player.pieces_in_goal() == []


# Test Board class #

@pytest.fixture
def board():
    return Board()


def test_initial_state_of_board(board: Board) -> None:
    assert len(board.get_board()) == 121
    assert all(value is None for value in board.get_board().values())


def test_add_pieces_to_board(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    assert board.get_board()[(0, 0)] == pieces[0]
    assert board.get_board()[(1, 1)] == pieces[1]


def test_reset_board(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (1, 1))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    board.reset_board()
    assert len(board.get_board()) == 121
    assert all(value is None for value in board.get_board().values())


def test_legal_moves_from_cell(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    assert board.legal_moves_from_cell((0, 0), 1) == {(0, 1), (-1, 1), (1, -1), (-1, 0), (1, 0), (0, -1)}


def test_distance_to_goal(board: Board, player: Player) -> None:
    assert board.path_to_cell((0, 0), (2, 2)) == 4
    assert board.path_to_cell((5, -4), (8, -4)) == 3
    assert board.path_to_cell((0, 0), (0, 0)) == 0
    assert board.path_to_cell((-1, -1), (-4, 8)) == 9
    pieces = [Piece(1, (0, 0))]
    player = Player(1, "Player1")
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    assert board.path_to_cell((3, 5), (0, 0)) == 10 ** 6


def test_move_piece(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    board.move_piece(pieces[0], (1, 1))
    assert board.get_board()[(1, 1)] == pieces[0]
    assert board.get_board()[(0, 0)] is None


def test_cell_content(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    assert board._cell_content((0, 0)) == pieces[0]


def test_check_single_move(board: Board, player: Player) -> None:
    assert board._check_single_step((0, 0), (1, 0)) == (1, 0)


def test_check_single_jump(board: Board, player: Player) -> None:
    pieces1 = [Piece(1, (0, 0))]
    player.add_pieces(pieces1)
    board.add_pieces_to_board(player)
    player2 = Player(2, "Player2")
    pieces2 = [Piece(2, (1, 0))]
    player2.add_pieces(pieces2)
    board.add_pieces_to_board(player2)
    player3 = Player(3, "Player3")
    pieces3 = [Piece(3, (-1, 0))]
    player3.add_pieces(pieces3)
    board.add_pieces_to_board(player3)
    assert board._check_single_jump((0, 0), (1, 0)) == (2, 0)
    assert board._check_single_jump((-1, 0), (1, 0)) is None


def test_check_long_jump(board: Board, player: Player) -> None:
    pieces1 = [Piece(1, (0, 0))]
    player.add_pieces(pieces1)
    board.add_pieces_to_board(player)
    player2 = Player(2, "Player2")
    pieces2 = [Piece(2, (1, 0))]
    player2.add_pieces(pieces2)
    board.add_pieces_to_board(player2)
    player3 = Player(3, "Player3")
    pieces3 = [Piece(3, (-1, 0))]
    player3.add_pieces(pieces3)
    board.add_pieces_to_board(player3)
    assert board._check_long_jump((0, 0), (1, 0)) == (2, 0)
    assert board._check_long_jump((-2, 0), (1, 0)) == (2, 0)


def test_search_jumps_short(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (2, 0)),
              Piece(1, (-1, 0)), Piece(1, (-2, 0)),
              Piece(1, (1, -1)), Piece(1, (2, -1)),
              Piece(1, (0, -2)), Piece(1, (0, 1)),
              Piece(1, (-2, 2)), Piece(1, (-2, 3)),
              Piece(1, (-3, 4))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    assert (board._search_jumps((3, 0), False) ==
            {(1, 0), (3, -2), (1, -2), (-1, -2), (-1, 2), (-3, 2), (3, 0)})


def test_search_jumps_long(board: Board, player: Player) -> None:
    pieces = [Piece(1, (0, 0)), Piece(1, (2, 0)),
              Piece(1, (-1, 0)), Piece(1, (-2, 0)),
              Piece(1, (1, -1)), Piece(1, (2, -1)),
              Piece(1, (0, -2)), Piece(1, (0, 1)),
              Piece(1, (-2, 2)), Piece(1, (-2, 3)),
              Piece(1, (-3, 4)), Piece(1, (1, -2))]
    player.add_pieces(pieces)
    board.add_pieces_to_board(player)
    print(board)
    assert (board._search_jumps((3, 0), True) ==
            {(0, -3), (1, -3), (2, -3), (3, -2), (3, -1), (0, -1), (-1, -1), (-2, -1), (-3, 0),
             (-2, 1), (-1, 1), (1, 1), (0, 2), (-1, 2), (-3, 2), (-3, 3), (-2, 4), (-3, 5), (-4, 5),
             (2, -2), (-3, 1), (2, 1), (-1, 3), (-4, 4), (3, 0), (1, 0), (-1, -2)})


# Test helper functions #

def test_add_cells() -> None:
    assert add_cells((1, 2), (3, 4)) == (4, 6)
    assert add_cells((1, 2), (-3, -4)) == (-2, -2)
    assert add_cells((1, 2), (0, 0)) == (1, 2)
    assert add_cells((0, 0), (0, 0)) == (0, 0)


def test_mult_cell() -> None:
    assert mult_cell((2, 3), 2) == (4, 6)
    assert mult_cell((2, 3), -2) == (-4, -6)
    assert mult_cell((2, 3), 0) == (0, 0)
    assert mult_cell((2, 3), 1) == (2, 3)


def test_mult_cells() -> None:
    assert mult_cells([(1, 2), (3, 4)], 2) == [(2, 4), (6, 8)]
    assert mult_cells([(1, 2), (3, 4)], -2) == [(-2, -4), (-6, -8)]
    assert mult_cells([(1, 2), (3, 4)], 0) == [(0, 0), (0, 0)]
    assert mult_cells([(1, 2), (3, 4)], 1) == [(1, 2), (3, 4)]


def test_distance() -> None:
    assert distance((0, 0), (1, 1)) == 2
    assert distance((0, 0), (0, 0)) == 0
    assert distance((4, -8), (-2, 0)) == 8
    assert distance((4, -8), (-4, -4)) == 8


def test_avg_distance() -> None:
    assert avg_distance([(0, 0), (1, 1)], (1, 1)) == 1
    assert avg_distance([(0, 0), (1, 1)], (0, 0)) == 1
    assert avg_distance([(4, -8), (-2, 0)], (0, 0)) == 5


def test_str_to_cell() -> None:
    assert str_to_cell("(1,2)") == (1, 2)
    assert str_to_cell("(-1,-2)") == (-1, -2)
    assert str_to_cell("(0,0)") == (0, 0)
    assert str_to_cell("(1,0)") == (1, 0)
    assert str_to_cell("john") is None


def test_axial_to_offset() -> None:
    assert axial_to_offset(1, 2) == (4, 2)
    assert axial_to_offset(0, 0) == (0, 0)
    assert axial_to_offset(-1, 2) == (0, 2)
    assert axial_to_offset(0, -1) == (-1, -1)
    assert axial_to_offset(-5, 2) == (-8, 2)


def test_offset_to_axial() -> None:
    assert offset_to_axial(4, 2) == (1, 2)
    assert offset_to_axial(0, 0) == (0, 0)
    assert offset_to_axial(0, 2) == (-1, 2)
    assert offset_to_axial(-1, -1) == (0, -1)
    assert offset_to_axial(-8, 2) == (-5, 2)


def test_coord_to_xn() -> None:
    assert coord_to_xn((1, 2)) == "N11"
    assert coord_to_xn((0, 0)) == "M9"
    assert coord_to_xn((-1, 2)) == "L11"
    assert coord_to_xn((-7, 3)) == "F12"


def test_xn_to_coord() -> None:
    assert xn_to_coord("M11") == (0, 2)
    assert xn_to_coord("M9") == (0, 0)
    assert xn_to_coord("L11") == (-1, 2)
    assert xn_to_coord("F12") == (-7, 3)


def test_player_to_game_coord() -> None:
    assert player_to_game_coord("M11") == (-1, 2)
    assert player_to_game_coord("M9") == (0, 0)
    assert player_to_game_coord("L11") == (-2, 2)
    assert player_to_game_coord("E11") == (-5, 2)


def test_game_to_player_coord() -> None:
    assert game_to_player_coord((-1, 2)) == "M11"
    assert game_to_player_coord((0, 0)) == "M9"
    assert game_to_player_coord((-2, 2)) == "K11"
    assert game_to_player_coord((-5, 2)) == "E11"

