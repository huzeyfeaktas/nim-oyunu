import flet as ft
import random
import socket
import threading
import json
import time
from copy import deepcopy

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
single_player = None  # None: Mod seçilmedi, True: Tek oyunculu, False: Çok oyunculu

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
        if game_over or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1))):
            return

        selected_pile = next((p for s in self.selected_stones for p, _ in [s]), None)
        if selected_pile is None or selected_pile == pile_idx:
            stone = (pile_idx, stone_idx)
            if stone in self.selected_stones:
                self.selected_stones.remove(stone)
            elif len(self.selected_stones) < self.max_selectable:
                self.selected_stones.append(stone)
            else:
                page.add(ft.SnackBar(ft.Text(f"En fazla {self.max_selectable} taş seçebilirsiniz!"), open=True))
                player_score -= 5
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
        nim_sum = 0
        for pile in self.piles:
            nim_sum ^= pile
        total_stones_before = sum(self.piles)
        if nim_sum != 0:
            for i, pile in enumerate(self.piles):
                target = pile ^ nim_sum
                if target < pile:
                    stones_to_remove = min(pile - target, self.max_selectable)
                    self.piles[i] -= stones_to_remove
                    if total_stones_before == stones_to_remove:
                        game_over = True
                        winner = 2
                        opponent_score += 20
                    else:
                        opponent_score += 10
                    break
        else:
            non_empty = [(i, pile) for i, pile in enumerate(self.piles) if pile > 0]
            pile_idx, pile_size = random.choice(non_empty)
            stones_to_remove = random.randint(1, min(self.max_selectable, pile_size))
            self.piles[pile_idx] -= stones_to_remove
            if total_stones_before == stones_to_remove:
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
                    disabled=game_over or self.board[x][y] != "" or (single_player and current_player == 2) or (not single_player and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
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
        best_score = -float("inf")
        best_move = None
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == "":
                    self.board[i][j] = "O"
                    score = self.minimax(False)
                    self.board[i][j] = ""
                    if score > best_score:
                        best_score = score
                        best_move = (i, j)
        if best_move:
            self.board[best_move[0]][best_move[1]] = "O"
            if self.check_winner():
                game_over = True
                winner = 2
                opponent_score += 10
            elif all(self.board[i][j] != "" for i in range(3) for j in range(3)):
                game_over = True
            else:
                current_player = 1
            update_ui(page)

    def minimax(self, is_maximizing):
        if self.check_winner():
            return 1 if not is_maximizing else -1
        if all(self.board[i][j] != "" for i in range(3) for j in range(3)):
            return 0
        if is_maximizing:
            best_score = -float("inf")
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == "":
                        self.board[i][j] = "O"
                        score = self.minimax(False)
                        self.board[i][j] = ""
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = float("inf")
            for i in range(3):
                for j in range(3):
                    if self.board[i][j] == "":
                        self.board[i][j] = "X"
                        score = self.minimax(True)
                        self.board[i][j] = ""
                        best_score = min(score, best_score)
            return best_score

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
        for c in range(max(0, col - 3), min(4, col + 1)):
            if all(self.board[row][c + i] == player for i in range(4) if c + i < 7):
                return True
        for r in range(max(0, row - 3), min(3, row + 1)):
            if all(self.board[r + i][col] == player for i in range(4) if r + i < 6):
                return True
        for offset in range(-3, 1):
            if 0 <= row + offset <= 2 and 0 <= col + offset <= 3:
                if all(self.board[row + offset + i][col + offset + i] == player for i in range(4) if 0 <= row + offset + i < 6 and 0 <= col + offset + i < 7):
                    return True
        for offset in range(-3, 1):
            if 0 <= row + offset <= 2 and 3 <= col - offset <= 6:
                if all(self.board[row + offset + i][col - offset - i] == player for i in range(4) if 0 <= row + offset + i < 6 and 0 <= col - offset - i < 7):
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
    global client_socket
    if client_socket and not single_player:
        state = f"{current_game.__class__.__name__};{json.dumps(current_game.get_state())};{player_score};{opponent_score};{current_player};{int(game_over)};{winner or 0}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Durum gönderme hatası: {e}")

