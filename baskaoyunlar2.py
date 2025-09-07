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
        page.add(ft.SnackBar(ft.Text("Sadece bir yığından taş seçebilirsiniz!", color=TEXT_COLOR), open=True))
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
        page.add(ft.SnackBar(ft.Text(f"En fazla {NIM_MAX_SELECTABLE_STONES} taş seçebilirsiniz!", color=TEXT_COLOR), open=True))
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
        page.add(ft.SnackBar(ft.Text("Taş seçmediniz!", color=TEXT_COLOR), open=True))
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
    else:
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
                page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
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

def nim_restart_game(page):
    global nim_piles, player_score, opponent_score, current_player, nim_game_over, nim_winner, nim_selected_stones, game_started
    nim_piles = [3, 5, 7]
    player_score = 0
    opponent_score = 0
    current_player = random.choice([1, 2])
    nim_game_over = False
    nim_winner = None
    nim_selected_stones = []
    game_started = True
    if mode == "multiplayer" and client_socket:
        nim_send_game_state()
    nim_update_ui(page)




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

        # Bekleme ekranını göster
        show_waiting_screen(page)

        def accept_connections():
            global client_socket, game_started, current_player
            try:
                client_socket, addr = server_socket.accept()
                page.add(ft.SnackBar(ft.Text(f"İstemci bağlandı: {addr}", color=TEXT_COLOR), open=True))
                game_started = True
                current_player = random.choice([1, 2])

                if selected_game == "Nim":
                    nim_send_game_state()
                    nim_update_ui(page)  # Oyun ekranına geç
                    threading.Thread(target=nim_receive_game_state, args=(page,), daemon=True).start()
                # Diğer oyunlar için buraya eklenecek

            except Exception as e:
                 if server_socket:
                    page.add(ft.SnackBar(ft.Text(f"Sunucu kabul hatası: {e}", color=TEXT_COLOR), open=True))


        threading.Thread(target=accept_connections, daemon=True).start()


    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Sunucu başlatma hatası: {e}", color=TEXT_COLOR), open=True))



def start_client(ip, port, page):
    global client_socket, connection_link, game_started

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((ip, port))
        connection_link = ""
        page.add(ft.SnackBar(ft.Text("Sunucuya bağlanıldı!", color=TEXT_COLOR), open=True))

        if selected_game == "Nim":
            game_started = True
            nim_update_ui(page)
            threading.Thread(target=nim_receive_game_state, args=(page,), daemon=True).start()
        # DİĞER OYUNLAR İÇİN BURAYA EKLENECEK

    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR), open=True))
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
        page.add(ft.SnackBar(ft.Text(f"Hatalı giriş: {e}", color=TEXT_COLOR), open=True))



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
            nim_update_ui(page)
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