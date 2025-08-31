import numpy as np

class Piece:
    def __init__(self, symbol: str, owner: int):
        self.value = 1
        self.symbol = symbol.lower()
        self.owner = owner

    def graduate(self):
        """
        Graduate the piece to a cat.
        """
        self.value = 2
        self.symbol = self.symbol.upper()

    def get_symbol(self):
        """
        Return the symbol of the piece.
        """
        return self.symbol

    def get_value(self):
        """
        Return the value of the piece.
        """
        return self.value

    def get_owner(self):
        """
        Return player number of the piece.
        """
        return self.owner

    def __str__(self):
        """
        Return a string representation of the piece.
        """
        if self.value == 1:
            return f"{self.symbol.lower()}"
        return f"{self.symbol.upper()}"
    
    def __repr__(self):
        return self.__str__()

class Cell:
    """
    A class to represent a cell on the board. Cells can contain a piece.
    Attributes:
        coordinates (tuple[int, int]): The coordinates of the cell.
        piece (Cats): The piece in the cell.
    """
    def __init__(self, coordinates: tuple[int, int]):
        self.coordinates = coordinates
        self.piece = None
        self.symbol = "   "

    def get_owner(self):
        """
        Return the owner id of the piece in the cell.
        """
        if self.piece is None:
            return None
        return self.piece.get_owner()

    def is_empty(self):
        """
        Return True if the cell is empty, False otherwise.
        """
        return self.piece is None

    def set_piece(self, piece):
        """
        Set the piece in the cell.
        """
        self.piece = piece

    def get_piece(self):
        """
        Return the piece in the cell.
        """
        return self.piece

    def pop_piece(self):
        """
        Remove the piece from the cell and return it.
        """
        piece = self.piece
        self.piece = None
        return piece

    def get_value(self):
        """
        Return the value of the piece in the cell.
        """
        if self.piece is None:
            return 0
        return self.piece.get_value()

    def __str__(self):
        """
        Return a string representation of the cell.
        """
        if self.piece is None:
            return "   "
        return f" {self.piece} "
    
    def __repr__(self):
        """
        Return a string representation of the cell.
        """
        return self.__str__()

class Board(Cell):
    """
    A class to represent the board. The board contains cells, which can contain pieces.
    Attributes:
        spaces (list[tuple[int, int]]): The coordinates of the spaces on the board.
        cells (list[Cell]): The cells on the board.
        players (list[Player]): The players on the board.
    """

    def __init__(self):
        self.x_labels = list(range(1, 7))
        self.y_labels = list(range(1, 7))
        self.spaces = [(x, y) for x in self.x_labels for y in self.y_labels]
        self.cells = {space:Cell(space) for space in self.spaces}
        self.game_over = False
        self.pieces = {
            0:{'kitten':[Piece("a", 0) for _ in range(8)], 'cat':[]},
            1:{'kitten':[Piece("b", 1) for _ in range(8)], 'cat':[]}
            }

    def return_piece(self, piece: Piece):
        owner = piece.get_owner()
        if piece.get_value() == 1:
            self.kitten_pool[owner].append(piece)
        else:
            self.cat_pool[owner].append(piece)

    def num_kittens(self, player: int) -> int:
        """
        Return True if the player has kittens in the pool, False otherwise.
        """
        return len(self.pieces[player]['kitten'])
    
    def num_cats(self, player: int) -> int:
        """
        Return True if the player has cats in the pool, False otherwise.
        """
        return len(self.pieces[player]['cat'])

    def has_kittens(self, player: int) -> bool:
        """
        Return True if the player has kittens in the pool, False otherwise.
        """
        return len(self.pieces[player]['kitten']) > 0

    def has_cats(self, player: int) -> bool:
        """
        Return True if the player has cats in the pool, False otherwise.
        """
        return len(self.pieces[player]['cat']) > 0

    def get_cell(self, space: tuple[int, int]) -> Cell:
        """
        Return the cell at a given space.
        """
        return self.cells[space]

    def get_owner(self, space: tuple[int, int] = None) -> int:
        """
        Return the owner of the piece in the cell at a given space.
        """
        return self.get_cell(space).get_owner()

    def get_value(self, space: tuple[int, int] = None) -> int:
        """
        Returns the value of the piece in the cell given a space.
        """
        return self.get_cell(space).get_value()

    def get_empty(self) -> list[tuple[int, int]]:
        """
        Return a list of empty cells.
        """
        return [space for space in self.cells.keys() if self.cells[space].is_empty()]

    def get_occupied(self, player: int = None) -> list[tuple[int, int]]:
        """
        Return a list of occupied cells. If a player is given, return a list of cells occupied by that player.
        """
        if player is None:
            return [space for space in self.cells.keys() if not self.cells[space].is_empty()]
        occupied = self.get_occupied()
        player_occupied = []
        for space in occupied:
            if player == self.cells[space].get_owner():
                player_occupied.append(space)
        return player_occupied

    def return_pool(self, piece: Piece):
        owner = piece.get_owner()
        if piece.get_value() == 1:
            self.pieces[owner]['kitten'].append(piece)
        self.pieces[owner]['cat'].append(piece)

    def get_piece(self, space: tuple[int, int] = None) -> Piece:
        """
        Return the piece in the cell at a given space.
        """
        return self.get_cell(space).get_piece()

    def pop_piece(self, space: tuple[int, int] = None):
        """
        Remove the piece from the cell at a given space.
        """
        return self.get_cell(space).pop_piece()

    def set_piece(self, piece: Piece, space: tuple[int, int] = None) -> None:
        """
        Add a piece to the cell at a given space.
        """
        return self.get_cell(space).set_piece(piece)

    def pop_pool(self, player: int, piece: str) -> Piece:
        """
        Remove a piece from the pool.
        """
        return self.pieces[player][piece].pop()

    def vectorize(self):
        """
        Vectorize the board.
        """
        # get first player for value perspective
        player = list(self.players.keys())[0]
        matrix = np.zeros((6, 6), dtype=int)
        for space, cell in self.cells.items():
            if cell.get_piece() is not None:
                if cell.get_piece().get_owner_id() == player:
                    matrix[space[1]-1, space[0]-1] = cell.get_value()
                else:
                    matrix[space[1]-1, space[0]-1] = -cell.get_value()
        return matrix
    
    def load_vectorized(self, matrix: np.ndarray):
        """
        Load a vectorized board.
        """
        for space, cell in self.cells.items():
            cell.set_piece(None)
        for y in range(6):
            for x in range(6):
                if matrix[y, x] != 0:
                    self.add_piece((x+1, y+1), matrix[y, x])
        print(self)

    def print_board(self):
        """
        Print the board.
        """
        print(self)

    def __str__(self):
        board = "     1   2   3   4   5   6\n"
        board += "  ===========================\n"
        for y in self.y_labels:
            board += f"{y} "
            board += "||"
            for x in self.x_labels:
                cell = self.get_cell((x, y))
                board += f"{cell}|"
                if x == self.x_labels[-1]:
                    board += f"| {y}"
            if y != self.y_labels[-1]:
                board += "\n  ||---+---+---+---+---+---||\n"
            else:
                board += "\n  ===========================\n"
        board += "     1   2   3   4   5   6\n"
        return board
    
    def __repr__(self):
        return self.__str__()