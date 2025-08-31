from player import PlayerList, Player
from logic import BoopAI
from game import Game
import os

class Menu:
    def __init__(self):
        options = ["Play", "Player Menu", "Quit"]
        self.player_list = PlayerList()
        self.players = []
        while True:
            self.clear_terminal()
            print("Boop. - Main Menu")
            for i, option in enumerate(options):
                print(f"{i+1}. {option}")
            choice = input("Enter your choice: ")
            if choice == "1":
                self.start_game()
            elif choice == "2":
                self.player_menu()
            elif choice == "3":
                break
    
    def player_menu(self):
        while True:
            self.clear_terminal()
            print("Boop. - Player Menu")
            if len(self.players) > 0:
                print("\tCurrent Players:")
                for player in self.players:
                    print(f"\t{player['name']}")
            print("Player Menu:")
            options = ["Create Player",
                        "Load Player",
                        "Remove Player",
                        "Back"]
            for i, option in enumerate(options):
                print(f"{i+1}. {option}")
            choice = input("Enter your choice: ")
            if choice == "1":
                self.create_player()
            elif choice == "2":
                player = self.load_player()
                if player is not None:
                    if player not in self.players:
                        self.players.append(player)
            elif choice == "3":
                self.remove_player_menu()
            else:
                break
    
    def create_player(self):
        print("Create player credentials")
        name = input("Enter player name: ")
        password = int(input("Enter password: "))
        return self.player_list.create_player(name, password)
    
    def load_player(self):
        print("Enter player credentials")
        name = input("Enter player name: ")
        password = int(input("Enter password: "))
        return self.player_list.load_player(name, password)
    
    def remove_player_menu(self):
        self.clear_terminal()
        print("Select a player to remove:")
        for i,player in enumerate(self.players):
            print(f"{i+1}. {player.get_name()}")
        print(f"{len(self.players)+1}. Back")
        choice = input("Enter your choice: ")
        if choice.isdigit() and int(choice) < len(self.players):
            self.players.pop(int(choice)-1)
    
    def start_game(self):
        self.clear_terminal()
        game = Game()
        game_players = [Player(player['name'], player['rating']) for player in self.players]
        while len(game_players) < 2:
            ai = Player("AI", 1000)
            ai.set_logic(BoopAI())
            game_players.append(ai)

        game.load_players(game_players[0], game_players[1])
        game.load_board()
        winner = game.start_game()
        if winner == 0:
            winner_rating, loser_rating = self.player_list(rate_game())

    def clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')