import animation
import game
import pygame
import random
from stage.stage import Stage
import game_ui.ui as ui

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

class SelectSlotButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, slots: list[game.Slot], stage: Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.slots = slots
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置
        self.hover_rect = None

        self.settlement_img = pygame.image.load(self.player.color.settlement_path).convert_alpha()
        self.settlement_img = pygame.transform.smoothscale(self.settlement_img, (22, 22))
        self.city_img = pygame.image.load(self.player.color.city_path).convert_alpha()
        self.city_img = pygame.transform.smoothscale(self.city_img, (34, 33))

    def render(self):
        mouse_pos = pygame.mouse.get_pos()
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False

        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True
        if self.hover_rect is not None:
            self.gameui.ui_screen.fill((0,0,0,0), self.hover_rect)
            renderBoxes.append(self.hover_rect)
            self.hover_rect = None

        for slot in self.slots:
            if slot.player_id == -1:
                img = self.settlement_img.copy()
            else:
                img = self.city_img.copy()
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = img.get_rect(center=slot_pos)

            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)

            self.gameui.ui_screen.fill((0,0,0,0), hitbox)
            if hitbox.collidepoint(mouse_pos):
                renderBoxes.append(hitbox)
                img.set_alpha(200)
                hitbox = hitbox.move(0, -15)
                self.hover_rect = hitbox
            else:
                img.set_alpha(200)
                img = pygame.transform.grayscale(img)
                img.fill(ui.color_over_time(self.player.color.color_value, hover_color), special_flags=pygame.BLEND_RGB_MULT)
                img.fill((100, 100, 100), special_flags=pygame.BLEND_RGB_ADD)
            self.gameui.ui_screen.blit(img, hitbox)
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
                        if self.hover_rect:
                            self.gameui.addRenderBoxes([self.hover_rect])
                            self.gameui.ui_screen.fill((0,0,0,0), self.hover_rect)
                        if self.backup_rects:
                            for rect in self.backup_rects:
                                self.gameui.addRenderBoxes([rect])
                                self.gameui.ui_screen.fill((0,0,0,0), rect)
                        return True, animations
        elif event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                if self.hover_rect:
                    self.gameui.addRenderBoxes([self.hover_rect])
                    self.gameui.ui_screen.fill((0,0,0,0), self.hover_rect)
                if self.backup_rects:
                    for rect in self.backup_rects:
                        self.gameui.addRenderBoxes([rect])
                        self.gameui.ui_screen.fill((0,0,0,0), rect)
                return True, animations

        return False, None

class SelectTerrianButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, terrian_slots: list[game.TerrianSlot], stage: Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.terrian_slots = terrian_slots
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        mouse_pos = pygame.mouse.get_pos()
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True
        for terrian_slot in self.terrian_slots:
            terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
            pygame.draw.circle(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), terrian_pos, 20, 5)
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
                return True, []

        return False, None

class SelectRoadButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, roads: list[game.Road], stage: Stage):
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
            pygame.draw.line(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), slot1_pos, slot2_pos, 10)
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
                return True, []

        return False, None

class RollDiceButton(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, stage: Stage):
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
        pygame.draw.rect(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), bg_rect, border_radius = 10)
        self.gameui.ui_screen.blit(button, button_rect)
        self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if self.backup_rect and event.button == LEFT_BUTTON and self.backup_rect.collidepoint(event.pos):
            success, animations = self.stage.choose([])
            if success:
                if self.backup_rect != None:
                    self.gameui.addRenderBoxes([self.backup_rect])
                    self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)
                return True, animations

        return False, None

class SelectPlayerButton(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, target_player_ids: list[int], stage: Stage):
            self.target_player_ids = target_player_ids
            self.player_id = player_id
            self.player = game_ui.katan.players[player_id]
            self.gameui = game_ui
            self.stage = stage
            self.backup_rects = None # 被按钮遮盖部分的位置

    def render(self):
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()

        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            needBackup = True

        for target_player_id in self.target_player_ids:
            color = self.gameui.katan.players[target_player_id].color.color_value
            hitbox = self.gameui.katan.players[target_player_id].pannel_pos
            if needBackup:
                backup_rect = hitbox.inflate(20, 20)
                self.backup_rects.append(backup_rect)

            pygame.draw.rect(self.gameui.ui_screen, hover_color + (100,) if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value) + (100,), hitbox, border_radius=10)
            pygame.draw.rect(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color.color_value), hitbox, width=3, border_radius=10)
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

