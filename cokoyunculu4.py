import flet as ft
import sys
import time
import random
import socket
import threading
import json

# Oyun durumu
piles = [3, 5, 7]
current_player = 1
game_over = False
winner = None
selected_stones = []
selected_pile = None
MAX_SELECTABLE_STONES = 3
player_score = 0
opponent_score = 0
mode = None
server_socket = None
client_socket = None
is_server = False
connection_link = ""
game_started = False

# Flet yardımcı fonksiyonları
def draw_piles(page):
    pile_controls = []
    for i, pile in enumerate(piles):
        pile_column = ft.Column(spacing=20, alignment=ft.MainAxisAlignment.CENTER)
        for j in range(pile):
            stone = ft.ElevatedButton(
                "",
                width=40,
                height=40,
                bgcolor="brown" if (i, j) not in selected_stones else "green",
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    elevation=5,
                    animation_duration=300,
                    padding=0,
                    bgcolor={"hovered": "brown700" if (i, j) not in selected_stones else "green700", "": "brown" if (i, j) not in selected_stones else "green"}
                ),
                on_click=lambda e, pile_idx=i, stone_idx=j: select_stone(pile_idx, stone_idx, page),
                disabled=not game_started or game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1)))
            )
            pile_column.controls.append(stone)
        pile_controls.append(ft.Container(
            content=pile_column,
            alignment=ft.alignment.center,
            width=100,
            left=200 + i * 200
        ))
    return pile_controls

