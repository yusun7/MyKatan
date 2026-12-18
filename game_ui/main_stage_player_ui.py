import game
import stage.game_play_stage as game_play_stage
import game_ui.player_ui as player_ui
import pygame
from stage.stage import Stage
import game_ui.ui as ui

LEFT_BUTTON = 1
RIGHT_BUTTON = 3

class MainStageUi(player_ui.PlayerUi):
    def __init__(self, player_id: int, game_ui: ui.GameUi, options:list[game_play_stage.MainStage.Substage], stage: Stage):
        self.player_id = player_id
        self.gameui = game_ui
        self.options = options
        self.stage = stage
        self.player = game_ui.katan.players[player_id]
        self.need_update= True

        self.backup_rects = [] # 被按钮遮盖部分的位置

        self.settlement_img = pygame.image.load(self.player.color.settlement_path).convert_alpha()
        self.settlement_img = pygame.transform.smoothscale(self.settlement_img, (22, 22))
        self.settlement_rect = self.settlement_img.get_rect()
        self.settlement_rect.center = (35, self.gameui.screen_height / 2 + 100)
        self.settlement_hover = False

        self.city_img = pygame.image.load(self.player.color.city_path).convert_alpha()
        self.city_img = pygame.transform.smoothscale(self.city_img, (34, 33))
        self.city_rect = self.city_img.get_rect()
        self.city_rect.center = (80, self.gameui.screen_height / 2 + 100)
        self.city_hover = False

        self.road_img = pygame.image.load(self.player.color.road_path).convert_alpha()
        self.road_img = pygame.transform.smoothscale(self.road_img, (44, 16))
        self.road_rect = self.road_img.get_rect()
        self.road_rect.center = (135, self.gameui.screen_height / 2 + 100)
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

        # 没手牌资源时，resource_card_pannel不会保持激活状态
        if score_board.resource_card_pannel.active:
            trade_bank_button_hover = self.trade_bank_button_rect.collidepoint(mouse_pos)
            self.trade_bank_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, hover_color if trade_bank_button_hover else self.player.color.color_value, self.trade_bank_button_rect, border_radius = 10)
            self.gameui.ui_screen.blit(self.trade_bank_button_text, self.trade_bank_button_text_rect)
            self.gameui.addRenderBoxes([self.trade_bank_button_rect.inflate(5, 5)])
            self.backup_rects.append(self.trade_bank_button_rect.inflate(5, 5))
        elif score_board.resource_card_pannel.active != self.trade_bank_button_active:
            self.trade_bank_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, (0,0,0,0), self.trade_bank_button_rect.inflate(5, 5))
            self.gameui.addRenderBoxes([self.trade_bank_button_rect.inflate(5, 5)])

        # 没手牌资源时，resource_card_pannel不会保持激活状态
        if score_board.resource_card_pannel.active:
            trade_player_button_hover = self.trade_player_button_rect.collidepoint(mouse_pos)
            self.trade_player_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, hover_color if trade_player_button_hover else self.player.color.color_value, self.trade_player_button_rect, border_radius = 10)
            self.gameui.ui_screen.blit(self.trade_player_button_text, self.trade_player_button_text_rect)
            self.gameui.addRenderBoxes([self.trade_player_button_rect.inflate(5, 5)])
            self.backup_rects.append(self.trade_player_button_rect.inflate(5, 5))
        elif score_board.resource_card_pannel.active != self.trade_player_button_active:
            self.trade_player_button_active = score_board.resource_card_pannel.active
            pygame.draw.rect(self.gameui.ui_screen, (0,0,0,0), self.trade_player_button_rect.inflate(5, 5))
            self.gameui.addRenderBoxes([self.trade_player_button_rect.inflate(5, 5)])

        if self.need_update or (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) or (self.end_button_hover != self.end_button_rect.collidepoint(mouse_pos)):
            self.end_button_hover = self.end_button_rect.collidepoint(mouse_pos)
            button_color = ui.color_over_time(self.player.color.color_value,(255,255,255)) if (len(self.options) == 1 and self.options[0] == game_play_stage.MainStage.Substage.END) else self.player.color.color_value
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
                self.cleanup_ui()
                return True, animations
        elif self.trade_player_button_rect.collidepoint(event.pos) and game_play_stage.MainStage.Substage.TRADE_WITH_PLAYER in self.options:
            success, animations = self.stage.choose([game_play_stage.MainStage.Substage.TRADE_WITH_PLAYER])
            if success:
                self.cleanup_ui()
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

