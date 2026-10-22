import game
import game_play_stage
import player_ui
import pygame
import stage
import ui

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class MainStageUi(player_ui.PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, options:list[game_play_stage.MainStage.Substage], stage: stage.Stage):
        self.player_id = player_id
        self.gameui = game_ui
        self.options = options
        self.stage = stage
        self.player = game_ui.katan.players[player_id]
        self.need_update= True

        self.backup_rects = [] # 被按钮遮盖部分的位置

        self.settlement_img = pygame.image.load(f"picture/settlement{player_id}.png").convert_alpha()
        self.settlement_img = pygame.transform.smoothscale(self.settlement_img, (22, 22))
        self.settlement_rect = self.settlement_img.get_rect()
        self.settlement_rect.center = (35, self.gameui.screen_height / 2 + 80)
        self.settlement_hover = False

        self.city_img = pygame.image.load(f"picture/city{player_id}.png").convert_alpha()
        self.city_img = pygame.transform.smoothscale(self.city_img, (34, 33))
        self.city_rect = self.city_img.get_rect()
        self.city_rect.center = (85, self.gameui.screen_height / 2 + 80)
        self.city_hover = False

        self.road_img = pygame.image.load(f"picture/road{player_id}.png").convert_alpha()
        self.road_img = pygame.transform.smoothscale(self.road_img, (44, 16))
        self.road_rect = self.road_img.get_rect()
        self.road_rect.center = (35, self.gameui.screen_height / 2 + 115)
        self.road_hover = False

        self.dev_card_img = pygame.image.load(f"picture/development_back.png").convert_alpha()
        self.dev_card_img = pygame.transform.smoothscale(self.dev_card_img, (84, 124.5))
        self.dev_card_rect = self.dev_card_img.get_rect()
        self.dev_card_rect.center = (self.gameui.screen_width - 80, self.gameui.screen_height / 2 + 100)
        self.dev_card_hover = False

        font = pygame.font.Font(None, 20)
        self.trade_bank_button_text = font.render("Trade with Bank", False, (0,0,0))
        self.trade_bank_button_text_rect = self.trade_bank_button_text.get_rect(center=(self.gameui.screen_width / 2 - 100, self.gameui.screen_height / 2 + 50))
        self.trade_bank_button_rect = self.trade_bank_button_text_rect.inflate(40, 20)
        self.trade_bank_button_active = False

        font = pygame.font.Font(None, 20)
        self.trade_player_button_text = font.render("Trade with Player", False, (0,0,0))
        self.trade_player_button_text_rect = self.trade_player_button_text.get_rect(center=(self.gameui.screen_width / 2 + 100, self.gameui.screen_height / 2 + 50))
        self.trade_player_button_rect = self.trade_player_button_text_rect.inflate(40, 20)
        self.trade_player_button_active = False
        
        self.end_button_text = font.render("END TURN", False, (0,0,0))
        self.end_button_text_rect = self.end_button_text.get_rect(center=(105, self.gameui.screen_height / 2 + 150))
        self.end_button_rect = self.end_button_text_rect.inflate(30, 15)
        self.end_button_hover = False

    def __del__(self):
        self.cleanup_ui()

    def render(self):
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()
        score_board = self.gameui.score_boards[self.player_id]

        self.cleanup_ui()

        if self.need_update or self.settlement_hover != self.settlement_rect.collidepoint(mouse_pos):
            self.settlement_hover = self.settlement_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.settlement_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.settlement_rect.inflate(6, 6)])
            if self.settlement_hover and game_play_stage.MainStage.Substage.BUILD_SETTLEMENT in self.options:
                self.gameui.addRenderBoxes([self.settlement_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.settlement_img), self.settlement_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.settlement_rect])
                self.gameui.screen.blit(self.settlement_img, self.settlement_rect)

        if self.need_update or self.city_hover != self.city_rect.collidepoint(mouse_pos):
            self.city_hover = self.city_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.city_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.city_rect.inflate(6, 6)])
            if self.city_hover and game_play_stage.MainStage.Substage.BUILD_CITY in self.options:
                self.gameui.addRenderBoxes([self.city_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.city_img), self.city_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.city_rect])
                self.gameui.screen.blit(self.city_img, self.city_rect)

        if self.need_update or self.road_hover != self.road_rect.collidepoint(mouse_pos):
            self.road_hover = self.road_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.road_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.road_rect.inflate(6, 6)])
            if self.road_hover and game_play_stage.MainStage.Substage.BUILD_ROAD in self.options:
                self.gameui.addRenderBoxes([self.road_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.road_img), self.road_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.road_rect])
                self.gameui.screen.blit(self.road_img, self.road_rect)

        if self.need_update or self.dev_card_hover != self.dev_card_rect.collidepoint(mouse_pos):
            self.dev_card_hover = self.dev_card_rect.collidepoint(mouse_pos)
            self.gameui.screen.fill((240, 214, 155), self.dev_card_rect.inflate(6, 6))
            self.gameui.addRenderBoxes([self.dev_card_rect.inflate(6, 6)])
            if self.dev_card_hover and game_play_stage.MainStage.Substage.BUILD_DEV_CARD in self.options:
                self.gameui.addRenderBoxes([self.dev_card_rect.inflate(6, 6)])
                self.gameui.screen.blit(self.makeHoverImage(self.dev_card_img), self.dev_card_rect.inflate(6, 6))
            else:
                self.gameui.addRenderBoxes([self.dev_card_rect])
                self.gameui.screen.blit(self.dev_card_img, self.dev_card_rect)

        if score_board.resource_card_pannel.active:
            trade_bank_button_hover = self.trade_bank_button_rect.collidepoint(mouse_pos)
            self.trade_bank_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, hover_color if trade_bank_button_hover else self.player.color, self.trade_bank_button_rect, border_radius = 10)
            self.gameui.ui_screen.blit(self.trade_bank_button_text, self.trade_bank_button_text_rect)
            self.gameui.addRenderBoxes([self.trade_bank_button_rect.inflate(5, 5)])
            self.backup_rects.append(self.trade_bank_button_rect.inflate(5, 5))
        elif score_board.resource_card_pannel.active != self.trade_bank_button_active:
            self.trade_bank_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, (0,0,0,0), self.trade_bank_button_rect.inflate(5, 5))
            self.gameui.addRenderBoxes([self.trade_bank_button_rect.inflate(5, 5)])

        if score_board.resource_card_pannel.active:
            trade_player_button_hover = self.trade_player_button_rect.collidepoint(mouse_pos)
            self.trade_player_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, hover_color if trade_player_button_hover else self.player.color, self.trade_player_button_rect, border_radius = 10)
            self.gameui.ui_screen.blit(self.trade_player_button_text, self.trade_player_button_text_rect)
            self.gameui.addRenderBoxes([self.trade_player_button_rect.inflate(5, 5)])
            self.backup_rects.append(self.trade_player_button_rect.inflate(5, 5))
        elif score_board.resource_card_pannel.active != self.trade_player_button_active:
            self.trade_player_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, (0,0,0,0), self.trade_player_button_rect.inflate(5, 5))
            self.gameui.addRenderBoxes([self.trade_player_button_rect.inflate(5, 5)])

        if self.need_update or (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) or (self.end_button_hover != self.end_button_rect.collidepoint(mouse_pos)):
            self.end_button_hover = self.end_button_rect.collidepoint(mouse_pos)
            button_color = ui.color_over_time(self.player.color,(255,255,255)) if (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) else self.player.color
            pygame.draw.rect(self.gameui.screen, hover_color if self.end_button_hover else button_color, self.end_button_rect, border_radius = 10)
            self.gameui.screen.blit(self.end_button_text, self.end_button_text_rect)
            self.gameui.addRenderBoxes([self.end_button_rect.inflate(5, 5)])

        self.need_update = False

    def forceRender(self):
        self.need_update = True
        self.render()

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button != LEFT_BUTTON:
            return False, None

        score_board = self.gameui.score_boards[self.player_id]
        if self.settlement_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_SETTLEMENT in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_SETTLEMENT])
            if success:
                self.cleanup_ui()
                return True, animations
        elif self.city_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_CITY in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_CITY])
            if success:
                self.cleanup_ui()
                return True, animations
        elif self.road_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_ROAD in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_ROAD])
            if success:
                self.cleanup_ui()
                return True, animations
        elif self.dev_card_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.BUILD_DEV_CARD in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.BUILD_DEV_CARD])
            if success:
                self.cleanup_ui()
                return True, animations
        elif score_board.dev_rect and score_board.dev_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.USE_DEV_CARD in self.options:
            if not score_board.dev_card_pannel.active:
                success, animations = self.stage.choose([game_play_stage.MainStage.Substage.USE_DEV_CARD])
                if success:
                    self.cleanup_ui()
                    return True, animations
        elif self.trade_bank_button_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.TRADE_WITH_BANK in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.TRADE_WITH_BANK])
            if success:
                self.cleanup_ui
                return True, animations
        elif self.end_button_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.END in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.END])
            if success:
                self.gameui.screen.fill((240, 214, 155), self.settlement_rect)
                self.gameui.screen.fill((240, 214, 155), self.city_rect)
                self.gameui.screen.fill((240, 214, 155), self.road_rect)
                self.gameui.screen.fill((240, 214, 155), self.dev_card_rect)
                self.gameui.screen.fill((240, 214, 155), self.end_button_rect)
                self.gameui.addRenderBoxes([self.settlement_rect, self.city_rect, self.road_rect, self.dev_card_rect, self.end_button_rect])
                self.cleanup_ui()
                return True, animations

        return False, None

    def cleanup_ui(self):
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = [] 

    @classmethod
    def makeHoverImage(cls, img, color=(30, 200, 30), thickness=3):
        """给图片生成贴合轮廓的描边图"""
        mask = pygame.mask.from_surface(img)

        # 创建比原图大 thickness*2 的画布
        w, h = img.get_size()
        pad = thickness
        outline_surf = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)

        # 把 mask 向 8 个方向偏移，叠加，得到"膨胀"的轮廓
        offsets = [(-pad, 0), (pad, 0), (0, -pad), (0, pad),
                (-pad, -pad), (pad, -pad), (-pad, pad), (pad, pad)]
        for ox, oy in offsets:
            # 用 mask 画彩色轮廓
            colored = mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
            outline_surf.blit(colored, (pad + ox, pad + oy))

        # 把原图叠在中间
        outline_surf.blit(img, (pad, pad))

        return outline_surf
