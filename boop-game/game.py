from board import Board, Piece
from player import Player
import random
from datetime import datetime
import os
import numpy as np

class Game:
    def __init__(self):
        self.turn = None
        self.players = None
        self.board = None
        self.game_log = {}
        self.game_over = False
        self.current_player = None
        self.turn_report = True
    
    def load_players(self, player_one: Player, player_two: Player):
        """
        """
        self.players = {0:player_one, 1:player_two}
    
    def load_board(self):
        """
        """
        self.board = Board()
    
    def toggle_log(self):
        """
        """
        self.log = not self.log
    
    def clear_terminal(self):
        """
        """
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_game_state(self):
        """
        """
        self.board.print_board()

    def display_game_stats(self):
        print("Boop.")
        print(f"Turn: {self.turn}")
        print(f"Player 0: {self.players[0].get_name()} ({self.players[0].get_rating()})")
        print(f"\tKittens: {self.board.num_kittens(0)}, Cats: {self.board.num_cats(0)}")
        print(f"Player 1: {self.players[1].get_name()} ({self.players[1].get_rating()})")
        print(f"\tKittens: {self.board.num_kittens(1)}, Cats: {self.board.num_cats(1)}")
        print()

    def start_game(self):
        """
        """
        self.turn = 1
        self.current_player = random.choice([0, 1])
        self.run_game()
    
    def run_game(self):
        """
        """
        while not self.game_over:
            selection, coordinates, graduation_options = self.play_turn()

            self.game_log[self.turn] = self.log_turn(selection, coordinates, graduation_options)
            if self.game_over:
                self.end_game()
                break
            else:
                self.turn += 1
                self.current_player = (self.current_player + 1) % 2
    
    def end_game(self):
        """
        """
        self.clear_terminal()
        self.display_game_stats()
        self.display_game_state()
        index = self.current_player
        print(f"Player {index}: {self.players[index].get_name()} ({self.players[index].get_rating()}) has won!")
        self.save_log()
        return self.current_player

    def log_turn(self, piece, coordinates, graduation_options) -> dict:
        """
        """
        if len(graduation_options) > 0:
            log = {
                'player': self.current_player,
                'piece': piece,
                'coordinates': coordinates,
                'graduation_options': graduation_options
                }
        else:
            log = {
                'player': self.current_player,
                'piece': piece,
                'coordinates': coordinates
                }
        return log

    def save_log(self):
        """
        """
        turns = self.game_log.keys()
        stream = ""
        for n in turns:
            turn = self.game_log[n]
            stream += f"Player {turn['player']} placed {turn['piece']} at {turn['coordinates']}"
            if 'graduation_options' in turn:
                stream += f" and graduated {turn['graduation_options']}"
            stream += "\n"
        filename = f"./games/game_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt"

        with open(filename, 'w') as file:
            file.write(stream)

    def play_turn(self):
        """
        """
        self.clear_terminal()
        self.display_game_stats()
        self.display_game_state()
        player = self.players[self.current_player]
        piece_options = self.build_piece_options()

        if len(piece_options) < 2:
            selection = piece_options[0]
        else:
            selection = player.determine_piece_selection(piece_options, self.current_player, self.board)

        piece = self.board.pop_pool(self.current_player, selection)
        empty_spaces = self.board.get_empty()
        coordinates = player.determine_placement_coordinates(empty_spaces, self.current_player, self.board)
        self.place_piece(piece, coordinates)
        
        self.clear_terminal()
        self.display_game_stats()
        self.display_game_state()
        if self.turn_report: input(f"Player {self.current_player} placed {selection} at {coordinates}...")

        final_graduation = []
        if len(self.board.get_occupied(self.current_player)) >= 3:
            graduation_options, self.game_over = self.build_graduation_options()
            if not self.game_over:
                if len(graduation_options) > 0:
                    if len(graduation_options) == 1:
                        graduation_options = graduation_options[0]
                    else:
                        graduation_options = player.determine_graduation_choice(graduation_options, self.current_player, self.board)
                    if len(graduation_options) > 3:
                        final_graduation = [player.determine_graduation_choice(graduation_options, self.current_player, self.board)]
                    else:
                        final_graduation = graduation_options
                    self.execute_graduation(final_graduation)
    
        if len(final_graduation) > 0:
            self.clear_terminal()
            self.display_game_stats()
            self.display_game_state()
            if self.turn_report: input(f"Player {self.current_player} graduated {final_graduation}...")

        return selection, coordinates, final_graduation

    def execute_graduation(self, graduation: list):
        """
        """
        for space in graduation:
            piece = self.board.pop_piece(space)
            piece.graduate()
            self.board.return_pool(piece)

    def build_piece_options(self):
        player = self.current_player
        options = []
        print(self.board.has_kittens(player))
        if self.board.has_kittens(player):
            options.append("kitten")
        if self.board.has_cats(player):
            options.append("cat")
        assert len(options) > 0, "Player has no pieces to play."
        return options
    
    def build_graduation_options(self):
        """
        """
        player = self.current_player
        graduation_options = []
        game_over = False
        player_occupied = self.board.get_occupied(player)
        if len(player_occupied) == 8:
            for space in player_occupied:
                if self.board.get_value(space) == 2:
                    game_over = True
            graduation_options.append(player_occupied)
            assert len(graduation_options) == 1, "Player has no graduation options."

        for occupied_space in player_occupied:
            graduation_lines = self.graduation_lines(occupied_space)
            for line in graduation_lines:
                space_one = line[0]
                space_two = line[1]
                if space_one in player_occupied and space_two in player_occupied:
                    for space in [space_one, occupied_space, space_two]:
                        if self.board.get_value(space) == 2:
                            game_over = True
                    graduation_options.append([space_one, occupied_space, space_two])
        return graduation_options, game_over
    
    def graduation_lines(self, space: tuple[int, int]):
        lines = [
            [(space[0] - 1, space[1]), (space[0] + 1, space[1])],
            [(space[0], space[1] - 1), (space[0], space[1] + 1)],
            [(space[0] - 1, space[1] - 1), (space[0] + 1, space[1] + 1)],
            [(space[0] + 1, space[1] - 1), (space[0] - 1, space[1] + 1)]
            ]
        return lines
    
    def place_piece(self, piece: Piece, coordinates: tuple[int, int]) -> bool:
        """
        Places a piece on the board and boops adjacent spaces.
        """
        self.board.set_piece(piece, coordinates)
        self.boop(piece, coordinates)
    
    def boop(self, piece: Piece, coordinates: tuple[int, int]):
        piece_value = piece.get_value()
        booped_spaces, back_spaces = self.booped_lines(coordinates)
        occupied_spaces = self.board.get_occupied()
        empty_spaces = self.board.get_empty()
        for booped_space, back_space in zip(booped_spaces, back_spaces):
            if booped_space in occupied_spaces:
                if self.compare_values(piece_value, booped_space):
                    if back_space not in occupied_spaces:
                        booped_piece = self.board.pop_piece(booped_space)
                        if booped_piece is not None:
                            if back_space in empty_spaces:
                                self.board.set_piece(booped_piece, back_space)
                            else:
                                self.board.return_pool(booped_piece)
    
    def compare_values(self, value: int, space: tuple[int, int]) -> bool:
        """
        """
        space_value = self.board.get_value(space)
        if value >= space_value:
            return True
        return False

    def adjacent_spaces(self, space: tuple[int, int], adjust: int = 1):
        """
        Returns adjacent spaces. If adjust is 0, returns spaces directly adjacent to the given space.
        """
        spaces = [
            (space[0] - adjust, space[1]),
            (space[0] + adjust, space[1]),
            (space[0], space[1] - adjust),
            (space[0], space[1] + adjust),
            (space[0] - adjust, space[1] - adjust),
            (space[0] + adjust, space[1] + adjust),
            (space[0] - adjust, space[1] + adjust),
            (space[0] - adjust, space[1] + adjust)
            ]
        return spaces

    def booped_lines(self, space):
        booped_spaces = self.adjacent_spaces(space)
        back_spaces = self.adjacent_spaces(space, 2)
        return booped_spaces, back_spaces