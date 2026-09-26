import pygame
import game
import random

def rect_from_points(p1, p2, padding:int = 5) -> pygame.Rect:
    x1, y1 = p1
    x2, y2 = p2
    left = min(x1, x2) - padding
    top = min(y1, y2) - padding
    width = abs(x2 - x1) + padding * 2 
    height = abs(y2 - y1) + padding * 2
    return pygame.Rect(left, top, width, height)

class Dice:
    def __init__(self):
        self.rolling = False
        self.total_rolls = 10         # 总 roll 次数
        self.frame_counter = 0        # 帧计数器
        self.roll_threshold = 3       # 当前需要多少帧 roll 一次
        self.roll_count = 0
        self.value = 1

    def startRoll(self):
        self.rolling = True
        self.frame_counter = 0
        self.roll_threshold = 3
        self.roll_count = 0

    def updateRoll(self):
        if not self.rolling:
            return

        self.frame_counter += 1

        if self.frame_counter >= self.roll_threshold:
            self.frame_counter = 0
            self.value = random.randint(1, 6)   # 改点数
            self.roll_count += 1
            self.roll_threshold += 2                  # 下次需要更多帧

            if self.roll_count >= self.total_rolls:
                self.rolling = False                  # 停下，dice 是结果

class GameUi:
    def __init__(self, katan: game.Katan):
        pygame.init()
        self.katan = katan
        self.screen_width = 900
        self.screen_height = 650
        self.hex_width = 96
        self.hex_height = 120
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        self.render_boxes = None
        self.dices = [Dice(), Dice()]

    def update(self, everything = False):
        if everything:
            pygame.display.flip()
        else:
            pygame.display.update(self.render_boxes)

        self.render_boxes = None

    def render(self):
        self.screen.fill((240, 214, 155))
        self.renderShores()
        self.renderBoard()
        self.renderSlots()
        self.renderPlayerPannel()
        self.renderDices()

    def renderBoard(self):
        for i, row in enumerate(self.katan.board):
            for j, terrian in enumerate(row):
                img = self.getTerrianImg(terrian.terrian)
                rect = img.get_rect()
                rect.center = self.getHexCenter(j,i)
                self.screen.blit(img, rect)

                if terrian.terrian == game.Terrian.DESERT:
                    img = pygame.image.load("picture/robber.png").convert_alpha()
                    img = pygame.transform.smoothscale(img, (21, 49))
                    rect = img.get_rect()
                    rect.center = (self.screen_width / 2 + (j - len(row) / 2 + 0.2) * 96, 
                                self.screen_height / 2 + (i - len(self.katan.board) / 2 + 0.2) * 90)
                    self.screen.blit(img, rect)
                else:
                    img = self.getNumDiscImg(terrian.num)
                    rect = img.get_rect()
                    rect.center = self.getHexCenter(j,i)
                    self.screen.blit(img, rect)

    def renderShores(self):
        #shore1
        img = pygame.image.load(self.katan.shores[0].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 0.45 * self.hex_width, 
                       self.screen_height / 2 - 2.8 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        #shore2
        img = pygame.image.load(self.katan.shores[1].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, -60.5)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 2 * self.hex_width, 
                       self.screen_height / 2 - 1.95 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        #shore3
        img = pygame.image.load(self.katan.shores[2].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, -120)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 2.45 * self.hex_width, 
                       self.screen_height / 2 + 0.975 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        #shore4
        img = pygame.image.load(self.katan.shores[3].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 180)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 + 0.45 * self.hex_width, 
                       self.screen_height / 2 + 2.8 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        #shore5
        img = pygame.image.load(self.katan.shores[4].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 119)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 1.95 * self.hex_width, 
                       self.screen_height / 2 + 1.975 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)
        #shore6
        img = pygame.image.load(self.katan.shores[5].img_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width * 3, self.hex_height / 4 * 3))
        img = pygame.transform.rotate(img, 60)
        rect = img.get_rect()
        rect.center = (self.screen_width / 2 - 2.45 * self.hex_width, 
                       self.screen_height / 2 - 0.95 * self.hex_height / 4 * 3)
        self.screen.blit(img, rect)

    def renderSlots(self):
        for road in self.katan.roads:
            color = self.katan.players[road.player_id].color
            p1 = self.getSlotPos(road.slot1.position[0], road.slot1.position[1])
            p2 = self.getSlotPos(road.slot2.position[0], road.slot2.position[1])
            self.addRenderBoxes([rect_from_points(p1, p2)])
            pygame.draw.line(self.screen, color, p1, p2, 10)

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
                    self.screen.blit(img, rect)

    def renderPlayerPannel(self):
        pannelPositions = [pygame.Rect(5, 5, 200, 150),
                      pygame.Rect(self.screen_width - 205, 5, 200, 150),
                      pygame.Rect(self.screen_width - 205, self.screen_height - 155, 200, 150),
                      pygame.Rect(5, self.screen_height - 155, 200, 150)]
        player_pos = 3
        for i, player in enumerate(self.katan.players):
            pannelPos = pannelPositions[(i + player_pos) % 4]
            pygame.draw.rect(self.screen, player.color, pannelPos, 0, 10)
            pygame.draw.rect(self.screen, (0,0,0), pannelPos, 1, 10)
            font = pygame.font.Font(None, 30)
            player_name = font.render(f"Player{i}     Score: {player.getScore()}", False, (0,0,0))
            self.screen.blit(player_name, pannelPos.move(5, 5))
            row1 = font.render(f"Wood: {player.getNumWood()}    Brick: {player.getNumBrick()}", False, (0,0,0))
            row2 = font.render(f"Wool: {player.getNumWool()}    Wheat: {player.getNumWheat()}", False, (0,0,0))
            row3 = font.render(f"Ore: {player.getNumOre()}", False, (0,0,0))
            self.screen.blit(row1, pannelPos.move(5, 30))
            self.screen.blit(row2, pannelPos.move(5, 50))
            self.screen.blit(row3, pannelPos.move(5, 70))
        self.addRenderBoxes(pannelPositions)

    def renderDices(self):
        for i in range(len(self.dices)):
            img = pygame.image.load(f"picture/dice{self.dices[i].value}.png").convert_alpha()
            img = pygame.transform.smoothscale(img, (45, 45))
            rect = img.get_rect()
            rect.center = (30 + i * 50, self.screen_height / 2 + 30)
            self.screen.blit(img, rect)
            self.addRenderBoxes([rect])
        
    def addRenderBoxes(self, render_boxes: list):
        if self.render_boxes != None:
            self.render_boxes.extend(render_boxes)
        elif len(render_boxes) > 0:
            self.render_boxes = []
            self.render_boxes.extend(render_boxes)

    def getTerrianImg(self, terrian:game.Terrian):
        img = pygame.image.load(terrian.image_path).convert_alpha()
        img = pygame.transform.smoothscale(img, (self.hex_width, self.hex_height))
        return img
    
    def getNumDiscImg(self, num:int):
        img = pygame.image.load(f"picture/{num}.png")
        img = pygame.transform.smoothscale(img, (30, 30))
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

# katan = game.Katan()
# gameui = GameUi(katan)

# running = True
# s = katan.slots[4][3]
# s.build_settlement(1)
# slots = katan.getSlotNeighborTerrianSlots(s)
# for slot in slots:
#     print(slot.position)

# gameui.render()
# while running:
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             running = False

#     gameui.update(True)
