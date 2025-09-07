import flet as ft
import sys
import time
import random
import socket
import threading
import json
from game_statistics import GameStatistics  # Add import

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
game_start_time = None  # Add variable for tracking game duration
move_times = []  # Add list for tracking move times

server_socket = None
client_socket = None

# Initialize statistics system
stats_system = GameStatistics()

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
mancala_selected_pit = None #Mancala için seçili kuyu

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
battleship_ai_board = [[0] * BATTLESHIP_COLS for _ in range(BATTLESHIP_ROWS)] #Yapay zeka için tahta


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
            client_socket = None
        if server_socket:
            server_socket.close()
            server_socket = None
        game_started = False
        is_server = False
        print("Bağlantı başarıyla kapatıldı.")
    except Exception as e:
        print(f"Bağlantı koparma hatası: {e}")


# --- Bağlantı Kurma Fonksiyonları ---
def start_server(page, port):
    global server_socket, is_server, connection_link
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind(('', port))
        server_socket.listen(1)
        is_server = True
        
        # Bağlantı bilgilerini göster
        host_name = socket.gethostname()
        host_ip = socket.gethostbyname(host_name)
        connection_link = f"{host_ip}:{port}"
        
        # Bağlantı bekleme ekranını göster
        show_waiting_screen(page)
        
        # Bağlantı kabul etme işlemini ayrı bir thread'de başlat
        accept_thread = threading.Thread(target=accept_connections, args=(page,))
        accept_thread.daemon = True
        accept_thread.start()
        
    except Exception as e:
        print(f"Sunucu başlatma hatası: {e}")
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Sunucu başlatma hatası: {e}"), open=True))
        disconnect()

def accept_connections(page):
    global client_socket, game_started
    try:
        print("Bağlantı bekleniyor...")
        client_socket, _ = server_socket.accept()
        print("Bağlantı kabul edildi!")
        game_started = True
        
        # Oyun ekranını göster
        page.clean()
        if selected_game == "Nim":
            nim_draw_board(page)
        elif selected_game == "Mancala":
            mancala_draw_board(page)
        elif selected_game == "Dots and Boxes":
            dots_draw_board(page)
        elif selected_game == "Connect Four":
            connect_four_draw_board(page)
        elif selected_game == "Battleship":
            battleship_draw_board(page)
        
        # Veri alma işlemini başlat
        receive_thread = threading.Thread(target=receive_game_data, args=(page,))
        receive_thread.daemon = True
        receive_thread.start()
        
    except Exception as e:
        print(f"Bağlantı kabul hatası: {e}")
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı kabul hatası: {e}"), open=True))
        disconnect()

def start_client(ip, port, page):
    global client_socket, is_server, game_started
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((ip, port))
        is_server = False
        game_started = True
        print("Sunucuya bağlanıldı!")
        
        # Oyun ekranını göster
        page.clean()
        if selected_game == "Nim":
            nim_draw_board(page)
        elif selected_game == "Mancala":
            mancala_draw_board(page)
        elif selected_game == "Dots and Boxes":
            dots_draw_board(page)
        elif selected_game == "Connect Four":
            connect_four_draw_board(page)
        elif selected_game == "Battleship":
            battleship_draw_board(page)
        
        # Veri alma işlemini başlat
        receive_thread = threading.Thread(target=receive_game_data, args=(page,))
        receive_thread.daemon = True
        receive_thread.start()
        
    except Exception as e:
        print(f"Sunucuya bağlanma hatası: {e}")
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Sunucuya bağlanma hatası: {e}"), open=True))
        disconnect()

def receive_game_data(page):
    global game_started, current_player
    try:
        while game_started:
            data = client_socket.recv(4096).decode()
            if not data:
                break
                
            game_data = json.loads(data)
            
            # Oyun verilerini güncelle
            if selected_game == "Nim":
                nim_receive_game_state(game_data, page)
            elif selected_game == "Mancala":
                mancala_receive_game_state(game_data, page)
            elif selected_game == "Dots and Boxes":
                dots_receive_game_state(game_data, page)
            elif selected_game == "Connect Four":
                connect_four_receive_game_state(data, page)
            elif selected_game == "Battleship":
                battleship_receive_game_state(game_data, page)
            
            # Sırayı değiştir
            current_player = 3 - current_player
            page.update()
            
    except Exception as e:
        print(f"Veri alma hatası: {e}")
        disconnect()
        page.show_snack_bar(ft.SnackBar(ft.Text(f"Bağlantı koptu: {e}"), open=True))

def send_game_data(game_data):
    try:
        if client_socket:
            data = json.dumps(game_data)
            client_socket.send(data.encode())
    except Exception as e:
        print(f"Veri gönderme hatası: {e}")
        disconnect()

# --- Nim Oyunu Fonksiyonları ---

