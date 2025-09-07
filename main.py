import flet as ft
from games.nim import NimGame
from games.mancala import MancalaGame
from games.dots_and_boxes import DotsAndBoxesGame
from games.connect_four import ConnectFourGame
from games.battleship import BattleshipGame

def main(page):
    page.title = "Oyun Merkezi"
    page.window_width = 1200
    page.window_height = 800
    page.window_resizable = False
    page.padding = 20
    page.theme_mode = "light"
    page.bgcolor = ft.Colors.WHITE

    # Başlık
    title = ft.Text("Oyun Merkezi", size=40, weight=ft.FontWeight.BOLD)
    
    # Oyun listesi
    games = [
        ("Nim Oyunu", NimGame),
        ("Mancala Oyunu", MancalaGame),
        ("Nokta ve Kutular Oyunu", DotsAndBoxesGame),
        ("Connect Four Oyunu", ConnectFourGame),
        ("Battleship Oyunu", BattleshipGame)
    ]
    
    # Oyun butonları
    game_buttons = []
    for game_name, game_class in games:
        button = ft.ElevatedButton(
            game_name,
            on_click=lambda e, game=game_class: switch_game(e, game)
        )
        game_buttons.append(button)
    
    # Ana düzen
    page.add(
        ft.Column(
            controls=[
                title,
                *game_buttons
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20
        )
    )
    page.update()

def switch_game(e, game_class):
    game = game_class()
    game.build_game(e.page)

if __name__ == "__main__":
    ft.app(target=main) 