import flet as ft
import random
import socket
import threading
import json
import time

# Genel durum değişkenleri
current_game = None
current_player = 1
game_over = False
winner = None
player_score = 0
opponent_score = 0
is_server = False
server_socket = None
client_socket = None
game_started = False
single_player = None
connection_link = ""

# Nim Oyunu
class NimGame:
    def __init__(self):
        self.piles = [3, 5, 7]
        self.selected_stones = []
        self.max_selectable = 3

    def draw(self, page):
        pile_controls = []
        for i, pile in enumerate(self.piles):
            pile_column = ft.Column(spacing=20, alignment=ft.MainAxisAlignment.CENTER)
            for j in range(pile):
                stone = ft.ElevatedButton(
                    "",
                    width=40,
                    height=40,
                    bgcolor="brown" if (i, j) not in self.selected_stones else "green",
                    style=ft.ButtonStyle(shape=ft.CircleBorder(), elevation=5, padding=0),
                    on_click=lambda e, pile_idx=i, stone_idx=j: self.select_stone(pile_idx, stone_idx, page),
                    disabled=game_over or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
                )
                pile_column.controls.append(stone)
            pile_controls.append(ft.Container(content=pile_column, alignment=ft.alignment.center, width=100, left=200 + i * 200))
        return pile_controls

    def select_stone(self, pile_idx, stone_idx, page):
        global player_score
        if len(self.selected_stones) >= self.max_selectable and (pile_idx, stone_idx) not in self.selected_stones:
            page.add(ft.SnackBar(ft.Text(f"En fazla {self.max_selectable} taş seçebilirsiniz!"), open=True))
            player_score -= 5
            return
        selected_pile = next((p for s in self.selected_stones for p, _ in [s]), None)
        if selected_pile is None or selected_pile == pile_idx:
            stone = (pile_idx, stone_idx)
            if stone in self.selected_stones:
                self.selected_stones.remove(stone)
            else:
                self.selected_stones.append(stone)
        else:
            page.add(ft.SnackBar(ft.Text("Sadece bir yığından taş seçebilirsiniz!"), open=True))
            player_score -= 5
        send_game_state()
        update_ui(page)

    def confirm(self, page):
        global current_player, game_over, winner, player_score, opponent_score
        if not self.selected_stones:
            page.add(ft.SnackBar(ft.Text("Taş seçmediniz!"), open=True))
            player_score -= 5
            update_ui(page)
            return
        total_stones_before = sum(self.piles)
        for pile_idx, _ in self.selected_stones:
            self.piles[pile_idx] -= 1
        self.selected_stones.clear()
        if total_stones_before == len(self.selected_stones):
            game_over = True
            winner = current_player
            player_score += 20
        else:
            player_score += 10
            current_player = 2 if current_player == 1 else 1
        send_game_state()
        update_ui(page)
        if single_player and current_player == 2 and not game_over:
            self.ai_move(page)

    def ai_move(self, page):
        global current_player, game_over, winner, opponent_score
        time.sleep(1)
        non_empty = [(i, pile) for i, pile in enumerate(self.piles) if pile > 0]
        if non_empty:
            pile_idx, pile_size = random.choice(non_empty)
            stones_to_remove = min(random.randint(1, self.max_selectable), pile_size)
            self.piles[pile_idx] -= stones_to_remove
            if sum(self.piles) == 0:
                game_over = True
                winner = 2
                opponent_score += 20
            else:
                opponent_score += 10
                current_player = 1
            update_ui(page)

    def get_state(self):
        return {"piles": self.piles, "selected_stones": self.selected_stones}

    def set_state(self, state):
        self.piles = state["piles"]
        self.selected_stones = state["selected_stones"]

# Tic-Tac-Toe Oyunu
class TicTacToeGame:
    def __init__(self):
        self.board = [["" for _ in range(3)] for _ in range(3)]

    def draw(self, page):
        board_controls = ft.Column(spacing=10)
        for i in range(3):
            row = ft.Row(spacing=10)
            for j in range(3):
                cell = ft.ElevatedButton(
                    self.board[i][j],
                    width=60,
                    height=60,
                    on_click=lambda e, x=i, y=j: self.make_move(x, y, page),
                    disabled=game_over or self.board[i][j] != "" or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
                )
                row.controls.append(cell)
            board_controls.controls.append(row)
        return [ft.Container(content=board_controls, alignment=ft.alignment.center)]

    def make_move(self, x, y, page):
        global current_player, game_over, winner, player_score, opponent_score
        if self.board[x][y] == "":
            self.board[x][y] = "X" if current_player == 1 else "O"
            if self.check_winner():
                game_over = True
                winner = current_player
                player_score += 10
            elif all(self.board[i][j] != "" for i in range(3) for j in range(3)):
                game_over = True
            else:
                current_player = 2 if current_player == 1 else 1
            send_game_state()
            update_ui(page)
            if single_player and current_player == 2 and not game_over:
                self.ai_move(page)

    def check_winner(self):
        for i in range(3):
            if self.board[i][0] == self.board[i][1] == self.board[i][2] != "":
                return True
            if self.board[0][i] == self.board[1][i] == self.board[2][i] != "":
                return True
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != "":
            return True
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != "":
            return True
        return False

    def ai_move(self, page):
        global current_player, game_over, winner, opponent_score
        time.sleep(1)
        empty_cells = [(i, j) for i in range(3) for j in range(3) if self.board[i][j] == ""]
        if empty_cells:
            x, y = random.choice(empty_cells)
            self.board[x][y] = "O"
            if self.check_winner():
                game_over = True
                winner = 2
                opponent_score += 10
            elif all(self.board[i][j] != "" for i in range(3) for j in range(3)):
                game_over = True
            else:
                current_player = 1
            update_ui(page)

    def get_state(self):
        return {"board": self.board}

    def set_state(self, state):
        self.board = state["board"]

