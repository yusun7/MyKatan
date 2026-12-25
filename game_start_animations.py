import animation
from enum import Enum
import game
import game_ui.ui as ui
import pygame

"""
- 需要地块从上方渐显落下（每块地块落下的开始时间有3帧间隔），全部地块落下后强盗标识从上方渐显落下，然后海岸线从上方渐显落下（每块海岸线落下的开始时间有3帧间隔）。
- 玩家面板渐显
- 骰子渐显，从1.5倍大变小到正常骰子界面大小
- 所有资源卡（每种一张）从正面渐显落下，落下时翻面到反面，落到屏幕中放资源卡的地方。所有发展卡（每种一张）从正面渐显落下，落下时翻面到反面，落到屏幕中放发展卡的地方。
"""

class TerrianSetupAnimation(animation.Animation):
    def __init__(self, terrian_slot: game.TerrianSlot, game_start_animation, duration: int = 15, delay:int = 0, is_num_disc = False):
        self.terrian_slot = terrian_slot
        self.gameui:ui.GameUi = game_start_animation.gameui
        self.base_screen:pygame.Surface = game_start_animation.base_screen
        self.animation_screen:pygame.Surface = game_start_animation.animation_screen
        self.duration = duration
        self.delay = delay

        self.frame = 0
        self.alpha_frame = 7
        self.active = True

        self.end_pos = self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1])
        self.start_pos = (self.end_pos[0], self.end_pos[1] - 30)
        if is_num_disc:
            if terrian_slot.robber == True:
                self.img = pygame.image.load("picture/robber.png").convert_alpha()
                self.img = pygame.transform.smoothscale(self.img, (21, 49))
                self.end_pos = (self.end_pos[0] - 25, self.end_pos[1] - 15)
                self.start_pos = (self.end_pos[0], self.end_pos[1] - 30)
            else:
                self.img = pygame.image.load(f"picture/{terrian_slot.num}.png")
                self.img = pygame.transform.smoothscale(self.img, (40, 40))
        else:
            self.img = pygame.image.load(terrian_slot.terrian.image_path).convert_alpha()
            self.img = pygame.transform.smoothscale(self.img, (self.gameui.hex_width, self.gameui.hex_height))

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        if self.delay > 0:
            self.delay -= 1
            return

        rect = self.img.get_rect(center=animation.calculateFallPosition(self.start_pos, self.end_pos, self.frame, self.duration))
        if self.frame >= self.duration:
            self.active = False
            self.base_screen.blit(self.img, rect)

        if self.active:
            if self.frame < self.alpha_frame:
                self.img.set_alpha(255 / self.alpha_frame * self.frame)
            self.animation_screen.blit(self.img, rect)

        self.frame += 1

    def isDone(self):
        return not self.active

class ShoreSetupAnimation(animation.Animation):
    def __init__(self, shore: game.Shore, shore_id:int, game_start_animation, duration: int = 15, delay:int = 0):
        self.shore_id = shore_id
        self.gameui:ui.GameUi = game_start_animation.gameui
        self.katan:game.Katan = game_start_animation.katan
        self.base_screen:pygame.Surface = game_start_animation.base_screen
        self.animation_screen:pygame.Surface = game_start_animation.animation_screen
        self.duration = duration
        self.delay = delay

        self.frame = 0
        self.alpha_frame = 7
        self.active = True

        cx = self.gameui.screen_width / 2
        cy = self.gameui.screen_height / 2
        w = self.gameui.hex_width
        h = self.gameui.hex_height
        shore_data = [
            ((-0.5 * w, -2.1 * h), 0),       # 0: 顶边
            (( 1.9 * w, -1.425 * h), -62),      # 1: 右上
            (( 2.375 * w,  0.68 * h), -120),     # 2: 右下
            (( 0.5 * w,  2.1 * h), 180),     # 3: 底边
            ((-1.9 * w,  1.4 * h), 118),      # 4: 左下
            ((-2.4 * w, -0.69 * h), 60)        # 5: 左上
        ]
        self.img = pygame.image.load(shore.img_path).convert_alpha()
        self.img = pygame.transform.smoothscale(self.img, (int(w * 3), int(h * 0.75)))

        (dx, dy), angle = shore_data[self.shore_id]
        if angle != 0:
            self.img = pygame.transform.rotozoom(self.img, angle, 1.0 if angle % 90 == 0 else 1.05)

        self.end_pos = (cx + dx, cy + dy)
        self.start_pos = (self.end_pos[0], self.end_pos[1] - 30)

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        if self.delay > 0:
            self.delay -= 1
            return

        rect = self.img.get_rect(center=animation.calculateFallPosition(self.start_pos, self.end_pos, self.frame, self.duration))
        if self.frame >= self.duration:
            self.active = False
            self.base_screen.blit(self.img, rect)

        if self.active:
            if self.frame < self.alpha_frame:
                self.img.set_alpha(255 / self.alpha_frame * self.frame)
            self.animation_screen.blit(self.img, rect)

        self.frame += 1

    def isDone(self):
        return not self.active

