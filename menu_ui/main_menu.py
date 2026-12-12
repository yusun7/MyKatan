import pygame
import user_data

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class MainMenu:
    def __init__(self, main_screen: pygame.Surface, user: user_data.UserData):
        self.main_screen = main_screen
        self.user = user
        self.screen_width = main_screen.get_rect().width
        self.screen_height = main_screen.get_rect().height

        self.need_update = True
        self.render_boxes:list[pygame.Rect] = []
        self.create_game_notified = False

        # 背景图层
        self.background_screen = pygame.Surface((self.screen_width, self.screen_height))
        self.background = pygame.image.load("picture/catan_the_game.png").convert_alpha()
        self.background = self._resize_image(self.background)
        self.background_rect = self.background.get_rect(center=self.main_screen.get_rect().center)
        self.background_screen.blit(self.background, self.background_rect)

        # 菜单图层
        self.menu_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)

        # 标题字体
        self.title_font = pygame.font.Font(
            "font/title.ttf", int(min(self.screen_width * 0.18, self.screen_height * 0.25))
        )
        self.subtitle_font = pygame.font.Font(None, int(self.screen_height * 0.055))

        # 标题图案
        self.title_img = self._createTitleImage(self.title_font, "CATAN")
        self.subtitle_img = self._createTitleImage(self.subtitle_font, "THE GAME")

        # 标题位置
        self.title_rect = self.title_img.get_rect(
            center=(self.screen_width / 2, self.screen_height * 0.30)
        )
        self.subtitle_rect = self.subtitle_img.get_rect(
            center=(self.screen_width / 2, self.title_rect.bottom)
        )

        # 菜单按钮
        self.button_font = pygame.font.Font("font/menu.otf", int(self.screen_height * 0.045))
        self.button_hover_font = pygame.font.Font("font/menu.otf", int(self.screen_height * 0.05))
        hover_color = (30, 200, 30)

        self.create_game_button = self.button_font.render("CREATE GAME", True, (0, 0, 0))
        self.create_game_rect = self.create_game_button.get_rect(center=(self.screen_width / 2, self.screen_height * 3 / 5))
        self.create_game_button_hovered = self.button_hover_font.render("CREATE GAME", True, hover_color)
        self.create_game_hovered_rect = self.create_game_button_hovered.get_rect(center=self.create_game_rect.center)
        self.create_game_hover = False

        # 用户名按钮
        self.user_name_font = pygame.font.Font(None, int(self.screen_height * 0.045))
        self.user_name_text = self.user_name_font.render(f"Player Name: {user.name}", True, (0, 0, 0))
        self.user_name_rect = self.user_name_text.get_rect(bottomleft=(10, self.screen_height - 10))
        self.user_name_hover = False

        self.user_name_pannel_active = False
        

    def render(self):
        mouse_pos = pygame.mouse.get_pos()

        # 渲染标题
        if self.need_update:
            self.background_screen.blit(self.background, self.background_rect)
            self.addRenderBox(self.background_rect)

            self.menu_screen.blit(self.title_img, self.title_rect)
            self.menu_screen.blit(self.subtitle_img, self.subtitle_rect)
            self.addRenderBoxes([self.title_rect, self.subtitle_rect])

        # 渲染创建游戏按钮
        if self.need_update or self.create_game_hover != self.create_game_rect.collidepoint(mouse_pos):
            self.create_game_hover = self.create_game_rect.collidepoint(mouse_pos)
            self.menu_screen.fill((0,0,0,0), self.create_game_hovered_rect)
            self.addRenderBox(self.create_game_hovered_rect)
            if self.create_game_hover:
                self.menu_screen.blit(self.create_game_button_hovered, self.create_game_hovered_rect)
            else:
                self.menu_screen.blit(self.create_game_button, self.create_game_rect)

        if self.need_update or self.user_name_hover != self.user_name_rect.collidepoint(mouse_pos):
            self.user_name_hover = self.user_name_rect.collidepoint(mouse_pos)
            self.menu_screen.fill((0,0,0,0), self.user_name_rect)
            self.addRenderBox(self.user_name_rect)
            if self.user_name_hover:
                self.menu_screen.fill((255, 240, 170, 200), self.user_name_rect)
                self.menu_screen.blit(self.user_name_text, self.user_name_rect)
            else:
                self.menu_screen.fill((255, 255, 255, 100), self.user_name_rect)
                self.menu_screen.blit(self.user_name_text, self.user_name_rect)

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
            if self.create_game_rect.collidepoint(event.pos):
                self.need_update = True
                self.create_game_notified = True

        return False

    def addRenderBox(self, render_box: pygame.Rect):
        self.render_boxes.append(render_box)

    def addRenderBoxes(self, render_boxes: list):
        self.render_boxes.extend(render_boxes)

    def _resize_image(self, image: pygame.Surface) -> pygame.Surface:
        image_width, image_height = image.get_size()
        scale = max(self.screen_width / image_width, self.screen_height / image_height)
        image = pygame.transform.smoothscale(
            image, (int(image_width * scale), int(image_height * scale))
            )
        return image

    def _createTitleImage(self, font: pygame.font.Font, text_str: str) -> pygame.Surface:
        """生成带金色渐变的标题图案"""
        text = font.render(text_str, True, (255, 255, 255))
        TITLE_GOLD_TOP = (255, 240, 170)
        TITLE_GOLD_BOTTOM = (184, 124, 20)
        size = text.get_size()
        gradient = pygame.Surface(size, pygame.SRCALPHA)
        height = size[1]
        for y in range(height):
            t = y / max(1, height - 1)
            color = (
                int(TITLE_GOLD_TOP[0] + (TITLE_GOLD_BOTTOM[0] - TITLE_GOLD_TOP[0]) * t),
                int(TITLE_GOLD_TOP[1] + (TITLE_GOLD_BOTTOM[1] - TITLE_GOLD_TOP[1]) * t),
                int(TITLE_GOLD_TOP[2] + (TITLE_GOLD_BOTTOM[2] - TITLE_GOLD_TOP[2]) * t),
                255,
            )
            pygame.draw.line(gradient, color, (0, y), (size[0], y))

        # 白色的文字遮罩乘上渐变，得到金色渐变文字
        text.blit(gradient, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        return text
