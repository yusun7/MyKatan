import game
import ui
import pygame

class Animation:
    def __init__(self):
        pass

    def update(self):
        raise NotImplementedError("子类必须实现update")

    def isDone(self) -> bool:
        raise NotImplementedError("子类必须实现update")

class BuildSettlementAnimation(Animation):
    def __init__(self, player_id: int, slot: game.Slot, gameui: ui.GameUi, duration: int = 20):
        self.player_id = player_id
        self.slot = slot
        self.gameui = gameui
        self.duration = duration
        self.active = True
        self.frame = 0
        self.end_pos = gameui.getSlotPos(slot.position[0], slot.position[1])
        self.start_pos = (self.end_pos[0], self.end_pos[1] - 30)
        self.backup_rect = None # 被动画遮盖部分的位置
        self.backup_image = None # 被动画遮盖部分的图像

    def update(self):
        if not self.active:
            return

        self.frame += 1

        if self.frame >= self.duration:
            self.current_pos = self.end_pos
            self.active = False
            return

        t = self.frame / self.duration
        # v0 是初速度系数，0 = 从静止掉落，1 = 匀速，>1 更快
        v0 = 0.2
        t_curve = v0 * t + (1 - v0) * t * t


        x1, y1 = self.start_pos
        x2, y2 = self.end_pos
        self.current_pos = (
            x1 + (x2 - x1) * t_curve,
            y1 + (y2 - y1) * t_curve,
        )

        if self.backup_rect != None:
            self.gameui.addRenderBoxes([self.backup_rect])
            self.gameui.screen.blit(self.backup_image, self.backup_rect)

        img = pygame.image.load(f"picture/settlement{self.player_id}.png").convert_alpha()
        img = pygame.transform.smoothscale(img, (22, 22))
        rect = img.get_rect()
        rect.center = (self.current_pos[0], self.current_pos[1])
        # 保存被覆盖的图像
        self.backup_image = self.gameui.screen.subsurface(rect).copy()
        self.backup_rect = rect
        # 更新动画
        self.gameui.screen.blit(img, rect)
        self.gameui.addRenderBoxes([rect])

    def isDone(self) -> bool:
        return not self.active

#TODO road动画