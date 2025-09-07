import flet as ft
import random

class ConnectFourGame:
    def __init__(self):
        self.rows = 6
        self.cols = 7
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.current_player = 1
        self.game_over = False
        self.winner = None

    def build_game(self, page):
        page.clean()
        page.title = "Connect Four Oyunu"
        page.window_width = 1200
        page.window_height = 800
        page.window_resizable = False
        page.padding = 20
        page.theme_mode = "light"
        page.bgcolor = ft.Colors.WHITE

        # Başlık
        title = ft.Text("Connect Four Oyunu", size=40, weight=ft.FontWeight.BOLD)
        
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
        board = ft.Column(spacing=10)
        
        # Sütun başlıkları
        header_row = ft.Row(spacing=10)
        for col in range(self.cols):
            header_row.controls.append(
                ft.Container(
                    width=80,
                    content=ft.Text(str(col + 1), size=20),
                    alignment=ft.alignment.center
                )
            )
        board.controls.append(header_row)
        
        # Oyun tahtası
        for row in range(self.rows):
            row_container = ft.Row(spacing=10)
            for col in range(self.cols):
                cell = self._create_cell(row, col)
                row_container.controls.append(cell)
            board.controls.append(row_container)
        
        return board

    def _create_cell(self, row, col):
        return ft.Container(
            width=80,
            height=80,
            bgcolor="blue" if self.board[row][col] == 0 else "red" if self.board[row][col] == 1 else "yellow",
            border_radius=40,
            on_click=lambda e: self._handle_cell_click(col) if self.current_player == 1 else None
        )

    def _handle_cell_click(self, col):
        if self.game_over or self.current_player != 1:
            return

        # Sütunda boş yer var mı kontrol et
        for row in range(self.rows - 1, -1, -1):
            if self.board[row][col] == 0:
                self.board[row][col] = self.current_player
                break
        else:
            return  # Sütun dolu

        # Kazanan var mı kontrol et
        if self._check_winner():
            self.game_over = True
            self.winner = self.current_player
        else:
            self.current_player = 2
            # Bilgisayar hamlesi
            self._make_ai_move()

    def _make_ai_move(self):
        # Rastgele bir sütun seç
        available_cols = [col for col in range(self.cols) if self.board[0][col] == 0]
        if available_cols:
            col = random.choice(available_cols)
            # Taşı en alt boş yere yerleştir
            for row in range(self.rows - 1, -1, -1):
                if self.board[row][col] == 0:
                    self.board[row][col] = self.current_player
                    break
            
            # Kazanan var mı kontrol et
            if self._check_winner():
                self.game_over = True
                self.winner = self.current_player
            else:
                self.current_player = 1

    def _check_winner(self):
        # Yatay kontrol
        for row in range(self.rows):
            for col in range(self.cols - 3):
                if all(self.board[row][col + i] == self.current_player for i in range(4)):
                    return True
        
        # Dikey kontrol
        for row in range(self.rows - 3):
            for col in range(self.cols):
                if all(self.board[row + i][col] == self.current_player for i in range(4)):
                    return True
        
        # Çapraz kontrol (soldan sağa)
        for row in range(self.rows - 3):
            for col in range(self.cols - 3):
                if all(self.board[row + i][col + i] == self.current_player for i in range(4)):
                    return True
        
        # Çapraz kontrol (sağdan sola)
        for row in range(self.rows - 3):
            for col in range(3, self.cols):
                if all(self.board[row + i][col - i] == self.current_player for i in range(4)):
                    return True
        
        return False

    def go_back(self, page):
        from main import main
        main(page) 