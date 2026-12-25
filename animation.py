import game
import math
import pygame
import random
import game_ui.ui as ui

def calculateFallPosition(p1: tuple[float, float], p2: tuple[float, float], frame: int, duration: int) -> tuple[float, float]:
    t = frame / duration
    # v0 是初速度系数，0 = 从静止掉落，1 = 匀速，>1 更快
    v0 = 0.2
    t_curve = v0 * t + (1 - v0) * t * t

    x1, y1 = p1
    x2, y2 = p2
    return (
        x1 + (x2 - x1) * t_curve,
        y1 + (y2 - y1) * t_curve,
    )

class Animation:
    def __init__(self):
        pass

    def preupdate(self):
        raise NotImplementedError("子类必须实现preupdate")

    def update(self):
        raise NotImplementedError("子类必须实现update")

    def isDone(self) -> bool:
        raise NotImplementedError("子类必须实现update")

class BuildSettlementAnimation(Animation):
    def __init__(self, player_id: int, slot: game.Slot, gameui: ui.GameUi, duration: int = 15):
        self.player_id = player_id
        self.slot = slot
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0
        self.alpha_frame = 7
        self.end_pos = gameui.getSlotPos(slot.position[0], slot.position[1])
        self.start_pos = (self.end_pos[0], self.end_pos[1] - 30)
        self.backup_rect = None # 被动画遮盖部分的位置

    def preupdate(self):
        if self.backup_rect != None:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.board_screen.fill((0,0,0,0), self.backup_rect) 

    def update(self):
        if not self.active:
            return

        if self.frame >= self.duration:
            self.active = False

        if self.active:
            current_pos = calculateFallPosition(self.start_pos, self.end_pos, self.frame, self.duration)
            img = pygame.image.load(self.gameui.katan.players[self.player_id].color.settlement_path).convert_alpha()
            img = pygame.transform.smoothscale(img, (22, 22))
            if self.frame < self.alpha_frame:
                img.set_alpha(255 / self.alpha_frame * self.frame)
            rect = img.get_rect()
            rect.center = (current_pos[0], current_pos[1])
            # 保存被覆盖的图像
            self.backup_rect = rect.inflate(1, 1)
            # 更新动画
            self.gameui.board_screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
        else:
            self.gameui.renderRoads()
            self.gameui.renderSlots()
            self.gameui.renderRobber()
            self.gameui.renderPlayerPannel()
        self.frame += 1

    def isDone(self) -> bool:
        return not self.active