class CardSetupAnimation(animation.Animation):
    def __init__(self, card: game.ResourceCard|game.DevelopmentCard, game_start_animation, duration: int = 25, delay:int = 0):
        self.card = card
        self.game_start_animation = game_start_animation
        self.gameui:ui.GameUi = game_start_animation.gameui
        self.katan:game.Katan = game_start_animation.katan
        self.base_screen:pygame.Surface = game_start_animation.base_screen
        self.animation_screen:pygame.Surface = game_start_animation.animation_screen
        self.duration = duration
        self.delay = delay

        self.frame = 0
        self.alpha_frame = 7
        self.flip_frame = 14
        self.flip_done_frame = 21
        self.active = True


        if isinstance(card, game.ResourceCard):
            self.end_pos = (self.gameui.screen_width - 80, self.gameui.screen_height / 2 - 75)
            self.card_back_img = pygame.image.load("picture/resource_back.png").convert_alpha()
        else:
            self.end_pos = (self.gameui.screen_width - 80, self.gameui.screen_height / 2 + 100)
            self.card_back_img = pygame.image.load("picture/development_back.png").convert_alpha()
        self.start_pos = (self.end_pos[0], self.end_pos[1] - 120)
        self.card_back_img = pygame.transform.smoothscale(self.card_back_img, (84, 124.5))

        self.card_img = pygame.image.load(card.value).convert_alpha()
        self.card_img = pygame.transform.smoothscale(self.card_img, (84, 124.5))

    def preupdate(self):
        pass

    def update(self):
        if not self.active:
            return

        if self.delay > 0:
            self.delay -= 1
            return

        if self.frame >= self.duration:
            self.active = False
            self.base_screen.blit(self.card_back_img, self.card_back_img.get_rect(center=self.end_pos))

        if self.active:
            if self.frame <= self.alpha_frame:
                self.card_img.set_alpha(255 / self.alpha_frame * self.frame)

            if self.frame < self.flip_frame:
                img = self.card_img
                if self.frame > self.alpha_frame:
                    img_w, img_h = img.get_size()
                    img = pygame.transform.smoothscale(img, (img_w / (self.flip_frame - self.alpha_frame) * (self.flip_frame - self.frame), img_h))
            else:
                img = self.card_back_img
                if self.frame < self.flip_done_frame:
                    img_w, img_h = img.get_size()
                    img = pygame.transform.smoothscale(img, (img_w / (self.flip_done_frame - self.flip_frame) * (self.frame - self.flip_frame), img_h))

            rect = img.get_rect(center=animation.calculateFallPosition(self.start_pos, self.end_pos, self.frame, self.duration))
            self.animation_screen.blit(img, rect)

        self.frame += 1

    def isDone(self):
        return not self.active

class GameStartAnimation(animation.Animation):
    class Stage(Enum):
        FADE_IN = 10
        ANIMATION = 11
        FADE_OUT = 15

    def __init__(self, gameui:ui.GameUi):
        self.gameui = gameui
        self.katan = gameui.katan

        self.base_screen = pygame.Surface((gameui.screen_width, gameui.screen_height), pygame.SRCALPHA)
        self.animation_screen = pygame.Surface((gameui.screen_width, gameui.screen_height), pygame.SRCALPHA)
        self.animations:list[animation.Animation] = []
        self.stage = self.Stage.FADE_IN
        self.frame = 0
        self.active = True

        self.addAnimations()

    def addAnimations(self):
        #TODO 添加所有动画
        count = 0
        for shore_id, shore in enumerate(self.katan.shores):
            self.animations.append(ShoreSetupAnimation(shore, shore_id, self, delay=count*3))
            count += 1
        for rows in self.katan.board:
            for terrian_slot in rows:
                self.animations.append(TerrianSetupAnimation(terrian_slot, self, delay=count*3))
                self.animations.append(TerrianSetupAnimation(terrian_slot, self, delay=count*3 + 10, is_num_disc=True))
                count += 1

        count = 0
        for resource in game.ResourceCard:
            self.animations.append(CardSetupAnimation(resource, self, delay=count*5))
            count += 1
        for dev_card in game.DevelopmentCard:
            self.animations.append(CardSetupAnimation(dev_card, self, delay=count*5))
            count+=1


    def preupdate(self):
        self.animation_screen.fill((0,0,0,0), self.animation_screen.get_rect())
        self.gameui.ui_screen.fill((0,0,0,0), self.base_screen.get_rect())

    def update(self):
        if self.stage == self.Stage.FADE_IN:
            if self.frame >= self.stage.value:
                self.frame = 0
                self.stage = self.Stage.ANIMATION
                return

            # TODO 这个fade_in没有成功
            color = tuple(x / self.stage.value * self.frame for x in self.gameui.bg_color)
            self.base_screen.fill(color, self.base_screen.get_rect())
            self.frame += 1
        elif self.stage == self.Stage.ANIMATION:
            if len(self.animations) != 0:
                for i in range(len(self.animations) - 1, -1, -1):
                    if self.animations[i].isDone():
                        del self.animations[i]
                    else:
                        self.animations[i].preupdate()
                for i in range(len(self.animations)):
                    self.animations[i].update()
            else:
                self.stage = self.Stage.FADE_OUT
        else: # self.Stage.FADE_OUT
            if self.frame >= self.stage.value:
                self.active = False
                self.gameui.ui_screen.fill((0,0,0,0), self.base_screen.get_rect())
                return

            self.frame += 1
            self.base_screen.set_alpha(255 / self.stage.value * (self.stage.value - self.frame))

        self.gameui.addRenderBoxes([self.base_screen.get_rect()])
        self.gameui.ui_screen.blit(self.base_screen, self.base_screen.get_rect())
        self.gameui.ui_screen.blit(self.animation_screen, self.animation_screen.get_rect())


    def isDone(self):
        return not self.active