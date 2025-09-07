import flet as ft
import random

class NimGame:
    def __init__(self):
        self.piles = [3, 4, 5]  # Başlangıçta 3, 4 ve 5 taşlı yığınlar
        self.current_player = 1
        self.game_over = False
        self.winner = None

    def build_game(self, page):
        page.clean()
        page.title = "Nim Oyunu"
        page.window_width = 1200
        page.window_height = 800
        page.window_resizable = False
        page.padding = 20
        page.theme_mode = "light"
        page.bgcolor = ft.Colors.WHITE

        # Başlık
        title = ft.Text("Nim Oyunu", size=40, weight=ft.FontWeight.BOLD)
        
        # Sıra bilgisi
        turn_text = ft.Text(
            f"Sıra: {'Sizin' if self.current_player == 1 else 'Bilgisayar'} Turunda",
            size=24
        )
        
        # Taş yığınları
        piles_row = ft.Row(
            controls=[self._create_pile(i, pile) for i, pile in enumerate(self.piles)],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=50
        )
        
        # Ana menü butonu
        menu_button = ft.ElevatedButton(
            "Ana Menüye Dön",
            on_click=lambda e: self.go_back(page)
        )
        
        # Ana düzen
        page.add(
            ft.Column(
                controls=[
                    title,
                    turn_text,
                    piles_row,
                    menu_button
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=50
            )
        )
        page.update()

    def _create_pile(self, pile_index, stone_count):
        return ft.Column(
            controls=[
                ft.Text(f"Yığın {pile_index + 1}", size=20),
                ft.Row(
                    controls=[
                        ft.Container(
                            width=40,
                            height=40,
                            bgcolor="red",
                            border_radius=20,
                            on_click=lambda e, i=i: self._handle_stone_click(pile_index, i)
                        )
                        for i in range(stone_count)
                    ],
                    spacing=5
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )

    def _handle_stone_click(self, pile_index, stone_index):
        if self.game_over or self.current_player != 1:
            return

        # Taşı kaldır
        self.piles[pile_index] -= 1
        
        # Oyun bitti mi kontrol et
        if all(pile == 0 for pile in self.piles):
            self.game_over = True
            self.winner = self.current_player
        else:
            self.current_player = 2
            # Bilgisayar hamlesi
            self._make_ai_move()

    def _make_ai_move(self):
        # Rastgele bir yığın seç
        available_piles = [i for i, pile in enumerate(self.piles) if pile > 0]
        if available_piles:
            pile_index = random.choice(available_piles)
            self.piles[pile_index] -= 1
            
            # Oyun bitti mi kontrol et
            if all(pile == 0 for pile in self.piles):
                self.game_over = True
                self.winner = self.current_player
            else:
                self.current_player = 1

    def go_back(self, page):
        from main import main
        main(page) 