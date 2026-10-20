import game
import game_play_stage
import pygame
import random
import stage
import ui

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

#用户交互界面
class PlayerUi:
    def __init__(self):
        pass

    def render(self):
        raise NotImplementedError("子类必须实现render")

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        raise NotImplementedError("子类必须实现mouseDownEvent")

class ScoreBoard(PlayerUi):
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

        self.need_update = True
        self.resource_rect_hover = False
        self.dev_rect_hover = False
        
    def render(self):
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        if self.need_update:
            pygame.draw.rect(self.gameui.screen, self.player.color, self.pannel_pos, 0, 10)
            pygame.draw.rect(self.gameui.screen, (0,0,0), self.pannel_pos, 1, 10)
            font = pygame.font.Font(None, 30)
            player_name = font.render(f"Player{self.player_id}     Score: {self.player.getScore()}", False, (0,0,0))
            name_rect = self.pannel_pos.move(5, 5)
            self.gameui.screen.blit(player_name, name_rect)
            self.gameui.addRenderBoxes([name_rect])

        font = pygame.font.Font(None, 20)
        # 渲染资源卡按钮
        if self.need_update or (self.resource_rect and self.resource_rect_hover != self.resource_rect.collidepoint(mouse_pos)):
            hitbox = self.pannel_pos.move(0, -25)
            button = font.render(f"Resource Cards: {len(self.player.resource_cards)}", False, (0,0,0))
            button_rect = button.get_rect(center=hitbox.center)
            bg_rect = button_rect.inflate(40, 20)
            self.resource_rect_hover = bg_rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.gameui.screen, hover_color if self.resource_rect_hover else self.getButtonColor(30), bg_rect, border_radius = 10)
            self.gameui.screen.blit(button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])
            self.resource_rect = bg_rect

        # 渲染开发卡按钮
        if self.need_update or (self.dev_rect and self.dev_rect_hover != self.dev_rect.collidepoint(mouse_pos)):
            hitbox = self.pannel_pos.move(0, 15)
            button = font.render(f"Development Cards: {len(self.player.development_cards)}", False, (0,0,0))
            button_rect = button.get_rect(center=hitbox.center)
            bg_rect = button_rect.inflate(40, 20)
            self.dev_rect_hover = bg_rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.gameui.screen, hover_color if self.dev_rect_hover else self.getButtonColor(50), bg_rect, border_radius = 10)
            self.gameui.screen.blit(button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])
            self.dev_rect = bg_rect

        self.need_update = False

    def forceRender(self):
        self.need_update = True
        self.render()

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button != LEFT_BUTTON:
            return False, None

        if self.resource_rect and self.resource_rect.collidepoint(event.pos):
            self.resource_card_pannel.toggleActive()
            if self.dev_card_pannel.active:
                self.dev_card_pannel.toggleActive()

        if self.dev_rect and self.dev_rect.collidepoint(event.pos):
            self.dev_card_pannel.toggleActive()
            if self.resource_card_pannel.active:
                self.resource_card_pannel.toggleActive()

        return False, None
        
    def getButtonColor(self, offset: int = 10) -> tuple[int, int, int]:
        return tuple(max(0, x - offset) for x in self.player.color)
        
class SelectSlotButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, slots: list[game.Slot], stage: stage.Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.slots = slots
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True
        for slot in self.slots:
            mouse_pos = pygame.mouse.get_pos()
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
            pygame.draw.circle(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), slot_pos, 15, 5)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button == LEFT_BUTTON:
            for slot in self.slots:
                slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
                hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
                if hitbox.collidepoint(event.pos):
                    success, animations = self.stage.choose([slot])
                    if success:
                        if self.backup_rects:
                            for rect in self.backup_rects:
                                self.gameui.addRenderBoxes([rect])
                                self.gameui.ui_screen.fill((0,0,0,0), rect)
                        return True, animations
        elif event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                if self.backup_rects:
                    for rect in self.backup_rects:
                        self.gameui.addRenderBoxes([rect])
                        self.gameui.ui_screen.fill((0,0,0,0), rect)
                return True, animations

        return False, None

class SelectTerrianButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, terrian_slots: list[game.TerrianSlot], stage: stage.Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.terrian_slots = terrian_slots
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True
        for terrian_slot in self.terrian_slots:
            mouse_pos = pygame.mouse.get_pos()
            terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
            pygame.draw.circle(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), terrian_pos, 20, 5)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button == LEFT_BUTTON:
            for terrian_slot in self.terrian_slots:
                terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
                hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
                if hitbox.collidepoint(event.pos):
                    success, animations = self.stage.choose([terrian_slot])
                    if success:
                        if self.backup_rects:
                            for i in range(len(self.backup_rects) - 1, -1, -1):
                                self.gameui.addRenderBoxes([self.backup_rects[i]])
                                self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                                self.gameui.renderSlots()

                        return True, animations
        elif event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                if self.backup_rects:
                    for i in range(len(self.backup_rects) - 1, -1, -1):
                        self.gameui.addRenderBoxes([self.backup_rects[i]])
                        self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                        self.gameui.renderSlots()

        return False, None

class SelectRoadButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, roads: list[game.Road], stage: stage.Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.roads = roads
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True
        for road in self.roads:
            mouse_pos = pygame.mouse.get_pos()
            slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
            slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
            hitbox = ui.rect_from_points(slot1_pos, slot2_pos)
            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
            pygame.draw.line(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), slot1_pos, slot2_pos, 10)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button == LEFT_BUTTON:
            for road in self.roads:
                slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
                slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
                hitbox = ui.rect_from_points(slot1_pos, slot2_pos)
                if hitbox.collidepoint(event.pos):
                    success, animations = self.stage.choose([road])
                    if success:
                        if self.backup_rects:
                            for i in range(len(self.backup_rects) - 1, -1, -1):
                                self.gameui.addRenderBoxes([self.backup_rects[i]])
                                self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                                self.gameui.renderSlots()

                        return True, animations
        elif event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                if self.backup_rects:
                    for i in range(len(self.backup_rects) - 1, -1, -1):
                        self.gameui.addRenderBoxes([self.backup_rects[i]])
                        self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                        self.gameui.renderSlots()

        return False, None

class RollDiceButton(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, stage: stage.Stage):
            self.player = game_ui.katan.players[player_id]
            self.gameui = game_ui
            self.stage = stage
            self.backup_rect = None # 被按钮遮盖部分的位置

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        hitbox = pygame.Rect(5, self.gameui.screen_height / 2 + 50, 80, 35)
        font = pygame.font.Font(None, 35)
        button = font.render("Roll!", False, (0,0,0))
        button_rect = button.get_rect(center=(55, self.gameui.screen_height / 2 + 80))
        bg_rect = button_rect.inflate(20, 20)
        if self.backup_rect == None:
            self.backup_rect = bg_rect
        pygame.draw.rect(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), bg_rect, border_radius = 10)
        self.gameui.ui_screen.blit(button, button_rect)
        self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if self.backup_rect and event.button == LEFT_BUTTON and self.backup_rect.collidepoint(event.pos):
            success, animations = self.stage.choose([random.randint(1, 6), random.randint(1, 6)])
            # success, animations = self.stage.choose([1, 6])
            if success:
                if self.backup_rect != None:
                    self.gameui.addRenderBoxes([self.backup_rect])
                    self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)
                return True, animations
        else:
            return False, None

class SelectPlayerButton(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, target_player_ids: list[int], stage: stage.Stage):
            self.target_player_ids = target_player_ids
            self.player_id = player_id
            self.player = game_ui.katan.players[player_id]
            self.gameui = game_ui
            self.stage = stage
            self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True

        for target_player_id in self.target_player_ids:
            hitbox = self.gameui.katan.players[target_player_id].pannel_pos
            if needBackup:
                backup_rect = hitbox.inflate(20, 20)
                self.backup_rects.append(backup_rect)

            pygame.draw.rect(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), hitbox, 3, 10)
            self.gameui.addRenderBoxes([hitbox])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button == LEFT_BUTTON:
            for target_player_id in self.target_player_ids:
                hitbox = self.gameui.katan.players[target_player_id].pannel_pos
                if hitbox.collidepoint(event.pos):
                    success, animations = self.stage.choose([target_player_id])
                    if success:
                        if self.backup_rects != None:
                            for backup_rect in self.backup_rects:
                                self.gameui.addRenderBoxes([backup_rect])
                                self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                        return True, animations

        return False, None

