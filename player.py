from piece import Piece

Cell = tuple[int, int]


class Player:
    """ A class representing a player """

    def __init__(self, kind: int, name: str, score=0) -> None:
        """
        Create a player object
        :param kind: Human (0), Easy Bot (1), Medium Bot (2), Hard Bot (3), Expert Bot (4)
        :param name: player's name
        :param score: player's score
        """
        self.__kind = kind
        self.__name = name
        self.__pieces = []
        self.__pieces_in_goal = []
        self.__target = None
        self.__score = score

    # API

    def add_pieces(self, pieces: list[Piece]) -> None:
        """ Adds the player's pieces """
        self.__pieces.extend(pieces)

    def remove_all_pieces(self) -> None:
        """ Removes all the player's pieces """
        self.__pieces = []

    def get_player_kind(self) -> int:
        """ Returns player's kind """
        return self.__kind

    def get_name(self) -> str:
        """ Returns player's name """
        return self.__name

    def get_pieces(self) -> list:
        """ Returns the player's pieces """
        return self.__pieces

    def get_pieces_locations(self) -> list[Cell]:
        """ Returns the player's pieces' locations """
        return [piece.get_current_location() for piece in self.__pieces]

    def add_single_piece(self, piece: Piece) -> None:
        """ Adds a single cell that was moved """
        self.__pieces.append(piece)

    def add_win(self):
        """ Adds a point to player's score if won """
        self.__score += 1

    def get_score(self) -> int:
        """ Returns the player's score """
        return self.__score

    def set_target(self, goal: Cell) -> None:
        """ Sets the player's target """
        self.__target = goal

    def get_target(self) -> Cell:
        """ Returns the player's target """
        return self.__target

    def pieces_in_goal(self) -> list[Cell]:
        """ Returns the player's pieces in goal """
        return self.__pieces_in_goal

    def remove_pieces_in_goal(self) -> None:
        """ Removes the player's pieces in goal """
        self.__pieces_in_goal = []

    def add_cell_to_goal(self, cell: Cell) -> None:
        """ Adds a piece to the player's pieces in goal """
        self.__pieces_in_goal.append(cell)

    def get_player_color(self) -> int:
        """ Returns the player's color """
        if len(self.__pieces) > 0:
            return self.__pieces[0].get_color()

