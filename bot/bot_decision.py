import bot.bot_state as bot_state
import bot.bot_initial_stage as bot_initial_stage
import bot.bot_production_stage as bot_production_stage
import game
import game_play_stage
import stage

class BotDecision:
    def __init__(self, katan: game.Katan, player_id: int):
        self.katan = katan
        self.player_id = player_id
        self.state = bot_state.BotState(katan, player_id)

    def decideAction(self, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
        """统一行动入口"""
        self.state.updateCurrentResourceScore()

        # 开局阶段判断
        if isinstance(current_stage, game_play_stage.InitialSelectSettlementRound1Stage):
            return bot_initial_stage.handleInitialSettlementRound1(self.state, option_type, options, current_stage)
            
        elif isinstance(current_stage, game_play_stage.InitialSelectSettlementRound2Stage):
            return bot_initial_stage.handleInitialSettlementRound2(self.state, option_type, options, current_stage)

        # 产出阶段
        elif isinstance(current_stage, game_play_stage.DiscardResourceStage):
            return bot_production_stage.handleDiscardResource(self.state, option_type, options, current_stage)

        
        # 主回合阶段判断
        # elif isinstance(current_stage, stage.MainStage):
        #     return bot_main.handleMainStage(self.state, option_type, options, current_stage)
        
        else:
            raise NotImplementedError(f"Bot 尚未实现当前阶段的决策: {type(current_stage).__name__}")