import pygame
import game
import math

def rect_from_points(p1, p2, padding:int = 5) -> pygame.Rect:
    x1, y1 = p1
    x2, y2 = p2
    left = min(x1, x2) - padding
    top = min(y1, y2) - padding
    width = abs(x2 - x1) + padding * 2 
    height = abs(y2 - y1) + padding * 2
    return pygame.Rect(left, top, width, height)

def color_over_time(c1, c2, period:float = 2.0):
    """随时间在两色间平滑往返，period 是单程秒数"""
    t = (math.sin(pygame.time.get_ticks() / 1000 * math.pi / period) + 1) / 2
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )

class GameUi:
    def __init__(self, katan: game.Katan):
        pygame.init()
        self.katan = katan
        self.screen_width = 900
        self.screen_height = 650
        self.hex_width = 96
        self.hex_height = 120

        # 图层
        self.main_screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        self.screen = pygame.Surface((self.screen_width, self.screen_height))
        self.board_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        self.ui_screen = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        self.render_boxes = []
        self.shake_offset = (0, 0)

        # UI相关数据
        self.dices = [1, 1]
        self.action_player = 0

        # 计分板
        self.score_boards = self.initScoreBoards()
        self.resource_card_rect = None
        self.dev_card_rect = None

    def initScoreBoards(self) -> list:
        import score_board_ui
        pannelPositions = [pygame.Rect(5, 5, 200, 150),
                      pygame.Rect(self.screen_width - 205, 5, 200, 150),
                      pygame.Rect(self.screen_width - 205, self.screen_height - 155, 200, 150),
                      pygame.Rect(5, self.screen_height - 155, 200, 150)]
        player_pos = 3
        score_boards = []
        for i, player in enumerate(self.katan.players):
            player.pannel_pos = pannelPositions[(i + player_pos) % 4]
            score_boards.append(score_board_ui.ScoreBoard(i, self, pannelPositions[(i + player_pos) % 4]))

        return score_boards

    def update(self, everything = False):
        ox, oy = self.shake_offset
        shaking = (ox != 0 or oy != 0)

        if everything or shaking:
            self.main_screen.fill((0, 0, 0))
            self.main_screen.blit(self.screen, (ox, oy))
            self.main_screen.blit(self.board_screen, (ox, oy))
            self.main_screen.blit(self.ui_screen, (0, 0))
            pygame.display.flip()
        else:
            for rect in self.render_boxes:
                self.main_screen.blit(self.screen, rect, rect)
                self.main_screen.blit(self.board_screen, rect, rect)
                self.main_screen.blit(self.ui_screen, rect, rect)

            if len(self.render_boxes) > 0:
                pygame.display.update(self.render_boxes)

        self.render_boxes.clear()

    def render(self):
        self.screen.fill((240, 214, 155))
        self.ui_screen.fill((0, 0, 0, 0))
        self.renderShores()
        self.renderBoard()
        self.renderRoads()
        self.renderSlots()
        self.renderRobber()
        self.renderPlayerPannel()
        self.renderDices()

    def renderBoard(self):
        for row in self.katan.board:
            for terrian in row:
                self.renderTerrian(terrian)

    def renderTerrian(self, terrian_slot: game.TerrianSlot):
        img = self.getTerrianImg(terrian_slot.terrian)
        rect = img.get_rect()
        rect.center = self.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])

        if terrian_slot.terrian != game.Terrian.DESERT:
            img = self.getNumDiscImg(terrian_slot.num)
            rect = img.get_rect()
            rect.center = self.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
            self.screen.blit(img, rect)

        self.renderRoads()
        self.renderSlots()

    def renderRobber(self):
        img = pygame.image.load("picture/robber.png").convert_alpha()
        img = pygame.transform.smoothscale(img, (21, 49))
        rect = img.get_rect()
        x, y = self.getHexCenter(self.katan.robber_location.position[0], self.katan.robber_location.position[1])
        rect.center = (x - 25, y - 15)

        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])

    def renderShores(self):
        #shore1
        img = pygame.image.load(self.katan.shores[0].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 0.45 * self.hex_width, 
                       self.screen_height / 2 - 2.8 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])
        #shore2
        img = pygame.image.load(self.katan.shores[1].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, -60.5)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 2 * self.hex_width, 
                       self.screen_height / 2 - 1.95 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])
        #shore3
        img = pygame.image.load(self.katan.shores[2].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, -120)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 2.45 * self.hex_width, 
                       self.screen_height / 2 + 0.975 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])
        #shore4
        img = pygame.image.load(self.katan.shores[3].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 180)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 0.45 * self.hex_width, 
                       self.screen_height / 2 + 2.8 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])
        #shore5
        img = pygame.image.load(self.katan.shores[4].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 119)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 1.95 * self.hex_width, 
                       self.screen_height / 2 + 1.975 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])
        #shore6
        img = pygame.image.load(self.katan.shores[5].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 60)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 2.45 * self.hex_width, 
                       self.screen_height / 2 - 0.95 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        self.addRenderBoxes([rect])

    def renderRoads(self):
        for road in self.katan.roads:
            color = self.katan.players[road.player_id].color
            p1 = self.getSlotPos(road.slot1.position[0], road.slot1.position[1])
            p2 = self.getSlotPos(road.slot2.position[0], road.slot2.position[1])
            self.addRenderBoxes([rect_from_points(p1, p2)])
            pygame.draw.line(self.board_screen, color, p1, p2, 10)

    def renderSlots(self):
        for i, row in enumerate(self.katan.slots):
            for j, slot in enumerate(row):
                img = None
                if slot.player_id >= 0:
                    if slot.vp == 1:
                        img = pygame.image.load(f"picture/settlement{slot.player_id}.png").convert_alpha()
                        img = pygame.transform.smoothscale(img, (22, 22))
                    elif slot.vp == 2:
                        img = pygame.image.load(f"picture/city{slot.player_id}.png").convert_alpha()
                        img = pygame.transform.smoothscale(img, (34, 33))

                if img != None:
                    rect = img.get_rect()
                    rect.center = (self.getSlotPos(j, i))
                    self.addRenderBoxes([rect])
                    self.board_screen.blit(img, rect)

    def renderPlayerPannel(self):
        for score_board in self.score_boards:
            score_board.forceRender()

        img = pygame.image.load("picture/resource_back.png").convert_alpha()
        img = pygame.transform.smoothscale(img, (84, 124.5))
        self.resource_card_rect = img.get_rect()
        self.resource_card_rect.center = (self.screen_width - 80, self.screen_height / 2 - 75)
        self.addRenderBoxes([self.resource_card_rect])
        self.screen.blit(img, self.resource_card_rect)

        img = pygame.image.load(f"picture/development_back.png").convert_alpha()
        img = pygame.transform.smoothscale(img, (84, 124.5))
        self.dev_card_rect = img.get_rect()
        self.dev_card_rect.center = (self.screen_width - 80, self.screen_height / 2 + 100)
        self.addRenderBoxes([self.dev_card_rect])
        self.screen.blit(img, self.dev_card_rect)

    def renderActionPlayerReminder(self, player_id: int):
        if player_id != self.action_player:
            pannel_pos = self.katan.players[self.action_player].pannel_pos.copy()
            pannel_pos.update(pannel_pos.left + 120, pannel_pos.top + 130, 80, 20)
            pygame.draw.rect(self.screen, self.katan.players[self.action_player].color, pannel_pos)
            self.addRenderBoxes([pannel_pos])
            self.action_player = player_id

        pannel_pos = self.katan.players[self.action_player].pannel_pos.copy()
        pannel_pos.update(pannel_pos.left + 120, pannel_pos.top + 130, 80, 20)
        font = pygame.font.Font(None, 20)
        reminder = font.render("Thinking...", False, color_over_time((0,0,0),self.katan.players[self.action_player].color, 5))
        self.screen.blit(reminder, pannel_pos)
        self.addRenderBoxes([pannel_pos])

    def renderDices(self):
        for i in range(len(self.dices)):
            img = pygame.image.load(f"picture/dice{self.dices[i]}.png").convert_alpha()
            img = pygame.transform.smoothscale(img, (45, 45))
            rect = img.get_rect()
            rect.center = (30 + i * 50, self.screen_height / 2 + 30)
            self.screen.blit(img, rect)
            self.addRenderBoxes([rect])
        
    def addRenderBoxes(self, render_boxes: list):
        self.render_boxes.extend(render_boxes)

    def getTerrianImg(self, terrian:game.Terrian):
        img = pygame.image.load(terrian.image_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width, self.hex_height))
        return img
    
    def getNumDiscImg(self, num:int):
        img = pygame.image.load(f"picture/{num}.png")
        img = pygame.transform.smoothscale(img, (40, 40))
        return img

    # 计算地块在屏幕上的坐标
    def getHexCenter(self, x:int, y:int):
        num_hexes = {0: 3, 1: 4, 2: 5, 3: 4, 4: 3}
        return self.screen_width / 2 + (x - num_hexes[y] / 2 + 0.5) * self.hex_width, self.screen_height / 2 + (y - len(self.katan.board) / 2 + 0.5) * self.hex_height / 4 * 3

    # 计算房屋节点在屏幕上的坐标
    def getSlotPos(self, x:int, y:int):
        if y < 3:
            hex_x_pos, hex_y_pos = self.getHexCenter(x/2, y)
            if x % 2 == 0:
                return hex_x_pos - 0.5 * self.hex_width, hex_y_pos - 0.25 * self.hex_height
            else:
                return hex_x_pos - 0.5 * self.hex_width, hex_y_pos - 0.5 * self.hex_height
        else:
            hex_x_pos, hex_y_pos = self.getHexCenter(x/2, y - 1)
            if x % 2 == 0:
                return hex_x_pos - 0.5 * self.hex_width, hex_y_pos + 0.25 * self.hex_height
            else:
                return  hex_x_pos - 0.5 * self.hex_width, hex_y_pos + 0.5 * self.hex_height    