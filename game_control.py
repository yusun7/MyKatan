import game
import ui
import player_ui
import stage
import pygame
    
class GameControl:
    def __init__(self, num_player: int):
        self.katan = game.Katan(num_player)
        self.gameui = ui.GameUi(self.katan)
        self.current_stage = stage.InitialSelectSettlementRound1Stage(self.katan, 0)
        self.option_type = stage.OptionType.NONE
        self.options = []
        self.updateAll = True
        self.hasUpdate = True

    def run(self):
        running = True

        while running:
            if self.option_type == stage.OptionType.NONE:
                self.next()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    #TODO需要检查是否需要执行选择
                    self.handleOptionEvent(event)
                    pass

            if self.hasUpdate:
                self.gameui.render()

            if self.option_type == stage.OptionType.SLOT:
                self.gameui.render_boxes = player_ui.PlayerUi.selectSlotButtonsRender(self.katan.players[self.current_stage.player_id], self.gameui, self.options)
            elif self.option_type == stage.OptionType.ROAD:
                self.gameui.render_boxes = player_ui.PlayerUi.selectRoadButtonsRender(self.katan.players[self.current_stage.player_id], self.gameui, self.options)
            self.gameui.update(self.updateAll)
            self.updateAll = False
            self.hasUpdate = False
            pygame.time.Clock().tick(60)

    def next(self):
        option_type, options = self.current_stage.options()
        if option_type == stage.OptionType.NONE:
            self.current_stage = self.current_stage.nextStage()
        else:
            self.option_type = option_type
            self.options = options

    def handleOptionEvent(self, event):
        if self.option_type == stage.OptionType.SLOT:
            for slot in self.options:
                slot_pos = self.gameui.getSlotPos(slot.position[0], slot.position[1])
                hitbox = pygame.Rect(slot_pos[0] - 15, slot_pos[1] - 15, 30 , 30)
                if hitbox.collidepoint(event.pos):
                    if self.current_stage.choose([slot]):
                        self.option_type = stage.OptionType.NONE
                        self.options = []
                        self.hasUpdate = True
                        self.updateAll = True
                        break
        elif self.option_type == stage.OptionType.ROAD:
            for road in self.options:
                slot1_pos = self.gameui.getSlotPos(road[0].position[0], road[0].position[1])
                slot2_pos = self.gameui.getSlotPos(road[1].position[0], road[1].position[1])
                hitbox = player_ui.PlayerUi.rect_from_points(slot1_pos, slot2_pos)
                if hitbox.collidepoint(event.pos):
                    if self.current_stage.choose([road]):
                        self.option_type = stage.OptionType.NONE
                        self.options = []
                        self.hasUpdate = True
                        self.updateAll = True
                        break
            

def main():
    game_control = GameControl(4)
    game_control.run()

if __name__ == "__main__":
    main()