class SelectResourceCard(PlayerUi):
    def __init__(self, player_id: int, available_resources: list[game.ResourceCard],
                 gameui: ui.GameUi, stage: Stage, max_total: int = None):
        self.player_id = player_id
        self.player = gameui.katan.players[player_id]
        self.gameui = gameui
        self.stage = stage

        self.available_resources = available_resources

        if max_total == None:
            self.max_per_resource = 4
        else:
            self.max_per_resource = max_total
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
        rects = self.gameui.renderTextOnUiScreen(f"Select {self.max_total} resource(s)" if self.max_total is not None else f"Select trade resource(s)",
                                                 (self.gameui.screen_width / 2, self.gameui.screen_height * 0.42),
                                                 self.player.color.color_value, font)
        self.backup_rects.extend(rects)
        self.gameui.addRenderBoxes(rects)

        # 确定按钮
        ok_text = font.render("OK", False, (0, 0, 0))
        ok_rect = ok_text.get_rect(center=(self.gameui.screen_width / 2,
                                           self.gameui.screen_height / 2 + 50))
        button_rect = ok_rect.inflate(40, 18)
        self.button_rect = button_rect
        color = (30, 200, 30) if (total > 0 and button_rect.collidepoint(mouse_pos)) \
                else self.player.color.color_value if total > 0 else (120, 120, 120)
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
            label = big_font.render(f"x{count}", False, (0, 0, 0))
            label_rect = label.get_rect(center=(base.centerx, base.bottom + 30))
            self.backup_rects.append(label_rect.inflate(5, 5))
            self.gameui.ui_screen.blit(label, label_rect)
            self.gameui.addRenderBoxes([label_rect])

        # ---- 悬停高亮 ----
        if base.collidepoint(mouse_pos):
            highlight_rect = base.inflate(0, self.stack_offset * max(0, count - 1))
            highlight_rect = highlight_rect.move(0, self.stack_offset / 2 * max(0, count - 1))
            self.backup_rects.append(highlight_rect)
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

            if event.button == LEFT_BUTTON:
                if self.counts[res] >= self.max_per_resource:
                    return False, None
                if self.max_total is not None and self._total() + 1 > self.max_total:
                    return False, None
                self.counts[res] += 1
                self.anims[res] = {"type": "add", "frame": 0}   # 覆盖旧动画

            elif event.button == RIGHT_BUTTON:
                if self.counts[res] <= 0:
                    return False, None
                self.counts[res] -= 1
                self.anims[res] = {"type": "remove", "frame": 0}

            return False, None

        if event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                self._clear_backup()
                return True, animations

        return False, None

