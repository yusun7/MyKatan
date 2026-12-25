import animation
import game
import stage.game_play_stage as game_play_stage
import player_decision
import game_ui.player_ui as player_ui
import pygame
import stage.stage as stage
import game_ui.ui as ui
import game_start_animations

class GameControl:
    def __init__(self, players: list[game.Player]):
        self.katan = game.Katan(players)
        self.gameui = ui.GameUi(self.katan)
        self.current_stage = game_play_stage.StartGameStage(self.gameui)
        # self.current_stage = game_play_stage.MainStage(self.gameui, 0) #TODO test
        self.player_decision = player_decision.PlayerDecision(self.gameui)
        self.updateAll = True
        self.hasUpdate = True
        self.animations:list[animation.Animation] = [game_start_animations.GameStartAnimation(self.gameui)]
        self.game_end = False

        # TODO test
        # self.katan.setSettlement(0, self.katan.slots[0][0], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][2], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][4], ignoreConnect=True)
        # self.katan.setSettlement(0, self.katan.slots[0][6], ignoreConnect=True)
        # self.katan.players[0].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        # self.katan.players[0].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        # self.katan.players[0].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        # self.katan.players[0].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        # self.katan.players[0].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        # self.katan.players[0].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])
        # # self.katan.setSettlement(1, self.katan.slots[2][3], ignoreConnect=True)
        # self.katan.players[1].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])
        # self.katan.players[1].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        # self.katan.players[1].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        # self.katan.players[1].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        # self.katan.players[1].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        # self.katan.players[1].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        # # self.katan.setSettlement(2, self.katan.slots[2][7], ignoreConnect=True)
        # self.katan.players[2].resource_cards.extend([game.ResourceCard.BRICK for _ in range(4)])
        # self.katan.players[2].resource_cards.extend([game.ResourceCard.WOOD for _ in range(4)])
        # self.katan.players[2].resource_cards.extend([game.ResourceCard.WOOL for _ in range(3)])
        # self.katan.players[2].resource_cards.extend([game.ResourceCard.WHEAT for _ in range(3)])
        # self.katan.players[2].resource_cards.extend([game.ResourceCard.ORE for _ in range(3)])
        # self.katan.players[2].development_cards.extend([game.DevelopmentCard.KNIGHT, game.DevelopmentCard.INVENTION, game.DevelopmentCard.ROAD_BUILDING, game.DevelopmentCard.MONOPOLY, game.DevelopmentCard.VICTORY_POINT])


        # self.katan.players[1].army_size = 2
        # self.katan.armyIncrease(1)
        # self.katan.players[0].army_size = 2
        # self.katan.armyIncrease(0)


    def run(self) -> bool:
        running = True
        app_quit = False

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    app_quit = True
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handleOptionEvent(event)
                elif event.type == pygame.WINDOWRESTORED:
                    self.hasUpdate = True
                    self.updateAll = True

            if self.gameui.end_game_notified and len(self.animations) == 0:
                running = False
                break

            # 处理机器人玩家的选择
            if self.player_decision.player != None and self.player_decision.player.player_type == game.Player.Type.BOT:
                success, animations = self.player_decision.getBotDecision()
                if success:
                    self.animations.extend(animations)

            # 更新全部场景
            if self.hasUpdate:
                self.gameui.render()
                if hasattr(self.player_decision.option_ui, "forceRender"):
                    self.player_decision.option_ui.forceRender()

            # 提示正在行动的玩家
            self.gameui.renderActionPlayerReminder(self.current_stage.player_id)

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
            if self.player_decision.option_ui != None:
                self.player_decision.option_ui.render()

            # 渲染手卡交互界面
            for score_board in self.gameui.score_boards:
                score_board.render()
                if self.player_decision.option_ui != score_board.resource_card_pannel:
                    score_board.resource_card_pannel.render()
                if self.player_decision.option_ui != score_board.dev_card_pannel:
                    score_board.dev_card_pannel.render()

            # 没动画且不等待答复且游戏未结束时，尝试进入下一个阶段
            if (self.player_decision.option_type == stage.OptionType.NONE and
                    len(self.animations) == 0 and
                    not self.gameui.end_game_notified):
                self.next()

            # 更新屏幕
            self.gameui.update(self.updateAll)
            self.updateAll = False
            self.hasUpdate = False
            pygame.time.Clock().tick(60)

        return not app_quit

    def next(self):
        if self.katan.winner != -1:
            game_over_animation = animation.GameOverAnimation(self.gameui)
            self.animations.append(game_over_animation)
            self.player_decision.option_ui = player_ui.GameOverUi(self.katan.winner, self.gameui, game_over_animation)

            # 游戏结束
            return

        option_type, options = self.current_stage.options()
        if option_type == stage.OptionType.NONE:
            self.current_stage = self.current_stage.nextStage()
            print(f"Current stage: {type(self.current_stage).__name__}, substage: {self.current_stage.substage if hasattr(self.current_stage, 'substage') else self.current_stage.complete if hasattr(self.current_stage, 'complete') else 'None'}, player: {self.current_stage.player_id}")
            return

        print(f"Current stage: {type(self.current_stage).__name__}, substage: {self.current_stage.substage if hasattr(self.current_stage, 'substage') else self.current_stage.complete if hasattr(self.current_stage, 'complete') else 'None'}, player: {self.current_stage.player_id}")
        self.player_decision.setOptions(option_type, options, self.current_stage)

    def handleOptionEvent(self, event):
        if self.player_decision.option_ui != None:
            success, animations = self.player_decision.getLocalPlayerDecision(event)
            if success:
                self.player_decision.clearOptions()
                self.animations.extend(animations)

        for score_board in self.gameui.score_boards:
            success, animations = score_board.mouseDownEvent(event)
            if success:
                if self.player_decision.option_ui != None:
                    # 这种情况一般是，选择手牌资源或手牌dev card的取消
                    self.animations.extend(animations)
                    self.player_decision.clearOptions()
                else:
                    print(f"Warning: 未预料到的阶段取消成功 {self.player_decision.option_type}")
            if score_board.resource_card_pannel.active and score_board.resource_card_pannel != self.player_decision.option_ui:
                score_board.resource_card_pannel.mouseDownEvent(event)
            if score_board.dev_card_pannel.active and score_board.dev_card_pannel != self.player_decision.option_ui:
                score_board.dev_card_pannel.mouseDownEvent(event)