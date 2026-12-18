import game
import game_ui.player_ui as player_ui
import pygame
from stage.stage import Stage
import game_ui.ui as ui

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class ScoreBoard(player_ui.PlayerUi):
    def __init__(self, player_id: int, gameui:ui.GameUi, position: pygame.Rect):
        self.player_id = player_id
        self.player = gameui.katan.players[player_id]
        self.gameui = gameui
        self.pannel_pos = position
        self.player.pannel_pos = position
        self.resource_rect = None
        self.dev_rect = None
        self.resource_card_pannel = SelectPlayerResourceCards(self.player_id, self.gameui)
        self.dev_card_pannel = SelectPlayerDevCards(self.player_id, self.gameui)

        self.largest_army_img = None
        self.largest_army_rect = None
        self.army_size = 0
        self.largest_army_hover = False

        self.longest_road_img = None
        self.longest_road_rect = None
        self.road_length = 0
        self.longest_road_hover = False

        self.need_update = True
        self.resource_rect_hover = False
        self.dev_rect_hover = False
        
    def render(self):
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        if self.need_update:
            self.gameui.addRenderBoxes([self.pannel_pos])
            pygame.draw.rect(self.gameui.screen, self.player.color.color_value, self.pannel_pos, 0, 10)
            pygame.draw.rect(self.gameui.screen, (0,0,0), self.pannel_pos, 1, 10)

            font = pygame.font.Font(None, 30)
            player_name = font.render(f"{self.player.name}", True, (0,0,0))
            player_name_rect = player_name.get_rect(topleft=(self.pannel_pos.left + 5, self.pannel_pos.top + 5))
            if player_name_rect.width > self.pannel_pos.width - 100:
                player_name = pygame.transform.smoothscale(player_name, (self.pannel_pos.width - 100, player_name_rect.height))
            self.gameui.screen.blit(player_name, player_name_rect)

            player_score = font.render(f"Score: {self.player.getScore() if self.gameui.katan.winner == -1 else self.player.getRealScore()}", True, (0,0,0))
            player_score_rect = player_score.get_rect(topright=(self.pannel_pos.right - 5, self.pannel_pos.top + 5))
            self.gameui.screen.blit(player_score, player_score_rect)

        font = pygame.font.Font(None, 20)
        # 渲染资源卡按钮
        if self.need_update or \
           (self.resource_rect and self.resource_rect_hover != self.resource_rect.collidepoint(mouse_pos)) or \
           (self.resource_card_pannel.tip_text != None and not self.resource_card_pannel.active):
            hitbox = self.pannel_pos.move(0, -35)
            button = font.render(f"Resource Cards: {len(self.player.resource_cards)}", False, (0,0,0))
            button_rect = button.get_rect(center=hitbox.center)
            bg_rect = button_rect.inflate(30, 15)
            self.resource_rect_hover = bg_rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.gameui.screen, self.getButtonColor(self.resource_rect_hover, self.resource_card_pannel.tip_text != None and not self.resource_card_pannel.active, 50), bg_rect, border_radius = 10)
            self.gameui.screen.blit(button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])
            self.resource_rect = bg_rect

        # 渲染开发卡按钮
        if self.need_update or \
           (self.dev_rect and self.dev_rect_hover != self.dev_rect.collidepoint(mouse_pos)) or \
           (self.dev_card_pannel.tip_text != None and not self.dev_card_pannel.active):
            hitbox = self.pannel_pos.move(0, 0)
            button = font.render(f"Development Cards: {len(self.player.development_cards)}", False, (0,0,0))
            button_rect = button.get_rect(center=hitbox.center)
            bg_rect = button_rect.inflate(30, 15)
            self.dev_rect_hover = bg_rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.gameui.screen, self.getButtonColor(self.dev_rect_hover, self.dev_card_pannel.tip_text != None and not self.dev_card_pannel.active, 50), bg_rect, border_radius = 10)
            self.gameui.screen.blit(button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])
            self.dev_rect = bg_rect

        # 渲染最大军队的卡片的提示
        if self.need_update or \
           self.player.is_largest_army != (self.largest_army_img != None) or \
           self.player.army_size != self.army_size or \
           (self.largest_army_rect != None and self.largest_army_hover != self.largest_army_rect.collidepoint(mouse_pos)):
            self.army_size = self.player.army_size
            self.largest_army_hover = self.largest_army_rect != None and self.largest_army_rect.collidepoint(mouse_pos)
            if self.largest_army_rect != None:
                pygame.draw.rect(self.gameui.screen, self.player.color.color_value, self.largest_army_rect)
                self.gameui.addRenderBoxes([self.largest_army_rect])
            
            if self.player.is_largest_army:
                self.largest_army_img = pygame.image.load("picture/largest_army.png").convert_alpha()
                self.largest_army_img = pygame.transform.smoothscale(self.largest_army_img, (31, 35))
                self.largest_army_rect = self.largest_army_img.get_rect()
                self.largest_army_rect.topleft = self.pannel_pos.move(10, 110).topleft
                self.gameui.screen.blit(self.largest_army_img, self.largest_army_rect)
                # if self.largest_army_hover:
                #     pygame.draw.rect(self.gameui.screen, hover_color, self.largest_army_rect.inflate(2, 2), width=5, border_radius=2)
                self.gameui.addRenderBoxes([self.largest_army_rect])
            else:
                self.largest_army_img = None
                self.largest_army_rect = None

            text_pos = self.pannel_pos.move(10, 95)
            army_text = font.render(f"Army: {self.player.army_size}", False, (0,0,0))
            army_text_rect = army_text.get_rect(topleft=text_pos.topleft)
            pygame.draw.rect(self.gameui.screen, self.player.color.color_value, army_text_rect.inflate(10, 0))
            self.gameui.screen.blit(army_text, army_text_rect)
            self.gameui.addRenderBoxes([army_text_rect])

        # 渲染最长道路的卡片的提示
        if self.need_update or \
           self.player.is_longest_road != (self.longest_road_img != None) or \
           self.player.road_length != self.road_length or \
           (self.longest_road_rect != None and self.longest_road_hover != self.longest_road_rect.collidepoint(mouse_pos)):
            self.road_length = self.player.road_length
            self.longest_road_hover = self.longest_road_rect != None and self.longest_road_rect.collidepoint(mouse_pos)
            if self.longest_road_rect != None:
                pygame.draw.rect(self.gameui.screen, self.player.color.color_value, self.longest_road_rect)
                self.gameui.addRenderBoxes([self.longest_road_rect])

            if self.player.is_longest_road:
                self.longest_road_img = pygame.image.load("picture/longest_road.png").convert_alpha()
                self.longest_road_img = pygame.transform.smoothscale(self.longest_road_img, (31, 35))
                self.longest_road_rect = self.longest_road_img.get_rect()
                self.longest_road_rect.topleft = self.pannel_pos.move(80, 110).topleft
                self.gameui.screen.blit(self.longest_road_img, self.longest_road_rect)
                # if self.longest_road_hover:
                #     pygame.draw.rect(self.gameui.screen, hover_color, self.longest_road_rect.inflate(2, 2), width=5, border_radius=2)
                self.gameui.addRenderBoxes([self.longest_road_rect])
            else:
                self.longest_road_img = None
                self.longest_road_rect = None

            text_pos = self.pannel_pos.move(80, 95)
            road_text = font.render(f"Road: {self.player.road_length}", False, (0,0,0))
            road_text_rect = road_text.get_rect(topleft=text_pos.topleft)
            pygame.draw.rect(self.gameui.screen, self.player.color.color_value, road_text_rect.inflate(10, 0))
            self.gameui.screen.blit(road_text, road_text_rect)
            self.gameui.addRenderBoxes([road_text_rect])
           
        self.need_update = False

    def forceRender(self):
        self.need_update = True
        self.render()

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button != LEFT_BUTTON:
            return False, None

        stage_changed = False
        if self.resource_rect and self.resource_rect.collidepoint(event.pos):
            stage_changed = self.activateResourcePannel(not self.resource_card_pannel.active)
        elif self.dev_rect and self.dev_rect.collidepoint(event.pos):
            stage_changed = self.activateDevCardPannel(not self.dev_card_pannel.active)

        return stage_changed, []

    def activateResourcePannel(self, activate: bool = True) -> bool:
        stage_changed = False
        if activate != self.resource_card_pannel.active:
            stage_changed = self.resource_card_pannel.toggleActive()

            if self.dev_card_pannel.active:
                stage_changed = self.dev_card_pannel.toggleActive() or stage_changed

        return stage_changed

    def activateDevCardPannel(self, activate: bool = True):
        stage_changed = False
        if activate != self.dev_card_pannel.active:
            stage_changed = self.dev_card_pannel.toggleActive()

            if self.resource_card_pannel.active:
                stage_changed = self.resource_card_pannel.toggleActive() or stage_changed

        return stage_changed


    def getButtonColor(self, hover: bool, highlight: bool, offset: int = 10) -> tuple[int, int, int]:
        hover_color = (30, 200, 30)
        highlight_color = (255, 255, 255)
        button_color = tuple(max(0, x - offset) for x in self.player.color.color_value)
        if hover:
            return hover_color
        elif highlight:
            return ui.color_over_time(button_color, highlight_color)
        else:
            return button_color

