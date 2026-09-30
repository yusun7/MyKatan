import game
import ui
import player_ui
import stage
import pygame

class GameControl:
    def __init__(self, num_player: int):
        self.katan = game.Katan(num_player)
        self.gameui = ui.GameUi(self.katan)
        self.current_stage = stage.InitialSelectSettlementRound1Stage(self.gameui, 0)
        self.option_type = stage.OptionType.NONE
        self.option_ui = None
        self.updateAll = True
        self.hasUpdate = True
        self.animations = []

        # test
        self.katan.players[0].resource_cards.extend([game.ResourceCard.BRICK for _ in range(12)])

    def run(self):
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handleOptionEvent(event)
      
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

            # 更新全部场景
            if self.hasUpdate:
                self.gameui.render()


            # 没动画时，尝试进入下一个阶段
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
        option_type, options = self.current_stage.options()
        if option_type == stage.OptionType.NONE:
            self.current_stage = self.current_stage.nextStage()
            return
        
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
            self.option_ui = player_ui.SelectDiscardPlayerResourceCard(self.current_stage.player_id, self.gameui, self.current_stage)
        elif option_type == stage.OptionType.PLAYER:
            self.option_ui = player_ui.SelectPlayerButton(self.current_stage.player_id, self.gameui, options, self.current_stage)
        else:
            raise RuntimeError(f"未实现的玩家选项界面：{option_type.name}")

    def handleOptionEvent(self, event):
        #TODO 需要分辨时左键还是右键点击
        if self.option_ui:
            success, animations = self.option_ui.mouseDownEvent(event)
            if success:
                self.animations.extend(animations)
                self.option_type = stage.OptionType.NONE
                self.option_ui = None


def main():
    game_control = GameControl(4)
    game_control.run()

if __name__ == "__main__":
    main()