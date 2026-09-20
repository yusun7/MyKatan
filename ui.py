import pygame
import game
import os

class GameUi:
    def __init__(self, katan: game.Katan):
        pygame.init()
        self.katan = katan
        self.screen_width = 900
        self.screen_height = 650
        self.hex_width = 96
        self.hex_height = 120
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

    def render(self, full = False):
        if (full):
            self.screen.fill((240, 214, 155))
            self.renderShores()
            self.renderBoard()
            self.renderSlots()
        pygame.display.flip()
        pygame.time.Clock().tick(60)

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
        for i, row in enumerate(self.katan.slots):
            for j, slot in enumerate(row):
                #TODO 放置房子道路
                img = None
                if slot.port == game.Port.GENERAL:
                    img = pygame.image.load("picture/settlement1.png").convert_alpha()
                elif slot.port == game.Port.BRICK:
                    img = pygame.image.load("picture/settlement2.png").convert_alpha()
                elif slot.port == game.Port.ORE:
                    img = pygame.image.load("picture/settlement3.png").convert_alpha()
                elif slot.port == game.Port.WHEAT:
                    img = pygame.image.load("picture/settlement4.png").convert_alpha()
                elif slot.port == game.Port.WOOD:
                    img = pygame.image.load("picture/city4.png").convert_alpha()
                elif slot.port == game.Port.WOOL:
                    img = pygame.image.load("picture/city3.png").convert_alpha()

                if img != None:
                    img = pygame.transform.smoothscale(img, (24, 22.5))
                    rect = img.get_rect()
                    rect.center = (self.getSlotPos(j, i))
                    self.screen.blit(img, rect)
                

    def getTerrianImg(self, terrian:game.Terrian):
        img = pygame.image.load(terrian.value).convert_alpha()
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

katan = game.Katan()
gameui = GameUi(katan)

running = True
gameui.render(True)
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    gameui.render()