def nim_draw_board(page):
    """Nim oyun tahtasını çizer"""
    page.clean()
    
    # Başlık ve durum bilgisi
    header = ft.Column(
        controls=[
            ft.Text("Nim Oyunu", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color=SECONDARY_COLOR
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )
    
    # Sıra ve skor bilgisi
    info_row = ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )
    
    # Yığınları çiz
    piles_row = nim_draw_piles(page)
    
    # Kontrol butonları
    control_row = ft.Row(
        controls=[
            ft.ElevatedButton(
                "Hamleyi Onayla",
                on_click=lambda e: nim_confirm_selection(page),
                disabled=not nim_selected_stones or not game_started or nim_game_over or 
                        (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                                  (not is_server and current_player == 1)))
            ),
            ft.ElevatedButton(
                "Seçimi Temizle",
                on_click=lambda e: nim_clear_selection(page),
                disabled=not nim_selected_stones
            )
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=20
    )
    
    # Geri butonu
    back_button = ft.ElevatedButton(
        "Ana Menüye Dön",
        on_click=lambda e: go_back(page)
    )
    
    # Ana düzen
    page.add(
        ft.Column(
            controls=[
                header,
                ft.Divider(),
                info_row,
                ft.Container(
                    content=piles_row,
                    margin=ft.margin.symmetric(vertical=20)
                ),
                control_row,
                ft.Divider(),
                back_button
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )
    )
    page.update()

def nim_draw_piles(page):
    """Nim yığınlarını çizer"""
    pile_controls = []
    for i, pile in enumerate(nim_piles):
        pile_column = ft.Column(
            controls=[
                ft.Text(f"Yığın {i+1}", size=16, weight=ft.FontWeight.BOLD),
                ft.Column(
                    controls=[
                        ft.ElevatedButton(
                            "",
                            width=40,
                            height=40,
                            bgcolor="brown" if (i, j) not in nim_selected_stones else SECONDARY_COLOR,
                            style=ft.ButtonStyle(
                                shape=ft.CircleBorder(),
                                elevation=5,
                                animation_duration=300,
                                padding=0,
                                bgcolor={
                                    "hovered": "brown700" if (i, j) not in nim_selected_stones else "green700",
                                    "": "brown" if (i, j) not in nim_selected_stones else SECONDARY_COLOR
                                }
                            ),
                            on_click=lambda e, pile_idx=i, stone_idx=j: nim_select_stone(pile_idx, stone_idx, page),
                            disabled=not game_started or nim_game_over or 
                                    (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                                              (not is_server and current_player == 1)))
                        )
                        for j in range(pile)
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            ],
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
        pile_controls.append(
            ft.Container(
                content=pile_column,
                padding=10,
                border=ft.border.all(1, "grey"),
                border_radius=10,
                width=150
            )
        )
    return ft.Row(
        controls=pile_controls,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=20
    )

def nim_select_stone(pile_idx, stone_idx, page):
    """Taş seçme işlemi"""
    global nim_selected_pile, nim_selected_stones
    
    # Sıra kontrolü
    if not game_started or nim_game_over or \
       (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                 (not is_server and current_player == 1))):
        return
    
    # Yığın kontrolü
    if nim_selected_pile is not None and pile_idx != nim_selected_pile:
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text("Sadece bir yığından taş seçebilirsiniz!"),
                bgcolor="red"
            )
        )
        return
    
    stone = (pile_idx, stone_idx)
    
    # Taş seçme/kaldırma
    if stone in nim_selected_stones:
        nim_selected_stones.remove(stone)
        if not nim_selected_stones:
            nim_selected_pile = None
    elif len(nim_selected_stones) < NIM_MAX_SELECTABLE_STONES:
        nim_selected_stones.append(stone)
        nim_selected_pile = pile_idx
    else:
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text(f"En fazla {NIM_MAX_SELECTABLE_STONES} taş seçebilirsiniz!"),
                bgcolor="red"
            )
        )
        return
    
    # Arayüzü güncelle
    nim_update_ui(page)

def nim_clear_selection(page):
    """Seçili taşları temizler"""
    global nim_selected_stones, nim_selected_pile
    nim_selected_stones = []
    nim_selected_pile = None
    nim_update_ui(page)

def nim_confirm_selection(page):
    """Seçilen hamleyi onaylar"""
    global nim_piles, current_player, nim_selected_stones, nim_selected_pile, nim_game_over, nim_winner, player_score
    
    if not nim_selected_stones:
        return
    
    # Seçili taşları kaldır
    pile_idx = nim_selected_pile
    stones_to_remove = sorted([stone[1] for stone in nim_selected_stones], reverse=True)
    stones_removed = len(stones_to_remove)
    
    for stone_idx in stones_to_remove:
        nim_piles[pile_idx] -= 1
    
    # Seçimleri temizle
    nim_selected_stones = []
    nim_selected_pile = None
    
    # Oyun bitti mi kontrol et
    total_stones = sum(nim_piles)
    if total_stones == 0:
        nim_game_over = True
        nim_winner = current_player
        # Son taşı alan oyuncu ekstra puan alır
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score += 20
        else:
            opponent_score += 20
    else:
        # Normal hamle puanı
        if (is_server and current_player == 1) or (not is_server and current_player == 2):
            player_score += stones_removed * 5  # Her taş için 5 puan
        else:
            opponent_score += stones_removed * 5
    
    # Sırayı değiştir
    current_player = 2 if current_player == 1 else 1
    
    # Çok oyunculu modda durumu gönder
    if mode == "multiplayer":
        nim_send_game_state()
    
    # Yapay zeka modunda ve sıra rakipteyse
    elif mode == "single" and current_player == 2:
        page.update()  # UI'ı güncelle
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text("Yapay zeka düşünüyor..."),
                bgcolor="orange",
                duration=1000
            )
        )
        # Yapay zeka hamlesini gecikmeli başlat
        threading.Thread(target=lambda: nim_ai_move(page), daemon=True).start()
    
    nim_update_ui(page)

def nim_update_ui(page):
    """Oyun arayüzünü günceller"""
    # Oyun durumunu kontrol et ve uygun mesajı göster
    if nim_game_over:
        winner_text = ""
        if nim_winner is not None:
            if (is_server and nim_winner == 1) or (not is_server and nim_winner == 2):
                winner_text = "Tebrikler! Kazandınız!"
                color = "green"
            else:
                winner_text = "Maalesef kaybettiniz!"
                color = "red"
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text(winner_text),
                    bgcolor=color,
                    duration=3000
                )
            )
    
    # Sıra değişiminde görsel geri bildirim
    elif game_started:
        is_my_turn = (is_server and current_player == 1) or (not is_server and current_player == 2)
        turn_text = "Sizin sıranız!" if is_my_turn else "Rakibin sırası..."
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text(turn_text),
                bgcolor="blue" if is_my_turn else "orange",
                duration=1000
            )
        )
    
    # Tahtayı yeniden çiz
    nim_draw_board(page)
    
    # Seçili taşları vurgula
    if nim_selected_stones:
        for pile_idx, stone_idx in nim_selected_stones:
            # Find the stone button in the UI and update its color
            pile_container = page.controls[0].controls[3].content.controls[pile_idx]
            stone_button = pile_container.content.controls[1].controls[stone_idx]
            stone_button.bgcolor = SECONDARY_COLOR
            stone_button.update()
    
    page.update()

