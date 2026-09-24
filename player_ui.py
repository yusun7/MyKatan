import pygame
import game
import ui
import math

class PlayerUi:
    @classmethod
    def selectSlotButtonsRender(cls, player: game.Player, game_ui: ui.GameUi, slots: list[game.Slot]) -> list:
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        for slot in slots:
            mouse_pos = pygame.mouse.get_pos()
            slot_pos = game_ui.getSlotPos(slot.position[0], slot.position[1])
            hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
            pygame.draw.circle(game_ui.screen, hover_color if hitbox.collidepoint(mouse_pos) else PlayerUi.color_over_time(color, player.color), slot_pos, 15, 5)
            renderBoxes.append(hitbox)
        return renderBoxes

    @classmethod
    def selectRoadButtonsRender(cls, player: game.Player, game_ui: ui.GameUi, roads: list[game.Road]) -> list:
        color = (255,255,255)
        hover_color = (30, 200, 30)
        renderBoxes = []
        for road in roads:
            mouse_pos = pygame.mouse.get_pos()
            slot1_pos = game_ui.getSlotPos(road[0].position[0], road[0].position[1])
            slot2_pos = game_ui.getSlotPos(road[1].position[0], road[1].position[1])
            hitbox = PlayerUi.rect_from_points(slot1_pos, slot2_pos)
            pygame.draw.line(game_ui.screen, hover_color if hitbox.collidepoint(mouse_pos) else PlayerUi.color_over_time(color, player.color), slot1_pos, slot2_pos, 10)
            renderBoxes.append(hitbox)
        return renderBoxes

    @classmethod
    def rect_from_points(cls, p1, p2, padding:int = 5):
        x1, y1 = p1
        x2, y2 = p2
        left = min(x1, x2) - padding
        top = min(y1, y2) - padding
        width = abs(x2 - x1) + padding * 2 
        height = abs(y2 - y1) + padding * 2
        return pygame.Rect(left, top, width, height)

    @classmethod
    def color_over_time(cls, c1, c2, period:float = 2.0):
        """随时间在两色间平滑往返，period 是单程秒数"""
        t = (math.sin(pygame.time.get_ticks() / 1000 * math.pi / period) + 1) / 2
        return (
            int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t),
        )