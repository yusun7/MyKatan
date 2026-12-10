import bot.bot_dev_card_stage as bot_dev_card_stage
import bot.bot_initial_stage as bot_initial_stage
import bot.bot_main_stage as bot_main_stage
import bot.bot_state as bot_state
import bot.bot_production_stage as bot_production_stage
import stage.dev_card_stage as dev_card_stage
import game
import stage.game_play_stage as game_play_stage
from stage.stage import Stage, OptionType

class BotDecision:
    def __init__(self, katan: game.Katan, player_id: int):
        self.katan = katan
        self.player_id = player_id
        self.states = [ bot_state.BotState(katan, id) for id in range(len(katan.players)) ]

    def decideAction(self, option_type: OptionType, options: list, current_stage: Stage) -> tuple[bool, list]:
        """统一行动入口"""
        for state in self.states:
            state.updateCurrentResourceScore()

        # 开局阶段判断
        if isinstance(current_stage, game_play_stage.InitialSelectSettlementRound1Stage):
            return bot_initial_stage.handleInitialSettlementRound1(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, game_play_stage.InitialSelectSettlementRound2Stage):
            return bot_initial_stage.handleInitialSettlementRound2(self.states, self.player_id, option_type, options, current_stage)
        # 生产阶段判断
        elif isinstance(current_stage, game_play_stage.DiscardResourceStage):
            return bot_production_stage.handleDiscardResource(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, game_play_stage.ProductionStage):
            return bot_production_stage.handleProduction(self.states, self.player_id, option_type, options, current_stage)
        # 主回合阶段判断
        elif isinstance(current_stage, bot_main_stage.MainStage):
            return bot_main_stage.handleMain(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, game_play_stage.PlayerTradeStage):
            return bot_main_stage.handlePlayerTrade(self.states, self.player_id, current_stage.offer_player_id, option_type, options, current_stage)
        elif isinstance(current_stage, game_play_stage.PlayerTradeAcceptStage):
            return bot_main_stage.handlePlayerTradeAccept(self.states, self.player_id, option_type, options, current_stage)
        # 发展卡决断判断
        elif isinstance(current_stage, dev_card_stage.MonopolyStage):
            return bot_dev_card_stage.handleMonopoly(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, dev_card_stage.RoadBuildingStage):
            return bot_dev_card_stage.handleRoadBuilding(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, dev_card_stage.InventionStage):
            return bot_dev_card_stage.handleInvention(self.states, self.player_id, option_type, options, current_stage)
        elif isinstance(current_stage, dev_card_stage.KnightStage):
            return bot_dev_card_stage.handleKnight(self.states, self.player_id, option_type, options, current_stage)
        else:
            raise NotImplementedError(f"Bot 尚未实现当前阶段的决策: {type(current_stage).__name__}")