class SelectPlayerResourceCards(player_ui.PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi):
        self.player_id = player_id
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.active = False

        # 选择卡牌相关
        self.is_bank_trade = False
        self.num_card = 0 # 最大可以选中卡牌数
        self.stage = None
        self.selected_card_indexes = []
        self.tip_text = None

        # UI相关
        self.backup_rects = [] # 被按钮遮盖部分的位置
        self.card_width = 90
        self.frame = 0
        self.alpha_frame = 10 # 透明度最大值的frame
        self.duration = 40
        x, y, _, _ = self.player.pannel_pos.move(100, 75)
        self.start_pos = (x, y)
        self.button_rect = None

    def render(self):
        num_resources = len(self.player.resource_cards)
        if num_resources == 0 and self.active:
            self.toggleActive()

        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

        if not self.active:
            if self.button_rect:
                self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)
                self.gameui.addRenderBoxes([self.button_rect])
                self.button_rect = None
            return 

        color = (255,255,255)
        hover_color = (30, 200, 30)
        selected_color = (100, 255, 100)
        mouse_pos = pygame.mouse.get_pos()

        if self.frame <= self.duration:
            self.frame += 1

        # 渲染资源手牌 
        last_rect = None
        for i, resource in enumerate(self.player.resource_cards):
            img = pygame.image.load(resource.value).convert_alpha()
            img = pygame.transform.smoothscale(img, (90, 120))
            rect = img.get_rect()
            if self.frame <= self.duration:
                rect.center = self.getCardAnimaionPos(num_resources, i)
                if self.frame < self.alpha_frame:
                    img.set_alpha(self.frame * 25.5)
            else:
                rect.center = self.getCardPosition(num_resources, i)

            # 如果鼠标在未选择的卡上，会出现绿框
            if rect.collidepoint(mouse_pos):
                last_rect = (i, rect)
            elif last_rect != None:
                if last_rect[0] not in self.selected_card_indexes:
                    pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)
                last_rect = None

            backup_rect = rect.inflate(1, 1)
            self.backup_rects.append(backup_rect)
            self.gameui.ui_screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
            # 如果是选中的卡，添加绿框
            if i in self.selected_card_indexes:
                pygame.draw.rect(self.gameui.ui_screen, selected_color, rect, 5, 5)

        if last_rect != None and last_rect[0] not in self.selected_card_indexes:
            pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)

        # 渲染提示文字
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            rects = self.gameui.renderTextOnUiScreen(self.tip_text,
                                                     (self.gameui.screen_width / 2, self.gameui.screen_height / 2),
                                                     self.player.color.color_value,
                                                     font)
            self.backup_rects.extend(rects)
            self.gameui.addRenderBoxes(rects)

        # 渲染确认按钮
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            ok_button = font.render("OK", False, (0,0,0))
            button_rect = ok_button.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2 + 50))
            bg_rect = button_rect.inflate(40, 20)
            if self.button_rect == None:
                self.button_rect = bg_rect
            pygame.draw.rect(self.gameui.ui_screen, hover_color if bg_rect.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), bg_rect, border_radius = 20)
            self.gameui.ui_screen.blit(ok_button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if not self.active:
            return False, None

        # 如果点击的右键，隐藏这个界面
        if event.button == RIGHT_BUTTON:
            if self.toggleActive():
                return True, []
            else:
                return False, None
        elif event.button == LEFT_BUTTON and self.frame > self.alpha_frame:
            # 如果点在牌上
            num_resources = len(self.player.resource_cards)
            last_rect = None
            select_card_index = -1
            for i, _ in enumerate(self.player.resource_cards):
                rect = pygame.Rect(0 ,0, 90, 120)
                rect.center = self.getCardAnimaionPos(num_resources, i)
                if rect.collidepoint(event.pos):
                    select_card_index = i

            if self.is_bank_trade:
                self._select_card_bank_trade(select_card_index)
            else:
                self._select_card_normal(select_card_index)

            # 如果确认按钮存在并点在确认按钮上
            if self.tip_text and self.button_rect.collidepoint(event.pos):
                if self.is_bank_trade or self.num_card == None or len(self.selected_card_indexes) == self.num_card:
                    resource_cards = []
                    for card_index in self.selected_card_indexes:
                        resource_cards.append(self.player.resource_cards[card_index])

                    success, animations = self.stage.choose(resource_cards)
                    if success:
                        if self.backup_rects != None:
                            for backup_rect in self.backup_rects:
                                self.gameui.addRenderBoxes([backup_rect])
                                self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                        if self.button_rect != None:
                            self.gameui.addRenderBoxes([self.button_rect])
                            self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)

                        self.tip_text = None
                        self.stage = None
                        self.num_card = 0
                        self.is_bank_trade = False
                        self.selected_card_indexes.clear()
                        self.toggleActive()

                        return True, animations

        return False, None

    # 如果改变状态时也改变了stage状态，返回True
    def toggleActive(self) -> bool:
        if self.active:
            self.active = False
            self.frame = 0
            return self.trySkipStage()
        else:
            self.active = True
            self.player.resource_cards.sort()
            return False

    # 尝试取消这个阶段，成功时返回True
    def trySkipStage(self) -> bool:
        if self.tip_text:
            success, _ = self.stage.choose([])
            if success:
                if self.backup_rects != None:
                    for backup_rect in self.backup_rects:
                        self.gameui.addRenderBoxes([backup_rect])
                        self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                if self.button_rect != None:
                    self.gameui.addRenderBoxes([self.button_rect])
                    self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)
                self.tip_text = None
                self.stage = None
                self.num_card = 0
                self.is_bank_trade = False
                self.selected_card_indexes.clear()
                return True

        return False

    def selectResourceCard(self, num_card: int, tip_text: str, stage: Stage):
        self.is_bank_trade = False
        self.num_card = num_card
        self.stage = stage
        self.tip_text = tip_text

    def selectBankTradeResourceCard(self, tip_text: str, stage: Stage):
        self.is_bank_trade = True
        self.num_card = 0
        self.stage = stage
        self.tip_text = tip_text

    def _select_card_normal(self, select_card_index: int):
        if select_card_index == -1:
            return
        elif select_card_index in self.selected_card_indexes:
            self.selected_card_indexes.remove(select_card_index)
        elif self.num_card == None or len(self.selected_card_indexes) < self.num_card:
            self.selected_card_indexes.append(select_card_index)

    def _select_card_bank_trade(self, select_card_index: int):
        if select_card_index == -1:
            return

        resource_card = self.player.resource_cards[select_card_index]
        trade_rate = self.player.trade_rates[resource_card]

        if select_card_index in self.selected_card_indexes:
            deselect_indexes = []
            for i, idx in enumerate(self.selected_card_indexes):
                if self.player.resource_cards[idx] == resource_card:
                    deselect_indexes.append(idx)
                
            if len(deselect_indexes) >= trade_rate:
                for idx in deselect_indexes[-trade_rate:]:
                    self.selected_card_indexes.remove(idx)
        else:
            select_indexes = []
            for i, resource in enumerate(self.player.resource_cards):
                if resource == resource_card and i not in self.selected_card_indexes:
                    select_indexes.append(i)

            if len(select_indexes) >= trade_rate:
                for idx in select_indexes[:trade_rate]:
                    self.selected_card_indexes.append(idx)
                self.selected_card_indexes.sort()

    def getCardAnimaionPos(self, resource_count: int, resource_index: int) -> tuple[float, float]:
        """
        算出手卡里第 resource_index 张卡在当前帧的位置
        """
        # 1. 算这张卡的目标位置
        target = self.getCardPosition(resource_count, resource_index)

        # 2. 算动画进度
        if self.frame >= self.duration:
            return target
        if self.frame <= 0:
            return self.start_pos

        t = self.frame / self.duration
        t = 1 - (1 - t) ** 3        # ease-out，末尾减速

        # 3. 从起点插值到目标
        x1, y1 = self.start_pos
        x2, y2 = target
        return (
            x1 + (x2 - x1) * t,
            y1 + (y2 - y1) * t,
        )

    def getCardPosition(self, resource_count: int, resource_index: int) -> tuple[float, float]:
        """算第 card_index 张卡的目标位置"""
        if resource_count <= 0:
            return None

        # 理想间距（完全不重叠）
        card_gap = self.card_width + 15
        total_ideal = card_gap * (resource_count - 1)

        # 卡片少 → 完全展开；卡片多 → 压缩间距（允许重叠）
        max_spred = 400
        if total_ideal > max_spred:
            card_gap = (max_spred - self.card_width) / (resource_count - 1)

        # 整体居中
        total_width = card_gap * (resource_count - 1) + self.card_width
        start_x = self.gameui.screen_width / 2 - total_width / 2 + card_gap

        x = start_x + resource_index * card_gap
        y = self.gameui.screen_height / 5 * 4      # 展开后的垂直位置（屏幕中间偏下）
        return (x, y)

