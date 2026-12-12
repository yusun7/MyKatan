import pygame
import game
import user_data

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class PlayerSlot:
    def __init__(self, id: int):
        self.id = id
        self.player_type = game.Player.Type.UNKNOWN
        self.name = ""

    def setPlayerName(self, name: str):
        self.name = name

    def setPlayerType(self, player_type: game.Player.Type):
        self.player_type = player_type
        if player_type == game.Player.Type.BOT:
            self.player_name = f"BOT {self.id}"
        elif player_type == game.Player.Type.LOCAL or player_type == game.Player.Type.REMOTE:
            self.player_name = f"GUEST {self.id}"

class CreateGameMenu:
    def __init__(self, main_screen: pygame.Surface, user: user_data.UserData):
        self.main_screen = main_screen
        self.user = user
        self.screen_width = main_screen.get_rect().width
        self.screen_height = main_screen.get_rect().height

        self.player_slots = [PlayerSlot(i) for i in range(4)]
        self.player_slots[0].setPlayerType(game.Player.Type.LOCAL)
        self.player_slots[0].setPlayerName(user.name)

        self.need_update = True
        self.render_boxes:list[pygame.Rect] = []

        # 背景图层
        self.background_screen = pygame.Surface((self.screen_width, self.screen_height))
        self.background = self._create_background()

        # 菜单图层
        self.menu_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)

    def render(self):
            mouse_pos = pygame.mouse.get_pos()

            # 渲染标题
            if self.need_update:
                self.background_screen.blit(self.background, (0, 0))
                self.addRenderBox(self.background_screen.get_rect())

            # 渲染操作界面
            # if self.need_update or self.create_game_hover != self.create_game_rect.collidepoint(mouse_pos):
            #     pass

            self.need_update = False
    def update(self):
        for rect in self.render_boxes:
            self.main_screen.blit(self.background_screen, rect, rect)
            self.main_screen.blit(self.menu_screen, rect, rect)
        if len(self.render_boxes) > 0:
            pygame.display.update(self.render_boxes)

        self.render_boxes.clear()

    def mouseDownEvent(self, event: pygame.event.Event) -> bool:
        if event.button == LEFT_BUTTON:
            pass

        return False

    def addRenderBox(self, render_box: pygame.Rect):
        self.render_boxes.append(render_box)

    def addRenderBoxes(self, render_boxes: list):
        self.render_boxes.extend(render_boxes)

    def _create_background(self) -> pygame.Surface:
        background = pygame.Surface((self.screen_width, self.screen_height))
        screen_top_color = (255, 250, 209)
        screen_bottom_color = (255, 255, 255)
        for y in range(self.screen_height):
            t = y / max(1, self.screen_height - 1)
            color = (
                int(screen_top_color[0] + (screen_bottom_color[0] - screen_top_color[0]) * t),
                int(screen_top_color[1] + (screen_bottom_color[1] - screen_top_color[1]) * t),
                int(screen_top_color[2] + (screen_bottom_color[2] - screen_top_color[2]) * t),
            )
            pygame.draw.line(background, color, (0, y), (self.screen_width, y))

        return background