Cell = tuple[int, int]


class Piece:
    """ A class representing a piece in the game """

    def __init__(self, color: int, start_location: Cell) -> None:
        """ Create a piece object """
        self.__current_location = start_location
        self.__color = color

    def get_color(self) -> int:
        """ Returns the piece's color """
        return self.__color

    def get_current_location(self) -> Cell:
        """ Returns the piece's current location """
        return self.__current_location

    def set_current_location(self, new_location: Cell) -> None:
        """ Sets the piece's current location """
        self.__current_location = new_location

