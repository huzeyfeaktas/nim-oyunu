import flet as ft
import random

class BattleshipGame:
    def __init__(self):
        self.board_size = 10
        self.player_board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.computer_board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.player_shots = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.computer_shots = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.current_player = 1
        self.game_over = False
        self.winner = None
        
        # Gemileri yerleştir
        self._place_ships(self.player_board)
        self._place_ships(self.computer_board)

    def build_game(self, page):
        page.clean()
        page.title = "Battleship Oyunu"
        page.window_width = 1200
        page.window_height = 800
        page.window_resizable = False
        page.padding = 20
        page.theme_mode = "light"
        page.bgcolor = ft.Colors.WHITE

        # Başlık
        title = ft.Text("Battleship Oyunu", size=40, weight=ft.FontWeight.BOLD)
        
        # Sıra bilgisi
        turn_text = ft.Text(
            f"Sıra: {'Sizin' if self.current_player == 1 else 'Bilgisayar'} Turunda",
            size=24
        )
        
        # Oyun tahtaları
        boards = self._draw_boards()
        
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
                    boards,
                    menu_button
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=50
            )
        )
        page.update()

    def _draw_boards(self):
        boards_row = ft.Row(
            controls=[
                self._draw_board(self.player_board, self.computer_shots, "Sizin Tahtanız"),
                ft.Container(width=100),  # Boşluk
                self._draw_board(self.computer_board, self.player_shots, "Bilgisayarın Tahtası")
            ],
            alignment=ft.MainAxisAlignment.CENTER
        )
        return boards_row

    def _draw_board(self, board, shots, title):
        board_container = ft.Column(
            controls=[
                ft.Text(title, size=24, weight=ft.FontWeight.BOLD),
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                self._create_cell(row, col, board, shots)
                                for col in range(self.board_size)
                            ],
                            spacing=2
                        )
                        for row in range(self.board_size)
                    ],
                    spacing=2
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
        return board_container

    def _create_cell(self, row, col, board, shots):
        cell_value = board[row][col]
        shot = shots[row][col]
        
        if shot:
            bgcolor = "red" if cell_value > 0 else "blue"
        else:
            bgcolor = "white"
        
        return ft.Container(
            width=40,
            height=40,
            bgcolor=bgcolor,
            border=ft.border.all(1, "black"),
            on_click=lambda e: self._handle_shot(row, col) if self.current_player == 1 and not shot else None
        )

    def _handle_shot(self, row, col):
        if self.game_over or self.current_player != 1 or self.player_shots[row][col]:
            return

        self.player_shots[row][col] = True
        
        # Kazanan var mı kontrol et
        if self._check_winner(self.computer_board, self.player_shots):
            self.game_over = True
            self.winner = 1
        else:
            self.current_player = 2
            # Bilgisayar hamlesi
            self._make_ai_move()

    def _make_ai_move(self):
        # Rastgele bir hücre seç
        available_cells = [(row, col) for row in range(self.board_size) for col in range(self.board_size)
                          if not self.computer_shots[row][col]]
        
        if available_cells:
            row, col = random.choice(available_cells)
            self.computer_shots[row][col] = True
            
            # Kazanan var mı kontrol et
            if self._check_winner(self.player_board, self.computer_shots):
                self.game_over = True
                self.winner = 2
            else:
                self.current_player = 1

    def _place_ships(self, board):
        # Gemi boyutları
        ships = [5, 4, 3, 3, 2]
        
        for ship_size in ships:
            while True:
                # Rastgele yön seç (0: yatay, 1: dikey)
                direction = random.randint(0, 1)
                
                if direction == 0:  # Yatay
                    row = random.randint(0, self.board_size - 1)
                    col = random.randint(0, self.board_size - ship_size)
                    
                    # Gemi yerleştirilebilir mi kontrol et
                    if all(board[row][col + i] == 0 for i in range(ship_size)):
                        for i in range(ship_size):
                            board[row][col + i] = ship_size
                        break
                else:  # Dikey
                    row = random.randint(0, self.board_size - ship_size)
                    col = random.randint(0, self.board_size - 1)
                    
                    # Gemi yerleştirilebilir mi kontrol et
                    if all(board[row + i][col] == 0 for i in range(ship_size)):
                        for i in range(ship_size):
                            board[row + i][col] = ship_size
                        break

    def _check_winner(self, board, shots):
        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] > 0 and not shots[row][col]:
                    return False
        return True

    def go_back(self, page):
        from main import main
        main(page) 