class TradeOfferUi(player_ui.PlayerUi):
    def __init__(self, trade_player_id: int, player_id: int, game_ui: ui.GameUi, options:list[dict[game.ResourceCard, int]], stage: Stage, allow_counter_trade: bool = True):
        self.trade_player_id = trade_player_id
        self.player_id = player_id
        self.gameui = game_ui
        if len(options) != 2:
            raise RuntimeError("TradeOfferUi需要options为两个Resource的dict")
        self.trade_out_resources = options[0]
        self.trade_in_resources = options[1]
        self.stage = stage
        self.allow_counter_trade = allow_counter_trade
        self.need_update= True

        self.backup_rects = [] # 被按钮遮盖部分的位置

        font = pygame.font.Font(None, 20)
        self.accept_button_text = font.render("Accept", False, (0,0,0))
        self.accept_button_text_rect = self.accept_button_text.get_rect(center=(self.gameui.screen_width / 2 - 150, self.gameui.screen_height * 0.7))
        self.accept_button_rect = self.accept_button_text_rect.inflate(40, 20)

        self.counteroffer_button_text = font.render("Counteroffer", False, (0,0,0))
        self.counteroffer_button_text_rect = self.counteroffer_button_text.get_rect(center=(self.gameui.screen_width / 2, self.gameui.screen_height * 0.7))
        self.counteroffer_button_rect = self.counteroffer_button_text_rect.inflate(40, 20)

        self.refuse_button_text = font.render("Refuse", False, (0,0,0))
        self.refuse_button_text_rect = self.refuse_button_text.get_rect(center=(self.gameui.screen_width / 2 + 150, self.gameui.screen_height * 0.7))
        self.refuse_button_rect = self.refuse_button_text_rect.inflate(40, 20)

    def __del__(self):
        self.cleanup_ui()

    def render(self):
        self.cleanup_ui()

        player_color = self.gameui.katan.players[self.player_id].color.color_value
        hover_color = (30, 200, 30)
        mouse_pos = pygame.mouse.get_pos()
        title_font = pygame.font.Font(None, 40)

        # ---- 左组：Trade Out ----
        self._render_resource_group(
            self.trade_out_resources,
            center_x=self.gameui.screen_width * 0.3,
            center_y=self.gameui.screen_height * 0.5,
            title="Trade Out",
            title_font=title_font,
            max_width=self.gameui.screen_width * 0.35,
        )

        # ---- 右组：Trade In ----
        self._render_resource_group(
            self.trade_in_resources,
            center_x=self.gameui.screen_width * 0.7,
            center_y=self.gameui.screen_height * 0.5,
            title="Trade In",
            title_font=title_font,
            max_width=self.gameui.screen_width * 0.35,
        )

        # ---- 高亮交易对象的面板 ----
        target_player = self.gameui.katan.players[self.trade_player_id]
        target_rect = target_player.pannel_pos
        pygame.draw.rect(self.gameui.ui_screen, (30, 200, 30), target_rect, 4, 10)
        self.backup_rects.append(target_rect.inflate(10, 10))
        self.gameui.addRenderBoxes([target_rect])

        # ---- 文字提示（在两组卡牌上方居中） ----
        rects = self.gameui.renderTextOnUiScreen(f"Trade offer from {target_player.name}",
                                                 (self.gameui.screen_width / 2, self.gameui.screen_height * 0.15),
                                                 player_color,
                                                 title_font)

        self.backup_rects.extend(rects)
        self.gameui.addRenderBoxes(rects)
    
        # ---- 按钮 ----
        pygame.draw.rect(self.gameui.ui_screen, hover_color if self.accept_button_rect.collidepoint(mouse_pos) else player_color, self.accept_button_rect, border_radius = 10)
        self.gameui.ui_screen.blit(self.accept_button_text, self.accept_button_text_rect)
        self.backup_rects.append(self.accept_button_rect.inflate(5, 5))
        self.gameui.addRenderBoxes([self.accept_button_rect])

        pygame.draw.rect(self.gameui.ui_screen, hover_color if self.refuse_button_rect.collidepoint(mouse_pos) else player_color, self.refuse_button_rect, border_radius = 10)
        self.gameui.ui_screen.blit(self.refuse_button_text, self.refuse_button_text_rect)
        self.backup_rects.append(self.refuse_button_rect.inflate(5, 5))
        self.gameui.addRenderBoxes([self.refuse_button_rect])

        if self.allow_counter_trade and len(self.gameui.katan.players[self.player_id].resource_cards) > 0:
            pygame.draw.rect(self.gameui.ui_screen, hover_color if self.counteroffer_button_rect.collidepoint(mouse_pos) else player_color, self.counteroffer_button_rect, border_radius = 10)
            self.gameui.ui_screen.blit(self.counteroffer_button_text, self.counteroffer_button_text_rect)
            self.backup_rects.append(self.counteroffer_button_rect.inflate(5, 5))
            self.gameui.addRenderBoxes([self.counteroffer_button_rect])

    def mouseDownEvent(self, event) -> tuple[bool, list]:
        if event.button == LEFT_BUTTON:
            if self.accept_button_rect.collidepoint(event.pos):
                success, animations = self.stage.choose([True])
                if success:
                    return True, animations
            elif self.counteroffer_button_rect.collidepoint(event.pos):
                success, animations = self.stage.choose([game_play_stage.PlayerTradeStage.Substage.COUNTER_OFFER])
                if success:
                    return True, animations
            elif self.refuse_button_rect.collidepoint(event.pos):
                success, animations = self.stage.choose([False])
                if success:
                    return True, animations

            return False, None
        elif event.button == RIGHT_BUTTON:
            success, animations = self.stage.choose([])
            if success:
                return True, animations

            return False, None
        else:
            return False, None

    def cleanup_ui(self):
        for rect in self.backup_rects:
            self.gameui.ui_screen.fill((0,0,0,0), rect)
            self.gameui.addRenderBoxes([rect])
        self.backup_rects = []

    def _render_resource_group(self, resources, center_x, center_y, title,
                            title_font, max_width):
        card_w, card_h = 90, 120
        gap = 10

        # ---- 标题 ----
        rects = self.gameui.renderTextOnUiScreen(title,
                                                 (center_x, center_y - card_h / 2 - 40),
                                                 self.gameui.katan.players[self.player_id].color.color_value,
                                                 title_font)
        self.backup_rects.extend(rects)
        self.gameui.addRenderBoxes(rects)

        # ---- 展开成卡牌列表（按 dict 顺序，同类挨着） ----
        cards = []
        for res, count in resources.items():
            cards.extend([res] * count)

        if not cards:
            empty = title_font.render("—", False, (120, 120, 120))
            empty_rect = empty.get_rect(center=(center_x, center_y))
            self.gameui.ui_screen.blit(empty, empty_rect)
            self.backup_rects.append(empty_rect.inflate(10, 10))
            self.gameui.addRenderBoxes([empty_rect])
            return

        n = len(cards)

        # ---- 动态间距 ----
        ideal_spacing = card_w + gap
        total_ideal = ideal_spacing * (n - 1) + card_w

        if total_ideal <= max_width:
            spacing = ideal_spacing
        else:
            spacing = (max_width - card_w) / (n - 1) if n > 1 else 0

        total_w = spacing * (n - 1) + card_w
        start_x = center_x - total_w / 2 + card_w / 2

        # ---- 逐张绘制 ----
        for i, res in enumerate(cards):
            img = pygame.image.load(res.value).convert_alpha()
            img = pygame.transform.smoothscale(img, (card_w, card_h))
            rect = img.get_rect(center=(start_x + i * spacing, center_y))

            self.gameui.ui_screen.blit(img, rect)
            self.backup_rects.append(rect.inflate(10, 10))
            self.gameui.addRenderBoxes([rect])