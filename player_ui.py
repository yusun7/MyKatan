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
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
                self.backup_images.append(self.gameui.screen.subsurface(backup_rect).copy())
            pygame.draw.circle(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), slot_pos, 15, 5)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for slot in self.slots:
            slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([slot])
                if success:
                    if self.backup_rects:
                        for i, rect in enumerate(self.backup_rects):
                            self.gameui.addRenderBoxes([rect])
                            self.gameui.screen.blit(self.backup_images[i], rect)
                    return True, animations

        return False, None

class SelectTerrianButtons(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, terrian_slots: list[game.TerrianSlot], stage: stage.Stage):
        self.player = game_ui.katan.players[player_id]
        self.gameui = game_ui
        self.terrian_slots = terrian_slots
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
        for terrian_slot in self.terrian_slots:
            mouse_pos = pygame.mouse.get_pos()
            terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
            if needBackup:
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
                self.backup_images.append(self.gameui.screen.subsurface(backup_rect).copy())
            pygame.draw.circle(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), terrian_pos, 20, 5)
            renderBoxes.append(hitbox)
        self.gameui.addRenderBoxes(renderBoxes)

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        for terrian_slot in self.terrian_slots:
            terrian_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            hitbox = pygame.Rect(terrian_pos[0] - 20, terrian_pos[1] - 20, 40, 40)
            if hitbox.collidepoint(event.pos):
                success, animations = self.stage.choose([terrian_slot])
                if success:
                    if self.backup_rects:
                        for i in range(len(self.backup_rects) - 1, -1, -1):
                            self.gameui.addRenderBoxes([self.backup_rects[i]])
                            self.gameui.screen.blit(self.backup_images[i], self.backup_rects[i])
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
                backup_rect = hitbox.inflate(5, 5)
                self.backup_rects.append(backup_rect)
                self.backup_images.append(self.gameui.screen.subsurface(backup_rect).copy())
            pygame.draw.line(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), slot1_pos, slot2_pos, 10)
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
                        for i in range(len(self.backup_rects) - 1, -1, -1):
                            self.gameui.addRenderBoxes([self.backup_rects[i]])
                            self.gameui.screen.blit(self.backup_images[i], self.backup_rects[i])
                            self.gameui.renderSlots()

                    return True, animations

        return False, None

class RollDiceButton(PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, stage: stage.Stage):
            self.player = game_ui.katan.players[player_id]
            self.gameui = game_ui
            self.stage = stage
            self.backup_rect = None # 被按钮遮盖部分的位置
            self.backup_image = None # 被按钮遮盖部分的图像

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
            self.backup_image = self.gameui.screen.subsurface(bg_rect).copy()
        pygame.draw.rect(self.gameui.screen, hover_color if hitbox.collidepoint(mouse_pos) else ui.color_over_time(color, self.player.color), bg_rect, border_radius = 10)
        self.gameui.screen.blit(button, button_rect)
        self.gameui.addRenderBoxes([bg_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if self.backup_rect and self.backup_rect.collidepoint(event.pos):
            #success, animations = self.stage.choose([random.randint(1, 6), random.randint(1, 6)])
            success, animations = self.stage.choose([1, 6])
            if success:
                if self.backup_rect != None:
                    self.gameui.addRenderBoxes([self.backup_rect])
                    self.gameui.screen.blit(self.backup_image, self.backup_rect)
                return True, animations
        else:
            return False, None