class SelectPlayerResourceCards(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi):
        self.player_id = player_id
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.num_card = 0 # 最大可以选中卡牌数
        self.stage = None
        self.active = False
        self.selected_card_indexes = []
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

            backup_rect = rect.inflate(5, 5)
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
            tip_text = font.render(self.tip_text, False, (255,255,255), self.player.color)
            tip_rect = tip_text.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2))
            self.backup_rects.append(tip_rect)
            self.gameui.ui_screen.blit(tip_text, tip_rect)
            self.gameui.addRenderBoxes([tip_rect])

        # 渲染确认按钮
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            ok_button = font.render("OK", False, (0,0,0))
            button_rect = ok_button.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2 + 50))
            bg_rect = button_rect.inflate(40, 20)
            if self.button_rect == None:
                self.button_rect = bg_rect
            pygame.draw.rect(self.gameui.ui_screen, hover_color if bg_rect.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), bg_rect, border_radius = 20)
            self.gameui.ui_screen.blit(ok_button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if not self.active:
            return False, None

        # 如果点击的右键，隐藏这个界面
        if event.button == RIGHT_BUTTON:
            self.toggleActive()
            if self.tip_text:
                success, animations = self.stage.choose([])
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
                    self.selected_card_indexes.clear()
                    return True, animations
            return False, None
        elif event.button == LEFT_BUTTON:
            # 如果点在牌上
            num_resources = len(self.player.resource_cards)
            last_rect = None
            select_card_index = -1
            for i, _ in enumerate(self.player.resource_cards):
                rect = pygame.Rect(0 ,0, 90, 120)
                rect.center = self.getCardAnimaionPos(num_resources, i)
                if rect.collidepoint(event.pos):
                    select_card_index = i

            if select_card_index in self.selected_card_indexes:
                self.selected_card_indexes.remove(select_card_index)
            elif select_card_index != -1 and len(self.selected_card_indexes) < self.num_card:
                self.selected_card_indexes.append(select_card_index)

            # 如果确认按钮存在并点在确认按钮上
            if self.tip_text and self.button_rect.collidepoint(event.pos):
                if len(self.selected_card_indexes) == self.num_card:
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
                        self.selected_card_indexes.clear()
                        self.toggleActive()

                        return True, animations

        return False, None

    def toggleActive(self):
        if self.active:
            self.active = False
            self.frame = 0
        else:
            self.active = True

    def selectResourceCard(self, num_card: int, tip_text: str, stage: stage.Stage):
        self.num_card = num_card
        self.stage = stage
        self.tip_text = tip_text
        if not self.active:
            self.toggleActive()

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
        max_spred = 600
        if total_ideal > max_spred:
            card_gap = (max_spred - self.card_width) / (resource_count - 1)

        # 整体居中
        total_width = card_gap * (resource_count - 1) + self.card_width
        start_x = self.gameui.screen_width / 2 - total_width / 2 + card_gap

        x = start_x + resource_index * card_gap
        y = self.gameui.screen_height / 5 * 4      # 展开后的垂直位置（屏幕中间偏下）
        return (x, y)

class SelectPlayerDevCards(PlayerUi):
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
                    last_rect = (i, rect, dev_card)
                elif last_rect != None:
                    if last_rect[2] != game.DevelopmentCard.VICTORY_POINT:
                        pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)
                    last_rect = None

            # 渲染卡牌
            backup_rect = rect.inflate(5, 5)
            self.backup_rects.append(backup_rect)
            self.gameui.ui_screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
            # 如果是选中的卡，添加绿框
            if self.selected_card_index != None and i == self.selected_card_index:
                pygame.draw.rect(self.gameui.ui_screen, selected_color, rect, 5, 5)

        if last_rect != None:
            if last_rect[2] != game.DevelopmentCard.VICTORY_POINT:
                pygame.draw.rect(self.gameui.ui_screen, hover_color, last_rect[1], 5, 5)

        # 渲染提示文字
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            tip_text = font.render(self.tip_text, False, (255,255,255), self.player.color)
            tip_rect = tip_text.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2))
            self.backup_rects.append(tip_rect)
            self.gameui.ui_screen.blit(tip_text, tip_rect)
            self.gameui.addRenderBoxes([tip_rect])

        # 渲染确认按钮
        if self.tip_text:
            font = pygame.font.Font(None, 30)
            ok_button = font.render("Use", False, (0,0,0))
            button_rect = ok_button.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height / 2 + 50))
            bg_rect = button_rect.inflate(40, 20)
            if self.button_rect == None:
                self.button_rect = bg_rect
            pygame.draw.rect(self.gameui.ui_screen, hover_color if bg_rect.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), bg_rect, border_radius = 20)
            self.gameui.ui_screen.blit(ok_button, button_rect)
            self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if not self.active or self.frame < self.alpha_frame:
            return False, None

        # 如果点击的右键，隐藏这个界面
        if event.button == RIGHT_BUTTON:
            self.toggleActive()
            if self.tip_text:
                success, animations = self.stage.choose([])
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
                    return True, animations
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
            elif select_card[1] != game.DevelopmentCard.VICTORY_POINT:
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

    def toggleActive(self):
        if self.active:
            self.active = False
            self.frame = 0
        else:
            self.active = True

    def selectDevCard(self, tip_text: str, stage: stage.Stage):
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
        max_spred = 600
        if total_ideal > max_spred:
            card_gap = (max_spred - self.card_width) / (dev_count - 1)

        # 整体居中
        total_width = card_gap * (dev_count - 1) + self.card_width
        start_x = self.gameui.screen_width / 2 - total_width / 2 + card_gap

        x = start_x + dev_index * card_gap
        y = self.gameui.screen_height / 5 * 4      # 展开后的垂直位置（屏幕中间偏下）
        return (x, y)