class BuildCityAnimation(Animation):
    def __init__(self, player_id: int, slot: game.Slot, gameui: ui.GameUi, duration: int = 30):
        self.player_id = player_id
        self.slot = slot
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0
        self.alpha_frame = 7
        self.slot_pos = gameui.getSlotPos(slot.position[0], slot.position[1])
        self.target_pos = (self.slot_pos[0], self.slot_pos[1] - 30)
        self.backup_rect = None # 被动画遮盖部分的位置

    def preupdate(self):
        if self.backup_rect != None:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.board_screen.fill((0,0,0,0), self.backup_rect)

    def update(self):
        if not self.active:
            return

        if self.frame >= self.duration:
            self.active = False

        if self.active:
            player = self.gameui.katan.players[self.player_id]
            if self.frame <= self.duration // 2: 
                current_pos = calculateFallPosition(self.slot_pos, self.target_pos, self.frame, self.duration // 2)
                img = pygame.image.load(player.color.settlement_path).convert_alpha()
                img = pygame.transform.smoothscale(img, (22, 22))
                rect = img.get_rect()
                if self.duration // 2 - self.frame < self.alpha_frame:
                    img.set_alpha(255 / self.alpha_frame * (self.duration // 2 - self.frame))
                rect.center = (current_pos[0], current_pos[1])
                # 保存被覆盖的图像
                self.backup_rect = rect.inflate(1, 1)
                # 更新动画
                self.gameui.board_screen.blit(img, rect)
                self.gameui.addRenderBoxes([rect])
            else:
                current_pos = calculateFallPosition(self.target_pos, self.slot_pos, self.frame - self.duration // 2, self.duration // 2)
                img = pygame.image.load(player.color.city_path).convert_alpha()
                img = pygame.transform.smoothscale(img, (35, 33))
                rect = img.get_rect()
                if self.frame - self.duration // 2 < self.alpha_frame:
                    img.set_alpha(255 / self.alpha_frame * (self.frame - self.duration // 2))
                rect.center = (current_pos[0], current_pos[1])
                # 保存被覆盖的图像
                self.backup_rect = rect.inflate(1, 1)
                self.backup_image = self.gameui.screen.subsurface(self.backup_rect).copy()
                # 更新动画
                self.gameui.board_screen.blit(img, rect)
                self.gameui.addRenderBoxes([rect])
        else:
            self.gameui.renderRoads()
            self.gameui.renderSlots()
            self.gameui.renderRobber()
            self.gameui.renderPlayerPannel()
        self.frame += 1

    def isDone(self) -> bool:
        return not self.active  

class BuildRoadAnimation(Animation):
    def __init__(self, player_id: int, road: game.Road, gameui: ui.GameUi, duration: int = 20):
        self.player = gameui.katan.players[player_id]
        self.road = road
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0
        self.end_slots = (gameui.getSlotPos(road.slot1.position[0], road.slot1.position[1]), gameui.getSlotPos(road.slot2.position[0], road.slot2.position[1]))
        self.start_slots = ((self.end_slots[0][0], self.end_slots[0][1] - 30), (self.end_slots[1][0], self.end_slots[1][1] - 30))
        self.backup_rect = None # 被动画遮盖部分的位置

    def preupdate(self):
        if self.backup_rect != None:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.board_screen.fill((0,0,0,0), self.backup_rect)

    def update(self):
        if not self.active:
            return

        self.frame += 1

        if self.frame >= self.duration:
            self.active = False
            current_pos1 = self.end_slots[0]
            current_pos2 = self.end_slots[1]

        if self.active:
            current_pos1 = calculateFallPosition(self.start_slots[0], self.end_slots[0], self.frame, self.duration)
            current_pos2 = calculateFallPosition(self.start_slots[1], self.end_slots[1], self.frame, self.duration)
            rect = ui.rect_from_points(current_pos1, current_pos2).inflate(1, 1)
            # 保存被覆盖的图像
            self.backup_rect = rect
            pygame.draw.line(self.gameui.board_screen, self.player.color.color_value, current_pos1, current_pos2, 10)
            self.gameui.addRenderBoxes([rect])
            self.gameui.renderSlots()
        else:
            self.gameui.renderRoads()
            self.gameui.renderSlots()
            self.gameui.renderRobber()

    def isDone(self) -> bool:
        return not self.active

class RollDiceAnimation(Animation):
    def __init__(self, target_num1: int, target_num2: int, gameui: ui.GameUi,
                 duration: int = 200,
                 pulse_duration: int = 20, pulse_scale: float = 0.1,
                 glow_duration: int = 20, glow_max_radius: int = 40):
        self.target_num1 = target_num1
        self.target_num2 = target_num2
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.dice_skip1 = 0
        self.dice_skip2 = 0
        self.max_skip = 30

        self.phase = "rolling"
        self.frame = 0
        self.pulse_duration = pulse_duration
        self.pulse_scale = pulse_scale
        self.glow_duration = glow_duration
        self.glow_max_radius = glow_max_radius
        self.is_seven = (target_num1 + target_num2) == 7

        self.backup_rects = []
        self._dice_img_cache = {}

    def preupdate(self):
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0, 0, 0, 0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

    def update(self):
        if not self.active:
            return
        if self.phase == "rolling":
            self._update_rolling()
        elif self.phase == "pulsing":
            self._update_pulsing()
        elif self.phase == "glowing":
            self._update_glowing()

    def isDone(self) -> bool:
        if not self.active:
            for rect in self.backup_rects:
                self.gameui.ui_screen.fill((0, 0, 0, 0), rect)
                self.gameui.addRenderBoxes([rect])
            self.backup_rects = []
            return True
        return False

    def _update_rolling(self):
        self.frame += 1
        locked1 = self.dice_skip1 >= self.max_skip
        locked2 = self.dice_skip2 >= self.max_skip

        if self.frame >= self.duration or (locked1 and locked2):
            self.gameui.dices[0] = self.target_num1
            self.gameui.dices[1] = self.target_num2
            self.phase = "pulsing"
            self.frame = 0
            self.gameui.renderDices()
            return

        probability = (1 - self.frame / self.duration) ** 2

        r = random.random()
        if not locked1:
            if r > probability:
                self.dice_skip1 += 1
                if self.dice_skip1 >= self.max_skip:
                    self.gameui.dices[0] = self.target_num1
            else:
                self.gameui.dices[0] = random.randint(1, 6)
                self.dice_skip1 = 0

        r = random.random()
        if not locked2:
            if r > probability:
                self.dice_skip2 += 1
                if self.dice_skip2 >= self.max_skip:
                    self.gameui.dices[1] = self.target_num2
            else:
                self.gameui.dices[1] = random.randint(1, 6)
                self.dice_skip2 = 0

        self.gameui.renderDices()

    def _update_pulsing(self):
        self.frame += 1
        if self.frame > self.pulse_duration:
            if self.is_seven:
                self.active = False
            else:
                self.phase = "glowing"
                self.frame = 0
            return

        t = self.frame / self.pulse_duration
        scale = 1.0 + self.pulse_scale * math.sin(t * math.pi)
        self._draw_dice_scaled(scale)

    def _update_glowing(self):
        self.frame += 1
        if self.frame > self.glow_duration:
            self.active = False
            return

        t = self.frame / self.glow_duration
        radius = 20 + self.glow_max_radius * t
        alpha = int(255 * (1 - t) ** 0.5)

        for i in range(2):
            cx = 30 + i * 50
            cy = self.gameui.screen_height / 2 + 30
            pygame.draw.circle(self.gameui.ui_screen,
                               (255, 215, 0, alpha),
                               (cx, cy), int(radius), 6)
            r = int(radius) + 6
            rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
            self.backup_rects.append(rect)
            self.gameui.addRenderBoxes([rect])

        self._draw_dice_scaled(1.0)

    def _get_dice_img(self, num):
        if num not in self._dice_img_cache:
            self._dice_img_cache[num] = pygame.image.load(
                f"picture/dice{num}.png").convert_alpha()
        return self._dice_img_cache[num]

    def _draw_dice_scaled(self, scale):
        base_size = 45
        size = max(1, int(base_size * scale))
        for i in range(2):
            img = self._get_dice_img(self.gameui.dices[i])
            img = pygame.transform.smoothscale(img, (size, size))
            rect = img.get_rect()
            rect.center = (30 + i * 50, self.gameui.screen_height / 2 + 30)

            self.gameui.ui_screen.blit(img, rect)
            self.backup_rects.append(rect.inflate(1, 1))
            self.gameui.addRenderBoxes([rect])

class ResourceCardAnimation(Animation):
    def __init__(self, resource_card: game.ResourceCard,
                  start_pos: tuple[float, float], end_pos: tuple[float, float],
                  gameui: ui.GameUi, duration: int = 40, delay: int = 0, wait_animation: Animation = None):
        self.resource_card = resource_card
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.gameui = gameui
        self.duration = duration
        self.delay = delay
        self.wait_animation = wait_animation
        self.active = True
        self.frame = 0
        self.fade_frame_num = 5
        self.alpha = 0
        self.backup_rect = None # 被动画遮盖部分的位置

    def preupdate(self):
        if self.backup_rect:
            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)
            self.gameui.addRenderBoxes([self.backup_rect])

    def update(self):
        if not self.active:
            return

        if self.wait_animation != None and not self.wait_animation.isDone():
            return

        if self.delay != 0:
            self.delay -= 1
            return

        self.frame += 1
        if self.frame >= self.duration:
            self.active = False

        if self.active:
            img = pygame.image.load(self.resource_card.value).convert_alpha()
            img = pygame.transform.smoothscale(img, (90, 120))
            if self.frame < self.fade_frame_num:
                self.alpha += 255 / self.fade_frame_num
            elif self.duration - self.frame < self.fade_frame_num:
                self.alpha -= 255 / self.fade_frame_num
            else:
                self.alpha = 255
            img.set_alpha(self.alpha)

            t = self.frame / self.duration
            x1, y1 = self.start_pos
            x2, y2 = self.end_pos
            current_pos = (
                x1 + (x2 - x1) * t,
                y1 + (y2 - y1) * t
            )
            rect = img.get_rect()
            rect.center = (current_pos[0], current_pos[1])

            # 保存被覆盖的图像
            self.backup_rect = rect.inflate(1, 1)
            self.gameui.ui_screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
        else:
            self.gameui.renderPlayerPannel()

    def isDone(self) -> bool:
        return not self.active

class MoveRobberAnimation(Animation):
    def __init__(self, terrian_slot: game.TerrianSlot, gameui: ui.GameUi, duration: int = 40):
            self.terrian_slot = terrian_slot
            x, y = gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            self.start_pos = (x - 25, y - 15)
            x, y = gameui.getHexCenter(gameui.katan.robber_location.position[0], gameui.katan.robber_location.position[1])
            self.end_pos = (x - 25, y - 15)
            self.gameui = gameui
            self.duration = duration
            self.active = True
            self.frame = 0
            self.backup_rect = None # 被动画遮盖部分的位置
            self.backup_image = None # 被动画遮盖部分的图像

    def preupdate(self):
        if self.backup_rect:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.screen.blit(self.backup_image, self.backup_rect)
        else:
            self.gameui.renderTerrian(self.terrian_slot)

    def update(self):
        if not self.active:
            return

        self.frame += 1
        if self.frame >= self.duration:
            self.active = False

        if self.active:
            img = pygame.image.load("picture/robber.png").convert_alpha()
            img = pygame.transform.smoothscale(img, (21, 49))

            t = self.frame / self.duration
            x1, y1 = self.start_pos
            x2, y2 = self.end_pos

            peak_height = 40
            x = x1 + (x2 - x1) * t

            # 二次函数：t=0 时 y=y1，t=1 时 y=y2，中间经过 peak_y
            y = y1 * (1 - t) + y2 * t - peak_height * 4 * t * (1 - t)

            rect = img.get_rect()
            rect.center = (x, y)

            # 保存被覆盖的图像
            self.backup_rect = rect.inflate(1, 1)
            self.backup_image = self.gameui.screen.subsurface(self.backup_rect).copy()
            self.gameui.screen.blit(img, rect)
            self.gameui.addRenderBoxes([rect])
        else:
            self.gameui.renderRobber()

    def isDone(self) -> bool:
        return not self.active

class DevCardAnimation(Animation):
    def __init__(self, player_id: int, dev_card: game.DevelopmentCard, is_build_dev: bool, gameui: ui.GameUi, duration: int = 40):
        self.player_id = player_id
        self.show_card_pos = (gameui.screen_width / 2, gameui.screen_height / 2 )
        self.is_build_dev = is_build_dev
        if is_build_dev:
            self.start_pos = gameui.dev_card_rect.center
            x, y, _, _ = gameui.katan.players[player_id].pannel_pos.move(100, 75)
            self.end_pos = (x, y)
        else:
            x, y, _, _ = gameui.katan.players[player_id].pannel_pos.move(100, 75)
            self.start_pos = (x, y)
        self.dev_card = dev_card
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0
        self.backup_rect = None # 被动画遮盖部分的位置
        img = pygame.image.load("picture/development_back.png")
        self.dev_card_back_img = pygame.transform.smoothscale(img, (90, 120))
        img = pygame.image.load(self.dev_card.value).convert_alpha()
        self.dev_card_img = pygame.transform.smoothscale(img, (90, 120))

    
    def preupdate(self):
        if self.backup_rect:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)

    def update(self):
        if not self.active:
            return

        self.frame += 1
        if self.frame >= self.duration:
            self.active = False

        if self.active:
            if self.is_build_dev:
                self.update_build_dev_card_animation()
            else:
                self.update_use_dev_card_animation()
        else:
            self.gameui.renderPlayerPannel()

    def isDone(self) -> bool:
        return not self.active

    def update_build_dev_card_animation(self):
        half = self.duration / 2
        fade_frames = 10
        card_w, card_h = self.dev_card_img.get_size()

        if self.frame <= half:
            # ===== 第一阶段：从 start_pos 移到 show_card_pos，同时宽度缩放翻牌 =====
            t = self.frame / half                # 0 → 1

            # 位置：start_pos → show_card_pos
            x1, y1 = self.start_pos
            x2, y2 = self.show_card_pos
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t

            # 宽度：前半 back 变窄，后半正面变宽
            if t < 0.5:
                ratio = 1 - t * 2
                img = self.dev_card_back_img
            else:
                ratio = (t - 0.5) * 2
                img = self.dev_card_img

            new_w = max(1, int(card_w * ratio))
            scaled = pygame.transform.smoothscale(img, (new_w, card_h))
            rect = scaled.get_rect(center=(cx, cy))

        else:
            # ===== 第二阶段：从 show_card_pos 移到 end_pos + 渐隐 =====
            t = (self.frame - half) / half       # 0 → 1
            x1, y1 = self.show_card_pos
            x2, y2 = self.end_pos
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t

            remaining = self.duration - self.frame
            if remaining <= fade_frames:
                alpha = max(0, int(255 * remaining / fade_frames))
            else:
                alpha = 255

            scaled = self.dev_card_img.copy()
            scaled.set_alpha(alpha)
            rect = scaled.get_rect(center=(cx, cy))

        # ===== 备份 + 绘制 =====
        self.backup_rect = rect.inflate(1, 1)
        self.gameui.ui_screen.blit(scaled, rect)
        self.gameui.addRenderBoxes([rect])

    def update_use_dev_card_animation(self):
        move_phase_end = self.duration * 2 / 3      # 移动阶段结束帧
        fade_in_frames = 10                          # 前 10 帧渐显
        fade_out_frames = 10                         # 最后 10 帧渐隐
        card_w, card_h = self.dev_card_img.get_size()

        if self.frame <= move_phase_end:
            # ===== 阶段 1：从 start_pos 移到 show_card_pos + 前 10 帧渐显 =====
            t = self.frame / move_phase_end          # 0 → 1

            x1, y1 = self.start_pos
            x2, y2 = self.show_card_pos
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t

            if self.frame <= fade_in_frames:
                alpha = int(255 * self.frame / fade_in_frames)
            else:
                alpha = 255

            scaled = self.dev_card_img
            scaled.set_alpha(alpha)
            rect = scaled.get_rect(center=(cx, cy))

        else:
            # ===== 阶段 2：固定在 show_card_pos，放大到 150% + 最后 10 帧渐隐 =====
            t = (self.frame - move_phase_end) / (self.duration - move_phase_end)   # 0 → 1

            scale = 1.0 + 0.5 * t                    # 1.0 → 1.5
            new_w = max(1, int(card_w * scale))
            new_h = max(1, int(card_h * scale))
            scaled = pygame.transform.smoothscale(self.dev_card_img, (new_w, new_h))

            remaining = self.duration - self.frame
            if remaining <= fade_out_frames:
                alpha = max(0, int(255 * remaining / fade_out_frames))
            else:
                alpha = 255
            scaled.set_alpha(alpha)

            rect = scaled.get_rect(center=self.show_card_pos)

        # ===== 备份 + 绘制 =====
        self.backup_rect = rect.inflate(1, 1)
        self.gameui.ui_screen.blit(scaled, rect)
        self.gameui.addRenderBoxes([rect])

class SpecialCardAnimation(Animation):
    def __init__(self, player_id: int, source_player_id: int, is_largest_army: bool, gameui: ui.GameUi, duration: int = 40, delay: int = 0):
        self.player_id = player_id
        self.source_player_id = source_player_id
        self.show_card_pos = (gameui.screen_width / 2, gameui.screen_height / 2 )
        if source_player_id == None:
            self.start_pos = gameui.dev_card_rect.center
            x, y, _, _ = gameui.katan.players[player_id].pannel_pos.move(100, 75)
            self.end_pos = (x, y)
        elif player_id == None:
            x, y, _, _ = gameui.katan.players[source_player_id].pannel_pos.move(100, 75)
            self.start_pos = (x, y)
            self.end_pos = gameui.dev_card_rect.center
        else:
            x, y, _, _ = gameui.katan.players[source_player_id].pannel_pos.move(100, 75)
            self.start_pos = (x, y)
            x, y, _, _ = gameui.katan.players[player_id].pannel_pos.move(100, 75)
            self.end_pos = (x, y)
        self.gameui = gameui
        self.delay = delay
        self.duration = duration
        self.active = True
        self.frame = 0
        self.backup_rect = None # 被动画遮盖部分的位置
        img = pygame.image.load("picture/development_back.png")
        self.dev_card_back_img = pygame.transform.smoothscale(img, (90, 120))
        if is_largest_army:
            img = pygame.image.load("picture/largest_army.png").convert_alpha()
        else:
            img = pygame.image.load("picture/longest_road.png").convert_alpha()
        self.special_card_img = pygame.transform.smoothscale(img, (100, 113))
    
    def preupdate(self):
        if self.backup_rect:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)

    def update(self):
        if not self.active:
            return

        if self.delay > 0:
            self.delay -= 1
            return

        self.frame += 1
        if self.frame >= self.duration:
            self.active = False

        if self.active:
            self.update_build_special_card_animation(self.source_player_id == -1)
        else:
            self.gameui.renderPlayerPannel()

    def isDone(self) -> bool:
        return not self.active

    def update_build_special_card_animation(self, flip: bool):
        half = self.duration / 2
        fade_frames = 10
        card_w, card_h = self.special_card_img.get_size()

        if self.frame <= half: #TODO: 需要改成如果flip是真不变，如果flip是假则取数
            # ===== 第一阶段：从 start_pos 移到 show_card_pos，同时宽度缩放翻牌 =====
            t = self.frame / half                # 0 → 1

            # 位置：start_pos → show_card_pos
            x1, y1 = self.start_pos
            x2, y2 = self.show_card_pos
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t

            if flip:
                # 宽度：前半 back 变窄，后半正面变宽
                if t < 0.5:
                    ratio = 1 - t * 2
                    img = self.dev_card_back_img
                else:
                    ratio = (t - 0.5) * 2
                    img = self.special_card_img

                new_w = max(1, int(card_w * ratio))
                scaled = pygame.transform.smoothscale(img, (new_w, card_h))
                rect = scaled.get_rect(center=(cx, cy))
            else:
                scaled = self.special_card_img
                rect = scaled.get_rect(center=(cx, cy))

        else:
            # ===== 第二阶段：从 show_card_pos 移到 end_pos + 渐隐 =====
            t = (self.frame - half) / half       # 0 → 1
            x1, y1 = self.show_card_pos
            x2, y2 = self.end_pos
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t

            remaining = self.duration - self.frame
            if remaining <= fade_frames:
                alpha = max(0, int(255 * remaining / fade_frames))
            else:
                alpha = 255

            scaled = self.special_card_img.copy()
            scaled.set_alpha(alpha)
            rect = scaled.get_rect(center=(cx, cy))

        # ===== 备份 + 绘制 =====
        self.backup_rect = rect.inflate(1, 1)
        self.gameui.ui_screen.blit(scaled, rect)
        self.gameui.addRenderBoxes([rect])

class ShakeAnimation(Animation):
    def __init__(self, gameui: ui.GameUi, duration: int = 30,
                 amplitude: float = 8.0, frequency: float = 35.0,
                 decay_power: float = 1.0, delay: int = 0, wait_animation: Animation = None):
        """
        duration:     总帧数
        amplitude:    初始振幅（像素）
        frequency:    震荡频率，越大越快
        decay_power:  衰减曲线: 1=线性，>1 前慢后快，<1 前快后慢
        """
        self.gameui = gameui
        self.duration = duration
        self.amplitude = amplitude
        self.frequency = frequency
        self.decay_power = decay_power
        self.delay = delay
        self.wait_animation = wait_animation
        self.active = True
        self.frame = 0

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        if self.wait_animation != None and not self.wait_animation.isDone():
            return

        if self.delay > 0:
            self.delay -= 1
            return
        
        self.frame += 1
        if self.frame > self.duration:
            self.active = False
            self.gameui.shake_offset = (0, 0)
            self.gameui.update(True)
            return

        t = self.frame / self.duration
        decay = (1 - t) ** self.decay_power

        # sin/cos 不同频率，形成椭圆轨迹，比单轴更自然
        phase = t * self.frequency * math.pi
        ox = math.sin(phase) * self.amplitude * decay
        oy = math.cos(phase * 1.3) * self.amplitude * decay * 0.7

        self.gameui.shake_offset = (int(ox), int(oy))

    def isDone(self) -> bool:
        return not self.active

class GameOverAnimation(Animation): #TODO ai生成，未检查
    class _Particle:
        def __init__(self, x, y, vx, vy, life, color, size=3):
            self.x = x
            self.y = y
            self.vx = vx
            self.vy = vy
            self.life = life
            self.max_life = life
            self.color = color
            self.size = size

            self.active = True

        def update(self, gravity=0.15, drag=0.985):
            self.x += self.vx
            self.y += self.vy
            self.vy += gravity
            self.vx *= drag
            self.vy *= drag
            self.life -= 1

        def alive(self):
            return self.life > 0

        def draw(self, surface):
            t = self.life / self.max_life
            alpha = int(255 * t)
            if alpha <= 0:
                return
            color = (*self.color[:3], alpha)
            r = max(1, int(self.size * t))
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), r)
    
    def __init__(self, gameui: ui.GameUi, spawn_interval: int = 25):
        self.gameui = gameui
        self.spawn_interval = spawn_interval      # 每隔多少帧发射一颗
        self.frame = 0
        self.particles = []
        self.active = True
        self.backup_rects = []

    # ---------------- 内部 ----------------
    def _spawn_firework(self):
        """发射一颗烟花：从底部升空，到达高点后爆炸"""
        w, h = self.gameui.screen_width, self.gameui.screen_height
        # 随机爆炸点（屏幕上半部分）
        target_x = random.randint(int(w * 0.15), int(w * 0.85))
        target_y = random.randint(int(h * 0.15), int(h * 0.5))

        # 火箭起点（底部附近）
        start_x = target_x + random.randint(-40, 40)
        start_y = h + 10

        # 火箭：用一个粒子模拟，速度朝目标
        vx = (target_x - start_x) / 30
        vy = (target_y - start_y) / 30
        rocket = self._Particle(start_x, start_y, vx, vy,
                           life=30,
                           color=random.choice([(255, 220, 120),
                                                (255, 180, 120)]),
                           size=3)
        self.particles.append(rocket)

        # 用一个标记记录"这颗火箭爆炸时的目标点"
        rocket.explode_at = (target_x, target_y)

    def _explode(self, x, y):
        """在 (x, y) 生成爆炸粒子"""
        color = random.choice([
            (255, 80, 80),      # 红
            (80, 200, 255),     # 蓝
            (255, 200, 80),     # 黄
            (120, 255, 120),    # 绿
            (220, 120, 255),    # 紫
            (255, 255, 255),    # 白
        ])
        count = random.randint(25, 40)
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(1.5, 5.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(35, 55)
            self.particles.append(
                self._Particle(x, y, vx, vy, life, color, size=random.choice([2, 3, 4]))
            )

    # ---------------- Animation 接口 ----------------
    def preupdate(self):
        # 清掉上一帧画过的地方
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addRenderBoxes([rect])

        self.backup_rects = []

    def update(self):
        self.frame += 1

        if not self.active:
            return

        # 定时发射
        if self.frame % self.spawn_interval == 0:
            self._spawn_firework()

        # 更新粒子，收集消失的
        new_particles = []
        for p in self.particles:
            p.update()
            # 火箭到达爆点 → 爆炸
            if hasattr(p, "explode_at") and (p.vy >= 0 or not p.alive()):
                self._explode(*p.explode_at)
                continue
            if p.alive():
                new_particles.append(p)
        self.particles = new_particles

        # 绘制
        for p in self.particles:
            p.draw(self.gameui.ui_screen)
            r = pygame.Rect(int(p.x) - 6, int(p.y) - 6, 12, 12)
            self.backup_rects.append(r)
            self.gameui.addRenderBoxes([r])

    def isDone(self) -> bool:
        return not self.active

class GameFadeOutAnimation(Animation):
    def __init__(self, gameui: ui.GameUi, duration: int = 15):
        self.gameui = gameui
        self.duration = duration

        self.frame = 0
        self.active = True

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        self.frame += 1
        if self.frame >= self.duration:
            self.active = False

        alpha = 255 * self.frame / self.duration
        self.gameui.ui_screen.fill((0,0,0,alpha), self.gameui.ui_screen.get_rect())
        self.gameui.addRenderBoxes([self.gameui.ui_screen.get_rect()])

    def isDone(self):
        return not self.active