def nim_ai_move(page):
    """Yapay zeka hamlesi yapar"""
    global current_player, nim_game_over, nim_winner, nim_piles, opponent_score

    # Yapay zeka düşünme animasyonu için kısa gecikme
    time.sleep(0.5)

    total_stones_before_move = sum(nim_piles)
    nim_sum = 0
    for pile in nim_piles:
        nim_sum ^= pile

    if nim_ai_difficulty == "Kolay":
        # Rastgele hamle yap
        non_empty_piles = [(i, pile) for i, pile in enumerate(nim_piles) if pile > 0]
        if non_empty_piles:
            pile_index, pile_size = random.choice(non_empty_piles)
            stones_to_remove = random.randint(1, min(NIM_MAX_SELECTABLE_STONES, pile_size))
            
            # Hamleyi görselleştir
            for i in range(stones_to_remove):
                nim_selected_stones.append((pile_index, pile_size - i - 1))
            nim_update_ui(page)
            time.sleep(0.5)  # Seçimi göster
            
            # Hamleyi uygula
            nim_piles[pile_index] -= stones_to_remove
            nim_selected_stones.clear()
            
            # Puanı güncelle
            if total_stones_before_move == stones_to_remove:
                opponent_score += 20  # Oyunu bitiren hamle
                nim_game_over = True
                nim_winner = 2
            else:
                opponent_score += stones_to_remove * 5  # Normal hamle puanı

    elif nim_ai_difficulty == "Orta":
        # Nim toplamı stratejisi
        made_move = False
        if nim_sum != 0:
            for i, pile in enumerate(nim_piles):
                target_pile = pile ^ nim_sum
                if target_pile < pile:
                    stones_to_remove = min(pile - target_pile, NIM_MAX_SELECTABLE_STONES)
                    
                    # Hamleyi görselleştir
                    for j in range(stones_to_remove):
                        nim_selected_stones.append((i, pile - j - 1))
                    nim_update_ui(page)
                    time.sleep(0.5)  # Seçimi göster
                    
                    # Hamleyi uygula
                    nim_piles[i] -= stones_to_remove
                    nim_selected_stones.clear()
                    made_move = True
                    
                    # Puanı güncelle
                    if total_stones_before_move == stones_to_remove:
                        opponent_score += 20  # Oyunu bitiren hamle
                        nim_game_over = True
                        nim_winner = 2
                    else:
                        opponent_score += stones_to_remove * 5  # Normal hamle puanı
                    break
        
        if not made_move:  # Nim toplamı 0 ise veya uygun hamle bulunamadıysa
            non_empty_piles = [(i, pile) for i, pile in enumerate(nim_piles) if pile > 0]
            if non_empty_piles:
                pile_index, pile_size = random.choice(non_empty_piles)
                stones_to_remove = random.randint(1, min(NIM_MAX_SELECTABLE_STONES, pile_size))
                if pile_size - stones_to_remove != 1 or pile_size <= 1:
                    # Hamleyi görselleştir
                    for i in range(stones_to_remove):
                        nim_selected_stones.append((pile_index, pile_size - i - 1))
                    nim_update_ui(page)
                    time.sleep(0.5)  # Seçimi göster
                    
                    # Hamleyi uygula
                    nim_piles[pile_index] -= stones_to_remove
                    nim_selected_stones.clear()
                    opponent_score += stones_to_remove * 5
                else:
                    # Hamleyi görselleştir
                    nim_selected_stones.append((pile_index, pile_size - 1))
                    nim_update_ui(page)
                    time.sleep(0.5)  # Seçimi göster
                    
                    # Hamleyi uygula
                    nim_piles[pile_index] -= 1
                    nim_selected_stones.clear()
                    opponent_score += 5

    elif nim_ai_difficulty == "Zor":
        # Minimax algoritması
        best_move = None
        best_score = -float('inf')
        
        for i, pile in enumerate(nim_piles):
            for j in range(1, min(NIM_MAX_SELECTABLE_STONES, pile) + 1):
                new_piles = nim_piles[:]
                new_piles[i] -= j
                score = minimax(new_piles, 3, False)  # Derinliği artırdık
                if score > best_score:
                    best_score = score
                    best_move = (i, j)
        
        if best_move:
            pile_index, stones_to_remove = best_move
            
            # Hamleyi görselleştir
            for i in range(stones_to_remove):
                nim_selected_stones.append((pile_index, nim_piles[pile_index] - i - 1))
            nim_update_ui(page)
            time.sleep(0.5)  # Seçimi göster
            
            # Hamleyi uygula
            nim_piles[pile_index] -= stones_to_remove
            nim_selected_stones.clear()
            
            # Puanı güncelle
            if total_stones_before_move == stones_to_remove:
                opponent_score += 20  # Oyunu bitiren hamle
                nim_game_over = True
                nim_winner = 2
            else:
                opponent_score += stones_to_remove * 5  # Normal hamle puanı

    current_player = 1
    nim_update_ui(page)



def nim_send_game_state():
    """Oyun durumunu karşı tarafa gönderir"""
    global client_socket
    if client_socket:
        try:
            state = {
                "piles": nim_piles,
                "player_score": player_score,
                "opponent_score": opponent_score,
                "current_player": current_player,
                "game_over": nim_game_over,
                "winner": nim_winner,
                "selected_stones": nim_selected_stones,
                "game_started": game_started,
                "timestamp": time.time()  # Senkronizasyon için zaman damgası
            }
            client_socket.send(json.dumps(state).encode())
        except Exception as e:
            print(f"Nim durumu gönderme hatası: {e}")

def nim_receive_game_state(page):
    """Karşı taraftan gelen oyun durumunu alır ve uygular"""
    global nim_piles, player_score, opponent_score, current_player, nim_game_over
    global nim_winner, nim_selected_stones, game_started, last_state_timestamp

    while True:
        try:
            data = client_socket.recv(4096).decode()  # Buffer boyutunu artırdık
            if data:
                try:
                    state = json.loads(data)
                    
                    # Zaman damgası kontrolü - eski durumları yoksay
                    if not hasattr(nim_receive_game_state, 'last_state_timestamp'):
                        nim_receive_game_state.last_state_timestamp = 0
                    
                    if state.get('timestamp', 0) <= nim_receive_game_state.last_state_timestamp:
                        continue
                    
                    nim_receive_game_state.last_state_timestamp = state.get('timestamp', 0)
                    
                    # Durumu güncelle
                    nim_piles = state["piles"]
                    if is_server:
                        player_score, opponent_score = state["player_score"], state["opponent_score"]
                    else:
                        player_score, opponent_score = state["opponent_score"], state["player_score"]
                    current_player = state["current_player"]
                    nim_game_over = state["game_over"]
                    nim_winner = state["winner"]
                    nim_selected_stones = state["selected_stones"]
                    game_started = state["game_started"]
                    
                    # UI'ı güncelle
                    page.update()
                    nim_update_ui(page)
                    
                except json.JSONDecodeError as e:
                    print(f"JSON çözümleme hatası: {e}")
                    continue
                
        except Exception as e:
            if client_socket:
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text(f"Bağlantı hatası: {e}", color=TEXT_COLOR),
                        bgcolor="red",
                        duration=3000
                    )
                )
            print(f"Nim veri alma hatası: {e}")
            break