class MainStageUi(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, options:list[game_play_stage.MainStage.Substage], stage: stage.Stage):
        self.player_id = player_id
        self.gameui = game_ui
        self.options = options
        self.stage = stage
        self.player = game_ui.katan.players[player_id]
        self.need_update= True

        self.settlement_img = pygame.image.load(f"picture/settlement{player_id}.png").convert_alpha()
        self.settlement_img = pygame.transform.smoothscale(self.settlement_img, (22, 22))
        self.settlement_rect = self.settlement_img.get_rect()
        self.settlement_rect.center = (35, self.gameui.screen_height / 2 + 80)
        self.settlement_hover = False

        self.city_img = pygame.image.load(f"picture/city{player_id}.png").convert_alpha()
        self.city_img = pygame.transform.smoothscale(self.city_img, (34, 33))
        self.city_rect = self.city_img.get_rect()
        self.city_rect.center = (85, self.gameui.screen_height / 2 + 80)
        self.city_hover = False

        self.road_img = pygame.image.load(f"picture/road{player_id}.png").convert_alpha()
        self.road_img = pygame.transform.smoothscale(self.road_img, (44, 16))
        self.road_rect = self.road_img.get_rect()
        self.road_rect.center = (35, self.gameui.screen_height / 2 + 115)
        self.road_hover = False

        self.dev_card_img = pygame.image.load(f"picture/development_back.png").convert_alpha()
        self.dev_card_img = pygame.transform.smoothscale(self.dev_card_img, (84, 124.5))
        self.dev_card_rect = self.dev_card_img.get_rect()
        self.dev_card_rect.center = (self.gameui.screen_width - 80, self.gameui.screen_height / 2 + 100)
        self.dev_card_hover = False

        font = pygame.font.Font(None, 20)
        self.button_text = font.render(f"END TURN", False, (0,0,0))
        self.button_text_rect = self.button_text.get_rect(center=(105, self.gameui.screen_height / 2 + 150))
        self.button_rect = self.button_text_rect.inflate(30, 15)
        self.end_button_hover = False

    def render(self):
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        if self.need_update or self.settlement_hover != self.settlement_rect.collidepoint(mouse_pos):
            self.settlement_hover = self.settlement_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.settlement_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.settlement_rect.inflate(6, 6)])
            if self.settlement_hover and game_play_stage.MainStage.Substage.BUILD_SETTLEMENT in self.options:
                self.gameui.addRenderBoxes([self.settlement_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.settlement_img), self.settlement_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.settlement_rect])
                self.gameui.screen.blit(self.settlement_img, self.settlement_rect)

        if self.need_update or self.city_hover != self.city_rect.collidepoint(mouse_pos):
            self.city_hover = self.city_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.city_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.city_rect.inflate(6, 6)])
            if self.city_hover and game_play_stage.MainStage.Substage.BUILD_CITY in self.options:
                self.gameui.addRenderBoxes([self.city_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.city_img), self.city_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.city_rect])
                self.gameui.screen.blit(self.city_img, self.city_rect)

        if self.need_update or self.road_hover != self.road_rect.collidepoint(mouse_pos):
            self.road_hover = self.road_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.road_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.road_rect.inflate(6, 6)])
            if self.road_hover and game_play_stage.MainStage.Substage.BUILD_ROAD in self.options:
                self.gameui.addRenderBoxes([self.road_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.road_img), self.road_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.road_rect])
                self.gameui.screen.blit(self.road_img, self.road_rect)

        if self.need_update or self.dev_card_hover != self.dev_card_rect.collidepoint(mouse_pos):
            self.dev_card_hover = self.dev_card_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.dev_card_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.dev_card_rect.inflate(6, 6)])
            if self.dev_card_hover and game_play_stage.MainStage.Substage.BUILD_DEV_CARD in self.options:
                self.gameui.addRenderBoxes([self.dev_card_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.dev_card_img), self.dev_card_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.dev_card_rect])
                self.gameui.screen.blit(self.dev_card_img, self.dev_card_rect)

        if self.need_update or (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) or (self.end_button_hover != self.button_rect.collidepoint(mouse_pos)):
            self.end_button_hover = self.button_rect.collidepoint(mouse_pos)
            button_color = ui.color_over_time(self.player.color,(255,255,255)) if (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) else self.player.color
            pygame.draw.rect(self.gameui.screen, hover_color if self.end_button_hover else button_color, self.button_rect, border_radius = 10)
            self.gameui.screen.blit(self.button_text, self.button_text_rect)
            self.gameui.addRenderBoxes([self.button_rect.inflate(5, 5)])
        #TODO handle other options
        self.need_update = False

    def forceRender(self):
        self.need_update = True
        self.render()

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button != LEFT_BUTTON:
            return False, None

        score_board = self.gameui.score_boards[self.player_id]
        if self.settlement_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_SETTLEMENT in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_SETTLEMENT])
            if success:
                return True, animations
        elif self.city_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_CITY in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_CITY])
            if success:
                return True, animations
        elif self.road_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_ROAD in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_ROAD])
            if success:
                return True, animations
        elif self.dev_card_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_DEV_CARD in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_DEV_CARD])
            if success:
                return True, animations
        elif score_board.dev_rect and score_board.dev_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.USE_DEV_CARD in self.options:
            if not score_board.dev_card_pannel.active:
                success, animations = self.stage.choose([game_play_stage.MainStage.Substage.USE_DEV_CARD])
                if success:
                    return True, animations
        elif self.button_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.END in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.END])
            if success:
                self.gameui.screen.fill((240, 214, 155), self.settlement_rect)
                self.gameui.screen.fill((240, 214, 155), self.city_rect)
                self.gameui.screen.fill((240, 214, 155), self.road_rect)
                self.gameui.screen.fill((240, 214, 155), self.dev_card_rect)
                self.gameui.screen.fill((240, 214, 155), self.button_rect)
                self.gameui.addRenderBoxes([self.settlement_rect, self.city_rect, self.road_rect, self.dev_card_rect, self.button_rect])
                return True, animations

        return False, None

    @classmethod
    def makeHoverImage(cls, img, color=(30, 200, 30), thickness=3):
        """给图片生成贴合轮廓的描边图"""
        mask = pygame.mask.from_surface(img)

        # 创建比原图大 thickness*2 的画布
        w, h = img.get_size()
        pad = thickness
        outline_surf = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)

        # 把 mask 向 8 个方向偏移，叠加，得到"膨胀"的轮廓
        offsets = [(-pad, 0), (pad, 0), (0, -pad), (0, pad),
                (-pad, -pad), (pad, -pad), (-pad, pad), (pad, pad)]
        for ox, oy in offsets:
            # 用 mask 画彩色轮廓
            colored = mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
            outline_surf.blit(colored, (pad + ox, pad + oy))

        # 把原图叠在中间
        outline_surf.blit(img, (pad, pad))

        return outline_surf

