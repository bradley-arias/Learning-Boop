from board import Board
from player import Player
from pieces import Piece
from boop_ai import BoopAI
from game import Game

class GhostBoopAI(BoopAI):
    def get_ghost_placement_coordinates(self, options: list):
        return self.choose_from_options(options)

    def get_ghost_choice(self, options: list):
        return self.choose_from_options(options)

class GhostPiece(Piece):
    def __init__(self, owner_id: int, ghost_symbol: str):
        super().__init__(ghost_symbol, owner_id)
        self.value = 3
        self.orientation = None

class GhostPlayer(Player):
    def __init__(self, player_number: int, player_symbol: str, ghost_symbol: str):
        super().__init__(player_number, player_symbol)
        self.ghost_symbol = ghost_symbol.upper()
        self.ghost_piece = GhostPiece(player_number, ghost_symbol)

    def pop_ghost_piece(self):
        """
        Pop the ghost piece from the player's pool.
        """
        piece = self.ghost_piece
        self.ghost_piece = None
        return piece

    def get_ghost_symbol(self):
        """
        Return the symbol of the ghost piece.
        """
        return self.ghost_symbol

    def return_ghost_piece(self, piece):
        self.orientation = None
        self.ghost_piece = piece

    def get_ghost_choice(self, options: list):
        if self.ai is not None:
            return self.ai.get_ghost_choice(options)
        return self.choose_from_options(options)

    def get_ghost_placement_coordinates(self, options: list):
        if self.ai is not None:
            return self.ai.get_ghost_placement_coordinates(options)
        return self.choose_from_options(options)

class Stitch:
    """
    A class to represent a stitch, which sit between the cells of the board.
    """
    def __init__(self, orientation: str, lane: int, segment: int):
        self.piece = None
        self.orientation = orientation
        if orientation == "horizontal":
            self.symbol = "---"
        else:
            self.symbol = "|"
        self.lane = lane
        self.segment = segment

    def pop_piece(self):
        piece = self.piece
        self.piece = None
        if self.orientation == "horizontal":
            self.symbol = "---"
        else:
            self.symbol = "|"
        return piece

    def is_empty(self):
        return self.piece is None

    def set_piece(self, piece):
        self.piece = piece
        if self.orientation == "horizontal":
            self.symbol = f"-{piece}-"
        else:
            self.symbol = f"{piece}"

    def __str__(self):
        return self.symbol

    def __repr__(self):
        return self.__str__()
    