# Connect Four Oyunu
class ConnectFourGame:
    def __init__(self):
        self.board = [["" for _ in range(7)] for _ in range(6)]

    def draw(self, page):
        board_controls = ft.Column(spacing=5)
        for i in range(6):
            row = ft.Row(spacing=5)
            for j in range(7):
                cell = ft.ElevatedButton(
                    "",
                    width=40,
                    height=40,
                    bgcolor="red" if self.board[i][j] == "R" else "yellow" if self.board[i][j] == "Y" else "grey",
                    on_click=lambda e, col=j: self.drop_piece(col, page),
                    disabled=game_over or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
                )
                row.controls.append(cell)
            board_controls.controls.append(row)
        return [ft.Container(content=board_controls, alignment=ft.alignment.center)]

    def drop_piece(self, col, page):
        global current_player, game_over, winner, player_score, opponent_score
        for row in range(5, -1, -1):
            if self.board[row][col] == "":
                self.board[row][col] = "R" if current_player == 1 else "Y"
                if self.check_winner(row, col):
                    game_over = True
                    winner = current_player
                    player_score += 20
                elif all(self.board[0][j] != "" for j in range(7)):
                    game_over = True
                else:
                    current_player = 2 if current_player == 1 else 1
                send_game_state()
                update_ui(page)
                if single_player and current_player == 2 and not game_over:
                    self.ai_move(page)
                break

    def check_winner(self, row, col):
        player = self.board[row][col]
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            for step in range(1, 4):
                r, c = row + dr * step, col + dc * step
                if 0 <= r < 6 and 0 <= c < 7 and self.board[r][c] == player:
                    count += 1
                else:
                    break
            for step in range(1, 4):
                r, c = row - dr * step, col - dc * step
                if 0 <= r < 6 and 0 <= c < 7 and self.board[r][c] == player:
                    count += 1
                else:
                    break
            if count >= 4:
                return True
        return False

    def ai_move(self, page):
        global current_player, game_over, winner, opponent_score
        time.sleep(1)
        valid_cols = [col for col in range(7) if self.board[0][col] == ""]
        if valid_cols:
            col = random.choice(valid_cols)
            for row in range(5, -1, -1):
                if self.board[row][col] == "":
                    self.board[row][col] = "Y"
                    if self.check_winner(row, col):
                        game_over = True
                        winner = 2
                        opponent_score += 20
                    elif all(self.board[0][j] != "" for j in range(7)):
                        game_over = True
                    else:
                        current_player = 1
                    update_ui(page)
                    break

    def get_state(self):
        return {"board": self.board}

    def set_state(self, state):
        self.board = state["board"]

# Oyun yönetimi
def send_game_state():
    if client_socket and not single_player:
        state = f"{current_game.__class__.__name__};{json.dumps(current_game.get_state())};{player_score};{opponent_score};{current_player};{int(game_over)};{winner or 0}"
        try:
            client_socket.send(state.encode())
        except:
            pass

def receive_game_state(page):
    global current_game, player_score, opponent_score, current_player, game_over, winner
    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                game_name, state_str, ps, os, cp, go, w = data.split(";", 6)
                state = json.loads(state_str)
                if game_name == "NimGame":
                    current_game = NimGame()
                elif game_name == "TicTacToeGame":
                    current_game = TicTacToeGame()
                elif game_name == "ConnectFourGame":
                    current_game = ConnectFourGame()
                current_game.set_state(state)
                player_score = int(ps) if is_server else int(os)
                opponent_score = int(os) if is_server else int(ps)
                current_player = int(cp)
                game_over = bool(int(go))
                winner = int(w) if w != "0" else None
                update_ui(page)
        except Exception as e:
            page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}"), open=True))
            break

