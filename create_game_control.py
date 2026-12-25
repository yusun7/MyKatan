from menu_ui.create_game_menu import CreateGameMenu
import game
import game_control
import pygame
import random
import user_data

class CreateGameControl:
    def __init__(self, main_screen:pygame.Surface, user: user_data.UserData):
        self.main_screen = main_screen
        self.user = user
        self.create_game_menu = CreateGameMenu(main_screen, user)
        self.running = True
        self.app_quit = False

    def run(self) -> bool:
        while (self.running):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.app_quit = True
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handleOptionEvent(event)
                elif event.type == pygame.WINDOWRESTORED:
                    self.create_game_menu.need_update = True

            if not self.running:
                break

            self.create_game_menu.render()
            self.create_game_menu.update()
            self.handleNextMenuEvent()

            pygame.time.Clock().tick(60)

        return not self.app_quit

    def handleOptionEvent(self, event):
        self.create_game_menu.mouseDownEvent(event)

    def handleNextMenuEvent(self):
        # 等淡出动画放完再切换
        if self.create_game_menu.animation_in_progress:
            return

        if self.create_game_menu.menu_close_notified:
            self.create_game_menu.menu_close_notified = False
            self.running = False
        elif self.create_game_menu.start_game_notified:
            self.create_game_menu.start_game_notified = False
            self.running = False
            players = self.setupGame()
            print(players)

            game = game_control.GameControl(players)
            self.app_quit = not game.run()

    def setupGame(self) -> list[game.Player]:
        players = []
        
        player_slots = [ player_slot for player_slot in self.create_game_menu.player_slots if player_slot.player_type != game.Player.Type.UNKNOWN ]
        random.shuffle(player_slots)
        for player_id, player_slot in enumerate(player_slots):
            players.append(game.Player(player_id, player_slot.player_type, player_slot.color, name=player_slot.name, is_host=(player_slot.name==self.user.name and player_slot.player_type == game.Player.Type.LOCAL)))

        return players