class GameOverUi(PlayerUi): #TODO ai生成，未检查
    def __init__(self, winner_id:int, gameui:ui.GameUi, game_over_animation:animation.GameOverAnimation ,stage:Stage=None):
        self.winner_id = winner_id
        self.gameui = gameui
        self.game_over_animation = game_over_animation
        self.player = gameui.katan.players[winner_id]
        self.stage = stage
        self.backup_rects = []

        # 字体
        self.title_font = pygame.font.Font(None, 52)
        self.label_font = pygame.font.Font(None, 30)
        self.count_font = pygame.font.Font(None, 34)
        self.total_font = pygame.font.Font(None, 42)
        self.button_font = pygame.font.Font(None, 34)

        # 图标（缺失时返回 None，render 里画占位框）
        self.settlement_img = self._load_scaled(
            self.player.color.settlement_path, (30, 30))
        self.city_img = self._load_scaled(
            self.player.color.city_path, (44, 44))
        self.vp_card_img = self._load_scaled(
            game.DevelopmentCard.VICTORY_POINT.value, (40, 54))
        self.longest_road_img = self._load_scaled(
            "picture/longest_road.png", (40, 54))
        self.largest_army_img = self._load_scaled(
            "picture/largest_army.png", (40, 54))

        # OK 按钮文字
        self.ok_text = self.button_font.render("OK", True, (30, 30, 55))
        self.ok_text_rect = self.ok_text.get_rect()
        self.ok_button_rect = pygame.Rect(0, 0, 120, 42)

        self._compute_items()
        self._compute_layout()

    # ---------------- 内部工具 ----------------

    def _load_scaled(self, path, size):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.smoothscale(img, size)
        except (FileNotFoundError, pygame.error):
            return None

    def _count_buildings(self):
        settlements, cities = 0, 0
        for row in self.gameui.katan.slots:
            for slot in row:
                if slot.player_id != self.winner_id:
                    continue
                if slot.vp == 1:
                    settlements += 1
                elif slot.vp == 2:
                    cities += 1
        return settlements, cities

    def _compute_items(self):
        p = self.player
        settlements, cities = self._count_buildings()
        vp_cards = p.development_cards.count(game.DevelopmentCard.VICTORY_POINT)

        # (label, img, count, score, placeholder_text)
        self.items = []
        if settlements > 0:
            self.items.append(("Settlements", self.settlement_img,
                               settlements, settlements * 1, None))
        if cities > 0:
            self.items.append(("Cities", self.city_img,
                               cities, cities * 2, None))
        if vp_cards > 0:
            self.items.append(("Victory Point Cards", self.vp_card_img,
                               vp_cards, vp_cards * 1, None))
        if p.is_longest_road:
            self.items.append(("Longest Road", self.longest_road_img,
                               1, 2, "LR"))
        if p.is_largest_army:
            self.items.append(("Largest Army", self.largest_army_img,
                               1, 2, "LA"))

        self.total_score = sum(item[3] for item in self.items)

    def _compute_layout(self):
        self.panel_w = 480
        title_h = 80
        row_h = 52
        footer_h = 130
        rows = max(1, len(self.items))
        self.panel_h = title_h + rows * row_h + footer_h

        self.panel_rect = pygame.Rect(0, 0, self.panel_w, self.panel_h)
        self.panel_rect.center = (self.gameui.screen_width / 2,
                                  self.gameui.screen_height / 2)

        # OK 按钮：面板底部居中
        self.ok_button_rect.center = (self.panel_rect.centerx,
                                      self.panel_rect.bottom - 42)
        self.ok_text_rect.center = self.ok_button_rect.center

    def _add(self, rect):
        self.backup_rects.append(rect)
        self.gameui.addRenderBoxes([rect])

    def _clear(self):
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0, 0, 0, 0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

    # ---------------- 绘制 ----------------

    def render(self):
        self._clear()
        mouse_pos = pygame.mouse.get_pos()

        # ---- 阴影 ----
        shadow = self.panel_rect.move(6, 6)
        pygame.draw.rect(self.gameui.ui_screen, (0, 0, 0, 120),
                         shadow, border_radius=18)
        self._add(shadow)

        # ---- 背景 + 金色外框 ----
        pygame.draw.rect(self.gameui.ui_screen, (30, 30, 55, 235),
                         self.panel_rect, border_radius=18)
        pygame.draw.rect(self.gameui.ui_screen, (255, 215, 0),
                         self.panel_rect, 3, border_radius=18)
        pygame.draw.rect(self.gameui.ui_screen, (200, 180, 100),
                         self.panel_rect.inflate(-10, -10), 1, border_radius=14)
        self._add(self.panel_rect)

        # ---- 标题 ----
        title = self.title_font.render(f"Winner: {self.player.name}",
                                       True, (255, 215, 0))
        title_rect = title.get_rect(center=(self.panel_rect.centerx,
                                            self.panel_rect.top + 40))
        self.gameui.ui_screen.blit(title, title_rect)
        self._add(title_rect)

        # ---- 标题分隔线 ----
        line_y = self.panel_rect.top + 74
        pygame.draw.line(self.gameui.ui_screen, (200, 180, 100),
                         (self.panel_rect.left + 24, line_y),
                         (self.panel_rect.right - 24, line_y), 2)
        self._add(pygame.Rect(self.panel_rect.left + 24, line_y - 2,
                              self.panel_w - 48, 4))

        # ---- 得分项 ----
        row_h = 52
        row_start = self.panel_rect.top + 80
        left_x = self.panel_rect.left + 36
        right_x = self.panel_rect.right - 36
        icon_cx = left_x + 24

        for i, (label, img, count, score, placeholder) in enumerate(self.items):
            cy = row_start + i * row_h + row_h / 2

            # 图标 / 占位
            if img is not None:
                icon_rect = img.get_rect(center=(icon_cx, cy))
                self.gameui.ui_screen.blit(img, icon_rect)
                self._add(icon_rect)
            else:
                ph = pygame.Rect(0, 0, 40, 40)
                ph.center = (icon_cx, cy)
                pygame.draw.rect(self.gameui.ui_screen, (200, 180, 100),
                                 ph, 2, border_radius=6)
                self._add(ph)
                if placeholder:
                    ph_text = self.label_font.render(placeholder, True,
                                                     (255, 215, 0))
                    ph_text_rect = ph_text.get_rect(center=ph.center)
                    self.gameui.ui_screen.blit(ph_text, ph_text_rect)
                    self._add(ph_text_rect)

            # 标签
            label_surf = self.label_font.render(label, True, (255, 255, 255))
            label_rect = label_surf.get_rect(midleft=(left_x + 60, cy))
            self.gameui.ui_screen.blit(label_surf, label_rect)
            self._add(label_rect)

            # xN
            count_surf = self.count_font.render(f"x{count}", True,
                                                (220, 220, 220))
            count_rect = count_surf.get_rect(midright=(right_x - 70, cy))
            self.gameui.ui_screen.blit(count_surf, count_rect)
            self._add(count_rect)

            # +分数
            score_surf = self.count_font.render(f"+{score}", True,
                                                (255, 215, 0))
            score_rect = score_surf.get_rect(midright=(right_x, cy))
            self.gameui.ui_screen.blit(score_surf, score_rect)
            self._add(score_rect)

        # ---- 底部分隔线 + 总分 ----
        total_y = self.panel_rect.bottom - 100
        pygame.draw.line(self.gameui.ui_screen, (200, 180, 100),
                         (self.panel_rect.left + 24, total_y - 12),
                         (self.panel_rect.right - 24, total_y - 12), 2)
        self._add(pygame.Rect(self.panel_rect.left + 24, total_y - 14,
                              self.panel_w - 48, 4))

        total_label = self.total_font.render("Total Score", True,
                                             (255, 255, 255))
        total_label_rect = total_label.get_rect(
            midright=(right_x - 110, total_y + 14))
        self.gameui.ui_screen.blit(total_label, total_label_rect)
        self._add(total_label_rect)

        total_score = self.total_font.render(str(self.total_score), True,
                                             (255, 215, 0))
        total_score_rect = total_score.get_rect(
            midright=(right_x, total_y + 14))
        self.gameui.ui_screen.blit(total_score, total_score_rect)
        self._add(total_score_rect)

        # ---- OK 按钮 ----
        hovered = self.ok_button_rect.collidepoint(mouse_pos)
        btn_color = (255, 230, 120) if hovered else (255, 215, 0)
        pygame.draw.rect(self.gameui.ui_screen, btn_color,
                         self.ok_button_rect, border_radius=12)
        pygame.draw.rect(self.gameui.ui_screen, (120, 100, 40),
                         self.ok_button_rect, 2, border_radius=12)
        self.gameui.ui_screen.blit(self.ok_text, self.ok_text_rect)
        self._add(self.ok_button_rect)

    def mouseDownEvent(self, event) -> tuple[bool, list[animation.Animation]]:
        if (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.ok_button_rect.collidepoint(event.pos)):
            self.gameui.end_game_notified = True
            self.game_over_animation.active = False
            return True, [animation.GameFadeOutAnimation(self.gameui)]

        return False, None
