from enum import Enum
from typing import Self
import animation
import game_ui.ui as ui

class OptionType(Enum):
    NONE = 0
    ROAD = 1
    SLOT = 2
    DICE = 3
    RESOURCE_CARD_IN_HAND = 4
    DEVELOPMENT_CARD_IN_HAND = 5
    TERRIAN = 6
    PLAYER = 7
    MAIN_STEP = 8
    RESOURCE = 9 # options格式：[resource数量, resource1, resource2, ...]
    TRADE_OFFER = 10

# TODO stage应该返回Option而不是OptionType加list的组合
class Option:
    def __init__(self, type: OptionType, options: list, multi_choice = False):
        self.type = type
        self.options = options
        self.multi_choice = multi_choice

# Stage是用来实现游戏的每个步骤的母类，用法是options提供这个步骤的选项, 然后用choice提交玩家的选择。
# 反复这个步骤直到options返回OptionType.NONE，然后用nextStage进入下一个步骤(或返回上个步骤)
class Stage:
    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Self):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage

    def options(self) -> tuple[OptionType, list]:
        raise NotImplementedError("子类必须实现options")

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        raise NotImplementedError("子类必须实现choose")

    def nextStage(self) -> Self:
        raise NotImplementedError("子类必须实现nextStage")



        
        