def start_server(page):
    global server_socket, client_socket, is_server, game_started, connection_link
    is_server = True
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind(("0.0.0.0", 5555))
        server_socket.listen(1)
        ip = socket.gethostbyname(socket.gethostname())
        connection_link = f"nim://{ip}:5555"
        page.add(ft.SnackBar(ft.Text("Sunucu başlatıldı, istemci bekleniyor..."), open=True))
        update_ui(page)
        client_socket, addr = server_socket.accept()
        page.add(ft.SnackBar(ft.Text(f"İstemci bağlandı: {addr}"), open=True))
        game_started = True
        current_player = random.choice([1, 2])
        send_game_state()
        threading.Thread(target=receive_game_state, args=(page,), daemon=True).start()
        update_ui(page)
    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Sunucu başlatılamadı: {e}"), open=True))

def start_client(ip, page):
    global client_socket, game_started, connection_link
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((ip, 5555))
        connection_link = ""
        page.add(ft.SnackBar(ft.Text("Sunucuya bağlanıldı!"), open=True))
        game_started = True
        threading.Thread(target=receive_game_state, args=(page,), daemon=True).start()
        update_ui(page)
    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Bağlantı başarısız: {e}"), open=True))

def update_ui(page):
    page.controls.clear()
    if current_game is None:
        game_selection_screen(page)
    elif single_player is None:
        mode_selection_screen(page)
    elif not game_started and not single_player:
        multi_player_setup_screen(page)
    else:
        page.add(
            ft.Row([
                ft.Text(f"Sıra: {'Siz' if (single_player and current_player == 1) or (not single_player and ((is_server and current_player == 1) or (not is_server and current_player == 2))) else 'Rakip'}", size=20, color="blue"),
                ft.Text(f"Puanınız: {player_score}", size=20, color="red"),
                ft.Text(f"Rakip Puanı: {opponent_score}", size=20, color="red")
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        )
        page.add(ft.Stack(controls=current_game.draw(page), width=800, height=400))
        if hasattr(current_game, "confirm"):
            page.add(
                ft.ElevatedButton(
                    "Onayla",
                    on_click=lambda e: current_game.confirm(page),
                    bgcolor="black",
                    color="white",
                    disabled=game_over or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
                )
            )
        if connection_link and is_server:
            page.add(ft.Text(f"Link: {connection_link}", size=16))
        if game_over:
            winner_text = "Berabere" if winner is None else "Siz" if (single_player and winner == 1) or (not single_player and ((is_server and winner == 1) or (not is_server and winner == 2))) else "Rakip"
            page.add(
                ft.Column([
                    ft.Text(f"Oyun Bitti! Kazanan: {winner_text}", size=30, color="green"),
                    ft.ElevatedButton("Yeniden Oyna", on_click=lambda e: restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()

def restart_game(page):
    global current_player, game_over, winner, player_score, opponent_score
    current_game.__init__()
    player_score = 0
    opponent_score = 0
    current_player = 1 if single_player else random.choice([1, 2])
    game_over = False
    winner = None
    send_game_state()
    update_ui(page)

def game_selection_screen(page):
    page.add(ft.Text("Oyun Seçimi", size=40, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER))
    page.add(
        ft.Column([
            ft.ElevatedButton("Nim Oyunu", on_click=lambda e: set_game(NimGame, page), width=250, height=60, bgcolor="blue", color="white"),
            ft.ElevatedButton("Tic-Tac-Toe", on_click=lambda e: set_game(TicTacToeGame, page), width=250, height=60, bgcolor="green", color="white"),
            ft.ElevatedButton("Connect Four", on_click=lambda e: set_game(ConnectFourGame, page), width=250, height=60, bgcolor="orange", color="white"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def set_game(game_class, page):
    global current_game
    current_game = game_class()
    update_ui(page)

def mode_selection_screen(page):
    page.controls.clear()
    page.add(ft.Text("Mod Seçimi", size=40, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER))
    page.add(
        ft.Column([
            ft.ElevatedButton("Tek Oyunculu", on_click=lambda e: set_mode(True, page), width=250, height=60, bgcolor="purple", color="white"),
            ft.ElevatedButton("Çok Oyunculu", on_click=lambda e: set_mode(False, page), width=250, height=60, bgcolor="red", color="white"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def set_mode(is_single, page):
    global single_player, game_started
    single_player = is_single
    game_started = True if is_single else False
    update_ui(page)

def multi_player_setup_screen(page):
    page.add(ft.Text("Çok Oyunculu Ayar", size=40, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER))
    page.add(
        ft.Column([
            ft.ElevatedButton("Sunucu Ol", on_click=lambda e: start_server(page), width=250, height=60, bgcolor="purple", color="white"),
            ft.TextField(label="IP Gir (ör: 192.168.1.100)", on_submit=lambda e: start_client(e.control.value, page)),
            ft.ElevatedButton("Bağlan", on_click=lambda e: start_client(page.controls[-2].value, page), width=250, height=60, bgcolor="red", color="white")
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def main(page: ft.Page):
    page.title = "Zeka Oyunları"
    page.bgcolor = "white"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    update_ui(page)

ft.app(target=main)