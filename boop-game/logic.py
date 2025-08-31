import random
from board import Board

class BoopAI:
    def __init__(self):
        self.description = 'aggressive'

    def get_graduation_choice(self, options: list, current_player: int, board: Board):
        if not board.has_cats(current_player):
            for option in options:
                if len(option) == 3:
                    return option
        else:
            for option in options:
                if len(option) == 8:
                    return option
        return self.choose_from_options(options)

    def get_piece_choice(self, options: list, current_player: int, board: Board):
        if "cat" in options:
            return "cat"
        return self.choose_from_options(options)
    
    def get_placement_choice(self, options: list, current_player: int, board: Board):
        space_values = [self.cell_mapping(space) + self.proximity_mapping(space, current_player, board) for space in options]
        total_value = sum(space_values)
        weights = [value/total_value for value in space_values]
        return random.choices(options, weights)[0]

    def choose_from_options(self, options: list):
        return random.choice(options)

    def cell_mapping(self, space: tuple[int, int]) -> int:
        if (space[0] == 1 or space[0] == 6) and (space[1] == 1 or space[1] == 6):
            return 0 # corners
        if space[0] == 1 or space[0] == 6 or space[1] == 1 or space[1] == 6:
            return 1 # edges
        if space[0] == 2 or space[0] == 5 or space[1] == 2 or space[1] == 5:
            return 2 # center edges
        return 3 # center
    
    def proximity_mapping(self, space, current_player, board):
        opposing_player = (current_player + 1) % 2
        value = 0
        opponent_spaces = board.get_occupied(opposing_player)
        player_spaces = board.get_occupied(current_player)
        for opponent_space in opponent_spaces:
            if abs(space[0] - opponent_space[0]) == 1 or abs(space[1] - opponent_space[1]) == 1:
                value += 1
            if abs(space[0] - opponent_space[1]) == 1 or abs(space[1] - opponent_space[0]) == 1:
                value += 1
        for player_space in player_spaces:
            if abs(space[0] - player_space[0]) == 2 or abs(space[1] - player_space[1]) == 2:
                value += 1
            if abs(space[0] - player_space[1]) == 2 or abs(space[1] - player_space[0]) == 2:
                value += 1
                if board.get_value(player_space) == 2:
                    value += 2
        return value