def nim_handle_disconnect(page):
    """Bağlantı koptuğunda yapılacak işlemler"""
    global game_started, nim_game_over
    
    game_started = False
    nim_game_over = True
    
    page.show_snack_bar(
        ft.SnackBar(
            content=ft.Text("Bağlantı koptu! Oyun sonlandırıldı.", color=TEXT_COLOR),
            bgcolor="red",
            duration=5000
        )
    )
    
    # Ana menüye dön
    go_back(page)

def mancala_draw_board(page):
    """Mancala oyun tahtasını çizer"""
    page.clean()
    
    # Başlık ve durum bilgisi
    header = ft.Column(
        controls=[
            ft.Text("Mancala", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color=SECONDARY_COLOR
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )
    
    # Sıra ve skor bilgisi
    info_row = ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    def create_pit(pit_index, stones):
        global mancala_selected_pit
        stone_icons = []
        for _ in range(stones):
            stone_icons.append(
                ft.Icon(name=ft.icons.CIRCLE, color="brown", size=15))

        def pit_click(e):
            global mancala_selected_pit
            if not game_started or mancala_game_over:
                return

            # Doğru oyuncunun kuyusuna tıklandı mı?
            correct_player_pit = (current_player == 1 and pit_index <= 5) or (
                        current_player == 2 and 7 <= pit_index <= 12)
            if not correct_player_pit or (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                                                    (not is_server and current_player == 1))):
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text("Sıra sizde değil veya yanlış kuyu seçtiniz!", color=TEXT_COLOR),
                        bgcolor="red",
                        duration=2000
                    )
                )
                return

            if mancala_selected_pit is None:  # İlk tıklama
                if mancala_board[pit_index] > 0:
                    mancala_selected_pit = pit_index
                    # Seçili kuyuyu vurgula
                    e.control.border = ft.border.all(3, PRIMARY_COLOR)
                    e.control.update()
                    page.show_snack_bar(
                        ft.SnackBar(
                            content=ft.Text("Taşları taşımak için hedef kuyuyu seçin.", color=TEXT_COLOR),
                            bgcolor="blue",
                            duration=2000
                        )
                    )
            else:  # İkinci tıklama
                if mancala_selected_pit != pit_index:  # Aynı kuyu değilse
                    # Hamleyi yap
                    mancala_make_move(mancala_selected_pit, page, destination_pit=pit_index)
                    mancala_selected_pit = None
                else:  # Aynı kuyuya tekrar tıklandıysa, seçimi iptal et
                    mancala_selected_pit = None
                    e.control.border = ft.border.all(2, "grey")
                    e.control.update()

        return ft.Container(
            content=ft.Stack(controls=stone_icons),
            width=70,
            height=70,
            bgcolor="yellow",
            border_radius=10,
            on_click=pit_click,
            alignment=ft.alignment.center,
            border=ft.border.all(width=2, color="grey"),
            animate_opacity=300
        )

    # Oyuncu 2'nin kuyuları (üst sıra)
    player2_pits = ft.Row(
        controls=[create_pit(12 - i, mancala_board[12 - i]) for i in range(6)],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # Hazineler
    player1_store = ft.Container(
        content=ft.Stack(
            controls=[
                ft.Text(str(mancala_board[6]), size=24),
                ft.Stack(
                    controls=[ft.Icon(name=ft.icons.CIRCLE, color="brown", size=15) for _ in range(mancala_board[6])],
                    alignment=ft.alignment.center
                )
            ]
        ),
        width=70,
        height=120,
        alignment=ft.alignment.center,
        bgcolor="lightblue",
        border_radius=10,
    )
    
    player2_store = ft.Container(
        content=ft.Stack(
            controls=[
                ft.Text(str(mancala_board[13]), size=24),
                ft.Stack(
                    controls=[ft.Icon(name=ft.icons.CIRCLE, color="brown", size=15) for _ in range(mancala_board[13])],
                    alignment=ft.alignment.center
                )
            ]
        ),
        width=70,
        height=120,
        alignment=ft.alignment.center,
        bgcolor="lightgreen",
        border_radius=10,
    )

    # Oyuncu 1'in kuyuları (alt sıra)
    player1_pits = ft.Row(
        controls=[create_pit(i, mancala_board[i]) for i in range(6)],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    # Tahta düzeni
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

    # Ana düzen
    page.add(
        ft.Column(
            controls=[
                header,
                ft.Divider(),
                info_row,
                ft.Container(
                    content=board_ui,
                    margin=ft.margin.symmetric(vertical=20)
                ),
                ft.ElevatedButton(
                    "Ana Menüye Dön",
                    on_click=lambda e: go_back(page)
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )
    )
    page.update()

def mancala_make_move(pit_index, page, destination_pit=None):
    """Mancala hamlesi yapar"""
    global mancala_board, current_player, mancala_game_over, mancala_winner, player_score, opponent_score

    if not game_started or mancala_game_over:
        return

    # Hedef kuyu kontrolü
    if destination_pit is None:
        return

    # Yanlış oyuncu kontrolü
    if (current_player == 1 and destination_pit > 5) or (
            current_player == 2 and (destination_pit < 7 or destination_pit > 12)):
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text("Geçersiz hedef kuyu!", color=TEXT_COLOR),
                bgcolor="red",
                duration=2000
            )
        )
        return

    # Hedef kuyu boş mu kontrolü
    if mancala_board[destination_pit] != 0 and pit_index != destination_pit:
        page.show_snack_bar(
            ft.SnackBar(
                content=ft.Text("Hedef kuyu boş olmalı!", color=TEXT_COLOR),
                bgcolor="red",
                duration=2000
            )
        )
        return

    # Taşları al ve dağıt
    stones = mancala_board[pit_index]
    mancala_board[pit_index] = 0
    
    # Animasyon için kaynak kuyuyu temizle
    source_pit_container = None
    if pit_index <= 5:
        source_pit_container = page.controls[0].controls[3].content.controls[1].controls[1].controls[pit_index]
    else:
        source_pit_container = page.controls[0].controls[3].content.controls[1].controls[0].controls[12-pit_index]
    
    if source_pit_container:
        source_pit_container.content.controls.clear()
        source_pit_container.update()
    
    time.sleep(0.2)

    # Taşları dağıt
    current_pit = destination_pit
    while stones > 0:
        current_pit = (current_pit + 1) % 14
        page.controls[0].controls[1].content.controls[row].controls[col].content.bgcolor = "white"
        page.controls[0].controls[1].content.controls[row].controls[col].content.text = "X"
        page.controls[0].controls[1].content.controls[row].controls[col].content.update()
    # Oyun bitti mi kontrolü (tüm gemiler battı mı?)
    if mode == "single":
        if all(battleship_ai_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
             battleship_game_over = True
             battleship_winner = current_player

    elif mode == "multiplayer":
        # Sunucudan/client'dan tüm gemilerin batıp batmadığı bilgisi
        if is_server: #Server isek, client'ın tüm gemileri batmış mı?
            if all(battleship_opponent_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
                battleship_game_over= True
                battleship_winner = 1 #Server kazandı
        else: #Client isek, server'ın (opponent) tüm gemileri batmış mı?
             if all(battleship_player_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
                battleship_game_over = True
                battleship_winner = 2 #Client kazandı


    current_player = 2 if current_player == 1 else 1
    battleship_update_ui(page) #Güncelle
    if mode == "multiplayer" and client_socket:
      battleship_send_game_state()

def battleship_draw_board(page, opponent_view=False):
    """Battleship oyun tahtasını çizer"""
    board = ft.Column(controls=[])
    
    # Başlık satırı (A-J)
    header_row = ft.Row(
        controls=[ft.Text("   ")] +  # Boşluk
        [ft.Text(chr(65+i), size=20) for i in range(BATTLESHIP_COLS)],
        alignment=ft.MainAxisAlignment.CENTER
    )
    board.controls.append(header_row)
    
    # Tahta satırları
    for r in range(BATTLESHIP_ROWS):
        row = ft.Row(
            controls=[ft.Text(f"{r+1:2d} ", size=20)],  # Satır numarası
            alignment=ft.MainAxisAlignment.CENTER
        )
        
        for c in range(BATTLESHIP_COLS):
            if opponent_view:
                # Rakip tahtası görünümü
                if battleship_opponent_board[r][c] == -1:  # Vurulan gemi
                    color = "red"
                    text = "X"
                elif battleship_opponent_board[r][c] == 2:  # Iskalanan atış
                    color = "lightblue"
                    text = "O"
                else:  # Bilinmeyen
                    color = "white"
                    text = ""
            else:
                # Kendi tahtası görünümü
                if battleship_player_board[r][c] == 1:  # Gemi
                    color = "gray"
                    text = "■"
                elif battleship_player_board[r][c] == -1:  # Vurulan gemi
                    color = "red"
                    text = "X"
                elif battleship_player_board[r][c] == 2:  # Iskalanan atış
                    color = "lightblue"
                    text = "O"
                else:  # Boş
                    color = "white"
                    text = ""
            
            cell = ft.Container(
                content=ft.Text(text, size=20, color="black"),
                width=40,
                height=40,
                bgcolor=color,
                border=ft.border.all(1, "black"),
                border_radius=5,
                alignment=ft.alignment.center,
                on_click=lambda e, row=r, col=c: battleship_cell_click(row, col, page, opponent_view)
            )
            row.controls.append(cell)
        
        board.controls.append(row)
    
    return board

def battleship_cell_click(row, col, page, opponent_view):
    """Hücreye tıklama olayını işler"""
    global battleship_placing_ships, battleship_current_ship, battleship_ship_orientation
    
    if not game_started or (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                                      (not is_server and current_player == 1))):
        return
    
    if battleship_placing_ships:
        if not opponent_view:  # Sadece kendi tahtanda gemi yerleştirebilirsin
            if battleship_can_place_ship(row, col, BATTLESHIP_SHIPS[battleship_current_ship], battleship_ship_orientation):
                battleship_place_ship(row, col, BATTLESHIP_SHIPS[battleship_current_ship], battleship_ship_orientation)
                
                # Animasyon ve bildirim
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text(f"{BATTLESHIP_SHIPS[battleship_current_ship]} birimlik gemi yerleştirildi!", color=TEXT_COLOR),
                        bgcolor="green",
                        duration=1000
                    )
                )
                
                battleship_current_ship += 1
                if battleship_current_ship >= len(BATTLESHIP_SHIPS):
                    battleship_placing_ships = False
                    if mode == "single":
                        battleship_ai_place_ships()
                    
                battleship_update_ui(page)
                if mode == "multiplayer" and client_socket:
                    battleship_send_game_state()
            else:
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text("Buraya gemi yerleştirilemez!", color=TEXT_COLOR),
                        bgcolor="red",
                        duration=1000
                    )
                )
    else:
        if opponent_view:  # Sadece rakip tahtasına ateş edebilirsin
            if battleship_opponent_board[row][col] != -1 and battleship_opponent_board[row][col] != 2:
                battleship_make_move(row, col, page)

