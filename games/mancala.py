import flet as ft
import random

class MancalaGame:
    def __init__(self):
        self.board = [4] * 6 + [0] + [4] * 6 + [0]  # 6 kuyu + 1 hazine
        self.current_player = 1
        self.game_over = False
        self.winner = None

    def build_game(self, page):
        page.clean()
        page.title = "Mancala Oyunu"
        page.window_width = 1200
        page.window_height = 800
        page.window_resizable = False
        page.padding = 20
        page.theme_mode = "light"
        page.bgcolor = ft.Colors.WHITE

        # Başlık
        title = ft.Text("Mancala Oyunu", size=40, weight=ft.FontWeight.BOLD)
        
        # Sıra bilgisi
        turn_text = ft.Text(
            f"Sıra: {'Sizin' if self.current_player == 1 else 'Bilgisayar'} Turunda",
            size=24
        )
        
        # Oyun tahtası
        board = self._draw_board()
        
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
                    board,
                    menu_button
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=50
            )
        )
        page.update()

    def _draw_board(self):
        # Üst sıra (bilgisayarın kuyuları)
        top_row = ft.Row(
            controls=[
                self._create_pit(i, is_player=False)
                for i in range(7, 13)
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=20
        )
        
        # Alt sıra (oyuncunun kuyuları)
        bottom_row = ft.Row(
            controls=[
                self._create_pit(i, is_player=True)
                for i in range(6)
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=20
        )
        
        # Hazine kuyuları
        store_row = ft.Row(
            controls=[
                self._create_store(13, is_player=False),  # Bilgisayarın hazinesi
                ft.Container(width=300),  # Boşluk
                self._create_store(6, is_player=True)  # Oyuncunun hazinesi
            ],
            alignment=ft.MainAxisAlignment.CENTER
        )
        
        return ft.Column(
            controls=[top_row, store_row, bottom_row],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=30
        )

    def _create_pit(self, index, is_player):
        return ft.Container(
            width=80,
            height=80,
            bgcolor="brown",
            border_radius=40,
            content=ft.Text(
                str(self.board[index]),
                size=24,
                color="white"
            ),
            on_click=lambda e: self._handle_pit_click(index) if is_player and self.current_player == 1 else None
        )

    def _create_store(self, index, is_player):
        return ft.Container(
            width=100,
            height=160,
            bgcolor="brown",
            border_radius=10,
            content=ft.Text(
                str(self.board[index]),
                size=32,
                color="white"
            )
        )

    def _handle_pit_click(self, pit_index):
        if self.game_over or self.current_player != 1:
            return

        # Taşları dağıt
        stones = self.board[pit_index]
        self.board[pit_index] = 0
        current_index = pit_index
        
        while stones > 0:
            current_index = (current_index + 1) % 14
            if current_index != pit_index:  # Başlangıç kuyusunu atla
                self.board[current_index] += 1
                stones -= 1
        
        # Son taşın düştüğü kuyu boşsa ve karşı kuyuda taş varsa
        if self.board[current_index] == 1 and 0 <= current_index < 6:
            opposite_index = 12 - current_index
            if self.board[opposite_index] > 0:
                self.board[6] += self.board[current_index] + self.board[opposite_index]
                self.board[current_index] = 0
                self.board[opposite_index] = 0
        
        # Oyun bitti mi kontrol et
        if self._is_game_over():
            self._end_game()
        else:
            self.current_player = 2
            # Bilgisayar hamlesi
            self._make_ai_move()

    def _make_ai_move(self):
        # Rastgele bir kuyu seç
        valid_pits = [i for i in range(7, 13) if self.board[i] > 0]
        if valid_pits:
            pit_index = random.choice(valid_pits)
            stones = self.board[pit_index]
            self.board[pit_index] = 0
            current_index = pit_index
            
            while stones > 0:
                current_index = (current_index + 1) % 14
                if current_index != pit_index:  # Başlangıç kuyusunu atla
                    self.board[current_index] += 1
                    stones -= 1
            
            # Son taşın düştüğü kuyu boşsa ve karşı kuyuda taş varsa
            if self.board[current_index] == 1 and 7 <= current_index < 13:
                opposite_index = 12 - current_index
                if self.board[opposite_index] > 0:
                    self.board[13] += self.board[current_index] + self.board[opposite_index]
                    self.board[current_index] = 0
                    self.board[opposite_index] = 0
            
            # Oyun bitti mi kontrol et
            if self._is_game_over():
                self._end_game()
            else:
                self.current_player = 1

    def _is_game_over(self):
        # Oyuncunun tüm kuyuları boş mu?
        player_empty = all(self.board[i] == 0 for i in range(6))
        # Bilgisayarın tüm kuyuları boş mu?
        computer_empty = all(self.board[i] == 0 for i in range(7, 13))
        return player_empty or computer_empty

    def _end_game(self):
        self.game_over = True
        # Kalan taşları hazinelere ekle
        for i in range(6):
            self.board[6] += self.board[i]
            self.board[i] = 0
        for i in range(7, 13):
            self.board[13] += self.board[i]
            self.board[i] = 0
        # Kazananı belirle
        if self.board[6] > self.board[13]:
            self.winner = 1
        elif self.board[13] > self.board[6]:
            self.winner = 2
        else:
            self.winner = 0  # Berabere

    def go_back(self, page):
        from main import main
        main(page) 