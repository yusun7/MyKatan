import pygame

import main_menu_control
import user_data

def main():
    user = user_data.UserData("data.json")

    pygame.init()
    screen_width = 900
    screen_height = 650
    main_screen = pygame.display.set_mode((screen_width, screen_height))
    menu_control = main_menu_control.MainMenuControl(main_screen, user)
    menu_control.run()

if __name__ == "__main__":
    main()