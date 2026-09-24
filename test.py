import pygame
import sys

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("移动方块")
clock = pygame.time.Clock()

# 方块位置和速度
x, y = 400, 300
speed = 5

screen.fill((30, 30, 30))
pygame.draw.rect(screen, (0, 200, 255), (x, y, 50, 50))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 键盘控制
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:  x -= speed
    if keys[pygame.K_RIGHT]: x += speed
    if keys[pygame.K_UP]:    y -= speed
    if keys[pygame.K_DOWN]:  y += speed

    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), (x, y, 50, 50))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()