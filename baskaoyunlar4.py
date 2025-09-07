import flet as ft
import sys
import time
import random
import socket
import threading
import json

# --- Sabitler ve Ortak Değişkenler ---
GAME_PORTS = {
    "Nim": 5555,
    "Mancala": 5556,
    "Dots and Boxes": 5557,
    "Connect Four": 5558,
    "Battleship": 5559,
}

selected_game = None
mode = None
is_server = False
connection_link = ""
game_started = False
current_player = 1
player_score = 0
opponent_score = 0

server_socket = None
client_socket = None

# --- Renkler (Tema) ---
PRIMARY_COLOR = "blue"
SECONDARY_COLOR = "green"
BUTTON_HOVER_COLOR = "blue700"
TEXT_COLOR = "black"

# --- Nim Oyunu Değişkenleri ---
nim_piles = [3, 5, 7]
nim_selected_stones = []
nim_selected_pile = None
NIM_MAX_SELECTABLE_STONES = 3
nim_game_over = False
nim_winner = None
nim_ai_difficulty = "Orta"  # Varsayılan zorluk

# --- Mancala Oyunu Değişkenleri ---
MANCALA_INITIAL_STONES = 4
mancala_board = [MANCALA_INITIAL_STONES] * 6 + [0] + [MANCALA_INITIAL_STONES] * 6 + [0]
mancala_game_over = False
mancala_winner = None
mancala_ai_difficulty = "Orta"

# --- Dots and Boxes Değişkenleri ---
DOTS_ROWS = 5
DOTS_COLS = 5
dots_board = {}
dots_boxes = {}
dots_game_over = False
dots_winner = None
dots_ai_difficulty = "Orta"

# --- Connect Four Değişkenleri ---
CONNECT_FOUR_ROWS = 6
CONNECT_FOUR_COLS = 7
connect_four_board = [[0] * CONNECT_FOUR_COLS for _ in range(CONNECT_FOUR_ROWS)]
connect_four_game_over = False
connect_four_winner = None
connect_four_ai_difficulty = "Orta"

# --- Battleship Değişkenleri ---
BATTLESHIP_ROWS = 10
BATTLESHIP_COLS = 10
BATTLESHIP_SHIPS = [5, 4, 3, 3, 2]
battleship_player_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)]
battleship_opponent_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)]
battleship_game_over = False
battleship_winner = None
battleship_placing_ships = True
battleship_current_ship = 0
battleship_ship_orientation = "H"
battleship_ai_difficulty = "Orta"
battleship_ai_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_COLS)] #Yapay zeka için tahta


# --- Yardımcı Fonksiyonlar ---

def create_styled_button(text, on_click, color=PRIMARY_COLOR, width=250, height=60):
    """Stilize edilmiş bir buton oluşturur."""
    return ft.ElevatedButton(
        text,
        width=width,
        height=height,
        bgcolor=color,
        color="white",
        on_click=on_click,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=15),
            elevation=5,
            animation_duration=300,
            padding=20,
            bgcolor={"hovered": BUTTON_HOVER_COLOR, "": color},
        ),
    )

# --- Geri Butonu Fonksiyonu ---
def go_back(page):
    """Önceki ekrana geri dönmeyi sağlar."""
    if page.route == "/game_selection": #zaten ana menüdeysek geri dönmesin
      return
    if page.route.startswith("/mode_selection"):
        game_selection_screen(page)
    elif page.route.startswith("/game"):  # Oyun içindeyken
        if mode == "multiplayer": #çok oyunculu modda direkt ana menüye dönsün
            #Burada bağlantıları da koparmak gerek
            disconnect()
            game_selection_screen(page)
        else: #tek oyunculu modda mod seçimine geri dönsün
            mode_selection_screen(selected_game, page)


# --- Bağlantı Koparma Fonksiyonu ---
def disconnect():
    global client_socket, server_socket, game_started, is_server
    try:
        if client_socket:
            client_socket.close()
        if server_socket:
            server_socket.close()
    except Exception as e:
        print(f"Bağlantı koparma hatası: {e}")
    finally:
        client_socket = None
        server_socket = None
        game_started = False
        is_server = False


# --- Nim Oyunu Fonksiyonları ---

def nim_draw_piles(page):
    pile_controls = []
    for i, pile in enumerate(nim_piles):
        pile_column = ft.Column(spacing=20, alignment=ft.MainAxisAlignment.CENTER)
        for j in range(pile):
            stone = ft.ElevatedButton(
                "",
                width=40,
                height=40,
                bgcolor="brown" if (i, j) not in nim_selected_stones else SECONDARY_COLOR,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    elevation=5,
                    animation_duration=300,
                    padding=0,
                    bgcolor={"hovered": "brown700" if (i, j) not in nim_selected_stones else "green700", "": "brown" if (i, j) not in nim_selected_stones else SECONDARY_COLOR}

                ),
                on_click=lambda e, pile_idx=i, stone_idx=j: nim_select_stone(pile_idx, stone_idx, page),
                disabled=not game_started or nim_game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
            )
            pile_column.controls.append(stone)
        pile_controls.append(ft.Container(
            content=pile_column,
            alignment=ft.alignment.center,
            width=100,
            left=200 + i * 200
        ))
    return pile_controls