class HalloweenBoard(Board, Stitch):
    def __init__(self, players: dict[int, Player]):
        super().__init__(players)
        self.lanes = [1, 2, 3, 4, 5]
        self.segments = [1, 2, 3, 4, 5, 6]
        self.horizontal_stitches = {y : {i : Stitch('horizontal', y, i) for i in self.segments} for y in self.lanes}
        self.vertical_stitches = {x : {i : Stitch('vertical', x, i) for i in self.segments} for x in self.lanes}
        self.ghost_paths = {player.get_player_number() : [] for player in players.values()}

    def stitch_empty(self, lane: int, segment: int, orientation: str):
        if orientation == "horizontal":
            return self.get_horizontal_stitch(lane, segment).is_empty()
        return self.get_vertical_stitch(lane, segment).is_empty()

    def get_stitch(self, lane: int, segment: int, orientation: str):
        if orientation == "horizontal":
            return self.get_horizontal_stitch(lane, segment)
        return self.get_vertical_stitch(lane, segment)

    def get_horizontal_stitch(self, lane: int, segment: int):
        return self.horizontal_stitches[lane][segment]

    def get_vertical_stitch(self, lane: int, segment: int):
        return self.vertical_stitches[lane][segment]

    def add_ghost_piece(self, player: Player, lane: int, segment: int, orientation: str):
        """
        Add a ghost piece to the board.
        """
        stitch = self.get_stitch(lane, segment, orientation)
        stitch.set_piece(player.ghost_piece)
        ghost_path = self.generate_ghost_path(lane, segment, orientation)
        self.ghost_paths[player.get_player_number()] = ghost_path

    def ghost_movement(self, player_id: int):
        """
        Ghost move forward one stitch. If opponent ghost is on the stitch, the ghost is moved to the space after the opponent ghost.
        If a ghost reaches the end of the lane, it is removed from the board and returned to the player's pool.
        """
        ghost_path = self.ghost_paths[player_id]
        current_stitch = self.get_stitch(ghost_path[0][0], ghost_path[0][1], ghost_path[0][2])
        piece = current_stitch.pop_piece()
        ghost_path.pop(0)

        if len(ghost_path) == 0:
            self.players[player_id].return_ghost_piece(piece)
            return
        
        next_stitch = self.get_stitch(ghost_path[0][0], ghost_path[0][1], ghost_path[0][2])
        while not next_stitch.is_empty():
            ghost_path.pop(0)
            if len(ghost_path) == 0:
                self.players[player_id].return_ghost_piece(piece)
            else:
                next_stitch = self.get_stitch(ghost_path[0][0], ghost_path[0][1], ghost_path[0][2])

        self.ghost_paths[player_id] = ghost_path
        next_stitch.set_piece(piece)
        self.ghost_boop(next_stitch.lane, next_stitch.segment, next_stitch.orientation)

    def lane_orientation_match(self, orientation: str, opponent_orientation: str):
        horizontal = orientation == "right" or orientation == "left"
        opponent_horizontal = opponent_orientation == "right" or opponent_orientation == "left"

        vertical = orientation == "up" or orientation == "down"
        opponent_vertical = opponent_orientation == "up" or opponent_orientation == "down"
        return horizontal == opponent_horizontal or vertical == opponent_vertical
    
    def generate_ghost_path(self, lane: int, segment: int, orientation: str):
        """
        Generate the path of a ghost piece.
        """
        stitches = [(lane, x, orientation) for x in self.segments]
        if segment == self.segments[-1]:
            stitches = stitches[::-1]
        return stitches

    def get_ghost_boop_spaces(self, lane: int, segment: int, orientation: str):
        if orientation == "horizontal":
            upper = (lane, segment)
            lower = (lane + 1, segment)
        else:
            upper = (lane, segment)
            lower = (lane + 1, segment)
        return upper, lower

    def get_slices_cells(self, lane: int, segment: int, orientation: str):
        spaces_one, spaces_two = self.get_slices_spaces(lane, segment, orientation)
        return [self.get_cell(space) for space in spaces_one], [self.get_cell(space) for space in spaces_two]

    def get_ghost_start_stitches(self):
        left_horizontal_stitches = [self.get_horizontal_stitch(lane, 1) for lane in self.lanes]
        right_horizontal_stitches = [self.get_horizontal_stitch(lane, 6) for lane in self.lanes]
        top_vertical_stitches = [self.get_vertical_stitch(lane, 1) for lane in self.lanes]
        bottom_vertical_stitches = [self.get_vertical_stitch(lane, 6) for lane in self.lanes]
        start_stitches = left_horizontal_stitches + right_horizontal_stitches + top_vertical_stitches + bottom_vertical_stitches
        for stitch in start_stitches:
            if not stitch.is_empty():
                start_stitches.remove(stitch)
        return start_stitches

    def ghost_piece_stitch(self, player: Player):
        """
        Returns the stitch that holds the player's ghost piece.
        """
        for lane in self.lanes:
            for segment in self.segments:
                stitch = self.get_stitch(lane, segment, "horizontal")
                if not stitch.is_empty():
                    piece = stitch.get_piece()
                    if piece.owner == player:
                        return stitch
    
    def pop_ghost_piece(self, player: Player):
        """
        Removes the player's ghost piece from the board and returns it to the player's pool.
        """
        stitch = self.ghost_piece_stitch(player)
        piece = stitch.pop_piece()
        player.return_ghost_piece(piece)

    def ghost_landing_space(self, coordinates, direction, orientation):
        occupied_spaces = self.get_occupied_spaces()
        if direction == 'upper':
            if orientation == 'horizontal':
                initial = (coordinates[0], coordinates[1] - 1)
                while initial in occupied_spaces:
                    initial = (initial[0], initial[1] - 1)
            else:
                initial = (coordinates[0] - 1, coordinates[1])
                while initial in occupied_spaces:
                    initial = (initial[0] - 1, initial[1])
        else:
            if orientation == 'horizontal':
                initial = (coordinates[0], coordinates[1] + 1)
                while initial in occupied_spaces:
                    initial = (initial[0], initial[1] + 1)
            else:
                initial = (coordinates[0] + 1, coordinates[1])
                while initial in occupied_spaces:
                    initial = (initial[0] + 1, initial[1])
        return initial

    def ghost_boop(self, lane: int, segment: int, orientation: str):
        occupied_spaces = self.get_occupied_spaces()
        upper_space, lower_space = self.get_ghost_boop_spaces(lane, segment, orientation)
        if upper_space in occupied_spaces:
            upper_piece = self.pop_space_piece(upper_space)
            upper_landing_space = self.ghost_landing_space(upper_space, 'upper', orientation)
            if upper_landing_space in self.spaces:
                self.boop_piece(upper_piece, upper_landing_space)
            else:
                self.players[upper_piece.get_owner_id()].return_ghost_piece(upper_piece)

        if lower_space in occupied_spaces:
            lower_piece = self.pop_space_piece(lower_space)
            lower_landing_space = self.ghost_landing_space(lower_space, 'lower', orientation)
            if lower_landing_space in self.spaces:
                self.boop_piece(lower_piece, lower_landing_space)
            else:
                self.players[lower_piece.get_owner_id()].return_ghost_piece(lower_piece)
    
    def __str__(self):
        board = "     1   2   3   4   5   6\n"
        board += "  ===========================\n"
        for y in self.y_labels:
            board += f"{y} "
            board += "||"
            for x in self.x_labels:
                cell = self.get_space_cell((x, y))
                board += f"{cell}"

                if x in self.lanes:
                    stitch = self.get_stitch(x, y, "vertical")
                    board += f"{stitch}"
            
            board += "||\n"
            if y != self.y_labels[-1]:
                board += "  ||"
                for x in self.segments:
                    stitch = self.get_stitch(y, x, "horizontal")
                    board += f"{stitch}"
                    if x != self.segments[-1]:
                        board += "+"
                board += f"|| H{y}\n"
            else:
                board += "  ===========================\n"
        board += "       V1  V2  V3  V4  V5\n"
        return board

