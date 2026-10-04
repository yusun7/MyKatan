import game
import pygame
import random
import stage
import ui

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
        self.dev_card_pannel = None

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
        if self.resource_rect and not self.resource_card_pannel.active and self.resource_rect.collidepoint(event.pos):
            self.resource_card_pannel.toggleActive()
        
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
        self.gameui.addUiRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for slot in self.slots:
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([slot])
                if success:
                    if self.backup_rects:
                        for rect in self.backup_rects:
                            self.gameui.addUiRenderBoxes([rect])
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
        self.gameui.addUiRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for terrian_slot in self.terrian_slots:
            terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([terrian_slot])
                if success:
                    if self.backup_rects:
                        for i in range(len(self.backup_rects) - 1, -1, -1):
                            self.gameui.addUiRenderBoxes([self.backup_rects[i]])
                            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                            self.gameui.renderSlots()

                    return True, animations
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
        self.gameui.addUiRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for road in self.roads:
            slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
            slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
            hitbox = ui.rect_from_points(slot1_pos, slot2_pos)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([road])
                if success:
                    if self.backup_rects:
                        for i in range(len(self.backup_rects) - 1, -1, -1):
                            self.gameui.addUiRenderBoxes([self.backup_rects[i]])
                            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rects[i])
                            self.gameui.renderSlots()

                    return True, animations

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
        self.gameui.addUiRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if self.backup_rect and self.backup_rect.collidepoint(event.pos):
            #success, animations = self.stage.choose([random.randint(1, 6), random.randint(1, 6)])
            success, animations = self.stage.choose([1, 6])
            if success:
                if self.backup_rect != None:
                    self.gameui.addUiRenderBoxes([self.backup_rect])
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
            self.gameui.addUiRenderBoxes([hitbox])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for target_player_id in self.target_player_ids:
            hitbox = self.gameui.katan.players[target_player_id].pannel_pos
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([target_player_id])
                if success:
                    if self.backup_rects != None:
                        for backup_rect in self.backup_rects:
                            self.gameui.addUiRenderBoxes([backup_rect])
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
        # print(f"player: {self.player_id}, num_card: {self.num_card}, selected_cards_num: {len(self.selected_card_indexes)}, string: {self.tip_text}")

        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addUiRenderBoxes([rect])
        self.backup_rects = []

        if not self.active:
            if self.button_rect:
                self.gameui.ui_screen.fill((0,0,0,0), self.button_rect)
                self.gameui.addUiRenderBoxes([self.button_rect])
            return 

        color = (255,255,255)
        hover_color = (30, 200, 30)
        selected_color = (100, 255, 100)
        mouse_pos = pygame.mouse.get_pos()

        if self.frame <= self.duration:
            self.frame += 1

        # 渲染资源手牌 
        num_resources = len(self.player.resource_cards)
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
            self.gameui.addUiRenderBoxes([rect])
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
            self.gameui.addUiRenderBoxes([tip_rect])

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
            self.gameui.addUiRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if not self.active:
            return False, None

        # 如果点击的右键，隐藏这个界面
        if event.button == 3:
            self.toggleActive()
            return False, None

        # 如果点在牌上
        num_resources = len(self.player.resource_cards)
        last_rect = None
        select_card_index = -1
        for i, _ in enumerate(self.player.resource_cards):
            rect = pygame.Rect(0 ,0, 90, 120)
            rect.center = self.getCardAnimaionPos(num_resources, i)
            if rect.collidepoint(event.pos):
                select_card_index = i

        print(f"select: {select_card_index}")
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
                            self.gameui.addUiRenderBoxes([backup_rect])
                            self.gameui.ui_screen.fill((0,0,0,0), backup_rect)
                    if self.button_rect != None:
                        self.gameui.addUiRenderBoxes([self.button_rect])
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