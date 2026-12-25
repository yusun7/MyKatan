import pygame
import user_data

import menu_ui.text_box as text_box

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

# —— 用户名面板 ——
USER_NAME_HINT_TEXT = "ENTER NEW NAME"
USER_NAME_CONFIRM_TEXT = "CONFIRM"
USER_NAME_CLOSE_TEXT = "CLOSE"

PANEL_COLOR = (242, 230, 201)               # 面板：羊皮纸色（不透明，每帧直接盖住旧内容）
PANEL_BORDER_COLOR = (184, 124, 20)         # 面板：金色边框
PANEL_HINT_COLOR = (110, 70, 25)
PANEL_TEXT_COLOR = (74, 44, 16)
PANEL_BUTTON_HOVER_COLOR = (30, 200, 30)
PANEL_OVERLAY_COLOR = (0, 0, 0, 140)        # 面板后面的半透明遮罩
PANEL_PADDING = 24

class MainMenu:
    FADE_IN_LENGTH = 15
    FADE_OUT_LENGTH = 10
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

        self.cover_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        self.fade_in_frame = 0
        self.fade_out_frame = 0
        self.animation_in_progress = True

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
        self.user_name_pannel_need_update = True

        # 用户名面板字体
        self.pannel_font = pygame.font.Font("font/menu.otf", int(self.screen_height * 0.032))
        self.text_box_font = pygame.font.Font("font/menu.otf", int(self.screen_height * 0.04))
        self.pannel_button_font = pygame.font.Font("font/menu.otf", int(self.screen_height * 0.038))

        self.user_name_hint_img = self.pannel_font.render(USER_NAME_HINT_TEXT, True, PANEL_HINT_COLOR)
        self.confirm_button_img = self.pannel_button_font.render(USER_NAME_CONFIRM_TEXT, True, PANEL_TEXT_COLOR)
        self.confirm_button_hover_img = self.pannel_button_font.render(USER_NAME_CONFIRM_TEXT, True, PANEL_BUTTON_HOVER_COLOR)
        self.close_button_img = self.pannel_button_font.render(USER_NAME_CLOSE_TEXT, True, PANEL_TEXT_COLOR)
        self.close_button_hover_img = self.pannel_button_font.render(USER_NAME_CLOSE_TEXT, True, PANEL_BUTTON_HOVER_COLOR)

        # 面板大小由内容算出来：上下内边距 + 提示 + 输入框 + 按钮 + 间距
        pannel_width = int(self.screen_width * 0.42)
        text_box_height = int(self.screen_height * 0.075)
        pannel_height = (PANEL_PADDING * 2 + self.user_name_hint_img.get_height() + 16
                         + text_box_height + 32 + self.confirm_button_img.get_height())
        self.user_name_pannel_rect = pygame.Rect(0, 0, pannel_width, pannel_height)
        self.user_name_pannel_rect.center = (self.screen_width / 2, self.screen_height / 2)

        # 提示文字
        self.user_name_hint_rect = self.user_name_hint_img.get_rect(
            midtop=(self.user_name_pannel_rect.centerx, self.user_name_pannel_rect.top + PANEL_PADDING)
        )

        # 输入框
        text_box_rect = pygame.Rect(0, 0, pannel_width - 64, text_box_height)
        text_box_rect.midtop = (self.user_name_pannel_rect.centerx, self.user_name_hint_rect.bottom + 16)
        self.user_name_text_box = text_box.TextBox(self.text_box_font, text_box_rect, user.name)

        # 确认 / 关闭 按钮
        button_y = text_box_rect.bottom + 32 + self.confirm_button_img.get_height() // 2
        self.confirm_button_rect = self.confirm_button_img.get_rect(
            center=(self.user_name_pannel_rect.centerx - pannel_width * 0.18, button_y)
        )
        self.close_button_rect = self.close_button_img.get_rect(
            center=(self.user_name_pannel_rect.centerx + pannel_width * 0.18, button_y)
        )

    def render(self):
        mouse_pos = pygame.mouse.get_pos()

        # 面板打开时只画面板，底下的菜单保持被遮罩压暗的样子
        if self.user_name_pannel_active:
            self._renderUserNamePannel(mouse_pos)
            return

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

        self.animation_in_progress = self._renderFadeAnimation()

        self.need_update = False

    def _renderUserNamePannel(self, mouse_pos: tuple[int, int]):
        """画用户名面板：遮罩 + 面板 + 提示 + 输入框 + 确认/关闭按钮"""
        pannel_rect = self.user_name_pannel_rect

        # 刚打开时铺一次全屏遮罩；之后每帧只重画面板区域
        if self.user_name_pannel_need_update:
            overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
            overlay.fill(PANEL_OVERLAY_COLOR)
            self.menu_screen.blit(overlay, (0, 0))
            self.addRenderBox(self.menu_screen.get_rect())
            self.user_name_pannel_need_update = False

        # 面板是不透明的，每帧直接重画即可盖掉上一帧的光标和按钮高亮
        self.addRenderBox(pannel_rect)

        pygame.draw.rect(self.menu_screen, PANEL_COLOR, pannel_rect, border_radius=16)
        pygame.draw.rect(self.menu_screen, PANEL_BORDER_COLOR, pannel_rect, width=3, border_radius=16)

        self.menu_screen.blit(self.user_name_hint_img, self.user_name_hint_rect)

        self.user_name_text_box.update()
        self.user_name_text_box.render(self.menu_screen)

        self._renderPannelButton(self.confirm_button_rect, self.confirm_button_img,
                                 self.confirm_button_hover_img, mouse_pos)
        self._renderPannelButton(self.close_button_rect, self.close_button_img,
                                 self.close_button_hover_img, mouse_pos)

    def _renderPannelButton(self, rect: pygame.Rect, img: pygame.Surface,
                            hover_img: pygame.Surface, mouse_pos: tuple[int, int]):
        """面板按钮：悬停时换成高亮文字"""
        self.menu_screen.blit(hover_img if rect.collidepoint(mouse_pos) else img, rect)

    def _renderFadeAnimation(self) -> bool:
        alpha = 0
        if self.fade_in_frame < self.FADE_IN_LENGTH:
            alpha = 255 / self.FADE_IN_LENGTH * (self.FADE_IN_LENGTH - self.fade_in_frame)
            self.fade_in_frame += 1

        if self.fade_out_frame > 0:
            self.fade_out_frame -= 1
            alpha = max(alpha, 255 / self.FADE_OUT_LENGTH * (self.FADE_OUT_LENGTH - self.fade_out_frame))

        rect = self.cover_screen.get_rect()
        if alpha > 0:
            pygame.draw.rect(self.cover_screen, (0, 0, 0, int(alpha)), rect)
            self.addRenderBox(rect)
            return True

        # 淡入刚结束的下一帧不再画遮罩，并补一次整屏重绘，
        # 把最后一帧留下的半透明遮罩完全去掉；
        # 淡出结束时保持全黑画面，由 MainMenuControl 切到下一个菜单
        if self.animation_in_progress and not self.create_game_notified:
            self.addRenderBox(rect)
        return False

    def update(self):
        # 淡出已经全黑、等待切到下一个菜单的那一帧：保持黑屏，不再重画菜单
        if not self.animation_in_progress and self.create_game_notified:
            self.render_boxes.clear()
            return

        for rect in self.render_boxes:
            self.main_screen.blit(self.background_screen, rect, rect)
            self.main_screen.blit(self.menu_screen, rect, rect)
            if self.animation_in_progress:
                self.main_screen.blit(self.cover_screen, rect, rect)
        if len(self.render_boxes) > 0:
            pygame.display.update(self.render_boxes)

        self.render_boxes.clear()

    def mouseDownEvent(self, event: pygame.event.Event) -> bool:
        # 面板打开时，右键直接关掉面板
        if event.button == RIGHT_BUTTON:
            if self.user_name_pannel_active:
                self.closeUserNamePannel()
                return True
            return False

        if event.button != LEFT_BUTTON:
            return False

        if self.user_name_pannel_active:
            if self.confirm_button_rect.collidepoint(event.pos):
                self.confirmUserName()
            elif self.close_button_rect.collidepoint(event.pos):
                self.closeUserNamePannel()
            # 面板打开时吞掉所有左键点击，防止点到底下的按钮
            return True

        if self.create_game_rect.collidepoint(event.pos):
            self.need_update = True
            self.create_game_notified = True
            if not self.animation_in_progress:
                self.fade_out_frame = self.FADE_OUT_LENGTH
        elif self.user_name_rect.collidepoint(event.pos):
            self.openUserNamePannel()

        return False

    def keyDownEvent(self, event: pygame.event.Event) -> bool:
        if not self.user_name_pannel_active:
            return False

        if event.key == pygame.K_ESCAPE:
            self.closeUserNamePannel()
            return True
        if event.key == pygame.K_RETURN:
            self.confirmUserName()
            return True

        return self.user_name_text_box.handleEvent(event)

    def textInputEvent(self, event: pygame.event.Event) -> bool:
        if not self.user_name_pannel_active:
            return False

        return self.user_name_text_box.handleEvent(event)

    def openUserNamePannel(self):
        """打开用户名面板，输入框自动获得焦点"""
        self.user_name_pannel_active = True
        self.user_name_pannel_need_update = True
        self.user_name_text_box.setText(self.user.name)
        self.user_name_text_box.setActive(True)
        pygame.key.start_text_input()       # 打开输入法，支持输入中文

    def closeUserNamePannel(self):
        """关闭面板，并重画被遮住的菜单"""
        if not self.user_name_pannel_active:
            return

        self.user_name_pannel_active = False
        self.user_name_text_box.setActive(False)
        pygame.key.stop_text_input()

        # 遮罩和面板画在 menu_screen 上，整层清掉后让下一帧重画菜单
        self.menu_screen.fill((0, 0, 0, 0))
        self.addRenderBox(self.menu_screen.get_rect())
        self.need_update = True

    def confirmUserName(self):
        """用输入框里的名字更新 UserData，然后关闭面板"""
        new_name = self.user_name_text_box.getText().strip()
        if new_name == "":
            return          # 空名字不保存，面板保持打开

        self.user.set_name(new_name)
        self._updateUserNameText()
        self.closeUserNamePannel()

    def _updateUserNameText(self):
        """用户名改完后，重新渲染左下角的名字"""
        self.user_name_text = self.user_name_font.render(f"Player Name: {self.user.name}", True, (0, 0, 0))
        self.user_name_rect = self.user_name_text.get_rect(bottomleft=(10, self.screen_height - 10))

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