class HalloweenGame(Game):
    def __init__(self, player_one_number: int, player_two_number: int):
        super().__init__(player_one_number, player_two_number)
        self.title = "BOOoop. - Board Game"
        self.players = {player_one_number: GhostPlayer(player_one_number, 'a', 'g'), player_two_number: GhostPlayer(player_two_number, 'b', 'w')}
        self.board = HalloweenBoard(self.players)

    def play_turn(self, player: GhostPlayer):
        self.clear_terminal()
        self.display_game_state()
        success = False
        while not success:
            selection = self.determine_piece_selection(player)
            piece = self.pop_player_piece(player, selection)
            coordinates = self.determine_placement_coordinates(player)
            success = self.place_piece(player, piece, coordinates)
        
        self.display_game_state()
        input(f"Placed at {coordinates}...")
    
        if len(self.board.ghost_paths[player.get_player_number()]) == 0:
            selection = self.determine_ghost_selection(player)
            if selection == 'y':
                edge_stitches = self.board.get_ghost_start_stitches()
                stitch = player.get_ghost_placement_coordinates(edge_stitches)
                lane, segment, orientation = stitch.lane, stitch.segment, stitch.orientation
                self.place_ghost_piece(player, lane, segment, orientation)
                self.display_game_state()
                input(f"Ghost placed at {lane}, {segment}, {orientation}...")
        else:
            self.board.ghost_movement(player.get_player_number())
            self.display_game_state()
            input(f"Ghost moved to {self.board.ghost_paths[player.get_player_number()][0]}...")

        final_graduation = None
        graduation_options, winner = self.board.graduation_check(player)
        if not winner:
            graduation_choice = None
            if len(graduation_options) > 1:
                graduation_choice = player.get_graduation_choice(graduation_options)
            elif len(graduation_options) == 1:
                graduation_choice = graduation_options[0]

            if graduation_choice is not None:
                final_graduation = self.execute_graduation(player, graduation_choice)
        self.display_game_state()
        input(f"Graduation {final_graduation}...")

        self.game_log[self.turn] = {"turn player": player.get_player_number(),
                            "move": (piece, coordinates),
                            "board": self.board.vectorize_board,
                            "graduation": final_graduation if final_graduation else None,
                            "winner": player.get_player_number() if winner else None}
        
        return winner

    def determine_ghost_selection(self, player: GhostPlayer):
        options = ['y', 'n']
        return player.get_ghost_choice(options)

    def determine_ghost_placement_coordinates(self, player: GhostPlayer):
        stitches = self.board.get_ghost_start_stitches()
        stitch = player.get_ghost_placement_coordinates(stitches)
        return stitch.lane, stitch.segment, stitch.orientation
    
    def set_ai(self, player_number: int):
        self.players[player_number].set_ai(BoopAI_Ghost())

    def place_ghost_piece(self, player, lane, segment, orientation):
        self.board.add_ghost_piece(player, lane, segment, orientation)