import game
import math
import pygame
import stage
import ui

def color_over_time(c1, c2, period:float = 2.0):
    """随时间在两色间平滑往返，period 是单程秒数"""
    t = (math.sin(pygame.time.get_ticks() / 1000 * math.pi / period) + 1) / 2
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )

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
        self.backup_images = None # 被按钮遮盖部分的图像

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            self.backup_images = []
            needBackup = True
        for slot in self.slots:
            mouse_pos = pygame.mouse.get_pos()
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            if needBackup:
                self.backup_images.append(self.gameui.screen.subsurface(hitbox).copy())
                self.backup_rects.append(hitbox)
            pygame.draw.circle(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else color_over_time(color, self.player.color), slot_pos, 15, 5)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for slot in self.slots:
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([slot])
                if success:
                    for i, rect in enumerate(self.backup_rects):
                        self.gameui.addRenderBoxes([rect])
                        self.gameui.screen.blit(self.backup_images[i], rect)
                    return True, animations

        return False, None

  
class SelectRoadButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, roads: list[game.Road], stage: stage.Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.roads = roads
        self.stage = stage
        self.backup_rects = None # 被按钮遮盖部分的位置
        self.backup_images = None # 被按钮遮盖部分的图像

    def render(self):
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        needBackup = False
        if self.backup_rects == None:
            self.backup_rects = []
            self.backup_images = []
            needBackup = True
        for road in self.roads:
            mouse_pos = pygame.mouse.get_pos()
            slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
            slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
            hitbox = ui.rect_from_points(slot1_pos, slot2_pos)
            if needBackup:
                self.backup_images.append(self.gameui.screen.subsurface(hitbox).copy())
                self.backup_rects.append(hitbox)
            pygame.draw.line(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else color_over_time(color, self.player.color), slot1_pos, slot2_pos, 10)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for road in self.roads:
            slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
            slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
            hitbox = ui.rect_from_points(slot1_pos, slot2_pos)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([road])
                if success:
                    if self.backup_rects:
                        for i, rect in enumerate(self.backup_rects):
                            self.gameui.addRenderBoxes([rect])
                            self.gameui.screen.blit(self.backup_images[i], rect)
                    self.gameui.renderSlots()
                    return True, animations

        return False, None




