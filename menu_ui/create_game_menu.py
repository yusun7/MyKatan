import pygame
import game
import user_data

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class PlayerSlot:
    def __init__(self, id: int, rect: pygame.Rect, render_boxes:list[pygame.Rect], kickable: bool = True):
        self.id = id
        self.player_type = game.Player.Type.UNKNOWN
        self.name = ""
        self.color = game.Player.Color.DEFAULT

        # UI数据
        self.rect = rect
        self.render_boxes = render_boxes
        self.kickable = kickable
        self.need_update = True

        self.default_font = pygame.font.Font(None, int(self.rect.height * 0.2))
        self.close_button_size = int(self.rect.height * 0.15)
        self.close_button_rect = pygame.Rect(self.rect.right - self.close_button_size - 20, 
                                             self.rect.top + 20,
                                             self.close_button_size, self.close_button_size)

        # 空槽位的“添加玩家”界面
        self.add_label_font = pygame.font.Font(None, int(self.rect.height * 0.15))
        self.add_ai_text = self.add_label_font.render("AI", True, (55, 55, 55))
        self.add_ai_rect = pygame.Rect(self.rect.left, self.rect.top, self.rect.width // 2, self.rect.height)
        self.add_ai_hover = False
        
        self.add_local_text = self.add_label_font.render("LOCAL", True, (55, 55, 55))
        self.add_local_rect = pygame.Rect(self.rect.left + self.rect.width // 2, self.rect.top,
                self.rect.width - self.rect.width // 2, self.rect.height)
        self.add_local_hover = False

        self.setPlayerType(game.Player.Type.UNKNOWN)

    def setPlayerName(self, name: str):
        self.name = name
        self.name_label = self.default_font.render(f"Player: {self.name}", True, (0, 0, 0))
        self.name_label_rect = self.name_label.get_rect(midleft=(self.rect.left + 20, self.rect.top + int(self.rect.height * 0.4)))
        if self.name_label_rect.width > (self.rect.width - 40):
            self.name_label = pygame.transform.smoothscale(self.name_label, (self.rect.width - 40, self.name_label_rect.height))
        self.need_update = True

    def setPlayerType(self, player_type: game.Player.Type):
        self.player_type = player_type
        if player_type == game.Player.Type.BOT:
            self.setPlayerName(f"BOT {self.id}")
        elif player_type == game.Player.Type.LOCAL or player_type == game.Player.Type.REMOTE:
            self.setPlayerName(f"GUEST {self.id}")
        else:
            self.setPlayerName("")
            self.color = game.Player.Color.DEFAULT

        if self.kickable:
            self.type_label = self.default_font.render(f"({self.player_type.name})", True, (0, 0, 0))
        else:
            self.type_label = self.default_font.render(f"(Me)", True, (0, 0, 0))
        self.type_label_rect = self.type_label.get_rect(topleft=self.name_label_rect.bottomleft)
        self.add_ai_hover = False
        self.add_local_hover = False
        self.need_update = True

    def setColor(self, color: game.Player.Color):
        if color is not None and color != game.Player.Color.DEFAULT:
            self.color = color
            self.need_update = True

    def render(self, screen: pygame.Surface, mouse_pos, force:bool = False):
        if force or self.need_update:
            self.render_boxes.append(self.rect)
            pygame.draw.rect(screen, self.color.color_value, self.rect, border_radius=6)
            pygame.draw.rect(screen, tuple(max(c - 50, 0) for c in self.color.color_value), self.rect, width=2, border_radius=6)

        if self.player_type == game.Player.Type.UNKNOWN:
            """画空槽位：中间分隔线，左半边“+ AI”，右半边“+ LOCAL”"""
            center_x = self.rect.centerx
            pygame.draw.line(screen, (100, 100, 100),
                            (center_x, self.rect.top + 14), (center_x, self.rect.bottom - 14), 2)

            # 加号圆圈和文字的位置：在各自半区水平居中，整体垂直居中
            add_icon_radius = int(self.rect.height * 0.15)
            label_height = self.add_ai_text.get_height()
            content_height = add_icon_radius * 2 + int(self.rect.height * 0.06) + label_height
            content_top = self.rect.centery - content_height // 2
            add_icon_center_y = content_top + add_icon_radius
            add_label_center_y = content_top + add_icon_radius * 2 + int(self.rect.height * 0.06) + label_height // 2

            # 添加AI玩家界面
            if force or self.need_update or self.add_ai_hover != self.add_ai_rect.collidepoint(mouse_pos):
                self.add_ai_hover = self.add_ai_rect.collidepoint(mouse_pos)
                if self.add_ai_hover:
                    self.render_boxes.append(self.add_ai_rect)
                    pygame.draw.rect(screen, (255, 240, 170, 200), self.add_ai_rect.inflate(-12, -12), border_radius=6)
                else:
                    self.render_boxes.append(self.add_ai_rect)
                    pygame.draw.rect(screen, self.color.color_value, self.add_ai_rect.inflate(-12, -12), border_radius=6)

                icon_center = (self.add_ai_rect.centerx, add_icon_center_y)
                self._renderAddIcon(screen, icon_center, add_icon_radius)
                label_rect = self.add_ai_text.get_rect(center=(self.add_ai_rect.centerx, add_label_center_y))
                screen.blit(self.add_ai_text, label_rect)

            # 添加LOCAL玩家界面
            if force or self.need_update or self.add_local_hover != self.add_local_rect.collidepoint(mouse_pos):
                self.add_local_hover = self.add_local_rect.collidepoint(mouse_pos)
                if self.add_local_hover:
                    self.render_boxes.append(self.add_local_rect)
                    pygame.draw.rect(screen, (255, 240, 170, 200), self.add_local_rect.inflate(-12, -12), border_radius=6)
                else:
                    self.render_boxes.append(self.add_local_rect)
                    pygame.draw.rect(screen, self.color.color_value, self.add_local_rect.inflate(-12, -12), border_radius=6)

                icon_center = (self.add_local_rect.centerx, add_icon_center_y)
                self._renderAddIcon(screen, icon_center, add_icon_radius)
                label_rect = self.add_local_text.get_rect(center=(self.add_local_rect.centerx, add_label_center_y))
                screen.blit(self.add_local_text, label_rect)   
        else:
            if len(self.name) > 0:
                self.render_boxes.append(self.name_label_rect)
                screen.blit(self.name_label, self.name_label_rect)

                self.render_boxes.append(self.type_label_rect)
                screen.blit(self.type_label, self.type_label_rect)

                if self.kickable:
                    self.render_boxes.append(self.close_button_rect)
                    close_button_radius = self.close_button_size // 2
                    close_button_center = self.close_button_rect.center
                    if self.close_button_rect.collidepoint(mouse_pos):
                        pygame.draw.circle(screen, (255, 0, 0), close_button_center, close_button_radius)
                    else:
                        pygame.draw.circle(screen, self.color.color_value, close_button_center, close_button_radius)
                    pygame.draw.circle(screen, (70, 70, 70), close_button_center, close_button_radius, 2)

                    # 画圆圈里的 X
                    arm = close_button_radius // 2 - 2
                    x, y = close_button_center
                    pygame.draw.line(screen, (70, 70, 70), (x - arm, y - arm), (x + arm, y + arm), 2)
                    pygame.draw.line(screen, (70, 70, 70), (x - arm, y + arm), (x + arm, y - arm), 2)

        self.need_update = False

    def mouseDownEvent(self, event: pygame.event.Event) -> bool:
        """点击左半边添加 AI，点击右半边添加本地玩家"""
        if event.button != LEFT_BUTTON:
            return False

        if self.player_type == game.Player.Type.UNKNOWN:
            if self.add_ai_rect.collidepoint(event.pos):
                self.setPlayerType(game.Player.Type.BOT)
                return True
            elif self.add_local_rect.collidepoint(event.pos):
                self.setPlayerType(game.Player.Type.LOCAL)
                return True
        else:
            if self.kickable and self.close_button_rect.collidepoint(event.pos):
                self.setPlayerType(game.Player.Type.UNKNOWN)
                return True

        return False

    def _renderAddIcon(self, screen: pygame.Surface, center: tuple[int, int], add_icon_radius):
        """画圆圈里的加号"""
        pygame.draw.circle(screen, (70, 70, 70), center, add_icon_radius, width=3)

        arm = add_icon_radius // 2
        x, y = center
        pygame.draw.line(screen, (70, 70, 70), (x - arm, y), (x + arm, y), 3)
        pygame.draw.line(screen, (70, 70, 70), (x, y - arm), (x, y + arm), 3)

class CreateGameMenu:
    FADE_IN_LENGTH = 15
    FADE_OUT_LENGTH = 10

    def __init__(self, main_screen: pygame.Surface, user: user_data.UserData):
        self.main_screen = main_screen
        self.user = user
        self.screen_width = main_screen.get_rect().width
        self.screen_height = main_screen.get_rect().height

        self.need_update = True
        self.render_boxes:list[pygame.Rect] = []
        self.menu_close_notified = False
        self.start_game_notified = False

        self.current_color = game.Player.Color.ORANGE

        self.player_slots:list[PlayerSlot] = \
            [ PlayerSlot(i, pygame.Rect(i % 2 * self.screen_width * 0.4 + self.screen_width * 0.15,
                                        i // 2 * self.screen_height * 0.4 + self.screen_height * 0.15,
                                        self.screen_width * 0.3,
                                        self.screen_height * 0.3), self.render_boxes, kickable=(i != 0)) for i in range(4)]
        self.player_slots[0].setPlayerType(game.Player.Type.LOCAL)
        self.player_slots[0].setPlayerName(user.name)
        self.player_slots[0].setColor(self._nextUnusedColor())
        self.player_slots_hover = [False, False, False, False]

        # 背景图层
        self.background_screen = pygame.Surface((self.screen_width, self.screen_height))
        self.background = self._create_background()

        # 菜单图层
        self.menu_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)

        # 淡入淡出动画
        self.cover_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        self.fade_in_frame = 0
        self.fade_out_frame = 0
        self.animation_in_progress = True

        self.back_font = pygame.font.Font(None, int(self.screen_height * 0.045))
        self.back_text = self.back_font.render("< BACK", True, (0, 0, 0))
        self.back_text_rect = self.back_text.get_rect(topleft=(20, 20))
        self.back_button_rect = self.back_text_rect.inflate((10, 10))
        self.back_text_hover = False

        self.title_font = pygame.font.Font(None, int(self.screen_height * 0.06))
        self.title_text = self.title_font.render(f"{self.user.name}'s Room", True, (0, 0, 0))
        self.title_text_rect = self.title_text.get_rect(midtop=(self.screen_width / 2, 20))

        self.start_game_font = pygame.font.Font(None, int(self.screen_height * 0.1))
        self.start_game_text = self.start_game_font.render(f"START", True, (0,0,0))
        self.start_game_rect = self.start_game_text.get_rect(bottomright=(self.screen_width - 40, self.screen_height - 20)).inflate(30, 30)
        self.start_game_hover = False
        self.start_game_enable = False

    def render(self):
        mouse_pos = pygame.mouse.get_pos()

        # 渲染背景、标题
        if self.need_update:
            self.background_screen.blit(self.background, (0, 0))
            self.addRenderBox(self.background_screen.get_rect())

            self.addRenderBox(self.title_text_rect)
            self.menu_screen.blit(self.title_text, self.title_text_rect)

        # 渲染操作界面
        for slot_id, player_slot in enumerate(self.player_slots):
            player_slot.render(self.menu_screen, mouse_pos, self.need_update)
            if ((player_slot.player_type == game.Player.Type.LOCAL or
                    player_slot.player_type == game.Player.Type.BOT) and
                    self.player_slots_hover[slot_id] != player_slot.rect.collidepoint(mouse_pos)):
                self.player_slots_hover[slot_id] = player_slot.rect.collidepoint(mouse_pos)
                if self.player_slots_hover[slot_id]:
                    self.addRenderBox(player_slot.rect)
                    overlay = pygame.Surface(player_slot.rect.size, pygame.SRCALPHA)
                    pygame.draw.rect(overlay, (255, 255, 255), overlay.get_rect(), border_radius=6)
                    overlay.set_alpha(50)
                    self.menu_screen.blit(overlay, player_slot.rect.topleft)

                else:
                    player_slot.need_update = True

        if self.need_update or self.back_text_hover != self.back_text_rect.collidepoint(mouse_pos):
            self.back_text_hover = self.back_text_rect.collidepoint(mouse_pos)
            self.menu_screen.fill((0,0,0,0), self.back_button_rect)
            self.addRenderBox(self.back_button_rect)
            if self.back_text_hover:
                self.menu_screen.fill((255, 240, 170, 200), self.back_button_rect)
                self.menu_screen.blit(self.back_text, self.back_text_rect)
            else:
                self.menu_screen.blit(self.back_text, self.back_text_rect)

        if (self.need_update or 
                self.start_game_enable != sum(1 for player_slot in self.player_slots if player_slot.player_type != game.Player.Type.UNKNOWN) >= 3 or
                self.start_game_hover != self.start_game_rect.collidepoint(mouse_pos)):
            self.start_game_hover = self.start_game_rect.collidepoint(mouse_pos)
            self.start_game_enable = sum(1 for player_slot in self.player_slots if player_slot.player_type != game.Player.Type.UNKNOWN) >= 3
            self.addRenderBox(self.start_game_rect)
            if self.start_game_enable:
                if self.start_game_hover:
                    pygame.draw.rect(self.menu_screen, (80, 250, 80), self.start_game_rect, border_radius = 5)
                else:
                    pygame.draw.rect(self.menu_screen, (30, 200, 30), self.start_game_rect, border_radius = 5)
            else:
                pygame.draw.rect(self.menu_screen, (100, 100, 100), self.start_game_rect, border_radius = 5)
            self.menu_screen.blit(self.start_game_text, self.start_game_text.get_rect(center=self.start_game_rect.center))

        self.animation_in_progress = self._renderFadeAnimation()

        self.need_update = False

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

        # 刚结束淡入时补一次整屏无遮罩重绘，清掉最后一帧留下的半透明遮罩；
        # 淡出结束时保持全黑画面，由 CreateGameControl 切到下一个界面
        if self.animation_in_progress and not (self.menu_close_notified or self.start_game_notified):
            self.addRenderBox(rect)
        return False

    def update(self):
        # 淡出已经全黑、等待切到下一个界面的那一帧：保持黑屏，不再重画菜单
        if not self.animation_in_progress and (self.menu_close_notified or self.start_game_notified):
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
        if event.button == LEFT_BUTTON:
            exit_requested = self.menu_close_notified or self.start_game_notified
            if self.back_text_rect.collidepoint(event.pos):
                self.menu_close_notified = True
            elif self.start_game_enable and self.start_game_rect.collidepoint(event.pos):
                self.start_game_notified = True

            # 只有第一次请求退出时才开始淡出；淡出途中再点按钮不会重置进度
            if not exit_requested and (self.menu_close_notified or self.start_game_notified):
                self.fade_out_frame = self.FADE_OUT_LENGTH

        for slot_id, player_slot in enumerate(self.player_slots):
            if player_slot.mouseDownEvent(event):
                if player_slot.player_type != game.Player.Type.UNKNOWN:
                    player_slot.setColor(self._nextUnusedColor())
            elif event.button == LEFT_BUTTON and player_slot.rect.collidepoint(event.pos):
                if (player_slot.player_type == game.Player.Type.LOCAL or 
                        player_slot.player_type == game.Player.Type.BOT):
                    player_slot.setColor(self._nextUnusedColor())
                    self.player_slots_hover[slot_id] = False

        return False

    def _nextUnusedColor(self) -> game.Player.Color:
        """从还没被占用的颜色里随机挑下个作为新玩家颜色"""
        selected_color = self.current_color
        while True:
            color_used = False
            for player_slot in self.player_slots:
                if player_slot.color == selected_color:
                    color_used = True
                    break
            if not color_used:
                self.current_color = selected_color.next()
                return selected_color
            selected_color = selected_color.next()
            if selected_color == self.current_color:
                break

        return None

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