def select_stone(pile_idx, stone_idx, page):
    global selected_pile, selected_stones, player_score
    if not game_started or game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))):
        return

    if selected_pile is None:
        selected_pile = pile_idx
    if pile_idx != selected_pile:
        page.add(ft.SnackBar(ft.Text("Sadece bir yığından taş seçebilirsiniz!"), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score -= 5
        update_ui(page)
        return

    stone = (pile_idx, stone_idx)
    if stone in selected_stones:
        selected_stones.remove(stone)
    elif len(selected_stones) < MAX_SELECTABLE_STONES:
        selected_stones.append(stone)
    else:
        page.add(ft.SnackBar(ft.Text(f"En fazla {MAX_SELECTABLE_STONES} taş seçebilirsiniz!"), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score -= 5

    if not selected_stones:
        selected_pile = None
    if mode == "multiplayer" and client_socket:
        send_game_state()
    update_ui(page)

def confirm_selection(page):
    global current_player, game_over, winner, selected_stones, selected_pile, player_score, opponent_score
    if not selected_stones:
        page.add(ft.SnackBar(ft.Text("Taş seçmediniz!"), open=True))
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score -= 5
        update_ui(page)
        return

    total_stones_before_move = sum(piles)
    for pile_index, _ in selected_stones:
        piles[pile_index] -= 1

    is_final_move = total_stones_before_move == len(selected_stones)
    if is_final_move:
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score += 20
        else:
            opponent_score += 20
        game_over = True
        winner = current_player
    else:
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score += 10
        else:
            opponent_score += 10

    selected_stones.clear()
    selected_pile = None
    current_player = 2 if current_player == 1 else 1
    if mode == "multiplayer" and client_socket:
        send_game_state()
    update_ui(page)

def ai_move(page):
    global current_player, game_over, winner, opponent_score
    time.sleep(1)
    nim_sum = 0
    for pile in piles:
        nim_sum ^= pile

    total_stones_before_move = sum(piles)
    if nim_sum != 0:
        for i, pile in enumerate(piles):
            target_pile = pile ^ nim_sum
            if target_pile < pile:
                stones_to_remove = min(pile - target_pile, MAX_SELECTABLE_STONES)
                piles[i] -= stones_to_remove
                if total_stones_before_move == stones_to_remove:
                    opponent_score += 20
                    game_over = True
                    winner = 2
                else:
                    opponent_score += 10
                break
    else:
        non_empty_piles = [(i, pile) for i, pile in enumerate(piles) if pile > 0]
        pile_index, pile_size = random.choice(non_empty_piles)
        stones_to_remove = random.randint(1, min(MAX_SELECTABLE_STONES, pile_size))
        piles[pile_index] -= stones_to_remove
        if total_stones_before_move == stones_to_remove:
            opponent_score += 20
            game_over = True
            winner = 2
        else:
            opponent_score += 10
    current_player = 1
    update_ui(page)

def send_game_state():
    global client_socket
    state = f"{piles[0]},{piles[1]},{piles[2]},{player_score},{opponent_score},{current_player},{int(game_over)},{winner or 0},{json.dumps(selected_stones)},{int(game_started)}"
    try:
        client_socket.send(state.encode())
    except Exception as e:
        print(f"Durum gönderme hatası: {e}")

def receive_game_state(page):
    global piles, player_score, opponent_score, current_player, game_over, winner, selected_stones, game_started
    while True:
        try:
            data = client_socket.recv(1024).decode()
            if data:
                p1, p2, p3, ps, os, cp, go, w, sel, gs = data.split(",", 9)
                piles = [int(p1), int(p2), int(p3)]
                if is_server:
                    player_score, opponent_score = int(ps), int(os)
                else:
                    player_score, opponent_score = int(os), int(ps)
                current_player = int(cp)
                game_over = bool(int(go))
                winner = int(w) if w != "0" else None
                selected_stones = json.loads(sel)
                game_started = bool(int(gs))
                if is_server and not game_started and client_socket:
                    game_started = True
                    current_player = random.choice([1, 2])
                    send_game_state()
                update_ui(page)
        except Exception as e:
            page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}"), open=True))
            break

def start_server(page):
    global server_socket, client_socket, is_server, connection_link, game_started
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind(("0.0.0.0", 5555))
        server_socket.listen(1)
        ip = socket.gethostbyname(socket.gethostname())
        connection_link = f"nim://{ip}:5555"
        is_server = True
        update_ui(page)  # Bekleme odasına gir
        page.add(ft.SnackBar(ft.Text("Sunucu başlatıldı, istemci bekleniyor..."), open=True))
        client_socket, addr = server_socket.accept()
        page.add(ft.SnackBar(ft.Text(f"İstemci bağlandı: {addr}"), open=True))
        game_started = True  # İstemci bağlandığında oyunu başlat
        current_player = random.choice([1, 2])  # Rastgele başlangıç
        send_game_state()  # İlk durumu istemciye gönder
        threading.Thread(target=receive_game_state, args=(page,), daemon=True).start()
    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Sunucu başlatma hatası: {e}"), open=True))

def start_client(ip, page):
    global client_socket, connection_link, game_started
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((ip, 5555))
        connection_link = ""
        page.add(ft.SnackBar(ft.Text("Sunucuya bağlanıldı!"), open=True))
        threading.Thread(target=receive_game_state, args=(page,), daemon=True).start()
    except Exception as e:
        page.add(ft.SnackBar(ft.Text(f"Bağlantı hatası: {e}"), open=True))

def update_ui(page):
    page.controls.clear()
    if mode == "multiplayer" and not game_started and is_server:
        page.add(
            ft.Column([
                ft.Text("Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color="black"),
                ft.Text(f"Link: {connection_link}", size=16),
                ft.Text("Diğer oyuncunun bağlanmasını bekliyoruz...", size=20, color="blue")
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
                controls=draw_piles(page),
                width=800,
                height=400
            )
        )
        page.add(
            ft.ElevatedButton(
                "Onayla",
                on_click=lambda e: confirm_selection(page),
                bgcolor="black",
                color="white",
                disabled=not game_started or game_over or (mode == "multiplayer" and ((is_server and current_player == 2) or (not is_server and current_player == 1))),
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=10),
                    elevation=5,
                    animation_duration=300,
                    padding=20
                )
            )
        )
        if connection_link and is_server:
            page.add(ft.Text(f"Link: {connection_link}", size=16))
        if game_over:
            page.add(
                ft.Column([
                    ft.Text(f"Oyun Bitti! Kazanan: {'Oyuncu' if winner == 1 else 'Rakip'}", size=30, color="green"),
                    ft.Text(f"Son Puan: {player_score} - {opponent_score}", size=20, color="blue"),
                    ft.ElevatedButton(
                        "Yeniden Oyna",
                        on_click=lambda e: restart_game(page),
                        bgcolor="blue",
                        color="white",
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=10),
                            elevation=5,
                            animation_duration=300,
                            padding=20
                        )
                    )
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
    page.update()
    if mode == "single" and current_player == 2 and not game_over:
        threading.Thread(target=ai_move, args=(page,), daemon=True).start()

def restart_game(page):
    global piles, player_score, opponent_score, current_player, game_over, winner, selected_stones, game_started
    piles = [3, 5, 7]
    player_score = 0
    opponent_score = 0
    current_player = random.choice([1, 2])
    game_over = False
    winner = None
    selected_stones.clear()
    game_started = True
    if mode == "multiplayer" and client_socket:
        send_game_state()
    update_ui(page)

def mode_selection_screen(page):
    global mode, connection_link

    def on_hover(e):
        e.control.scale = 1.1 if e.data == "true" else 1.0
        e.control.update()

    page.controls.clear()
    page.add(
        ft.Text("Mod Seçimi", size=40, weight=ft.FontWeight.BOLD, color="black", text_align=ft.TextAlign.CENTER)
    )
    page.add(
        ft.Column([
            ft.ElevatedButton(
                "Tek Oyunculu",
                width=250,
                height=60,
                bgcolor="blue",
                color="white",
                on_click=lambda e: set_mode("single", page),
                on_hover=on_hover,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=15),
                    elevation=5,
                    animation_duration=300,
                    padding=20,
                    bgcolor={"hovered": "blue700", "": "blue500"}
                )
            ),
            ft.ElevatedButton(
                "Sunucu Ol",
                width=250,
                height=60,
                bgcolor="green",
                color="white",
                on_click=lambda e: set_mode("multiplayer_server", page),
                on_hover=on_hover,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=15),
                    elevation=5,
                    animation_duration=300,
                    padding=20,
                    bgcolor={"hovered": "green700", "": "green500"}
                )
            ),
            ft.ElevatedButton(
                "Bağlan",
                width=250,
                height=60,
                bgcolor="orange",
                color="white",
                on_click=lambda e: show_connect_input(page),
                on_hover=on_hover,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=15),
                    elevation=5,
                    animation_duration=300,
                    padding=20,
                    bgcolor={"hovered": "orange700", "": "orange500"}
                )
            )
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    if connection_link:
        page.add(ft.Text(f"Link: {connection_link}", size=16, text_align=ft.TextAlign.CENTER))
    page.update()

def set_mode(selected_mode, page):
    global mode
    if selected_mode == "single":
        mode = "single"
        update_ui(page)
    elif selected_mode == "multiplayer_server":
        mode = "multiplayer"
        threading.Thread(target=start_server, args=(page,), daemon=True).start()
        while not connection_link:  # Link oluşana kadar bekle
            time.sleep(0.1)

def show_connect_input(page):
    input_field = ft.TextField(label="Link veya IP girin", width=300)
    connect_button = ft.ElevatedButton(
        "Bağlan",
        bgcolor="blue",
        color="white",
        on_click=lambda e: connect_to_server(input_field.value, page),
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            elevation=5,
            animation_duration=300,
            padding=20
        )
    )
    page.controls.clear()
    page.add(
        ft.Column([
            ft.Text("Bağlantı Linki Girin", size=30, color="black"),
            input_field,
            connect_button
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
    )
    page.update()

def connect_to_server(ip, page):
    global mode
    mode = "multiplayer"
    ip = ip.split("://")[1].split(":")[0] if "://" in ip else ip
    threading.Thread(target=start_client, args=(ip, page), daemon=True).start()

def main(page: ft.Page):
    page.title = "Nim Oyunu"
    page.bgcolor = "white"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    mode_selection_screen(page)

ft.app(target=main)