import game
import pygame
import random
import ui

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
            img = pygame.image.load(f"picture/settlement{self.player_id}.png").convert_alpha()
            img = pygame.transform.smoothscale(img, (22, 22))
            if self.frame < self.alpha_frame:
                img.set_alpha(255 / self.alpha_frame * self.frame)
            rect = img.get_rect()
            rect.center = (current_pos[0], current_pos[1])
            # 保存被覆盖的图像
            self.backup_rect = rect.inflate(5, 5)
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
            if self.frame <= self.duration // 2: 
                current_pos = calculateFallPosition(self.slot_pos, self.target_pos, self.frame, self.duration // 2)
                img = pygame.image.load(f"picture/settlement{self.player_id}.png").convert_alpha()
                img = pygame.transform.smoothscale(img, (22, 22))
                rect = img.get_rect()
                if self.duration // 2 - self.frame < self.alpha_frame:
                    img.set_alpha(255 / self.alpha_frame * (self.duration // 2 - self.frame))
                rect.center = (current_pos[0], current_pos[1])
                # 保存被覆盖的图像
                self.backup_rect = rect.inflate(5, 5)
                # 更新动画
                self.gameui.board_screen.blit(img, rect)
                self.gameui.addRenderBoxes([rect])
            else:
                current_pos = calculateFallPosition(self.target_pos, self.slot_pos, self.frame - self.duration // 2, self.duration // 2)
                img = pygame.image.load(f"picture/city{self.player_id}.png").convert_alpha()
                img = pygame.transform.smoothscale(img, (35, 33))
                rect = img.get_rect()
                if self.frame - self.duration // 2 < self.alpha_frame:
                    img.set_alpha(255 / self.alpha_frame * (self.frame - self.duration // 2))
                rect.center = (current_pos[0], current_pos[1])
                # 保存被覆盖的图像
                self.backup_rect = rect.inflate(5, 5)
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
            rect = ui.rect_from_points(current_pos1, current_pos2).inflate(5, 5)
            # 保存被覆盖的图像
            self.backup_rect = rect
            pygame.draw.line(self.gameui.board_screen, self.player.color, current_pos1, current_pos2, 10)
            self.gameui.addRenderBoxes([rect])
            self.gameui.renderSlots()
        else:
            self.gameui.renderRoads()
            self.gameui.renderSlots()
            self.gameui.renderRobber()

    def isDone(self) -> bool:
        return not self.active

class RollDiceAnimation(Animation):
    def __init__(self, target_num1: int, target_num2: int, gameui: ui.GameUi, duration: int = 200):
        self.target_num1 = target_num1
        self.target_num2 = target_num2
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0        # 帧计数器
        self.dice_locked1 = False
        self.dice_locked2 = False

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        self.frame += 1
        if self.frame >= self.duration or (self.dice_locked1 and self.dice_locked2):
            self.active = False
            self.gameui.dices[0] = self.target_num1
            self.gameui.dices[1] = self.target_num2

        probability = (1 - self.frame / self.duration) ** 2
        # 第一个骰子
        rand_value = random.random()
        if self.active and not self.dice_locked1 and rand_value < probability:
            if rand_value < 0.01:
                self.dice_locked1 = True
                
            if self.dice_locked1:
                self.gameui.dices[0] = self.target_num1
            else:
                self.gameui.dices[0] = random.randint(1, 6)
        # 第二个骰子
        rand_value = random.random()
        if self.active and not self.dice_locked2 and rand_value < probability:
            if rand_value < 0.01:
                self.dice_locked2 = True
                
            if self.dice_locked2:
                self.gameui.dices[1] = self.target_num2
            else:
                self.gameui.dices[1] = random.randint(1, 6)

        self.gameui.renderDices()

    def isDone(self) -> bool:
        return not self.active

class ResourceCardAnimation(Animation):
    def __init__(self, resource_card: game.ResourceCard, start_pos: tuple[float, float], end_pos: tuple[float, float], gameui: ui.GameUi, duration: int = 40, delay: int = 0):
        self.resource_card = resource_card
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.gameui = gameui
        self.duration = duration
        self.delay = delay
        self.active = True
        self.frame = 0
        self.fade_frame_num = 5
        self.alpha = 0
        self.backup_rect = None # 被动画遮盖部分的位置

    def preupdate(self):
        if self.backup_rect:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.ui_screen.fill((0,0,0,0), self.backup_rect)

    def update(self):
        if not self.active:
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
            self.backup_rect = rect.inflate(5, 5)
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
            self.backup_rect = rect.inflate(5, 5)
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
            self.start_pos = gameui.resource_card_rect.center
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
        self.backup_rect = rect.inflate(5, 5)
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
        self.backup_rect = rect.inflate(5, 5)
        self.gameui.ui_screen.blit(scaled, rect)
        self.gameui.addRenderBoxes([rect])