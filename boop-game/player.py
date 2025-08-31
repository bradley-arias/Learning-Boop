from logic import BoopAI
from board import Board
import random
import pickle

class Player:
    """
    A class to represent a player in the game. Players are collections of pieces.

    Attributes:
        number (int): The player number.
        kitten_pool (list): A list of kitten pieces.
        cat_pool (list): A list of cat pieces.
        symbol (str): The symbol of the player.
    """

    def __init__(self, name: str, rating: int):
        self.player_name = name
        self.player_rating = rating
        self.logic = None

    def __str__(self):
        return f"Player {self.player_number} with {self.player_symbol} kittens"

    def get_name(self):
        """
        Return the player number.
        """
        return self.player_name
    
    def get_rating(self):
        """
        Return the player rating.
        """
        return self.player_rating

    def determine_placement_coordinates(self, options: list, current_player: int, board: Board):
        if self.logic is not None:
            return self.logic.get_placement_choice(options, current_player, board)
        return self.choose_from_options(options)

    def determine_graduation_choice(self, options: list, current_player: int, board: Board):
        if self.logic is not None:
            return self.logic.get_graduation_choice(options, current_player, board)
        return self.choose_from_options(options)

    def determine_piece_selection(self, options: list, current_player: int, board: Board):
        if self.logic is not None:
            return self.logic.get_piece_choice(options, current_player, board)
        return self.choose_from_options(options)

    def set_logic(self, logic: BoopAI):
        """
        Set the AI for the player.
        """
        self.logic = logic

    def choose_from_options(self, options):
        """
        Presents the player with a list of options and allows them to choose one.
        """
        for i,option in enumerate(options):
            print(f"{i}: {option}")
        choice = input("Choose a piece from the options above.\n")
        if choice.isdigit() and int(choice) < len(options):
            return options[int(choice)]
        return random.choice(options)

    def is_logic(self):
        """
        Return whether the player is an AI.
        """
        return self.logic is not None
    
    def remove_logic(self):
        """
        Remove the AI from the player.
        """
        self.logic = None

class PlayerList():
    def __init__(self):
        self.load_player_list()
    
    def load_player_list(self):
        try:
            with open('player_list.pkl', 'rb') as file:
                player_list = pickle.load(file)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            player_list = {}
        self.player_list = player_list

    def create_player(self, name: str, password: str):
        self.load_player_list()
        if name in self.player_list:
            return "Player already exists."
        player = {'name': name, 'password': password, 'games': 0, 'wins': 0, 'rating': 1000}
        self.player_list[name] = player
        self.save_players()
        return "Player added."
    
    def load_player(self, name: str, password: str) -> dict:
        self.load_player_list()
        try:
            player = self.player_list[name]
            if player['password'] != password:
                player = None
                print("Incorrect password.")
        except KeyError:
            player = None
            print("Player does not exist.")
        return player
    
    def check_player(self, name: str):
        self.load_player_list()
        if name not in self.player_list:
            return "Player does not exist."
        player = self.player_list[name]
        return f'Rating: {player["rating"]}, Games: {player["games"]}, Wins: {player["wins"]}'
    
    def save_players(self):
        with open('player_list.pkl', 'wb') as file:
            pickle.dump(self.player_list, file)
    
    def update_ratings(self, winner: 'str', loser: 'str', outcome: list['int', 'int']):
        self.load_player_list()
        rating_one = self.player_list[winner]['rating']
        rating_two = self.player_list[loser]['rating']
        prob_b = 1.0 / (1 + 10 ** ((rating_two - rating_one) / 400.0))
        prob_a = 1.0 / (1 + 10 ** ((rating_one - rating_two) / 400.0))

        self.player_list[winner] = rating_one + 32 * (outcome - prob_a)
        self.player_list[loser] = rating_two + 32 * ((1 - outcome) - prob_b)
        self.save_players()
        