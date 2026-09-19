import pygame
import game
import os

class GameUi:
    def __init__(self, katan: game.Katan):
        pygame.init()
        self.katan = katan
        self.screen_width = 800
        self.screen_height = 600
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

    def render(self, full = False):
        if (full):
            self.screen.fill((30, 30, 30))
            self.renderBoard()
        pygame.display.flip()
        pygame.time.Clock().tick(60)

    def renderBoard(self):
        for i, row in enumerate(self.katan.board):
            for j, terrian in enumerate(row):
                img = self.getTerrianImg(terrian.terrian)
                rect = img.get_rect()
                rect.center = (self.screen_width / 2 + (j - len(row) / 2 + 0.5) * 96, 
                               self.screen_height / 2 + (i - len(self.katan.board) / 2 + 0.5) * 90)
                self.screen.blit(img, rect)

                if terrian.terrian == game.Terrian.DESERT:
                    img = pygame.image.load("picture/robber.png").convert_alpha()
                    img = pygame.transform.smoothscale(img, (24, 56))
                    rect = img.get_rect()
                    rect.center = (self.screen_width / 2 + (j - len(row) / 2 + 0.2) * 96, 
                                self.screen_height / 2 + (i - len(self.katan.board) / 2 + 0.2) * 90)
                    self.screen.blit(img, rect)
                else:
                    img = self.getNumDiscImg(terrian.num)
                    rect = img.get_rect()
                    rect.center = (self.screen_width / 2 + (j - len(row) / 2 + 0.5) * 96, 
                                self.screen_height / 2 + (i - len(self.katan.board) / 2 + 0.5) * 90)
                    self.screen.blit(img, rect)

    def getTerrianImg(self, terrian:game.Terrian):
        img = pygame.image.load(terrian.value).convert_alpha()
        img = pygame.transform.smoothscale(img, (96, 120))
        return img
    
    def getNumDiscImg(self, num:int):
        img = pygame.image.load(f"picture/{num}.png")
        img = pygame.transform.smoothscale(img, (30, 30))
        return img

katan = game.Katan()
gameui = GameUi(katan)

running = True
gameui.render(True)
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    gameui.render()

