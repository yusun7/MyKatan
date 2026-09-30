import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Surface 叠加测试")
clock = pygame.time.Clock()

# ---------- 1. 底层：不透明 Surface ----------
base = pygame.Surface((WIDTH, HEIGHT))
base.fill((240, 214, 155))                       # 米黄背景


# ---------- 2. 上层：透明 Surface ----------
overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
overlay.fill((0, 0, 0, 0))                       # 必须清成全透明

# 在上层画半透明的东西
pygame.draw.rect(overlay, (0, 255, 0), (300, 200, 300, 200))    # 半透明绿块
pygame.draw.circle(overlay, (255, 0, 255), (600, 150), 80)      # 半透明紫圆


rect = pygame.Rect(0, 0, WIDTH, 60)
img = overlay.subsurface(rect).copy()
pygame.draw.rect(overlay, (0, 0, 0), (0, 0, WIDTH, 60))          # 半透明黑条
overlay.blit(img, rect)


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # ---------- 按顺序叠加到 screen ----------
    screen.fill((255, 255, 255))          # 先清屏
    #screen.blit(base, (0, 0))        # 底层
    screen.blit(overlay, (0, 0))     # 上层（透明部分会露出底层）

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()