def nim_select_stone(pile_idx, stone_idx, page):
    global nim_selected_pile, nim_selected_stones, player_score
    if not game_started or nim_game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))):
            return

    if nim_selected_pile is None:
        nim_selected_pile = pile_idx

    if pile_idx != nim_selected_pile:
        page.show_snack_bar(ft.SnackBar(ft.Text("Sadece bir yığından taş seçebilirsiniz!", color=TEXT_COLOR), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
                player_score -= 5
        nim_update_ui(page)
        return

    stone = (pile_idx, stone_idx)
    if stone in nim_selected_stones:
        nim_selected_stones.remove(stone)
    elif len(nim_selected_stones) < NIM_MAX_SELECTABLE_STONES:
        nim_selected_stones.append(stone)
    else:
        page.show_snack_bar(ft.SnackBar(ft.Text(f"En fazla {NIM_MAX_SELECTABLE_STONES} taş seçebilirsiniz!", color=TEXT_COLOR), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
                player_score -= 5
    if not nim_selected_stones:
      nim_selected_pile = None

    if mode == "multiplayer" and client_socket:
        nim_send_game_state()
    nim_update_ui(page)



def nim_confirm_selection(page):
    global current_player, nim_game_over, nim_winner, nim_selected_stones, nim_selected_pile, player_score, opponent_score

    if not nim_selected_stones:
        page.show_snack_bar(ft.SnackBar(ft.Text("Taş seçmediniz!", color=TEXT_COLOR), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score -= 5
        nim_update_ui(page)
        return

    total_stones_before_move = sum(nim_piles)
    for pile_index, _ in nim_selected_stones:
        nim_piles[pile_index] -= 1

    is_final_move = total_stones_before_move == len(nim_selected_stones)

    if is_final_move:
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
          player_score += 20
        else:
          opponent_score += 20
        nim_game_over = True
        nim_winner = current_player
    else:
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
          player_score += 10
        else:
          opponent_score += 10

    nim_selected_stones.clear()
    nim_selected_pile = None
    current_player = 2 if current_player == 1 else 1
    if mode == "multiplayer" and client_socket:
        nim_send_game_state()
    nim_update_ui(page)


def nim_ai_move(page):
    global current_player, nim_game_over, nim_winner, nim_piles, opponent_score

    time.sleep(1)
    nim_sum = 0
    for pile in nim_piles:
        nim_sum ^= pile

    total_stones_before_move = sum(nim_piles)
    best_move = None

    if nim_ai_difficulty == "Kolay":
        # Rastgele hamle yap
        non_empty_piles = [(i, pile) for i, pile in enumerate(nim_piles) if pile > 0]
        if non_empty_piles:
            pile_index, pile_size = random.choice(non_empty_piles)
            stones_to_remove = random.randint(1, min(NIM_MAX_SELECTABLE_STONES, pile_size))
            nim_piles[pile_index] -= stones_to_remove
            if total_stones_before_move == stones_to_remove:
              opponent_score += 20
              nim_game_over = True
              nim_winner = 2
            else:
              opponent_score+= 10

    elif nim_ai_difficulty == "Orta":
        # Nim toplamı 0 değilse, Nim toplamını 0 yapmaya çalış
        if nim_sum != 0:
            for i, pile in enumerate(nim_piles):
                target_pile = pile ^ nim_sum
                if target_pile < pile:
                    stones_to_remove = min(pile - target_pile, NIM_MAX_SELECTABLE_STONES)
                    nim_piles[i] -= stones_to_remove
                    if total_stones_before_move == stones_to_remove:
                        opponent_score += 20
                        nim_game_over = True
                        nim_winner = 2
                    else:
                      opponent_score += 10
                    break
        else: # Nim toplamı 0 ise, rastgele bir hamle yap, ama mümkünse tek taş bırakmamaya çalış
          non_empty_piles = [(i, pile) for i, pile in enumerate(nim_piles) if pile > 0]
          if non_empty_piles:
            pile_index, pile_size = random.choice(non_empty_piles)
            stones_to_remove = random.randint(1, min(NIM_MAX_SELECTABLE_STONES, pile_size))
            if pile_size - stones_to_remove != 1 or pile_size <= 1 : #Eğer 1 kalmıyorsa ya da zaten 1 ise
                nim_piles[pile_index] -= stones_to_remove
                if total_stones_before_move == stones_to_remove:
                    opponent_score += 20
                    nim_game_over = True
                    nim_winner = 2
                else:
                    opponent_score += 10
            else:
              nim_piles[pile_index] -= 1
              opponent_score += 10


    elif nim_ai_difficulty == "Zor":
        # Minimax algoritması (basit versiyon)
        def minimax(piles, depth, maximizing_player):
            nim_sum = 0
            for pile in piles:
                nim_sum ^= pile

            if nim_sum == 0:  # Kaybeden pozisyon
                return -1 if maximizing_player else 1
            if all(pile <= 1 for pile in piles): #Oyun bitmek üzereyse
                return 1 if maximizing_player else -1

            if depth == 0:  # Derinlik sınırı
                return 0  # Nötr

            if maximizing_player:
                best_score = -float('inf')
                for i, pile in enumerate(piles):
                    for j in range(1, min(NIM_MAX_SELECTABLE_STONES, pile) + 1):
                        new_piles = piles[:]
                        new_piles[i] -= j
                        score = minimax(new_piles, depth - 1, False)
                        best_score = max(best_score, score)
                return best_score
            else:
                best_score = float('inf')
                for i, pile in enumerate(piles):
                    for j in range(1, min(NIM_MAX_SELECTABLE_STONES, pile) + 1):
                        new_piles = piles[:]
                        new_piles[i] -= j
                        score = minimax(new_piles, depth - 1, True)
                        best_score = min(best_score, score)
                return best_score

        best_score = -float('inf')
        for i, pile in enumerate(nim_piles):
            for j in range(1, min(NIM_MAX_SELECTABLE_STONES, pile) + 1):
                new_piles = nim_piles[:]
                new_piles[i] -= j
                score = minimax(new_piles, 2, False)  # Derinliği ayarla
                if score > best_score:
                    best_score = score
                    best_move = (i, j)
        if best_move:
          nim_piles[best_move[0]] -= best_move[1]
          if total_stones_before_move == best_move[1]:
            opponent_score += 20
            nim_game_over = True
            nim_winner = 2
          else:
            opponent_score += 10

    current_player = 1
    nim_update_ui(page)



def nim_send_game_state():
    global client_socket
    if client_socket:
        state = f"{nim_piles[0]};{nim_piles[1]};{nim_piles[2]};{player_score};{opponent_score};{current_player};{int(nim_game_over)};{nim_winner or 0};{json.dumps(nim_selected_stones)};{int(game_started)}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Nim durumu gönderme hatası: {e}")

def nim_receive_game_state(page):
    global nim_piles, player_score, opponent_score, current_player, nim_game_over, nim_winner, nim_selected_stones, game_started

    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                p1, p2, p3, ps, os, cp, go, w, sel, gs = data.split(";", 9)
                nim_piles = [int(p1), int(p2), int(p3)]
                if is_server:
                    player_score, opponent_score = int(ps), int(os)
                else:
                    player_score, opponent_score = int(os), int(ps)
                current_player = int(cp)
                nim_game_over = bool(int(go))
                nim_winner = int(w) if w != "0" else None
                nim_selected_stones = json.loads(sel)
                game_started = bool(int(gs))
                nim_update_ui(page)

        except Exception as e:
            if client_socket:
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
            print(f"Nim veri alma hatası: {e}")
            break


def nim_update_ui(page):
    page.controls.clear()

    # Geri butonu (her zaman görünür)
    page.add(create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40))

    if mode == "multiplayer" and not game_started and is_server:
      #Bekleme ekranı
      page.add(
          ft.Column([
              ft.Text("Nim - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
              ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
              ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
              ft.ProgressRing(color=PRIMARY_COLOR)
          ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
      )

    else:

        page.add(
            ft.Row([
                ft.Text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
                ft.Text(f"Oyuncu Puanı: {player_score}", size=20, color="red"),
                ft.Text(f"Rakip Puanı: {opponent_score}", size=20, color="red")
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        )
        page.add(
            ft.Stack(
                controls=nim_draw_piles(page),
                width=800,
                height=400
            )
        )
        page.add(

            ft.Container(
                content=  ft.ElevatedButton(
                "Onayla",
                on_click=lambda e: nim_confirm_selection(page),
                bgcolor="black",
                color="white",
                disabled=not game_started or nim_game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),

                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=10),
                    elevation=5,
                    animation_duration=300,
                    padding=20
                   )
                ),
                alignment=ft.alignment.center
            )
        )

        if nim_game_over:
            page.add(
                ft.Column([
                    ft.Text(f"Oyun Bitti! Kazanan: {'Oyuncu' if nim_winner == 1 else 'Rakip'}", size=30, color="green"),
                    ft.Text(f"Son Puan: {player_score} - {opponent_score}", size=20, color="blue"),
                    create_styled_button("Yeniden Oyna", lambda e: nim_restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )

    page.update()
    if mode == "single" and current_player == 2 and not nim_game_over:
        threading.Thread(target=nim_ai_move, args=(page,), daemon=True).start()

def nim_restart_game(page, test_mode = False):
    global nim_piles, player_score, opponent_score, current_player, nim_game_over, nim_winner, nim_selected_stones, game_started, nim_ai_difficulty
    if not test_mode: #normal modda normal başlangıç
        nim_piles = [3, 5, 7]
    else: #Test modunda kolay başlangıç
        nim_piles = [1,2,3] #Örnek bir test başlangıcı
    player_score = 0
    opponent_score = 0
    current_player = 1 #Test modunda da oyuncu başlasın
    nim_game_over = False
    nim_winner = None
    nim_selected_stones = []
    nim_ai_difficulty = "Orta"  # Test modunda zorluk başlangıçta orta olsun
    game_started = True # Test modunda da True olmalı
    if mode == "multiplayer" and client_socket:
        nim_send_game_state()
    #Test modunda update_ui'yi çağırma, determine_difficulty hallediyor.


# --- Mancala Oyunu Fonksiyonları ---

def mancala_draw_board(page):
    # Oyuncu 2'nin kuyuları (üst sıra)
    player2_pits = ft.Row(
        controls=[
            ft.ElevatedButton(
                str(mancala_board[12 - i]),
                width=50,
                height=50,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    bgcolor={"hovered": "yellow700", "": "yellow"},
                ),
                on_click=lambda e, pit_index=12 - i: mancala_make_move(pit_index, page),
                disabled=not game_started or mancala_game_over or current_player == 1 or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player==1))),
            ) for i in range(6)
        ],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # Oyuncu 1'in hazinesi (sol) ve Oyuncu 2'nin hazinesi (sağ)
    player1_store = ft.Container(
        content=ft.Text(str(mancala_board[6]), size=24),
        width=70,
        height=120,
        alignment=ft.alignment.center,
        bgcolor="lightblue",
    )
    player2_store = ft.Container(
        content=ft.Text(str(mancala_board[13]), size=24),
        width=70,
        height=120,
        alignment=ft.alignment.center,
        bgcolor="lightgreen",
    )

    # Oyuncu 1'in kuyuları (alt sıra)
    player1_pits = ft.Row(
        controls=[
            ft.ElevatedButton(
                str(mancala_board[i]),
                width=50,
                height=50,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    bgcolor={"hovered": "yellow700", "": "yellow"},
                ),
                on_click=lambda e, pit_index=i: mancala_make_move(pit_index, page),
                disabled=not game_started or mancala_game_over or current_player == 2 or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),
            ) for i in range(6)
        ],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # Tüm tahtayı bir araya getir
    board_ui = ft.Row(
        controls=[
            player1_store,
            ft.Column(
                controls=[player2_pits, player1_pits],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            player2_store,
        ],
        alignment=ft.MainAxisAlignment.CENTER,
    )
    return board_ui



def mancala_make_move(pit_index, page):
    global mancala_board, current_player, mancala_game_over, mancala_winner, player_score, opponent_score

    if not game_started or mancala_game_over:
        return

    if (current_player == 1 and pit_index > 5) or (current_player == 2 and (pit_index < 7 or pit_index > 12)):
        return  # Yanlış oyuncunun kuyusuna tıklanırsa

    stones = mancala_board[pit_index]
    if stones == 0:
        return  # Boş kuyuya tıklanırsa

    mancala_board[pit_index] = 0
    current_pit = pit_index

    while stones > 0:
        current_pit = (current_pit + 1) % 14
        # Rakibin hazinesini atla
        if current_player == 1 and current_pit == 13:
            continue
        if current_player == 2 and current_pit == 6:
            continue

        mancala_board[current_pit] += 1
        stones -= 1

    # Son taşın düştüğü yer
    last_pit = current_pit

    # Kural 1: Son taş kendi hazinene düşerse, bir tur daha oyna
    if current_player == 1 and last_pit == 6:
        mancala_update_ui(page)
        if mode == "multiplayer" and client_socket:
            mancala_send_game_state()
        return  # Sıra değişmez

    if current_player == 2 and last_pit == 13:
        mancala_update_ui(page)
        if mode == "multiplayer" and client_socket:
            mancala_send_game_state()
        return  # Sıra değişmez
    # Kural 2: Son taş kendi boş kuyuna düşerse, karşıdaki taşları da al
    if current_player == 1 and last_pit < 6 and mancala_board[last_pit] == 1 and mancala_board[12 - last_pit] > 0:
        mancala_board[6] += mancala_board[12 - last_pit] + 1
        mancala_board[last_pit] = 0
        mancala_board[12 - last_pit] = 0

    if current_player == 2 and 6 < last_pit < 13 and mancala_board[last_pit] == 1 and mancala_board[12 - last_pit] > 0:
        mancala_board[13] += mancala_board[12 - last_pit] + 1
        mancala_board[last_pit] = 0
        mancala_board[12 - last_pit] = 0

     # Oyun bitti mi kontrolü
    if all(mancala_board[i] == 0 for i in range(6)):  # Oyuncu 1'in tüm kuyuları boşsa
        mancala_game_over = True
        for i in range(7, 13):
            mancala_board[13] += mancala_board[i]
            mancala_board[i] = 0
        mancala_winner = 1 if mancala_board[6] > mancala_board[13] else 2 if mancala_board[13] > mancala_board[6] else 0

    elif all(mancala_board[i] == 0 for i in range(7, 13)):  # Oyuncu 2'nin tüm kuyuları boşsa
        mancala_game_over = True
        for i in range(6):
            mancala_board[6] += mancala_board[i]
            mancala_board[i] = 0
        mancala_winner = 1 if mancala_board[6] > mancala_board[13] else 2 if mancala_board[13] > mancala_board[6] else 0

    #Skorları Güncelle
    if is_server:
        player_score = mancala_board[6]
        opponent_score = mancala_board[13]
    else:
        player_score = mancala_board[13]
        opponent_score = mancala_board[6]


    current_player = 2 if current_player == 1 else 1  # Sırayı değiştir
    mancala_update_ui(page)
    if mode == "multiplayer" and client_socket:
      mancala_send_game_state()


def mancala_ai_move(page):
    global current_player, mancala_board, mancala_game_over, mancala_winner, opponent_score

    time.sleep(1)

    def get_possible_moves(board, player):
        start = 7 if player == 2 else 0
        end = 13 if player == 2 else 6
        return [i for i in range(start, end) if board[i] > 0]

    def make_temp_move(board_state, pit_index, current_player_temp):
        temp_board = board_state[:]
        stones = temp_board[pit_index]
        temp_board[pit_index] = 0
        current_pit = pit_index

        while stones > 0:
            current_pit = (current_pit + 1) % 14
            if current_player_temp == 1 and current_pit == 13:
                continue
            if current_player_temp == 2 and current_pit == 6:
                continue

            temp_board[current_pit] += 1
            stones -= 1

        last_pit = current_pit

        if current_player_temp == 1 and last_pit == 6:
            return temp_board, True
        if current_player_temp == 2 and last_pit == 13:
             return temp_board, True

        if current_player_temp == 1 and last_pit < 6 and temp_board[last_pit] == 1 and temp_board[12 - last_pit] > 0:
            temp_board[6] += temp_board[12 - last_pit] + 1
            temp_board[last_pit] = 0
            temp_board[12 - last_pit] = 0

        if current_player_temp == 2 and 6 < last_pit < 13 and temp_board[last_pit] == 1 and temp_board[12 - last_pit] > 0:
            temp_board[13] += temp_board[12 - last_pit] + 1
            temp_board[last_pit] = 0
            temp_board[12 - last_pit] = 0

        return temp_board, False



    def minimax(board_state, depth, alpha, beta, maximizing_player, current_player_temp):

      if depth == 0 or all(board_state[i] == 0 for i in range(6)) or all(board_state[i] == 0 for i in range(7, 13)):
          if current_player_temp == 1: #Mevcut oyuncuya göre değerlendir
            return board_state[6] - board_state[13]  # Oyuncu 1'in skoru - Oyuncu 2'nin skoru
          else:
            return board_state[13] - board_state[6]

      possible_moves = get_possible_moves(board_state, current_player if maximizing_player else (3 - current_player))

      if maximizing_player:
          max_eval = -float('inf')
          for move in possible_moves:
              new_board, extra_turn = make_temp_move(board_state, move, current_player_temp)
              if extra_turn:
                eval_child = minimax(new_board, depth, alpha, beta, True, current_player_temp)
              else:
                                eval_child = minimax(new_board, depth - 1, alpha, beta, False, 3- current_player_temp) #Sıra değişti
              max_eval = max(max_eval, eval_child)
              alpha = max(alpha, eval_child)
              if beta <= alpha:
                  break
          return max_eval
      else:
          min_eval = float('inf')
          for move in possible_moves:
              new_board, extra_turn = make_temp_move(board_state, move, 3- current_player_temp) #Rakip için hamle yap
              if extra_turn:
                eval_child = minimax(new_board, depth, alpha, beta, False, 3- current_player_temp)
              else:
                eval_child = minimax(new_board, depth - 1, alpha, beta, True, current_player_temp)
              min_eval = min(min_eval, eval_child)
              beta = min(beta, eval_child)
              if beta <= alpha:
                  break
          return min_eval


    best_move = -1

    if mancala_ai_difficulty == "Kolay":
        possible_moves = get_possible_moves(mancala_board, 2)
        if possible_moves:
            best_move = random.choice(possible_moves)

    elif mancala_ai_difficulty == "Orta":
      possible_moves = get_possible_moves(mancala_board, 2)
      if possible_moves:
          # Kendi hazinesine taş düşürme ihtimali olan hamleleri önceliklendir
          good_moves = [move for move in possible_moves if (move + mancala_board[move]) % 14 == 13]
          if good_moves:
            best_move = random.choice(good_moves)
          else: #Yoksa rastgele seç
            best_move = random.choice(possible_moves)


    elif mancala_ai_difficulty == "Zor":
        best_score = -float('inf')
        alpha = -float('inf')
        beta = float('inf')
        for move in get_possible_moves(mancala_board, 2):
            new_board, extra_turn = make_temp_move(mancala_board, move, 2) #AI için temp hamle
            if extra_turn:
              score = minimax(new_board, 4, alpha, beta, True, 2) #Derinlik, alpha, beta, oyuncu
            else:
              score = minimax(new_board, 3, alpha, beta, False, 1) #Sıra değişti
            if score > best_score:
                best_score = score
                best_move = move

    if best_move != -1:  # Geçerli bir hamle bulunduysa
      mancala_make_move(best_move, page)
    else: #Hamle yoksa oyun bitmiştir.
      mancala_game_over = True
      mancala_update_ui(page)


def mancala_update_ui(page):
    page.controls.clear()
    page.add(create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40))
    if mode == "multiplayer" and not game_started and is_server:
      # Bekleme ekranı
        page.add(
          ft.Column([
              ft.Text("Mancala - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
              ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
              ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
              ft.ProgressRing(color=PRIMARY_COLOR)
          ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        )
    else:
        page.add(
          ft.Row([
              ft.Text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
              ft.Text(f"Oyuncu Puanı: {mancala_board[6] if is_server else mancala_board[13]}", size=20, color="red"),
              ft.Text(f"Rakip Puanı: {mancala_board[13] if is_server else mancala_board[6]}", size=20, color="red")
          ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        )
        page.add(mancala_draw_board(page))

        if mancala_game_over:
            winner_text = "Berabere!"
            if mancala_winner == 1:
                winner_text = "Oyuncu 1 Kazandı!"
            elif mancala_winner == 2:
                winner_text = "Oyuncu 2 Kazandı!"

            page.add(
                ft.Column([
                    ft.Text(winner_text, size=30, color="green"),
                    create_styled_button("Yeniden Oyna", lambda e: mancala_restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()
    #Sıra yapay zekadaysa ve oyun bitmediyse
    if mode == "single" and current_player == 2 and not mancala_game_over:
        threading.Thread(target=mancala_ai_move, args=(page,), daemon=True).start()

def mancala_restart_game(page, test_mode=False):
    global mancala_board, current_player, mancala_game_over, mancala_winner, player_score, opponent_score, mancala_ai_difficulty
    if not test_mode:
      mancala_board = [MANCALA_INITIAL_STONES] * 6 + [0] + [MANCALA_INITIAL_STONES] * 6 + [0]
    else:
      mancala_board = [2,2,2,2,2,2,0,2,2,2,2,2,2,0] #Örnek bir test başlangıcı

    current_player = 1
    mancala_game_over = False
    mancala_winner = None
    player_score = 0
    opponent_score = 0
    mancala_ai_difficulty = "Orta" # Test modunda zorluk başlangıçta orta olsun
    game_started = True
    if mode == "multiplayer" and client_socket:
        mancala_send_game_state()
    #Test modunda update_ui'yi çağırma

def mancala_send_game_state():
    global client_socket
    if client_socket:
        state = f"{';'.join(map(str, mancala_board))};{player_score};{opponent_score};{current_player};{int(mancala_game_over)};{mancala_winner or 0};{int(game_started)}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Mancala durumu gönderme hatası: {e}")

def mancala_receive_game_state(page):
    global mancala_board, player_score, opponent_score, current_player, mancala_game_over, mancala_winner, game_started

    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                parts = data.split(";")
                mancala_board = list(map(int, parts[:14]))
                if is_server:
                    player_score, opponent_score = int(parts[14]), int(parts[15])
                else:
                    player_score, opponent_score = int(parts[15]), int(parts[14])
                current_player = int(parts[16])
                mancala_game_over = bool(int(parts[17]))
                mancala_winner = int(parts[18]) if parts[18] != "0" else None
                game_started = bool(int(parts[19]))
                mancala_update_ui(page)

        except Exception as e:
            if client_socket:
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
            print(f"Mancala veri alma hatası: {e}")
            break


# --- Dots and Boxes Oyunu Fonksiyonları ---

def dots_draw_board(page):
    # Oyun alanını oluştur (grid)
    rows = []
    for r in range(DOTS_ROWS):
        row_controls = []
        for c in range(DOTS_COLS):
            # Nokta
            row_controls.append(
                ft.Container(
                    width=10,
                    height=10,
                    bgcolor="black",
                    border_radius=5,
                )
            )
            # Yatay çizgi
            if c < DOTS_COLS - 1:
                line_color = "lightgrey"
                if (r,c, "H") in dots_board:
                   line_color = "blue" if dots_board[(r, c, "H")] == 1 else "red"
                row_controls.append(
                    ft.Container(
                        content= ft.ElevatedButton(
                            "",
                            width=40,
                            height=10,
                            bgcolor=line_color,
                            style=ft.ButtonStyle(
                                shape = ft.RoundedRectangleBorder(radius=2),

                            ),
                            on_click=lambda e, row=r, col=c, dir="H": dots_make_move(row, col, dir, page),
                            disabled=not game_started or dots_game_over or (r, c, "H") in dots_board or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),
                        ),
                        #width=40,
                        #height=10,
                        #bgcolor="lightgrey" ,
                        #border=ft.border.all(1, "black"),

                    )
                )
        rows.append(ft.Row(controls=row_controls))

        # Dikey çizgiler (son satır hariç)
        if r < DOTS_ROWS - 1:
            vertical_row_controls = []
            for c in range(DOTS_COLS):
                line_color = "lightgrey"
                if (r,c, "V") in dots_board:
                   line_color = "blue" if dots_board[(r, c, "V")] == 1 else "red"
                vertical_row_controls.append(
                    ft.Container(
                         content= ft.ElevatedButton(
                            "",
                            width=10,
                            height=40,
                            bgcolor=line_color,
                            style=ft.ButtonStyle(
                               shape = ft.RoundedRectangleBorder(radius=2)
                            ),
                            on_click=lambda e, row=r, col=c, dir="V": dots_make_move(row, col, dir, page),
                            disabled=not game_started or dots_game_over or (r, c, "V") in dots_board  or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),
                        ),
                       # width=10,
                        #height=40,
                        #bgcolor="lightgrey",
                        #border=ft.border.all(1, "black"),

                    )
                )
                # Kare (tamamlanmışsa renkli)
                if c < DOTS_COLS - 1:
                    box_color = "white"
                    if (r, c) in dots_boxes:
                        box_color = "blue" if dots_boxes[(r, c)] == 1 else "red"
                    vertical_row_controls.append(
                        ft.Container(
                            width=40,
                            height=40,
                            bgcolor=box_color,
                            #border=ft.border.all(1, "black"), #Karelerin kenarlıkları
                        )
                    )
            rows.append(ft.Row(controls=vertical_row_controls))

    return ft.Column(controls=rows)



def dots_make_move(row, col, direction, page):
    global dots_board, current_player, dots_game_over, dots_winner, player_score, opponent_score

    if not game_started or dots_game_over or (row, col, direction) in dots_board:
        return  # Zaten çizilmişse veya oyun bitmişse

    dots_board[(row, col, direction)] = current_player  # Çizgiyi çiz
    claimed_box = False

    # Kare tamamlandı mı kontrol et
    if direction == "H":  # Yatay çizgi
        # Üstteki kare
        if row > 0 and (row - 1, col, "H") in dots_board and (row - 1, col, "V") in dots_board and (row - 1, col + 1, "V") in dots_board:
            dots_boxes[(row - 1, col)] = current_player
            claimed_box = True
            if current_player == 1:
              player_score += 1
            else:
              opponent_score += 1
        # Alttaki kare
        if row < DOTS_ROWS - 1 and (row + 1, col, "H") in dots_board and (row, col, "V") in dots_board and (row, col + 1, "V") in dots_board:
            dots_boxes[(row, col)] = current_player
            claimed_box = True
            if current_player == 1:
                player_score += 1
            else:
                opponent_score += 1
    else:  # Dikey çizgi
        # Soldaki kare
        if col > 0 and (row, col - 1, "V") in dots_board and (row, col - 1, "H") in dots_board and (row + 1, col - 1, "H") in dots_board:
            dots_boxes[(row, col - 1)] = current_player
            claimed_box = True
            if current_player == 1:
              player_score += 1
            else:
              opponent_score += 1
        # Sağdaki kare
        if col < DOTS_COLS - 1 and (row, col + 1, "V") in dots_board and (row, col, "H") in dots_board and (row + 1, col, "H") in dots_board:
            dots_boxes[(row, col)] = current_player
            claimed_box = True
            if current_player == 1:
              player_score += 1
            else:
              opponent_score += 1

    # Oyun bitti mi?
    if len(dots_boxes) == (DOTS_ROWS - 1) * (DOTS_COLS - 1):
        dots_game_over = True
        dots_winner = 1 if player_score > opponent_score else 2 if opponent_score > player_score else 0


    # Sıra değiştir (eğer kare tamamlanmadıysa)
    if not claimed_box:
      current_player = 2 if current_player == 1 else 1
    dots_update_ui(page)
    if mode == "multiplayer" and client_socket:
        dots_send_game_state()



def dots_ai_move(page):
    global dots_board, current_player, dots_game_over, dots_winner
    time.sleep(1)

     #Strateji: Önce kare tamamlamaya çalış, sonra 3 kenarı olan kareleri ara, yoksa rastgele
    def find_completable_box():
        for r in range(DOTS_ROWS - 1):
            for c in range(DOTS_COLS - 1):
                #Kareyi oluşturan kenarlar
                top = (r,c,"H")
                bottom = (r+1, c, "H")
                left = (r, c, "V")
                right = (r, c+1, "V")

                # Tamamlanmış kenar sayısı
                completed_count = sum([1 for edge in [top, bottom, left, right] if edge in dots_board])

                if completed_count == 3:
                  #Boş kenarı bul ve hamle yap
                  for edge in [top, bottom, left, right]:
                    if edge not in dots_board:
                      return edge
        return None #Tamamlanabilir kare yok

    def find_three_sided_boxes():
      three_sided = []
      for r in range(DOTS_ROWS - 1):
            for c in range(DOTS_COLS - 1):
                #Kareyi oluşturan kenarlar
                top = (r,c,"H")
                bottom = (r+1, c, "H")
                left = (r, c, "V")
                right = (r, c+1, "V")

                # Tamamlanmış kenar sayısı
                completed_count = sum([1 for edge in [top, bottom, left, right] if edge in dots_board])

                if completed_count == 2:
                  #Boş kenarları bul
                  for edge in [top, bottom, left, right]:
                    if edge not in dots_board:
                      three_sided.append(edge)
      return three_sided


    completable_box = find_completable_box()
    if completable_box:
        dots_make_move(completable_box[0], completable_box[1], completable_box[2], page)
        return

    three_sided_boxes = find_three_sided_boxes()
    if dots_ai_difficulty == "Kolay": #Kolay modda rastgele
      possible_moves = []
      for r in range(DOTS_ROWS):
          for c in range(DOTS_COLS):
              if r < DOTS_ROWS - 1 and (r, c, "V") not in dots_board:
                possible_moves.append((r,c,"V"))
              if c < DOTS_COLS -1 and (r, c, "H") not in dots_board:
                possible_moves.append((r,c, "H"))
      if possible_moves:
        move = random.choice(possible_moves)
        dots_make_move(move[0], move[1], move[2], page)
      else:
        dots_game_over = True
        dots_update_ui(page)

    elif dots_ai_difficulty == "Orta": #Orta modda, 3 kenarı olanlardan kaçınmaya çalış
      if three_sided_boxes:
        safe_moves = []
        #Tüm olası hamleler
        for r in range(DOTS_ROWS):
          for c in range(DOTS_COLS):
              if r < DOTS_ROWS - 1 and (r, c, "V") not in dots_board:
                safe_moves.append((r,c,"V"))
              if c < DOTS_COLS -1 and (r, c, "H") not in dots_board:
                safe_moves.append((r,c, "H"))
        #3 kenarı olanlardan kaçın
        safe_moves = [move for move in safe_moves if move not in three_sided_boxes]

        if safe_moves:
           move = random.choice(safe_moves)
           dots_make_move(move[0], move[1], move[2], page)
           return
        else: #Güvenli hamle yoksa, rastgele birini seç.
           move = random.choice(three_sided_boxes)
           dots_make_move(move[0],move[1], move[2], page)
           return
      else:
        possible_moves = []
        for r in range(DOTS_ROWS):
            for c in range(DOTS_COLS):
                if r < DOTS_ROWS - 1 and (r, c, "V") not in dots_board:
                  possible_moves.append((r,c,"V"))
                if c < DOTS_COLS -1 and (r, c, "H") not in dots_board:
                  possible_moves.append((r,c, "H"))
        if possible_moves:
          move = random.choice(possible_moves)
          dots_make_move(move[0], move[1], move[2], page)
        else: #Hamle kalmadıysa
          dots_game_over = True
          dots_update_ui(page)

    elif dots_ai_difficulty == "Zor": #Zor seviye - minimax
      #Minimax algoritması
      def minimax(board, depth, alpha, beta, maximizing_player):
          if depth == 0 or len(dots_boxes) == (DOTS_ROWS-1) * (DOTS_COLS -1):
            return player_score - opponent_score #Skor farkı

          if maximizing_player: #AI için
            max_eval = -float('inf')
            possible_moves = []
            for r in range(DOTS_ROWS):
              for c in range(DOTS_COLS):
                if r < DOTS_ROWS -1 and (r,c,"V") not in board:
                    possible_moves.append((r,c,"V"))
                if c < DOTS_COLS - 1 and (r, c, "H") not in board:
                    possible_moves.append((r, c, "H"))

            for move in possible_moves:
                new_board = board.copy()
                new_board[move] = 2 #AI'nin hamlesi
                new_boxes = dots_boxes.copy()
                claimed_box_temp = False

                #Kare tamamlama kontrolü (AI için)
                if move[2] == "H":
                  if move[0] > 0 and (move[0] - 1, move[1], "H") in new_board and (move[0] - 1, move[1], "V") in new_board and (move[0] - 1, move[1] + 1, "V") in new_board:
                    new_boxes[(move[0]-1, move[1])] = 2
                    claimed_box_temp = True

                  if move[0] < DOTS_ROWS -1 and (move[0] + 1, move[1], "H") in new_board and (move[0], move[1], "V") in new_board and (move[0], move[1] + 1, "V") in new_board:
                    new_boxes[(move[0], move[1])] = 2
                    claimed_box_temp = True

                else:
                  if move[1] > 0 and (move[0], move[1] - 1, "V") in new_board and (move[0], move[1] - 1, "H") in new_board and (move[0] + 1, move[1] - 1, "H") in new_board:
                    new_boxes[(move[0], move[1]-1)] = 2
                    claimed_box_temp = True
                  if move[1] < DOTS_COLS - 1 and (move[0], move[1] + 1, "V") in new_board and (move[0], move[1], "H") in new_board and (move[0] + 1, move[1], "H") in new_board:
                    new_boxes[(move[0], move[1])] = 2
                    claimed_box_temp = True

                eval_child = minimax(new_board, depth -1, alpha, beta, False)
                max_eval = max(max_eval, eval_child)
                alpha = max(alpha, eval_child)
                if beta <= alpha:
                  break
            return max_eval

          else: #Rakip için (min)
            min_eval = float('inf')
            possible_moves = []
            for r in range(DOTS_ROWS):
              for c in range(DOTS_COLS):
                if r < DOTS_ROWS -1 and (r,c,"V") not in board:
                    possible_moves.append((r,c,"V"))
                if c < DOTS_COLS - 1 and (r, c, "H") not in board:
                    possible_moves.append((r, c, "H"))

            for move in possible_moves:
                new_board = board.copy()
                new_board[move] = 1 #Rakibin hamlesi
                new_boxes = dots_boxes.copy()
                claimed_box_temp = False
                #Kare tamamlama kontrolü
                if move[2] == "H":
                  if move[0] > 0 and (move[0] - 1, move[1], "H") in new_board and (move[0] - 1, move[1], "V") in new_board and (move[0] - 1, move[1] + 1, "V") in new_board:
                    new_boxes[(move[0]-1, move[1])] = 1
                    claimed_box_temp = True

                  if move[0] < DOTS_ROWS -1 and (move[0] + 1, move[1], "H") in new_board and (move[0], move[1], "V") in new_board and (move[0], move[1] + 1, "V") in new_board:
                    new_boxes[(move[0], move[1])] = 1
                    claimed_box_temp = True

                else:
                  if move[1] > 0 and (move[0], move[1] - 1, "V") in new_board and (move[0], move[1] - 1, "H") in new_board and (move[0] + 1, move[1] - 1, "H") in new_board:
                    new_boxes[(move[0], move[1]-1)] = 1
                    claimed_box_temp = True
                  if move[1] < DOTS_COLS - 1 and (move[0], move[1] + 1, "V") in new_board and (move[0], move[1], "H") in new_board and (move[0] + 1, move[1], "H") in new_board:
                    new_boxes[(move[0], move[1])] = 1
                    claimed_box_temp = True

                eval_child = minimax(new_board, depth -1, alpha, beta, True)
                min_eval = min(min_eval, eval_child)
                beta = min(beta, eval_child)
                if beta <= alpha:
                  break

            return min_eval

      best_score = -float('inf')
      best_move = None
      alpha = -float('inf')
      beta = float('inf')
      possible_moves = []

      for r in range(DOTS_ROWS):
        for c in range(DOTS_COLS):
          if r < DOTS_ROWS - 1 and (r,c,"V") not in dots_board:
              possible_moves.append((r,c,"V"))
          if c < DOTS_COLS - 1 and (r, c, "H") not in dots_board:
              possible_moves.append((r, c, "H"))

      for move in possible_moves:
        new_board = dots_board.copy()
        new_board[move] = 2 #AI'nin hamlesi
        score = minimax(new_board, 2, alpha, beta, False) #Rakip için min

        if score > best_score:
          best_score = score
          best_move = move

      if best_move:
        dots_make_move(best_move[0], best_move[1], best_move[2], page)
      else: #Hamle kalmadıysa
        dots_game_over= True
        dots_update_ui(page)



def dots_update_ui(page):
    page.controls.clear()
    page.add(create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40))
    if mode == "multiplayer" and not game_started and is_server:
       # Bekleme ekranı
        page.add(
          ft.Column([
              ft.Text("Dots and Boxes - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
              ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
              ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
              ft.ProgressRing(color=PRIMARY_COLOR)
          ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        )

    else:
        page.add(
            ft.Row([
                ft.Text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
                ft.Text(f"Oyuncu Puanı: {player_score}", size=20, color="red"),
                ft.Text(f"Rakip Puanı: {opponent_score}", size=20, color="red")
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        )
        page.add(dots_draw_board(page))
        if dots_game_over:
            winner_text = "Berabere!"
            if dots_winner == 1:
                winner_text = "Oyuncu 1 Kazandı!"
            elif dots_winner == 2:
                winner_text = "Oyuncu 2 Kazandı!"
            page.add(
                ft.Column([
                    ft.Text(winner_text, size=30, color="green"),
                    create_styled_button("Yeniden Oyna", lambda e: dots_restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()
    if mode == "single" and current_player == 2 and not dots_game_over:
        threading.Thread(target=dots_ai_move, args=(page,), daemon=True).start()

def dots_restart_game(page, test_mode=False):
    global dots_board, dots_boxes, current_player, dots_game_over, dots_winner, player_score, opponent_score, dots_ai_difficulty
    dots_board = {}
    dots_boxes = {}
    current_player = 1
    dots_game_over = False
    dots_winner = None
    player_score = 0
    opponent_score = 0
    dots_ai_difficulty = "Orta" # Test modunda zorluk başlangıçta orta olsun
    game_started = True
    if mode == "multiplayer" and client_socket:
      dots_send_game_state()
    if not test_mode: #test modunda ui'yi güncelleme
      dots_update_ui(page)

def dots_send_game_state():
    global client_socket
    if client_socket:
        # Sözlükleri JSON'a çevir
        board_json = json.dumps(dots_board)
        boxes_json = json.dumps(dots_boxes)
        state = f"{board_json};{boxes_json};{player_score};{opponent_score};{current_player};{int(dots_game_over)};{dots_winner or 0};{int(game_started)}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Dots and Boxes durumu gönderme hatası: {e}")

def dots_receive_game_state(page):
    global dots_board, dots_boxes, player_score, opponent_score, current_player, dots_game_over, dots_winner, game_started

    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                board_json, boxes_json, ps, os, cp, go, w, gs = data.split(";")
                # JSON'dan sözlüklere çevir
                dots_board = json.loads(board_json)
                dots_boxes = json.loads(boxes_json)
                # String anahtarları integer'a çevir (gerekliyse)
                dots_board = {(int(r), int(c), d): v for (r, c, d), v in dots_board.items()}
                dots_boxes = {(int(r), int(c)): int(v) for (r, c), v in dots_boxes.items()}
                if is_server:
                    player_score, opponent_score = int(ps), int(os)
                else:
                    player_score, opponent_score = int(os), int(ps)

                current_player = int(cp)
                dots_game_over = bool(int(go))
                dots_winner = int(w) if w != "0" else None
                game_started = bool(int(gs))

                dots_update_ui(page)

        except Exception as e:
            if client_socket:
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
            print(f"Dots and Boxes veri alma hatası: {e}")
            break

# --- Connect Four Oyunu Fonksiyonları ---

def connect_four_draw_board(page):
    rows = []
    for r in range(CONNECT_FOUR_ROWS):
        row_controls = []
        for c in range(CONNECT_FOUR_COLS):
            color = "white"
            if connect_four_board[r][c] == 1:
                color = "blue"  # Oyuncu 1
            elif connect_four_board[r][c] == 2:
                color = "red"  # Oyuncu 2
            row_controls.append(
                ft.Container(
                    content=ft.ElevatedButton(
                        "",
                        width=50,
                        height=50,
                        style=ft.ButtonStyle(
                            shape=ft.CircleBorder(),
                            bgcolor={"hovered": "lightgrey", "": color}
                        ),
                        on_click=lambda e, col=c: connect_four_make_move(col, page),
                        disabled=not game_started or connect_four_game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),

                    ),
                    # width=50, #ElevatedButton'dan alıyor
                    # height=50,
                    # bgcolor=color,
                    # border_radius=25, #ElevatedButton'dan alıyor
                )
            )
        rows.append(ft.Row(controls=row_controls))
    return ft.Column(controls=rows)


def connect_four_make_move(col, page):
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner,player_score, opponent_score

    if not game_started or connect_four_game_over:
        return

    # Seçilen sütunda boş yer var mı?
    for r in range(CONNECT_FOUR_ROWS - 1, -1, -1):
        if connect_four_board[r][col] == 0:
            connect_four_board[r][col] = current_player
            break
    else:  # Sütun doluysa
        return

    # Kazanma kontrolü
    if connect_four_check_win(current_player):
        connect_four_game_over = True
        connect_four_winner = current_player

    # Beraberlik kontrolü (tüm sütunlar doluysa)
    if all(connect_four_board[0][c] != 0 for c in range(CONNECT_FOUR_COLS)):
      connect_four_game_over = True
      connect_four_winner = 0 #Beraberlik

    # Skor Güncelleme
    if connect_four_winner == 1:
      player_score += 10
    elif connect_four_winner == 2:
      opponent_score += 10

    current_player = 2 if current_player == 1 else 1
    connect_four_update_ui(page)
    if mode == "multiplayer" and client_socket:
        connect_four_send_game_state()


def connect_four_check_win(player):
    # Yatay kontrol
    for r in range(CONNECT_FOUR_ROWS):
        for c in range(CONNECT_FOUR_COLS - 3):
            if (connect_four_board[r][c] == player and
                connect_four_board[r][c + 1] == player and
                connect_four_board[r][c + 2] == player and
                connect_four_board[r][c + 3] == player):
                return True

    # Dikey kontrol
    for r in range(CONNECT_FOUR_ROWS - 3):
        for c in range(CONNECT_FOUR_COLS):
            if (connect_four_board[r][c] == player and
                connect_four_board[r + 1][c] == player and
                connect_four_board[r + 2][c] == player and
                connect_four_board[r + 3][c] == player):
                return True

    # Çapraz kontrol (sol üstten sağ alta)
    for r in range(CONNECT_FOUR_ROWS - 3):
        for c in range(CONNECT_FOUR_COLS - 3):
            if (connect_four_board[r][c] == player and
                connect_four_board[r + 1][c + 1] == player and
                connect_four_board[r + 2][c + 2] == player and
                connect_four_board[r + 3][c + 3] == player):
                return True

    # Çapraz kontrol (sağ üstten sol alta)
    for r in range(CONNECT_FOUR_ROWS - 3):
        for c in range(3, CONNECT_FOUR_COLS):
            if (connect_four_board[r][c] == player and
                connect_four_board[r + 1][c - 1] == player and
                connect_four_board[r + 2][c - 2] == player and
                connect_four_board[r + 3][c - 3] == player):
                return True

    return False



def connect_four_ai_move(page):
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner, opponent_score
    time.sleep(1)

    def get_possible_moves(board):
      return [col for col in range(CONNECT_FOUR_COLS) if board[0][col] == 0]

    def make_temp_move(board, col, player):
      temp_board = [row[:] for row in board] #Derin kopyalama
      for row in range(CONNECT_FOUR_ROWS -1, -1, -1):
        if temp_board[row][col] == 0:
          temp_board[row][col] = player
          break
      return temp_board

    def check_win_temp(board, player):
      #Yatay
      for r in range(CONNECT_FOUR_ROWS):
        for c in range(CONNECT_FOUR_COLS - 3):
          if (board[r][c] == player and board[r][c+1] == player
              and board[r][c+2] == player and board[r][c+3] == player):
            return True
      #Dikey
      for r in range(CONNECT_FOUR_ROWS-3):
        for c in range(CONNECT_FOUR_COLS):
          if (board[r][c] == player and board[r+1][c] == player
              and board[r+2][c] == player and board[r+3][c] == player):
            return True

      #Çapraz (sol üst - sağ alt)
      for r in range(CONNECT_FOUR_ROWS -3):
        for c in range(CONNECT_FOUR_COLS -3):
          if (board[r][c] == player and board[r+1][c+1] == player
              and board[r+2][c+2] == player and board[r+3][c+3] == player):
            return True

      #Çapraz (sağ üst - sol alt)
      for r in range(CONNECT_FOUR_ROWS-3):
        for c in range(3, CONNECT_FOUR_COLS):
          if (board[r][c] == player and board[r+1][c-1] == player and
              board[r+2][c-2] == player and board[r+3][c-3] == player):
            return True
      return False

    def minimax(board, depth, alpha, beta, maximizing_player):
        if depth == 0 or check_win_temp(board, 1) or check_win_temp(board, 2) or all(board[0][c] != 0 for c in range(CONNECT_FOUR_COLS)):
            if check_win_temp(board, 2):  # AI kazandıysa
                return 100
            elif check_win_temp(board, 1):  # Rakip kazandıysa
                return -100
            else:  # Berabere veya derinlik bittiyse
                return 0

        possible_moves = get_possible_moves(board)

        if maximizing_player:
            max_eval = -float('inf')
            for move in possible_moves:
                new_board = make_temp_move(board, move, 2)  # AI hamlesi
                eval_child = minimax(new_board, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_child)
                alpha = max(alpha, eval_child)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in possible_moves:
                new_board = make_temp_move(board, move, 1)  # Rakip hamlesi
                eval_child = minimax(new_board, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_child)
                beta = min(beta, eval_child)
                if beta <= alpha:
                    break
            return min_eval

    best_move = -1

    if connect_four_ai_difficulty == "Kolay":
        possible_moves = get_possible_moves(connect_four_board)
        if possible_moves:
            best_move = random.choice(possible_moves)

    elif connect_four_ai_difficulty == "Orta":
        possible_moves = get_possible_moves(connect_four_board)
        if possible_moves:
            # Hemen kazanabileceği bir hamle varsa onu seç
            for move in possible_moves:
                temp_board = make_temp_move(connect_four_board, move, 2)
                if check_win_temp(temp_board, 2):
                    best_move = move
                    break
            # Eğer hemen kazanamıyorsa, rakibin kazanmasını engellemeye çalış
            if best_move == -1:
                for move in possible_moves:
                    temp_board = make_temp_move(connect_four_board, move, 1)
                    if check_win_temp(temp_board, 1):
                        best_move = move
                        break
            # Eğer ikisi de yoksa rastgele seç
            if best_move == -1:
                best_move = random.choice(possible_moves)

    elif connect_four_ai_difficulty == "Zor":
      best_score = -float('inf')
      alpha = -float('inf')
      beta = float('inf')
      for move in get_possible_moves(connect_four_board):
          new_board = make_temp_move(connect_four_board, move, 2)  # AI hamlesi
          score = minimax(new_board, 3, alpha, beta, False)  # Derinlik, alpha, beta
          if score > best_score:
              best_score = score
              best_move = move

    if best_move != -1:
        connect_four_make_move(best_move, page) #Hamleyi yap
    else:
      connect_four_game_over = True
      connect_four_update_ui(page)


def connect_four_update_ui(page):
    page.controls.clear()
    page.add(create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40))
    if mode == "multiplayer" and not game_started and is_server:
      # Bekleme ekranı
        page.add(
          ft.Column([
              ft.Text("Connect Four - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
              ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
              ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
              ft.ProgressRing(color=PRIMARY_COLOR)
          ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        )
    else:
        page.add(
            ft.Row([
                ft.Text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
                ft.Text(f"Oyuncu Puanı: {player_score}", size=20, color="red"),
                ft.Text(f"Rakip Puanı: {opponent_score}", size=20, color="red")
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        )
        page.add(connect_four_draw_board(page))

        if connect_four_game_over:
            winner_text = "Berabere!"
            if connect_four_winner == 1:
                winner_text = "Oyuncu 1 Kazandı!"
            elif connect_four_winner == 2:
                winner_text = "Oyuncu 2 Kazandı!"
            page.add(
                ft.Column([
                    ft.Text(winner_text, size=30, color="green"),
                    create_styled_button("Yeniden Oyna", lambda e: connect_four_restart_game(page))
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()
    if mode == "single" and current_player == 2 and not connect_four_game_over:
        threading.Thread(target=connect_four_ai_move, args=(page,), daemon=True).start()

def connect_four_restart_game(page, test_mode = False):
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner, player_score, opponent_score, connect_four_ai_difficulty
    connect_four_board = [[0] * CONNECT_FOUR_COLS for _ in range(CONNECT_FOUR_ROWS)]
    current_player = 1
    connect_four_game_over = False
    connect_four_winner = None
    player_score = 0
    opponent_score = 0
    connect_four_ai_difficulty = "Orta" # Test modunda zorluk başlangıçta orta olsun
    game_started = True
    if mode == "multiplayer" and client_socket:
        connect_four_send_game_state()
    if not test_mode:
      connect_four_update_ui(page)

def connect_four_send_game_state():
    global client_socket
    if client_socket:
        # Listeyi JSON'a çevir
        board_json = json.dumps(connect_four_board)
        state = f"{board_json};{player_score};{opponent_score};{current_player};{int(connect_four_game_over)};{connect_four_winner or 0};{int(game_started)}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Connect Four durumu gönderme hatası: {e}")

def connect_four_receive_game_state(page):
    global connect_four_board, player_score, opponent_score, current_player, connect_four_game_over, connect_four_winner, game_started

    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                board_json, ps, os, cp, go, w, gs = data.split(";")
                # JSON'dan listeye çevir
                connect_four_board = json.loads(board_json)

                if is_server:
                    player_score, opponent_score = int(ps), int(os)
                else:
                    player_score, opponent_score = int(os), int(ps)
                current_player = int(cp)
                connect_four_game_over = bool(int(go))
                connect_four_winner = int(w) if w != "0" else None
                game_started = bool(int(gs))

                connect_four_update_ui(page)

        except Exception as e:
            if client_socket:
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
            print(f"Connect Four veri alma hatası: {e}")
            break


# --- Battleship Oyunu Fonksiyonları ---
def battleship_draw_board(page, opponent_view=False):
    # opponent_view parametresi eklendi. True ise, rakibin tahtasını göster (sadece atış yapılan yerler görünür). False ise oyuncunun kendi tahtası
    rows = []
    for r in range(BATTLESHIP_ROWS):
        row_controls = []
        for c in range(BATTLESHIP_COLS):
            color = "lightblue"  # Varsayılan renk (su)
            btn_text = ""
            btn_disabled = False

            if opponent_view: #Rakip görünümü
              if battleship_opponent_board[r][c] == -1:
                color = "white" # Iska
                btn_text = "X"
              elif battleship_opponent_board[r][c] == 2:
                color = "red"  # Vuruldu
                btn_text = "!"
              btn_disabled = not game_started or battleship_game_over or battleship_placing_ships or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))) #Ateş etme durumu
            else: #Oyuncu görünümü
              if battleship_player_board[r][c] == 1:
                    color = "grey"  # Gemi
              elif battleship_player_board[r][c] == -1:
                    color = "black" #Vurulmuş Gemi
                    btn_text = "X"
              btn_disabled = not battleship_placing_ships #Gemi yerleştirme durumu

            row_controls.append(
                ft.Container(
                    content=ft.ElevatedButton(
                        btn_text,
                        width=30,
                        height=30,
                        style=ft.ButtonStyle(bgcolor={"hovered": "darkblue" if opponent_view else "darkgrey", "": color}),
                        on_click=lambda e, row=r, col=c: battleship_handle_click(row, col, page, opponent_view),
                        disabled=btn_disabled,

                    ),
                )
            )
        rows.append(ft.Row(controls=row_controls))
    return ft.Column(controls=rows)

def battleship_handle_click(row, col, page, opponent_view):
    global battleship_placing_ships, battleship_current_ship, player_score, opponent_score
    if opponent_view:
      #Rakibe ateş et
      battleship_make_move(row, col, page)

    else:
        # Gemi yerleştir
        if battleship_placing_ships:
            if battleship_place_ship(row, col):
                battleship_current_ship += 1
                if battleship_current_ship == len(BATTLESHIP_SHIPS):
                    battleship_placing_ships = False  # Yerleştirme bitti
                    if mode == "single": #Tek oyunculu modda, AI gemileri yerleştirsin
                        battleship_ai_place_ships()
                    elif mode == "multiplayer" and client_socket: #Çok oyunculu moddaysa, yerleşimi gönder
                        battleship_send_game_state()

                battleship_update_ui(page)

def battleship_place_ship(row, col):
    global battleship_player_board, battleship_ship_orientation
    ship_len = BATTLESHIP_SHIPS[battleship_current_ship]

    # Yerleştirmenin geçerli olup olmadığını kontrol et
    if battleship_ship_orientation == "H":  # Yatay
        if col + ship_len > BATTLESHIP_COLS:
            return False  # Sığmıyor
        for i in range(ship_len):
            if battleship_player_board[row][col + i] != 0:
                return False  # Başka gemi var
    else:  # Dikey
        if row + ship_len > BATTLESHIP_ROWS:
            return False  # Sığmıyor
        for i in range(ship_len):
            if battleship_player_board[row + i][col] != 0:
                return False  # Başka gemi var

    # Gemiyi yerleştir
    if battleship_ship_orientation == "H":
        for i in range(ship_len):
            battleship_player_board[row][col + i] = 1
    else:
        for i in range(ship_len):
            battleship_player_board[row + i][col] = 1

    return True


def battleship_make_move(row, col, page):
    global battleship_opponent_board, current_player, battleship_game_over, battleship_winner, player_score, opponent_score

    if not game_started or battleship_game_over or battleship_placing_ships:
        return

    # Zaten ateş edilmiş mi?
    if battleship_opponent_board[row][col] != 0:
        return

    # Ateş et
    # Rakip gemi var mı (gerçek oyunda bu bilgi gizli olurdu)
    opponent_has_ship = False
    if mode == "single":
        if battleship_ai_board[row][col] == 1:
            opponent_has_ship = True
    elif mode == "multiplayer": #Çok oyunculu modda, sunucudan bilgi almamız gerekecek. Ama şimdilik vuruldu varsayalım.
        #TODO: Sunucudan gemi bilgisini al. Şimdilik vurulmuş varsay
        opponent_has_ship = True #Geçici

    if opponent_has_ship:
        battleship_opponent_board[row][col] = 2  # Vuruldu
        if current_player == 1:
            player_score += 1
        else:
            opponent_score += 1
    else:
        battleship_opponent_board[row][col] = -1  # Iska
    # Oyun bitti mi kontrolü (tüm gemiler battı mı?)
    if mode == "single":
        if all(battleship_ai_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
             battleship_game_over = True
             battleship_winner = current_player

    elif mode == "multiplayer":
        #TODO: Sunucudan/client'dan tüm gemilerin batıp batmadığı bilgisi alınmalı.
        #Şimdilik, 10 puan alan kazandı varsayımı.
        if player_score >= 10:
            battleship_game_over = True
            battleship_winner = 1
        elif opponent_score >= 10:
            battleship_game_over = True
            battleship_winner = 2


    current_player = 2 if current_player == 1 else 1
    battleship_update_ui(page)
    if mode == "multiplayer" and client_socket:
      battleship_send_game_state()

def battleship_ai_place_ships():
    global battleship_ai_board
    battleship_ai_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)]  # AI'nin tahtası
    for ship_len in BATTLESHIP_SHIPS:
        placed = False
        while not placed:
            row = random.randint(0, BATTLESHIP_ROWS - 1)
            col = random.randint(0, BATTLESHIP_COLS - 1)
            orientation = random.choice(["H", "V"])
            if battleship_ai_can_place_ship(row, col, ship_len, orientation):
                battleship_ai_do_place_ship(row, col, ship_len, orientation)
                placed = True

def battleship_ai_can_place_ship(row, col, ship_len, orientation):
    if orientation == "H":
        if col + ship_len > BATTLESHIP_COLS:
            return False
        for i in range(ship_len):
            if battleship_ai_board[row][col + i] != 0:
                return False
    else:
        if row + ship_len > BATTLESHIP_ROWS:
            return False
        for i in range(ship_len):
            if battleship_ai_board[row + i][col] != 0:
                return False
    return True

def battleship_ai_do_place_ship(row, col, ship_len, orientation):
    if orientation == "H":
        for i in range(ship_len):
            battleship_ai_board[row][col + i] = 1
    else:
        for i in range(ship_len):
            battleship_ai_board[row + i][col] = 1

def battleship_ai_move(page):
    global current_player, battleship_game_over, battleship_winner, battleship_player_board, opponent_score

    time.sleep(1)

    #Basit AI: Rastgele ateş et
    possible_moves = []
    for r in range(BATTLESHIP_ROWS):
      for c in range(BATTLESHIP_COLS):
        if battleship_player_board[r][c] != -1 and battleship_player_board[r][c] != 2: #Kendi gemilerim
            possible_moves.append((r,c))
    if possible_moves:
      move = random.choice(possible_moves)
      row, col = move

      #Oyuncunun gemisine ateş etme simülasyonu
      if battleship_player_board[row][col] == 1:
        battleship_player_board[row][col] = -1 #Vuruldu
        opponent_score += 1
      else:
        battleship_player_board[row][col] = 2 #Boş alana ateş edildi. Kendi tahtamızda 2 ile işaretleyelim.

      #Oyun Bitti mi?
      if all(battleship_player_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
        battleship_game_over = True
        battleship_winner = 2

    else: #Hamle kalmadıysa
      battleship_game_over= True
      battleship_winner = 1 #Oyuncu kazandı.

    current_player = 1
    battleship_update_ui(page)


def battleship_update_ui(page):
    page.controls.clear()
    page.add(create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40))

    if mode == "multiplayer" and not game_started and is_server:
        # Bekleme ekranı
        page.add(
          ft.Column([
              ft.Text("Battleship - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
              ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
              ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
              ft.ProgressRing(color=PRIMARY_COLOR)
          ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        )
    else:
        if battleship_placing_ships:
            page.add(ft.Text("Gemilerini yerleştir!", size=20))
            page.add(ft.Text(f"Yerleştirilecek gemi: {BATTLESHIP_SHIPS[battleship_current_ship]} birim", size=16))
            page.add(
                ft.Row([
                    ft.Text("Yön:", size=16),
                    ft.IconButton(
                        icon=ft.icons.ROTATE_LEFT,
                        on_click=lambda e: battleship_change_orientation(page),
                    ),
                    ft.Text("Yatay" if battleship_ship_orientation == "H" else "Dikey", size=16)
                ],
                alignment=ft.MainAxisAlignment.CENTER
                )
            )

            page.add(battleship_draw_board(page))  # Kendi tahtan

        else: #Oyun başladı
            page.add(
                ft.Row([
                    ft.Text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", size=20, color="blue"),
                    ft.Text(f"Oyuncu Puanı: {player_score}", size=20, color="red"),
                    ft.Text(f"Rakip Puanı: {opponent_score}", size=20, color="red")
                ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
            )

            page.add(ft.Text("Rakip Tahtası", size=20))
            page.add(battleship_draw_board(page, opponent_view=True))  # Rakip tahtası
            if mode == "single":
                page.add(ft.Text("Senin Tahtan",size=20))
                page.add(battleship_draw_board(page, opponent_view = False))


        if battleship_game_over:
                winner_text = "Berabere!"  # Normalde beraberlik olmaz ama şimdilik ekleyelim
                if battleship_winner == 1:
                    winner_text = "Oyuncu 1 Kazandı!"
                elif battleship_winner == 2:
                    winner_text = "Oyuncu 2 Kazandı!"
                page.add(
                    ft.Column([
                        ft.Text(winner_text, size=30, color="green"),
                        create_styled_button("Yeniden Oyna", lambda e: battleship_restart_game(page))
                    ], alignment=ft.MainAxisAlignment.CENTER)
                )

    page.update()
    #Tek oyunculu modda, sıra AI'daysa ve oyun bitmediyse:
    if mode == "single" and current_player == 2 and not battleship_game_over and not battleship_placing_ships:
      threading.Thread(target=battleship_ai_move, args=(page,), daemon = True).start()


def battleship_change_orientation(page):
    global battleship_ship_orientation
    battleship_ship_orientation = "V" if battleship_ship_orientation == "H" else "H"
    battleship_update_ui(page)


def battleship_restart_game(page, test_mode=False):
    global battleship_player_board, battleship_opponent_board, current_player, battleship_game_over, battleship_winner, battleship_placing_ships, battleship_current_ship, player_score, opponent_score, battleship_ai_board, battleship_ai_difficulty
    battleship_player_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)]
    battleship_opponent_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)]
    battleship_ai_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)] #AI board'u da sıfırla
    current_player = 1
    battleship_game_over = False
    battleship_winner = None
    battleship_placing_ships = True
    battleship_current_ship = 0
    player_score = 0
    opponent_score = 0
    battleship_ai_difficulty = "Orta" # Test modunda zorluk başlangıçta orta olsun
    game_started = True

    if mode == "multiplayer" and client_socket:
        battleship_send_game_state()
    if not test_mode:
        battleship_update_ui(page)


def battleship_send_game_state():
    global client_socket
    if client_socket:
        player_board_json = json.dumps(battleship_player_board)
        opponent_board_json = json.dumps(battleship_opponent_board)
        #Gemi yerleştirme durumu, o an yerleştirilen gemi, yönü gibi bilgiler de gönderilmeli.
        state = f"{player_board_json};{opponent_board_json};{player_score};{opponent_score};{current_player};{int(battleship_game_over)};{battleship_winner or 0};{int(game_started)};{int(battleship_placing_ships)};{battleship_current_ship};{battleship_ship_orientation}"
        try:
            client_socket.send(state.encode())
        except Exception as e:
            print(f"Battleship durumu gönderme hatası: {e}")

def battleship_receive_game_state(page):
    global battleship_player_board, battleship_opponent_board, player_score, opponent_score, current_player, battleship_game_over, battleship_winner, game_started, battleship_placing_ships, battleship_current_ship, battleship_ship_orientation

    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                player_board_json, opponent_board_json, ps, os, cp, go, w, gs, placing_ships, current_ship, ship_orientation = data.split(";")

                if is_server:
                  battleship_player_board = json.loads(player_board_json)
                  battleship_opponent_board = json.loads(opponent_board_json)
                  player_score, opponent_score = int(ps), int(os)
                else: #Client iseniz, tam tersi
                  battleship_opponent_board = json.loads(player_board_json) #Rakip
                  battleship_player_board = json.loads(opponent_board_json) #Kendi
                  player_score, opponent_score = int(os), int(ps)

                current_player = int(cp)
                battleship_game_over = bool(int(go))
                battleship_winner = int(w) if w != "0" else None
                game_started = bool(int(gs))
                battleship_current_ship = int(current_ship)
                battleship_ship_orientation = ship_orientation


                battleship_update_ui(page)

        except Exception as e:
            if client_socket:
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
            print(f"Battleship veri alma hatası: {e}")
            break



# --- Seviye Belirleme Testi ---

def determine_difficulty(game_name, page):
    """Oyuncunun seviyesini belirlemek için bir test oyunu oynatır ve AI zorluğunu ayarlar."""
    global current_player, player_score, opponent_score, game_started

    # Oyun değişkenlerini sıfırla
    current_player = 1
    player_score = 0
    opponent_score = 0
    game_started = True # Test oyununu başlat

    # Test için geçici oyun durumu (örneğin, daha az taş veya daha küçük tahta)
    if game_name == "Nim":
        nim_restart_game(page, test_mode=True)
        nim_update_ui(page)  # Test modunda UI'yi hemen güncelle
    elif game_name == "Mancala":
        mancala_restart_game(page, test_mode=True)
        mancala_update_ui(page)
    elif game_name == "Dots and Boxes":
        dots_restart_game(page, test_mode=True)
        dots_update_ui(page)
    elif game_name == "Connect Four":
        connect_four_restart_game(page, test_mode=True)
        connect_four_update_ui(page)
    elif game_name == "Battleship":
        battleship_restart_game(page, test_mode = True)
        battleship_update_ui(page) #Test için UI
    # Diğer oyunlar için de eklenecek...


    # Test oyununu ana döngüde oynat.  Zamanlamayı ve güncellemeyi burada yap.
    def run_test_game():
      nonlocal game_name  # game_name'i nonlocal olarak işaretle

      if game_name == "Nim":
        while not nim_game_over:
          if current_player == 1:
            # Kullanıcının hamlesini bekle (UI güncellemeleri zaten yapılıyor)
            time.sleep(0.1)  # Çok kısa bir bekleme (gerekiyorsa)
          else:
              nim_ai_move(page)  # AI'nın hamlesini yap
              time.sleep(1)  # AI'nın hamlesi için bekleme süresi
      elif game_name == "Mancala":
            while not mancala_game_over:
                if current_player == 1:
                    time.sleep(0.1)
                else:
                    mancala_ai_move(page)
                    time.sleep(1)
      elif game_name == "Dots and Boxes":
          while not dots_game_over:
            if current_player == 1:
              time.sleep(0.1)
            else:
              dots_ai_move(page)
              time.sleep(1)
      elif game_name == "Connect Four":
        while not connect_four_game_over:
            if current_player == 1:
                time.sleep(0.1)
            else:
                connect_four_ai_move(page)
                time.sleep(1)
      elif game_name == "Battleship":
        while not battleship_game_over:
            if current_player == 1:
                time.sleep(0.1)
            else:
                if not battleship_placing_ships:  # AI sadece oynarken hamle yapsın
                    battleship_ai_move(page)
                time.sleep(1)
        # Gemi yerleştirme aşamasında AI'nın bir şey yapmasına gerek yok.

      # Diğer oyunlar için de benzer döngüler eklenecek.

      # Test oyunu bittikten sonra zorluğu belirle.
      determine_difficulty_after_test(game_name, page)

    # Test oyununu ayrı bir thread'de çalıştır.
    threading.Thread(target=run_test_game, daemon=True).start()



def determine_difficulty_after_test(game_name, page):
    """Test oyunu bittikten sonra zorluk seviyesini belirler ve ayarlar."""

    difficulty = "Orta"

    if game_name == "Nim":
      if nim_winner == 1:
          difficulty = "Zor"
      elif player_score > opponent_score * 2:
            difficulty = "Zor"
      elif player_score < opponent_score and nim_piles != [1,1,1]:
          difficulty = "Kolay"
      nim_ai_difficulty = difficulty  # Zorluğu ayarla
      nim_restart_game(page) # Normal oyunu başlat
      nim_update_ui(page)

    elif game_name == "Mancala":
        if mancala_winner == 1:
          difficulty = "Zor"
        elif player_score > opponent_score + 10:
          difficulty = "Zor"
        elif player_score < opponent_score - 10:
          difficulty = "Kolay"
        mancala_ai_difficulty = difficulty
        mancala_restart_game(page)
        mancala_update_ui(page)

    elif game_name == "Dots and Boxes":
        if dots_winner == 1:
            difficulty = "Zor"
        elif player_score > opponent_score + 3:
            difficulty = "Zor"
        elif player_score < opponent_score -3:
            difficulty = "Kolay"
        dots_ai_difficulty = difficulty
        dots_restart_game(page)
        dots_update_ui(page)
    elif game_name == "Connect Four":
        if connect_four_winner == 1:
          difficulty = "Zor"
        elif player_score > opponent_score * 2:
            difficulty = "Zor"
        elif player_score < opponent_score:
            difficulty = "Kolay"
        connect_four_ai_difficulty = difficulty
        connect_four_restart_game(page)
        connect_four_update_ui(page)

    elif game_name == "Battleship":
        if battleship_winner == 1:
            difficulty = "Zor"
        elif player_score > opponent_score + 5:
            difficulty = "Zor"
        elif player_score < opponent_score:
            difficulty ="Kolay"
        battleship_ai_difficulty = difficulty
        battleship_restart_game(page)
        battleship_update_ui(page)


    #Diğer oyunlar için de eklenecek.

    page.show_snack_bar(ft.SnackBar(ft.Text(f"Seviyeniz belirlendi: {difficulty}", color=TEXT_COLOR), open=True))




# --- Ağ İletişimi Fonksiyonları ---

def start_server(page, port):
    global server_socket, client_socket, is_server, connection_link, game_started, current_player

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind(("0.0.0.0", port))
        server_socket.listen(1)
        ip = socket.gethostbyname(socket.gethostname())
        connection_link = f"{selected_game.lower()}://{ip}:{port}"
        is_server = True

        show_waiting_screen(page)

        def accept_connections():
            global client_socket, game_started, current_player
            try:
                client_socket, addr = server_socket.accept()
                page.show_snack_bar(ft.SnackBar(ft.Text(f"İstemci bağlandı: {addr}", color=TEXT_COLOR), open=True))
                game_started = True
                current_player = random.choice([1, 2])

                if selected_game == "Nim":
                    nim_send_game_state()
                    nim_update_ui(page)
                    threading.Thread(target=nim_receive_game_state, args=(page,), daemon=True).start()
                elif selected_game == "Mancala":
                    mancala_send_game_state()
                    mancala_update_ui(page)
                    threading.Thread(target=mancala_receive_game_state, args=(page,), daemon=True).start()
                elif selected_game == "Dots and Boxes":
                    dots_send_game_state()
                    dots_update_ui(page)
                    threading.Thread(target=dots_receive_game_state, args=(page,), daemon = True).start()
                elif selected_game == "Connect Four":
                    connect_four_send_game_state()
                    connect_four_update_ui(page)
                    threading.Thread(target=connect_four_receive_game_state, args=(page,), daemon = True).start()
                elif selected_game == "Battleship":
                    battleship_send_game_state()
                    battleship_update_ui(page)
                    threading.Thread(target=battleship_receive_game_state, args=(page,), daemon=True).start()

                # Diğer oyunlar için buraya eklenecek

            except Exception as e:
                 if server_socket:
                    page.show_snack_bar(ft.SnackBar(ft.Text(f"Sunucu kabul hatası: {e}", color=TEXT_COLOR), open=True))


        threading.Thread(target=accept_connections, daemon=True).start()


    except Exception as e:
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Sunucu başlatma hatası: {e}", color=TEXT_COLOR), open=True))



def start_client(ip, port, page):
    global client_socket, connection_link, game_started

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((ip, port))
        connection_link = ""
        page.show_snack_bar(ft.SnackBar(ft.Text("Sunucuya bağlanıldı!", color=TEXT_COLOR), open=True))

        if selected_game == "Nim":
            game_started = True
            nim_update_ui(page)
            threading.Thread(target=nim_receive_game_state, args=(page,), daemon=True).start()
        elif selected_game == "Mancala":
            game_started = True
            mancala_update_ui(page)
            threading.Thread(target=mancala_receive_game_state, args=(page,), daemon=True).start()
        elif selected_game == "Dots and Boxes":
            game_started = True
            dots_update_ui(page)
            threading.Thread(target=dots_receive_game_state, args=(page,), daemon = True).start()
        elif selected_game == "Connect Four":
            game_started = True
            connect_four_update_ui(page)
            threading.Thread(target=connect_four_receive_game_state, args=(page,), daemon=True).start()
        elif selected_game == "Battleship":
            game_started = True
            battleship_update_ui(page)
            threading.Thread(target=battleship_receive_game_state, args=(page,), daemon=True).start()
        # DİĞER OYUNLAR İÇİN BURAYA EKLENECEK

    except Exception as e:
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
        print(f"İstemci bağlantı hatası: {selected_game}, {ip}:{port}, {e}")


def show_connect_input(page):
    input_field = ft.TextField(label="Link veya IP girin", width=300)
    connect_button = create_styled_button("Bağlan", lambda e: connect_to_server(input_field.value, page))
    page.controls.clear()
    page.add(
        ft.Column([
            ft.Text("Bağlantı Linki Girin", size=30, color=TEXT_COLOR),
            input_field,
            connect_button,
            create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40) # Geri butonu
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def connect_to_server(ip_str, page):
    global mode
    mode = "multiplayer"
    try:
        if "://" in ip_str:
            game_name, address = ip_str.split("://")
            ip, port_str = address.split(":")
            port = int(port_str)
        else:
            ip = ip_str
            port = GAME_PORTS[selected_game]

        threading.Thread(target=start_client, args=(ip, port, page), daemon=True).start()

    except Exception as e:
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Hatalı giriş: {e}", color=TEXT_COLOR), open=True))



# --- Bekleme Ekranı ---
def show_waiting_screen(page):
    page.controls.clear()
    page.add(
        ft.Column([
            ft.Text(f"{selected_game} - Sunucu Bekleme Ekranı", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
            ft.Text(f"Bağlantı Linki: {connection_link}", size=16, color=TEXT_COLOR),
            ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
            ft.ProgressRing(color=PRIMARY_COLOR),
             create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40) # Geri butonu
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

# --- Mod ve Oyun Seçim Ekranları ---

def set_mode(selected_mode, page):
    global mode
    if selected_mode == "single":
        mode = "single"
        if selected_game == "Nim":
            determine_difficulty("Nim", page)
        elif selected_game == "Mancala":
            determine_difficulty("Mancala", page)
        elif selected_game == "Dots and Boxes":
            determine_difficulty("Dots and Boxes", page)
        elif selected_game == "Connect Four":
            determine_difficulty("Connect Four", page)
        elif selected_game == "Battleship":
            determine_difficulty("Battleship", page)
        # DİĞER OYUNLAR İÇİN BURAYA EKLENECEK

    elif selected_mode == "multiplayer_server":
        mode = "multiplayer"
        port = GAME_PORTS[selected_game]
        start_server(page, port)

    elif selected_mode == "multiplayer_client":
        mode = "multiplayer"
        show_connect_input(page)


def mode_selection_screen(game, page):
    global selected_game
    selected_game = game
    page.route = f"/mode_selection/{game}" # Route'u güncelle
    page.controls.clear()
    page.add(ft.Text(f"{game} - Mod Seçimi", size=40, weight=ft.FontWeight.BOLD, color=TEXT_COLOR))
    page.add(
        ft.Column([
            create_styled_button("Tek Oyunculu", lambda e: set_mode("single", page)),
            create_styled_button("Sunucu Ol (Çok Oyunculu)", lambda e: set_mode("multiplayer_server", page), color="green"),
            create_styled_button("Bağlan (Çok Oyunculu)", lambda e: set_mode("multiplayer_client", page), color="orange"),
            create_styled_button("< Geri", lambda e: go_back(page), color="grey", width=100, height=40) # Geri butonu
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def game_selection_screen(page):
    page.route = "/game_selection" # Route'u güncelle
    page.controls.clear()
    page.add(ft.Text("Oyun Seçimi", size=40, weight=ft.FontWeight.BOLD, color=TEXT_COLOR))
    page.add(
        ft.Column([
            create_styled_button("Nim", lambda e: mode_selection_screen("Nim", page)),
            create_styled_button("Mancala", lambda e: mode_selection_screen("Mancala", page)),
            create_styled_button("Dots and Boxes", lambda e: mode_selection_screen("Dots and Boxes", page)),
            create_styled_button("Connect Four", lambda e: mode_selection_screen("Connect Four", page)),
            create_styled_button("Battleship", lambda e: mode_selection_screen("Battleship", page)),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()


def main(page: ft.Page):
    page.title = "Çoklu Zeka Oyunları"
    page.bgcolor = "white"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    game_selection_screen(page)

ft.app(target=main)
                