def battleship_can_place_ship(row, col, ship_len, orientation):
    """Geminin yerleştirilebilir olup olmadığını kontrol eder"""
    if orientation == "H":
        if col + ship_len > BATTLESHIP_COLS:
            return False
        # Çakışma kontrolü
        for i in range(ship_len):
            if battleship_player_board[row][col + i] != 0:
                return False
            # Komşu hücre kontrolü
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    r, c = row + dr, col + i + dc
                    if 0 <= r < BATTLESHIP_ROWS and 0 <= c < BATTLESHIP_COLS:
                        if battleship_player_board[r][c] == 1:
                            return False
    else:  # Dikey
        if row + ship_len > BATTLESHIP_ROWS:
            return False
        # Çakışma kontrolü
        for i in range(ship_len):
            if battleship_player_board[row + i][col] != 0:
                return False
            # Komşu hücre kontrolü
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    r, c = row + i + dr, col + dc
                    if 0 <= r < BATTLESHIP_ROWS and 0 <= c < BATTLESHIP_COLS:
                        if battleship_player_board[r][c] == 1:
                            return False
    return True

def battleship_place_ship(row, col, ship_len, orientation):
    """Gemiyi yerleştirir"""
    if orientation == "H":
        for i in range(ship_len):
            battleship_player_board[row][col + i] = 1
    else:
        for i in range(ship_len):
            battleship_player_board[row + i][col] = 1

