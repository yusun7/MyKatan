import animation
import game
import game_play_stage
import main_stage_player_ui
import player_ui
import pygame
import stage
import ui

class GameControl:
    def __init__(self, num_player: int):
        self.katan = game.Katan(num_player)
        self.gameui = ui.GameUi(self.katan)
        # self.current_stage = game_play_stage.InitialSelectSettlementRound1Stage(self.gameui, 0)
        self.current_stage = game_play_stage.MainStage(self.gameui, 0) #TODO test
        self.option_type = stage.OptionType.NONE
        self.option_ui = None
        self.updateAll = True
        self.hasUpdate = True
        self.animations = []
        self.game_end = False

        # TODO test
        self.katan.setSettlement(0, self.katan.slots[0][0], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][2], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][4], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][6], ignoreConnect=True)
        self.katan.players[0].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        self.katan.players[0].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        self.katan.players[0].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        self.katan.players[0].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        self.katan.players[0].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        self.katan.players[0].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])
        # self.katan.setSettlement(1, self.katan.slots[2][3], ignoreConnect=True)
        self.katan.players[1].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])
        self.katan.players[1].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        self.katan.players[1].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        self.katan.players[1].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        self.katan.players[1].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        self.katan.players[1].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        # self.katan.setSettlement(2, self.katan.slots[2][7], ignoreConnect=True)
        self.katan.players[2].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        self.katan.players[2].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        self.katan.players[2].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        self.katan.players[2].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        self.katan.players[2].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        self.katan.players[2].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])


        self.katan.players[1].army_size = 2
        self.katan.armyIncrease(1)
        self.katan.players[0].army_size = 2
        self.katan.armyIncrease(0)


    def run(self):
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handleOptionEvent(event)
                elif event.type == pygame.WINDOWRESTORED:
                    self.hasUpdate = True
                    self.updateAll = True
      
            # 更新全部场景
            if self.hasUpdate:
                self.gameui.render()
                if hasattr(self.option_ui, "forceRender"):
                    self.option_ui.forceRender()

            # 更新动画
            if len(self.animations) != 0:
                for i in range(len(self.animations) - 1, -1, -1):
                    if self.animations[i].isDone():
                        del self.animations[i]
                    else:
                        self.animations[i].preupdate()

                for i in range(len(self.animations)):
                    self.animations[i].update()

            # 渲染用户交互界面
            if self.option_ui != None:
                self.option_ui.render()

            # 渲染手卡交互界面
            for score_board in self.gameui.score_boards:
                score_board.render()
                if self.option_ui != score_board.resource_card_pannel:
                    score_board.resource_card_pannel.render()
                if self.option_ui != score_board.dev_card_pannel:
                    score_board.dev_card_pannel.render()

            # 没动画且不等待答复且游戏未结束时，尝试进入下一个阶段
            if self.option_type == stage.OptionType.NONE and len(self.animations) == 0:
                self.next()

            # 提示正在行动的玩家
            self.gameui.renderActionPlayerReminder(self.current_stage.player_id)

            # 更新屏幕
            self.gameui.update(self.updateAll)
            self.updateAll = False
            self.hasUpdate = False
            pygame.time.Clock().tick(60)

    def next(self):
        if self.katan.winner != -1:
            self.animations.append(animation.GameOverAnimation(self.gameui))
            self.option_ui = player_ui.GameOverUi(self.katan.winner, self.gameui)

            # 游戏结束
            return

        option_type, options = self.current_stage.options()
        if option_type == stage.OptionType.NONE:

            self.current_stage = self.current_stage.nextStage()
            print(f"Current stage: {type(self.current_stage).__name__}, substage: {self.current_stage.substage if hasattr(self.current_stage, 'substage') else self.current_stage.complete if hasattr(self.current_stage, 'complete') else 'None'}, player: {self.current_stage.player_id}")
            return

        print(f"Current stage: {type(self.current_stage).__name__}, substage: {self.current_stage.substage if hasattr(self.current_stage, 'substage') else self.current_stage.complete if hasattr(self.current_stage, 'complete') else 'None'}, player: {self.current_stage.player_id}")

        self.option_type = option_type
        if option_type == stage.OptionType.SLOT:
            self.option_ui = player_ui.SelectSlotButtons(self.current_stage.player_id, self.gameui, options, self.current_stage)
        elif option_type == stage.OptionType.ROAD:
            self.option_ui = player_ui.SelectRoadButtons(self.current_stage.player_id, self.gameui, options, self.current_stage)
        elif option_type == stage.OptionType.DICE:
            self.option_ui = player_ui.RollDiceButton(self.current_stage.player_id, self.gameui, self.current_stage)
        elif option_type == stage.OptionType.TERRIAN:
            self.option_ui = player_ui.SelectTerrianButtons(self.current_stage.player_id, self.gameui, options, self.current_stage)
        elif option_type == stage.OptionType.RESOURCE_CARD_IN_HAND:
            if isinstance(self.current_stage, game_play_stage.DiscardResourceStage):
                player_id = self.current_stage.player_id
                discard_cards_num = len(self.katan.players[player_id].resource_cards) // 2
                self.gameui.score_boards[player_id].resource_card_pannel.selectResourceCard(discard_cards_num, f"Discard {discard_cards_num} resource cards", self.current_stage)
                self.gameui.score_boards[player_id].activateResourcePannel()
                self.option_ui = self.gameui.score_boards[player_id].resource_card_pannel
            elif isinstance(self.current_stage, game_play_stage.MainStage) and \
                 self.current_stage.substage == game_play_stage.MainStage.Substage.TRADE_WITH_BANK:
                player_id = self.current_stage.player_id
                self.gameui.score_boards[player_id].resource_card_pannel.selectBankTradeResourceCard("Choose resources trade with bank", self.current_stage)
                self.gameui.score_boards[player_id].activateResourcePannel()
                self.option_ui = self.gameui.score_boards[player_id].resource_card_pannel
            elif isinstance(self.current_stage, game_play_stage.MainStage) and \
                 self.current_stage.substage == game_play_stage.MainStage.Substage.TRADE_WITH_PLAYER:
                player_id = self.current_stage.player_id
                self.gameui.score_boards[player_id].resource_card_pannel.selectResourceCard(None, "Choose resources trade with player", self.current_stage)
                self.gameui.score_boards[player_id].activateResourcePannel()
                self.option_ui = self.gameui.score_boards[player_id].resource_card_pannel
            elif isinstance(self.current_stage, game_play_stage.PlayerTradeStage):
                player_id = self.current_stage.player_id
                self.gameui.score_boards[player_id].resource_card_pannel.selectResourceCard(None, "Choose resources trade with player", self.current_stage)
                self.gameui.score_boards[player_id].activateResourcePannel()
                self.option_ui = self.gameui.score_boards[player_id].resource_card_pannel
        elif option_type == stage.OptionType.PLAYER:
            self.option_ui = player_ui.SelectPlayerButton(self.current_stage.player_id, self.gameui, options, self.current_stage)
        elif option_type == stage.OptionType.MAIN_STEP:
            self.gameui.score_boards[self.current_stage.player_id].activateDevCardPannel(False)
            self.option_ui = main_stage_player_ui.MainStageUi(self.current_stage.player_id, self.gameui, options, self.current_stage)
        elif option_type == stage.OptionType.DEVELOPMENT_CARD_IN_HAND:
            player_id = self.current_stage.player_id
            self.gameui.score_boards[player_id].dev_card_pannel.selectDevCard("Select a development card to play", self.current_stage)
            self.gameui.score_boards[player_id].activateDevCardPannel()
            self.option_ui = self.gameui.score_boards[player_id].dev_card_pannel
        elif option_type == stage.OptionType.RESOURCE:
            self.option_ui = player_ui.SelectResourceCard(self.current_stage.player_id, options[1:], self.gameui, self.current_stage, max_total=options[0])
        elif option_type == stage.OptionType.TRADE_OFFER:
            if isinstance(self.current_stage, game_play_stage.PlayerTradeStage):
                self.option_ui = main_stage_player_ui.TradeOfferUi(self.current_stage.offer_player_id, self.current_stage.player_id, self.gameui, options, self.current_stage)
            elif isinstance(self.current_stage, game_play_stage.PlayerTradeAcceptStage):
                self.option_ui = main_stage_player_ui.TradeOfferUi(self.current_stage.offer_player_id, self.current_stage.player_id, self.gameui, options, self.current_stage, allow_counter_trade=False)
            else:
                raise RuntimeError("只有在PlayerTradeStage阶段有TradeOfferUi")
        else:
            raise RuntimeError(f"未实现的玩家选项界面：{option_type.name}")

    def handleOptionEvent(self, event):
        if self.option_ui:
            success, animations = self.option_ui.mouseDownEvent(event)
            if success:
                self.animations.extend(animations)
                self.option_type = stage.OptionType.NONE
                self.option_ui = None

        for score_board in self.gameui.score_boards:
            success, animations = score_board.mouseDownEvent(event)
            if success:
                # 这种情况一般是，选择手牌资源或手牌dev card的取消
                self.animations.extend(animations)
                self.option_type = stage.OptionType.NONE
                self.option_ui = None
            if score_board.resource_card_pannel.active and score_board.resource_card_pannel != self.option_ui:
                score_board.resource_card_pannel.mouseDownEvent(event)
            if score_board.dev_card_pannel.active and score_board.dev_card_pannel != self.option_ui:
                score_board.dev_card_pannel.mouseDownEvent(event)

def main():
    game_control = GameControl(4)
    game_control.run()

if __name__ == "__main__":
    main()