class SelectResourceCard(PlayerUi):
    def __init__(self, player_id: int, available_resources: list[game.ResourceCard],
                 gameui: ui.GameUi, stage: stage.Stage, max_total: int = None):
        self.player_id = player_id
        self.player = gameui.katan.players[player_id]
        self.gameui = gameui
        self.stage = stage

        self.available_resources = available_resources

        self.max_per_resource = 4
        self.max_total = max_total
        self.counts = {res: 0 for res in self.available_resources}

        self.backup_rects = []
        self.button_rect = None
        self.resource_rects = {}

        self.card_w, self.card_h = 90, 120
        self.stack_offset = 15          # 堆叠时每张向下偏移
        self.anim_duration = 20         # 动画总帧数
        self.fade_frames = 10           # 渐显/渐隐帧数
        self.drop_height = 60           # 落下/上移距离
        self.anims = {}                 # {res: {"type": "add"/"remove", "frame": int}}

        self._compute_positions()
        self._img_cache = {}            # 缓存缩放后的图，避免每帧 load

    def _compute_positions(self):
        n = len(self.available_resources)
        if n == 0:
            return
        spacing = self.card_w + 25
        total_w = spacing * n - 25
        start_x = self.gameui.screen_width / 2 - total_w / 2 + self.card_w / 2
        cy = self.gameui.screen_height - self.card_h / 2 - 100
        for i, res in enumerate(self.available_resources):
            cx = start_x + i * spacing
            rect = pygame.Rect(0, 0, self.card_w, self.card_h)
            rect.center = (cx, cy)
            self.resource_rects[res] = rect

    def _get_card_img(self, res):
        if res not in self._img_cache:
            img = pygame.image.load(res.value).convert_alpha()
            img = pygame.transform.smoothscale(img, (self.card_w, self.card_h))
            self._img_cache[res] = img
        return self._img_cache[res]

    def _total(self):
        return sum(self.counts.values())

    def _clear_backup(self):
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0, 0, 0, 0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

    def _update_anims(self):
        for res in list(self.anims.keys()):
            self.anims[res]["frame"] += 1
            if self.anims[res]["frame"] >= self.anim_duration:
                del self.anims[res]

    def render(self):
        self._update_anims()
        self._clear_backup()
        mouse_pos = pygame.mouse.get_pos()
        font = pygame.font.Font(None, 30)

        for res in self.available_resources:
            self._render_resource_stack(res, mouse_pos)

        # 总数提示
        total = self._total()
        hint_text = f"Select {self.max_total} resource(s)" if self.max_total is not None \
                    else f"Select trade resource(s)"
        hint = font.render(hint_text, False, (0, 0, 0))
        hint_rect = hint.get_rect(center=(self.gameui.screen_width / 2,
                                          self.gameui.screen_height * 0.42))
        self.backup_rects.append(hint_rect.inflate(5, 5))
        self.gameui.ui_screen.blit(hint, hint_rect)
        self.gameui.addRenderBoxes([hint_rect])

        # 确定按钮
        ok_text = font.render("OK", False, (0, 0, 0))
        ok_rect = ok_text.get_rect(center=(self.gameui.screen_width / 2,
                                           self.gameui.screen_height - 35))
        button_rect = ok_rect.inflate(40, 18)
        self.button_rect = button_rect
        color = (30, 200, 30) if (total > 0 and button_rect.collidepoint(mouse_pos)) \
                else (200, 200, 200) if total > 0 else (120, 120, 120)
        pygame.draw.rect(self.gameui.ui_screen, color, button_rect, border_radius=12)
        self.gameui.ui_screen.blit(ok_text, ok_rect)
        self.backup_rects.append(button_rect.inflate(5, 5))
        self.gameui.addRenderBoxes([button_rect])

    def _render_resource_stack(self, res, mouse_pos):
        base = self.resource_rects[res]
        count = self.counts[res]
        anim = self.anims.get(res)

        # 正常显示的卡数量（排除 add 动画正在落下的那张）
        normal_count = count
        if anim and anim["type"] == "add":
            normal_count -= 1

        # ---- 正常卡 / 半透明占位 ----
        if count == 0 and not anim:
            img = self._get_card_img(res).copy()
            img.set_alpha(200)
            rect = img.get_rect(center=base.center)
            self._blit(img, rect)
        else:
            for i in range(normal_count):
                img = self._get_card_img(res)
                rect = img.get_rect(center=(base.centerx, base.centery + i * self.stack_offset))
                self._blit(img, rect)

        # ---- 动画卡 ----
        if anim:
            if anim["type"] == "add":
                i = count - 1
            else:
                i = count
            target_y = base.centery + i * self.stack_offset
            progress = anim["frame"] / self.anim_duration

            if anim["type"] == "add":
                # 加速落下
                ease = progress * progress
                y = target_y - self.drop_height * (1 - ease)
                # 前 10 帧渐显
                if anim["frame"] <= self.fade_frames:
                    alpha = int(255 * anim["frame"] / self.fade_frames)
                else:
                    alpha = 255
            else:
                # 减速上移
                ease = 1 - (1 - progress) ** 2
                y = target_y - self.drop_height * ease
                # 最后 10 帧渐隐
                remaining = self.anim_duration - anim["frame"]
                if remaining <= self.fade_frames:
                    alpha = max(0, int(255 * remaining / self.fade_frames))
                else:
                    alpha = 255

            img = self._get_card_img(res).copy()
            img.set_alpha(alpha)
            rect = img.get_rect(center=(base.centerx, y))
            self._blit(img, rect)

        # ---- 计数 ×N ----
        if count > 1:
            big_font = pygame.font.Font(None, 40)
            label = big_font.render(f"×{count}", False, (0, 0, 0))
            label_rect = label.get_rect(center=(base.centerx, base.bottom + 30))
            self.backup_rects.append(label_rect.inflate(5, 5))
            self.gameui.ui_screen.blit(label, label_rect)
            self.gameui.addRenderBoxes([label_rect])

        # ---- 悬停高亮 ----
        if base.collidepoint(mouse_pos):
            highlight_rect = base.inflate(0, self.stack_offset * max(0, count - 1))
            highlight_rect = highlight_rect.move(0, self.stack_offset / 2 * max(0, count - 1))
            pygame.draw.rect(self.gameui.ui_screen, (30, 200, 30),
                             highlight_rect, 3, 5)
            self.gameui.addRenderBoxes([highlight_rect])

    def _blit(self, img, rect):
        self.backup_rects.append(rect.inflate(5, 5))
        self.gameui.ui_screen.blit(img, rect)
        self.gameui.addRenderBoxes([rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        # 确定按钮
        if (event.button == LEFT_BUTTON and self.button_rect
                and self.button_rect.collidepoint(event.pos)):
            if self._total() > 0:
                selected = []
                for res in self.available_resources:
                    selected.extend([res] * self.counts[res])
                success, animations = self.stage.choose(selected)
                if success:
                    self._clear_backup()
                    return True, animations
            return False, None

        # 资源位置：左键 +1 / 右键 -1
        for res in self.available_resources:
            if not self.resource_rects[res].collidepoint(event.pos):
                continue

            if event.button == 1:
                if self.counts[res] >= self.max_per_resource:
                    return False, None
                if self.max_total is not None and self._total() + 1 > self.max_total:
                    return False, None
                self.counts[res] += 1
                self.anims[res] = {"type": "add", "frame": 0}   # 覆盖旧动画

            elif event.button == 3:
                if self.counts[res] <= 0:
                    return False, None
                self.counts[res] -= 1
                self.anims[res] = {"type": "remove", "frame": 0}

            return False, None

        return False, None