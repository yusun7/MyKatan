import game_control
import game

players = [
    game.Player(0, game.Player.Type.LOCAL, game.Player.Color.BLUE, is_host=True),
    game.Player(1, game.Player.Type.LOCAL, game.Player.Color.ORANGE),
    game.Player(2, game.Player.Type.LOCAL, game.Player.Color.WHITE),
    game.Player(3, game.Player.Type.LOCAL, game.Player.Color.RED),
]
game_c = game_control.GameControl(players)
# game_c.katan.players[0].vp = 9
game_c.run()