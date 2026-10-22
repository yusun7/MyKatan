import game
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
            #success, animations = self.stage.choose([1, 6])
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

            pygame.draw.rect(self.gameui.ui_screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), hitbox, 3, 20)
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
                 gameui: ui.GameUi, stage: stage.Stage, max_total: int = None):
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
                                           self.gameui.screen_height / 2 + 50))
        button_rect = ok_rect.inflate(40, 18)
        self.button_rect = button_rect
        color = (30, 200, 30) if (total > 0 and button_rect.collidepoint(mouse_pos)) \
                else self.player.color if total > 0 else (120, 120, 120)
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