from menu_ui.create_game_menu import CreateGameMenu
import pygame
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
            pygame.time.Clock().tick(60)

        return not self.app_quit

    def handleOptionEvent(self, event):
        self.create_game_menu.mouseDownEvent(event)
        if self.create_game_menu.menu_close_notified:
            self.running = False
        