class SelectPlayerDevCards(player_ui.PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi):
        self.player_id = player_id
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.stage = None
        self.active = False
        self.selected_card_index = None
        self.backup_rects = [] # 被按钮遮盖部分的位置
        self.card_width = 90
        self.frame = 0
        self.alpha_frame = 10 # 透明度最大值的frame
        self.duration = 40
        x, y, _, _ = self.player.pannel_pos.move(100, 75)
        self.start_pos = (x, y)
        self.button_rect = None
        self.tip_text = None

    def render(self):
        num_dev_cards = len(self.player.development_cards)
        if num_dev_cards == 0 and self.active:
            self.toggleActive()

        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

        if not self.active:
            if self.button_rect:
                self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)
                self.gameui.addRenderBoxes([self.button_rect])
                self.button_rect = None
            return 

        color = (255,255,255)
        hover_color = (30, 200, 30)
        selected_color = (100, 255, 100)
        mouse_pos = pygame.mouse.get_pos()

        if self.frame <= self.duration:
            self.frame += 1

        # 渲染资源手牌 
        last_rect = None
        playable_indexes = self.getPlayableCardIndexes()
        for i, dev_card in enumerate(self.player.development_cards):
            img = pygame.image.load(dev_card.value).convert_alpha()
            img = pygame.transform.smoothscale(img, (90, 120))
            rect = img.get_rect()
            if self.frame <= self.duration:
                rect.center = self.getCardAnimaionPos(num_dev_cards, i)
                if self.frame < self.alpha_frame:
                    img.set_alpha(self.frame * 25.5)
            else:
                rect.center = self.getCardPosition(num_dev_cards, i)

            # 如果没有选中的卡，鼠标悬停在卡上，会出现绿框
            if self.selected_card_index == None:
                if rect.collidepoint(mouse_pos):
                    if i in playable_indexes:
                        last_rect = (i, rect, dev_card)
                    else:
                        last_rect = None
                elif last_rect != None:
                    pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)
                    last_rect = None

            # 渲染卡牌
            backup_rect = rect.inflate(1, 1)
            self.backup_rects.append(backup_rect)
            self.gameui.ui_screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
            # 如果是选中的卡，添加绿框
            if self.selected_card_index != None and i == self.selected_card_index:
                pygame.draw.rect(self.gameui.ui_screen, selected_color, rect, 5, 5)

        if last_rect != None:
            pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)

        # 渲染提示文字
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            rects = self.gameui.renderTextOnUiScreen(self.tip_text,
                                                     (self.gameui.screen_width / 2, self.gameui.screen_height / 2),
                                                     self.player.color.color_value,
                                                     font)
            self.backup_rects.extend(rects)
            self.gameui.addRenderBoxes(rects)

        # 渲染确认按钮
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            ok_button = font.render("Use", False, (0,0,0))
            button_rect = ok_button.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2 + 50))
            bg_rect = button_rect.inflate(40, 20)
            if self.button_rect == None:
                self.button_rect = bg_rect
            pygame.draw.rect(self.gameui.ui_screen, hover_color if bg_rect.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), bg_rect, border_radius = 20)
            self.gameui.ui_screen.blit(ok_button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if not self.active or self.frame < self.alpha_frame:
            return False, None

        # 如果点击的右键，隐藏这个界面
        if event.button == RIGHT_BUTTON:
            if self.toggleActive():
                return True, []
            else:
                return False, None
        elif event.button == LEFT_BUTTON:
            # 如果点在牌上
            num_dev_cards = len(self.player.development_cards)
            last_rect = None
            select_card = None
            for i, dev_card in enumerate(self.player.development_cards):
                rect = pygame.Rect(0 ,0, 90, 120)
                rect.center = self.getCardAnimaionPos(num_dev_cards, i)
                if rect.collidepoint(event.pos):
                    select_card = (i, dev_card)

            if select_card == None:
                pass # 跳过
            elif select_card[0] == self.selected_card_index:
                self.selected_card_index = None
            elif select_card[0] in self.getPlayableCardIndexes():
                self.selected_card_index = select_card[0]

            # 如果确认按钮存在并点在确认按钮上
            if self.tip_text and self.button_rect.collidepoint(event.pos):
                if self.selected_card_index != None:
                    success, animations = self.stage.choose([self.player.development_cards[self.selected_card_index]])
                    if success:
                        if self.backup_rects != None:
                            for backup_rect in self.backup_rects:
                                self.gameui.addRenderBoxes([backup_rect])
                                self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                        if self.button_rect != None:
                            self.gameui.addRenderBoxes([self.button_rect])
                            self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)

                        self.tip_text = None
                        self.stage = None
                        self.selected_card_index = None
                        self.toggleActive()

                        return True, animations

        return False, None

    # 如果改变状态时也改变了stage状态，返回True
    def toggleActive(self) -> bool:
        if self.active:
            self.active = False
            self.frame = 0
            return self.trySkipStage()
        else:
            self.active = True
            return False
        
    # 尝试取消这个阶段，成功时返回True
    def trySkipStage(self) -> bool:
        if self.tip_text:
            success, _ = self.stage.choose([])
            if success:
                if self.backup_rects != None:
                    for backup_rect in self.backup_rects:
                        self.gameui.addRenderBoxes([backup_rect])
                        self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                if self.button_rect != None:
                    self.gameui.addRenderBoxes([self.button_rect])
                    self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)
                self.tip_text = None
                self.stage = None
                self.selected_card_index = None
                return True
        return False

    def selectDevCard(self, tip_text: str, stage: Stage):
        self.stage = stage
        self.tip_text = tip_text
        if not self.active:
            self.toggleActive()

    def getCardAnimaionPos(self, dev_count: int, dev_index: int) -> tuple[float, float]:
        """
        算出手卡里第 dev_index 张卡在当前帧的位置
        """
        # 1. 算这张卡的目标位置
        target = self.getCardPosition(dev_count, dev_index)

        # 2. 算动画进度
        if self.frame >= self.duration:
            return target
        if self.frame <= 0:
            return self.start_pos

        t = self.frame / self.duration
        t = 1 - (1 - t) ** 3        # ease-out，末尾减速

        # 3. 从起点插值到目标
        x1, y1 = self.start_pos
        x2, y2 = target
        return (
            x1 + (x2 - x1) * t,
            y1 + (y2 - y1) * t,
        )

    def getCardPosition(self, dev_count: int, dev_index: int) -> tuple[float, float]:
        """算第 card_index 张卡的目标位置"""
        if dev_count <= 0:
            return None

        # 理想间距（完全不重叠）
        card_gap = self.card_width + 15
        total_ideal = card_gap * (dev_count - 1)

        # 卡片少 → 完全展开；卡片多 → 压缩间距（允许重叠）
        max_spred = 400
        if total_ideal > max_spred:
            card_gap = (max_spred - self.card_width) / (dev_count - 1)

        # 整体居中
        total_width = card_gap * (dev_count - 1) + self.card_width
        start_x = self.gameui.screen_width / 2 - total_width / 2 + card_gap

        x = start_x + dev_index * card_gap
        y = self.gameui.screen_height / 5 * 4      # 展开后的垂直位置（屏幕中间偏下）
        return (x, y)

    def getPlayableCardIndexes(self) -> set[int]:
        """
        标记可以打出的Dev Card
        排除胜利点卡和本回合新抽的
        """
        if self.stage == None:
            return set()          # 查看模式，本来就不能打

        # 拿到一份“可用卡”清单
        if hasattr(self.stage, "_getUsableDevCards"):
            usable = self.stage._getUsableDevCards()      # MainStage
        else:
            usable = [c for c in self.player.development_cards
                    if c != game.DevelopmentCard.VICTORY_POINT]   # ProductionStage

        # 把清单转成 {类型: 还剩几张可点}
        remaining = {}
        for card in usable:
            remaining[card] = remaining.get(card, 0) + 1

        # 按手牌顺序，前 N 张同类型的标为可点
        indexes = set()
        for i, card in enumerate(self.player.development_cards):
            if remaining.get(card, 0) > 0:
                remaining[card] -= 1
                indexes.add(i)
        return indexes