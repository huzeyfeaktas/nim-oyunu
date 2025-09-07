import flet as ft
import random

class DotsAndBoxesGame:
    def __init__(self):
        self.grid_size = 3  # 3x3 grid
        self.lines = set()  # Çizgilerin koordinatları
        self.boxes = {}  # Kutuların sahipleri
        self.current_player = 1
        self.game_over = False
        self.winner = None

    def build_game(self, page):
        page.clean()
        page.title = "Nokta ve Kutular Oyunu"
        page.window_width = 1200
        page.window_height = 800
        page.window_resizable = False
        page.padding = 20
        page.theme_mode = "light"
        page.bgcolor = ft.Colors.WHITE

        # Başlık
        title = ft.Text("Nokta ve Kutular Oyunu", size=40, weight=ft.FontWeight.BOLD)
        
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
        board = ft.Column(spacing=20)
        
        # Noktaları ve çizgileri çiz
        for row in range(self.grid_size + 1):
            row_container = ft.Row(spacing=20)
            for col in range(self.grid_size + 1):
                # Nokta
                dot = self._create_dot(row, col)
                row_container.controls.append(dot)
                
                # Yatay çizgi
                if col < self.grid_size:
                    line = self._create_horizontal_line(row, col)
                    row_container.controls.append(line)
            
            board.controls.append(row_container)
            
            # Dikey çizgiler
            if row < self.grid_size:
                vertical_row = ft.Row(spacing=20)
                for col in range(self.grid_size + 1):
                    vertical_row.controls.append(ft.Container(width=20))
                    if col < self.grid_size:
                        line = self._create_vertical_line(row, col)
                        vertical_row.controls.append(line)
                board.controls.append(vertical_row)
        
        return board

    def _create_dot(self, row, col):
        return ft.Container(
            width=20,
            height=20,
            bgcolor="black",
            border_radius=10
        )

    def _create_horizontal_line(self, row, col):
        line_key = f"h_{row}_{col}"
        return ft.Container(
            width=100,
            height=4,
            bgcolor="blue" if line_key in self.lines else "gray",
            on_click=lambda e: self._handle_line_click(line_key)
        )

    def _create_vertical_line(self, row, col):
        line_key = f"v_{row}_{col}"
        return ft.Container(
            width=4,
            height=100,
            bgcolor="blue" if line_key in self.lines else "gray",
            on_click=lambda e: self._handle_line_click(line_key)
        )

    def _handle_line_click(self, line_key):
        if self.game_over or self.current_player != 1 or line_key in self.lines:
            return

        self.lines.add(line_key)
        completed_boxes = self._check_completed_boxes(line_key)
        
        if not completed_boxes:
            self.current_player = 2
            # Bilgisayar hamlesi
            self._make_ai_move()
        
        # Oyun bitti mi kontrol et
        if self._is_game_over():
            self._end_game()

    def _check_completed_boxes(self, line_key):
        completed_boxes = []
        line_type, row, col = line_key.split('_')
        row, col = int(row), int(col)
        
        if line_type == 'h':
            # Üst kutu
            if row > 0:
                box_key = f"{row-1}_{col}"
                if self._is_box_complete(box_key):
                    self.boxes[box_key] = self.current_player
                    completed_boxes.append(box_key)
            # Alt kutu
            if row < self.grid_size:
                box_key = f"{row}_{col}"
                if self._is_box_complete(box_key):
                    self.boxes[box_key] = self.current_player
                    completed_boxes.append(box_key)
        else:  # line_type == 'v'
            # Sol kutu
            if col > 0:
                box_key = f"{row}_{col-1}"
                if self._is_box_complete(box_key):
                    self.boxes[box_key] = self.current_player
                    completed_boxes.append(box_key)
            # Sağ kutu
            if col < self.grid_size:
                box_key = f"{row}_{col}"
                if self._is_box_complete(box_key):
                    self.boxes[box_key] = self.current_player
                    completed_boxes.append(box_key)
        
        return completed_boxes

    def _is_box_complete(self, box_key):
        row, col = map(int, box_key.split('_'))
        required_lines = [
            f"h_{row}_{col}",
            f"h_{row+1}_{col}",
            f"v_{row}_{col}",
            f"v_{row}_{col+1}"
        ]
        return all(line in self.lines for line in required_lines)

    def _make_ai_move(self):
        # Mevcut çizgileri kontrol et
        available_lines = []
        for row in range(self.grid_size + 1):
            for col in range(self.grid_size + 1):
                if col < self.grid_size:
                    h_line = f"h_{row}_{col}"
                    if h_line not in self.lines:
                        available_lines.append(h_line)
                if row < self.grid_size:
                    v_line = f"v_{row}_{col}"
                    if v_line not in self.lines:
                        available_lines.append(v_line)
        
        if available_lines:
            # Rastgele bir çizgi seç
            line_key = random.choice(available_lines)
            self.lines.add(line_key)
            completed_boxes = self._check_completed_boxes(line_key)
            
            if not completed_boxes:
                self.current_player = 1
            
            # Oyun bitti mi kontrol et
            if self._is_game_over():
                self._end_game()

    def _is_game_over(self):
        total_boxes = self.grid_size * self.grid_size
        return len(self.boxes) == total_boxes

    def _end_game(self):
        self.game_over = True
        player1_score = sum(1 for owner in self.boxes.values() if owner == 1)
        player2_score = sum(1 for owner in self.boxes.values() if owner == 2)
        
        if player1_score > player2_score:
            self.winner = 1
        elif player2_score > player1_score:
            self.winner = 2
        else:
            self.winner = 0  # Berabere

    def go_back(self, page):
        from main import main
        main(page) 