def receive_game_state(page):
    global current_game, player_score, opponent_score, current_player, game_over, winner
    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                game_name, game_state_str, ps, os, cp, go, w = data.split(";", 6)
                game_state = json.loads(game_state_str)
                if game_name == "NimGame":
                    current_game = NimGame()
                elif game_name == "TicTacToeGame":
                    current_game = TicTacToeGame()
                elif game_name == "ConnectFourGame":
                    current_game = ConnectFourGame()
                current_game.set_state(game_state)
                if is_server:
                    player_score, opponent_score = int(ps), int(os)
                else:
                    player_score, opponent_score = int(os), int(ps)
                current_player = int(cp)
                game_over = bool(int(go))
                winner = int(w) if w != "0" else None
                update_ui(page)
        except Exception as e:
            page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}"), open=True))
            break

def start_server(page):
    global server_socket, client_socket, is_server, game_started
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("0.0.0.0", 5555))
    server_socket.listen(1)
    ip = socket.gethostbyname(socket.gethostname())
    page.controls.clear()
    page.add(
        ft.Column([
            ft.Text("Sunucu Başlatıldı", size=30, weight=ft.FontWeight.BOLD),
            ft.Text(f"IP: {ip}", size=16),
            ft.Text("İstemci bekleniyor...", size=20, color="blue")
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()
    client_socket, addr = server_socket.accept()
    page.add(ft.SnackBar(ft.Text(f"İstemci bağlandı: {addr}"), open=True))
    game_started = True
    current_player = random.choice([1, 2])
    send_game_state()
    threading.Thread(target=receive_game_state, args=(page,), daemon=True).start()
    update_ui(page)

def start_client(ip, page):
    global client_socket, game_started
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((ip, 5555))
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
                ft.Text(f"Sıra: {'Siz' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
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
        if game_over:
            page.add(
                ft.Column([
                    ft.Text(f"Oyun Bitti! Kazanan: {'Siz' if winner == 1 else 'Rakip'}", size=30, color="green"),
                    ft.ElevatedButton("Yeniden Oyna", on_click=lambda e: restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()

def restart_game(page):
    global current_player, game_over, winner, player_score, opponent_score, game_started
    current_game.__init__()
    player_score = 0
    opponent_score = 0
    current_player = 1 if single_player else random.choice([1, 2])
    game_over = False
    winner = None
    game_started = True
    send_game_state()
    update_ui(page)

def game_selection_screen(page):
    def set_game(game_class):
        global current_game
        current_game = game_class()
        update_ui(page)  # Mod seçim ekranına geç

    page.add(ft.Text("Oyun Seçimi", size=40, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER))
    page.add(
        ft.Column([
            ft.ElevatedButton("Nim Oyunu", on_click=lambda e: set_game(NimGame), width=250, height=60, bgcolor="blue", color="white"),
            ft.ElevatedButton("Tic-Tac-Toe", on_click=lambda e: set_game(TicTacToeGame), width=250, height=60, bgcolor="green", color="white"),
            ft.ElevatedButton("Connect Four", on_click=lambda e: set_game(ConnectFourGame), width=250, height=60, bgcolor="orange", color="white"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def mode_selection_screen(page):
    def set_single_player(e):
        global single_player, game_started
        single_player = True
        game_started = True
        update_ui(page)

    def set_multi_player(e):
        global single_player
        single_player = False
        update_ui(page)

    page.controls.clear()  # Önceki ekranı temizle
    page.add(ft.Text("Mod Seçimi", size=40, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER))
    page.add(
        ft.Column([
            ft.ElevatedButton("Tek Oyunculu", on_click=set_single_player, width=250, height=60, bgcolor="purple", color="white"),
            ft.ElevatedButton("Çok Oyunculu", on_click=set_multi_player, width=250, height=60, bgcolor="red", color="white"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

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