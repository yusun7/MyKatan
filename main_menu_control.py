from menu_ui.main_menu import MainMenu
import create_game_control
import pygame
import user_data

class MainMenuControl:
    def __init__(self, main_screen, user: user_data.UserData):
        self.main_screen = main_screen
        self.user = user

        self.main_menu = MainMenu(main_screen, self.user)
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
                elif event.type == pygame.KEYDOWN:
                    self.main_menu.keyDownEvent(event)
                elif event.type == pygame.TEXTINPUT:
                    self.main_menu.textInputEvent(event)
                elif event.type == pygame.WINDOWRESTORED:
                    self.main_menu.need_update = True

            if not self.running:
                break

            self.main_menu.render()
            self.main_menu.update()

            self.handleNextMenuEvent()

            pygame.time.Clock().tick(60)

        return not self.app_quit

    def handleOptionEvent(self, event):
        self.main_menu.mouseDownEvent(event)

    def handleNextMenuEvent(self):
        if self.main_menu.create_game_notified and not self.main_menu.animation_in_progress:
            self.main_menu.create_game_notified = False
            create_game_menu = create_game_control.CreateGameControl(self.main_screen, self.user)
            self.app_quit = not create_game_menu.run()
            if self.app_quit:
                self.running = False
                self.app_quit = True
            else:
                self.main_menu.fade_in_frame = 0



