import bot.bot_decision
import game
import stage.game_play_stage as game_play_stage
import game_ui.main_stage_player_ui as main_stage_player_ui
import game_ui.player_ui as player_ui
import game_ui.ui as ui
from stage.stage import Stage, OptionType

class PlayerDecision:
    def __init__(self, game_ui: ui.GameUi):
        self.gameui = game_ui
        self.katan = game_ui.katan
        self.option_type = OptionType.NONE
        self.options = None
        self.option_ui = None
        self.current_stage = None
        self.player = None
        self.bot_decisions = [ bot.bot_decision.BotDecision(self.katan, i) for i in range(self.katan.num_player) ]

    def setOptions(self, option_type: OptionType, options: list, current_stage: Stage):
        if option_type == OptionType.NONE:
            self.clearOptions()
            return

        self.option_type = option_type
        self.options = options
        self.current_stage = current_stage
        self.player = self.gameui.katan.players[current_stage.player_id]
        if self.player.player_type == game.Player.Type.LOCAL:
            self._setLocalPlayerUi()

    def clearOptions(self):
        self.option_type = OptionType.NONE
        self.options = None
        self.option_ui = None
        self.current_stage = None
        self.player = None

    def getBotDecision(self) -> tuple[bool, list]:
        success, animations = self.bot_decisions[self.current_stage.player_id].decideAction(self.option_type, self.options, self.current_stage)
        if success:
            self.clearOptions()

        return success, animations

    def getLocalPlayerDecision(self, event) -> tuple[bool, list]:
        if self.option_ui:
            success, animations = self.option_ui.mouseDownEvent(event)
            if success:
                self.clearOptions()

            return success, animations
        else:
            print("Warning: 未预料到的getLocalPlayerDecision调用")
            return False, None

    def _setLocalPlayerUi(self):
        if self.option_type == OptionType.SLOT:
            self.option_ui = player_ui.SelectSlotButtons(self.current_stage.player_id, self.gameui, self.options, self.current_stage)
        elif self.option_type == OptionType.ROAD:
            self.option_ui = player_ui.SelectRoadButtons(self.current_stage.player_id, self.gameui, self.options, self.current_stage)
        elif self.option_type == OptionType.DICE:
            self.option_ui = player_ui.RollDiceButton(self.current_stage.player_id, self.gameui, self.current_stage)
        elif self.option_type == OptionType.TERRIAN:
            self.option_ui = player_ui.SelectTerrianButtons(self.current_stage.player_id, self.gameui, self.options, self.current_stage)
        elif self.option_type == OptionType.RESOURCE_CARD_IN_HAND:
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
        elif self.option_type == OptionType.PLAYER:
            self.option_ui = player_ui.SelectPlayerButton(self.current_stage.player_id, self.gameui, self.options, self.current_stage)
        elif self.option_type == OptionType.MAIN_STEP:
            self.gameui.score_boards[self.current_stage.player_id].activateDevCardPannel(False)
            self.option_ui = main_stage_player_ui.MainStageUi(self.current_stage.player_id, self.gameui, self.options, self.current_stage)
        elif self.option_type == OptionType.DEVELOPMENT_CARD_IN_HAND:
            player_id = self.current_stage.player_id
            self.gameui.score_boards[player_id].dev_card_pannel.selectDevCard("Select a development card to play", self.current_stage)
            self.gameui.score_boards[player_id].activateDevCardPannel()
            self.option_ui = self.gameui.score_boards[player_id].dev_card_pannel
        elif self.option_type == OptionType.RESOURCE:
            self.option_ui = player_ui.SelectResourceCard(self.current_stage.player_id, self.options[1:], self.gameui, self.current_stage, max_total=self.options[0])
        elif self.option_type == OptionType.TRADE_OFFER:
            if isinstance(self.current_stage, game_play_stage.PlayerTradeStage):
                self.option_ui = main_stage_player_ui.TradeOfferUi(self.current_stage.offer_player_id, self.current_stage.player_id, self.gameui, self.options, self.current_stage)
            elif isinstance(self.current_stage, game_play_stage.PlayerTradeAcceptStage):
                self.option_ui = main_stage_player_ui.TradeOfferUi(self.current_stage.selected_player_id, self.current_stage.player_id, self.gameui, self.options, self.current_stage, allow_counter_trade=False)
            else:
                raise RuntimeError("只有在PlayerTradeStage阶段有TradeOfferUi")
        else:
            raise RuntimeError(f"未实现的玩家选项界面：{self.option_type.name}")