def battleship_make_move(row, col, page):
    """Hamle yapar (ateş eder)"""
    global current_player, battleship_game_over, battleship_winner, player_score, opponent_score

    if mode == "single":
        # Yapay zekaya ateş etme
        if battleship_ai_board[row][col] == 1:  # İsabet
            battleship_opponent_board[row][col] = -1
            player_score += 1
            
            # Animasyon
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("İsabet!", color=TEXT_COLOR),
                    bgcolor="green",
                    duration=1000
                )
            )
        else:  # Iska
            battleship_opponent_board[row][col] = 2
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("Iska!", color=TEXT_COLOR),
                    bgcolor="red",
                    duration=1000
                )
            )
    else:  # Çok oyunculu
        if battleship_opponent_board[row][col] == 1:  # İsabet
            battleship_opponent_board[row][col] = -1
            player_score += 1
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("İsabet!", color=TEXT_COLOR),
                    bgcolor="green",
                    duration=1000
                )
            )
        else:  # Iska
            battleship_opponent_board[row][col] = 2
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("Iska!", color=TEXT_COLOR),
                    bgcolor="red",
                    duration=1000
                )
            )

    # Oyun bitti mi kontrolü
    if mode == "single":
        if all(battleship_ai_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
            battleship_game_over = True
            battleship_winner = current_player
            player_score += 10  # Kazanma bonusu
    else:
        if is_server:  # Server isek, client'ın tüm gemileri batmış mı?
            if all(battleship_opponent_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
                battleship_game_over = True
                battleship_winner = 1
                player_score += 10
        else:  # Client isek, server'ın tüm gemileri batmış mı?
            if all(battleship_player_board[r][c] != 1 for r in range(BATTLESHIP_ROWS) for c in range(BATTLESHIP_COLS)):
                battleship_game_over = True
                battleship_winner = 2
                player_score += 10

    current_player = 2 if current_player == 1 else 1
    battleship_update_ui(page)
    if mode == "multiplayer" and client_socket:
        battleship_send_game_state()

def battleship_update_ui(page):
    """Battleship arayüzünü günceller"""
    page.clean()
    
    # Başlık ve durum bilgisi
    header = ft.Column(
        controls=[
            ft.Text("Battleship", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color=SECONDARY_COLOR
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )
    
    # Sıra ve skor bilgisi
    info_row = ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # Gemi yerleştirme bilgisi
    if battleship_placing_ships:
        ship_info = ft.Column([
            ft.Text("Gemilerini yerleştir!", size=20),
            ft.Text(f"Yerleştirilecek gemi: {BATTLESHIP_SHIPS[battleship_current_ship]} birim", size=16),
            ft.Row([
                ft.Text("Yön:", size=16),
                ft.IconButton(
                    icon=ft.icons.ROTATE_LEFT,
                    on_click=lambda e: battleship_change_orientation(page),
                ),
                ft.Text("Yatay" if battleship_ship_orientation == "H" else "Dikey", size=16)
            ], alignment=ft.MainAxisAlignment.CENTER)
        ])
    else:
        ship_info = ft.Column([])

    # Oyun tahtaları
    if mode == "single":
        boards = ft.Column([
            ft.Text("Rakip Tahtası", size=20),
            battleship_draw_board(page, opponent_view=True),
            ft.Text("Senin Tahtan", size=20),
            battleship_draw_board(page, opponent_view=False)
        ])
    else:
        boards = ft.Column([
            ft.Text("Rakip Tahtası", size=20),
            battleship_draw_board(page, opponent_view=True)
        ])

    # Ana düzen
    main_layout = ft.Column(
        controls=[
            header,
            ft.Divider(),
            info_row,
            ship_info,
            boards,
            ft.ElevatedButton(
                "Ana Menüye Dön",
                on_click=lambda e: go_back(page)
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10
    )

    if mode == "multiplayer" and not game_started and is_server:
        # Bekleme ekranı
        main_layout.controls.insert(1, ft.Column([
            ft.Text("Battleship - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
            ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
            ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
            ft.ProgressRing(color=PRIMARY_COLOR)
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20))
    elif battleship_game_over:
        winner_text = "Berabere!"
        if battleship_winner == 1:
            winner_text = "Oyuncu 1 Kazandı!"
        elif battleship_winner == 2:
            winner_text = "Oyuncu 2 Kazandı!"
        main_layout.controls.append(ft.Column([
            ft.Text(winner_text, size=30, color="green"),
            ft.ElevatedButton(
                "Yeniden Oyna",
                on_click=lambda e: battleship_restart_game(page)
            )
        ], alignment=ft.MainAxisAlignment.CENTER))

    page.add(main_layout)
    page.update()

    # Yapay zeka hamlesi
    if mode == "single" and current_player == 2 and not battleship_game_over and not battleship_placing_ships:
        threading.Thread(target=battleship_ai_move, args=(page,), daemon=True).start()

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
            print(f"Connect Four durumu gönderme hatası: {e}")

def connect_four_draw_board(page):
    """Connect Four oyun tahtasını çizer"""
    page.clean()
    
    # Başlık ve durum bilgisi
    header = ft.Column(
        controls=[
            ft.Text("Connect Four", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color=SECONDARY_COLOR
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )
    
    # Sıra ve skor bilgisi
    info_row = ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # Oyun tahtası
    board = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "",
                        width=50,
                        height=50,
                        bgcolor="blue" if connect_four_board[r][c] == 1 else "red" if connect_four_board[r][c] == 2 else "white",
                        style=ft.ButtonStyle(
                            shape=ft.CircleBorder(),
                            elevation=5,
                            animation_duration=300,
                            padding=0,
                            bgcolor={
                                "hovered": "blue700" if connect_four_board[r][c] == 0 else "blue" if connect_four_board[r][c] == 1 else "red",
                                "": "blue" if connect_four_board[r][c] == 1 else "red" if connect_four_board[r][c] == 2 else "white"
                            }
                        ),
                        on_click=lambda e, row=r, col=c: connect_four_make_move(row, col, page),
                        disabled=not game_started or connect_four_game_over or 
                                (mode == "multiplayer" and ((is_server and current_player == 2) or 
                                                          (not is_server and current_player == 1)))
                    )
                    for c in range(CONNECT_FOUR_COLS)
                ],
                alignment=ft.MainAxisAlignment.CENTER
            )
            for r in range(CONNECT_FOUR_ROWS)
        ],
        spacing=5
    )

    # Ana düzen
    page.add(
        ft.Column(
            controls=[
                header,
                ft.Divider(),
                info_row,
                ft.Container(
                    content=board,
                    margin=ft.margin.symmetric(vertical=20)
                ),
                ft.ElevatedButton(
                    "Ana Menüye Dön",
                    on_click=lambda e: go_back(page)
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )
    )
    page.update()

def connect_four_make_move(row, col, page):
    """Connect Four hamlesi yapar"""
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner, player_score, opponent_score

    if not game_started or connect_four_game_over:
        return

    # Sütunun en üst boş satırını bul
    for r in range(CONNECT_FOUR_ROWS-1, -1, -1):
        if connect_four_board[r][col] == 0:
            # Hamleyi yap
            connect_four_board[r][col] = current_player
            
            # Animasyon
            button = page.controls[0].controls[3].content.controls[r].controls[col]
            button.bgcolor = "blue" if current_player == 1 else "red"
            button.update()
            time.sleep(0.2)

            # Kazanma kontrolü
            if connect_four_check_win(r, col):
                connect_four_game_over = True
                connect_four_winner = current_player
                
                # Puanları güncelle
                if current_player == 1:
                    player_score += 10  # Kazanma bonusu
                else:
                    opponent_score += 10  # Kazanma bonusu
                
                # Sonucu göster
                is_winner = (is_server and connect_four_winner == 1) or (not is_server and connect_four_winner == 2)
                message = "Tebrikler! Kazandınız!" if is_winner else "Maalesef kaybettiniz!"
                color = "green" if is_winner else "red"
                
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text(message, color=TEXT_COLOR),
                        bgcolor=color,
                        duration=5000
                    )
                )
            else:
                # Beraberlik kontrolü
                if all(connect_four_board[0][c] != 0 for c in range(CONNECT_FOUR_COLS)):
                    connect_four_game_over = True
                    connect_four_winner = 0
                    page.show_snack_bar(
                        ft.SnackBar(
                            content=ft.Text("Oyun berabere bitti!", color=TEXT_COLOR),
                            bgcolor="orange",
                            duration=5000
                        )
                    )
                else:
                    # Sırayı değiştir
                    current_player = 2 if current_player == 1 else 1
                    # Sıra değişimi bildirimi
                    page.show_snack_bar(
                        ft.SnackBar(
                            content=ft.Text("Sıra rakibe geçti", color=TEXT_COLOR),
                            bgcolor="blue",
                            duration=1000
                        )
                    )

            connect_four_update_ui(page)
            if mode == "multiplayer" and client_socket:
                connect_four_send_game_state()
            break

def connect_four_check_win(row, col):
    """Kazanma durumunu kontrol eder"""
    directions = [
        [(0, 1), (0, -1)],  # Yatay
        [(1, 0), (-1, 0)],  # Dikey
        [(1, 1), (-1, -1)],  # Çapraz (sağ alt - sol üst)
        [(1, -1), (-1, 1)]  # Çapraz (sol alt - sağ üst)
    ]
    
    player = connect_four_board[row][col]
    
    for dir_pair in directions:
        count = 1  # Mevcut taş
        for dr, dc in dir_pair:
            r, c = row + dr, col + dc
            while 0 <= r < CONNECT_FOUR_ROWS and 0 <= c < CONNECT_FOUR_COLS and connect_four_board[r][c] == player:
                count += 1
                r += dr
                c += dc
        if count >= 4:
            return True
    return False

def connect_four_update_ui(page):
    """Connect Four arayüzünü günceller"""
    page.clean()
    
    # Başlık ve durum bilgisi
    header = ft.Column(
        controls=[
            ft.Text("Connect Four", size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color=SECONDARY_COLOR
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )
    
    # Sıra ve skor bilgisi
    info_row = ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # Oyun tahtası
    board = connect_four_draw_board(page)

    # Ana düzen
    main_layout = ft.Column(
        controls=[
            header,
            ft.Divider(),
            info_row,
            ft.Container(
                content=board,
                margin=ft.margin.symmetric(vertical=20)
            ),
            ft.ElevatedButton(
                "Ana Menüye Dön",
                on_click=lambda e: go_back(page)
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10
    )

    if mode == "multiplayer" and not game_started and is_server:
        # Bekleme ekranı
        main_layout.controls.insert(1, ft.Column([
            ft.Text("Connect Four - Bekleme Odası", size=30, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
            ft.Text(f"Link: {connection_link}", size=16, color=TEXT_COLOR),
            ft.Text("Oyuncu bekleniyor...", size=20, color="blue"),
            ft.ProgressRing(color=PRIMARY_COLOR)
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20))
    elif connect_four_game_over:
        winner_text = "Berabere!"
        if connect_four_winner == 1:
            winner_text = "Oyuncu 1 Kazandı!"
        elif connect_four_winner == 2:
            winner_text = "Oyuncu 2 Kazandı!"
        main_layout.controls.append(ft.Column([
            ft.Text(winner_text, size=30, color="green"),
            ft.ElevatedButton(
                "Yeniden Oyna",
                on_click=lambda e: connect_four_restart_game(page)
            )
        ], alignment=ft.MainAxisAlignment.CENTER))

    page.add(main_layout)
    page.update()

    # Yapay zeka hamlesi
    if mode == "single" and current_player == 2 and not connect_four_game_over:
        threading.Thread(target=connect_four_ai_move, args=(page,), daemon=True).start()

def connect_four_ai_move(page):
    """Yapay zeka hamlesi yapar"""
    global current_player, connect_four_game_over, connect_four_winner, connect_four_board, opponent_score

    time.sleep(1)  # Düşünme animasyonu

    if connect_four_ai_difficulty == "Kolay":
        # Rastgele hamle yap
        available_cols = [c for c in range(CONNECT_FOUR_COLS) if connect_four_board[0][c] == 0]
        if available_cols:
            col = random.choice(available_cols)
            connect_four_make_move(0, col, page)

    elif connect_four_ai_difficulty == "Orta":
        # Kazanma ve engelleme stratejisi
        move = connect_four_find_winning_move()
        if move is None:
            move = connect_four_find_blocking_move()
        if move is None:
            # Rastgele hamle
            available_cols = [c for c in range(CONNECT_FOUR_COLS) if connect_four_board[0][c] == 0]
            if available_cols:
                move = random.choice(available_cols)
        
        if move is not None:
            connect_four_make_move(0, move, page)

    elif connect_four_ai_difficulty == "Zor":
        # Minimax algoritması
        move = connect_four_minimax_move()
        if move is not None:
            connect_four_make_move(0, move, page)

def connect_four_find_winning_move():
    """Kazandıracak hamleyi bul"""
    for col in range(CONNECT_FOUR_COLS):
        if connect_four_board[0][col] == 0:  # Sütun boş mu?
            # En alt boş satırı bul
            for row in range(CONNECT_FOUR_ROWS-1, -1, -1):
                if connect_four_board[row][col] == 0:
                    # Hamleyi dene
                    connect_four_board[row][col] = 2
                    if connect_four_check_win(row, col):
                        connect_four_board[row][col] = 0  # Geri al
                        return col
                    connect_four_board[row][col] = 0  # Geri al
                    break
    return None

def connect_four_find_blocking_move():
    """Rakibin kazanmasını engelleyecek hamleyi bul"""
    for col in range(CONNECT_FOUR_COLS):
        if connect_four_board[0][col] == 0:  # Sütun boş mu?
            # En alt boş satırı bul
            for row in range(CONNECT_FOUR_ROWS-1, -1, -1):
                if connect_four_board[row][col] == 0:
                    # Rakibin hamlesini simüle et
                    connect_four_board[row][col] = 1
                    if connect_four_check_win(row, col):
                        connect_four_board[row][col] = 0  # Geri al
                        return col
                    connect_four_board[row][col] = 0  # Geri al
                    break
    return None

def connect_four_minimax_move():
    """Minimax algoritması ile en iyi hamleyi bul"""
    best_score = float('-inf')
    best_move = None
    
    for col in range(CONNECT_FOUR_COLS):
        if connect_four_board[0][col] == 0:  # Sütun boş mu?
            # En alt boş satırı bul
            for row in range(CONNECT_FOUR_ROWS-1, -1, -1):
                if connect_four_board[row][col] == 0:
                    connect_four_board[row][col] = 2
                    score = connect_four_minimax(3, False)  # Derinlik 3
                    connect_four_board[row][col] = 0
                    
                    if score > best_score:
                        best_score = score
                        best_move = col
                    break
    
    return best_move

def connect_four_minimax(depth, is_maximizing):
    """Minimax algoritması"""
    if depth == 0:
        return connect_four_evaluate_board()
    
    if is_maximizing:
        best_score = float('-inf')
        for col in range(CONNECT_FOUR_COLS):
            if connect_four_board[0][col] == 0:
                for row in range(CONNECT_FOUR_ROWS-1, -1, -1):
                    if connect_four_board[row][col] == 0:
                        connect_four_board[row][col] = 2
                        score = connect_four_minimax(depth - 1, False)
                        connect_four_board[row][col] = 0
                        best_score = max(score, best_score)
                        break
        return best_score
    else:
        best_score = float('inf')
        for col in range(CONNECT_FOUR_COLS):
            if connect_four_board[0][col] == 0:
                for row in range(CONNECT_FOUR_ROWS-1, -1, -1):
                    if connect_four_board[row][col] == 0:
                        connect_four_board[row][col] = 1
                        score = connect_four_minimax(depth - 1, True)
                        connect_four_board[row][col] = 0
                        best_score = min(score, best_score)
                        break
        return best_score

def connect_four_evaluate_board():
    """Tahtanın durumunu değerlendir"""
    score = 0
    
    # Yatay kontrol
    for row in range(CONNECT_FOUR_ROWS):
        for col in range(CONNECT_FOUR_COLS - 3):
            window = [connect_four_board[row][col+i] for i in range(4)]
            score += connect_four_evaluate_window(window)
    
    # Dikey kontrol
    for row in range(CONNECT_FOUR_ROWS - 3):
        for col in range(CONNECT_FOUR_COLS):
            window = [connect_four_board[row+i][col] for i in range(4)]
            score += connect_four_evaluate_window(window)
    
    # Çapraz kontrol (sağ alt - sol üst)
    for row in range(CONNECT_FOUR_ROWS - 3):
        for col in range(CONNECT_FOUR_COLS - 3):
            window = [connect_four_board[row+i][col+i] for i in range(4)]
            score += connect_four_evaluate_window(window)
    
    # Çapraz kontrol (sol alt - sağ üst)
    for row in range(CONNECT_FOUR_ROWS - 3):
        for col in range(3, CONNECT_FOUR_COLS):
            window = [connect_four_board[row+i][col-i] for i in range(4)]
            score += connect_four_evaluate_window(window)
    
    return score

def connect_four_evaluate_window(window):
    """4'lü pencereyi değerlendir"""
    score = 0
    
    if window.count(2) == 4:  # AI kazandı
        score += 100
    elif window.count(2) == 3 and window.count(0) == 1:  # AI 3'lü
        score += 5
    elif window.count(2) == 2 and window.count(0) == 2:  # AI 2'li
        score += 2
    
    if window.count(1) == 3 and window.count(0) == 1:  # Rakip 3'lü
        score -= 4
    
    return score

def connect_four_restart_game(page):
    """Oyunu yeniden başlat"""
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner, player_score, opponent_score
    connect_four_board = [[0] * CONNECT_FOUR_COLS for _ in range(CONNECT_FOUR_ROWS)]
    current_player = 1
    connect_four_game_over = False
    connect_four_winner = None
    player_score = 0
    opponent_score = 0
    
    if mode == "multiplayer" and client_socket:
        connect_four_send_game_state()
    connect_four_update_ui(page)

def connect_four_send_game_state():
    """Oyun durumunu karşı tarafa gönder"""
    if client_socket:
        try:
            state = {
                "board": connect_four_board,
                "current_player": current_player,
                "game_over": connect_four_game_over,
                "winner": connect_four_winner,
                "player_score": player_score,
                "opponent_score": opponent_score
            }
            client_socket.send(json.dumps(state).encode())
        except Exception as e:
            print(f"Connect Four durumu gönderme hatası: {e}")

def connect_four_receive_game_state(data, page):
    """Karşı taraftan gelen oyun durumunu al"""
    global connect_four_board, current_player, connect_four_game_over, connect_four_winner, player_score, opponent_score
    
    try:
        state = json.loads(data)
        connect_four_board = state["board"]
        current_player = state["current_player"]
        connect_four_game_over = state["game_over"]
        connect_four_winner = state["winner"]
        
        if is_server:
            player_score = state["player_score"]
            opponent_score = state["opponent_score"]
        else:
            player_score = state["opponent_score"]
            opponent_score = state["player_score"]
        
        connect_four_update_ui(page)
        
    except Exception as e:
        print(f"Connect Four durumu alma hatası: {e}")

def main(page: ft.Page):
    page.title = "Çoklu Zeka Oyunları"
    page.bgcolor = "white"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    game_selection_screen(page)

ft.app(target=main)