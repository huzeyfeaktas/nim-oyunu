import pygame
import sys
import time
import random
import socket
import threading

# Pygame başlatma
pygame.init()

# Ekran ayarları
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Nim Oyunu - Ödül ve Ceza Sistemi")

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Fontlar
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 24)  # Butonlar için daha küçük font
large_font = pygame.font.SysFont("Arial", 48)

# Yığınlar ve taşlar
pile_positions = [(200, 300), (400, 300), (600, 300)]
piles = [3, 5, 7]
stone_radius = 20

# Oyuncu sırası ve durum
current_player = 1
game_over = False
winner = None
selected_stones = []
selected_pile = None
MAX_SELECTABLE_STONES = 3

# Puanlar
player_score = 0
opponent_score = 0

# Butonlar
button_rect = pygame.Rect(350, 500, 100, 50)
restart_rect = pygame.Rect(300, 300, 200, 50)

# Uyarı mesajı
warning_message = ""

# Mod ve ağ değişkenleri
mode = None
server_socket = None
client_socket = None
is_server = False
connection_link = ""
input_text = ""
input_active = False
input_rect = pygame.Rect(300, 450, 200, 40)
connect_rect = pygame.Rect(300, 500, 200, 50)

def draw_piles():
    for i, pile in enumerate(piles):
        x, y = pile_positions[i]
        for j in range(pile):
            color = GREEN if (i, j) in selected_stones else (139, 69, 19)
            pygame.draw.circle(screen, color, (x, y - j * 2 * stone_radius), stone_radius)

def draw_text(text, x, y, color=BLACK, size="small"):
    fnt = font if size == "small" else large_font if size == "large" else small_font
    label = fnt.render(text, True, color)
    screen.blit(label, (x, y))

def draw_button():
    pygame.draw.rect(screen, BLACK, button_rect)
    draw_text("Onayla", 360, 510, WHITE)

def draw_restart_button():
    pygame.draw.rect(screen, BLUE, restart_rect)
    draw_text("Yeniden Oyna", 330, 310, WHITE, "small")

def select_stone(mouse_x, mouse_y):
    global selected_pile, warning_message, player_score
    for i, (x, y) in enumerate(pile_positions):
        for j in range(piles[i]):
            stone_x, stone_y = x, y - j * 2 * stone_radius
            if abs(mouse_x - stone_x) < stone_radius and abs(mouse_y - stone_y) < stone_radius:
                if selected_pile is None:
                    selected_pile = i
                if i != selected_pile:
                    warning_message = "Sadece bir yığından taş seçebilirsiniz!"
                    player_score -= 5
                    return
                if len(selected_stones) < MAX_SELECTABLE_STONES or (i, j) in selected_stones:
                    if (i, j) in selected_stones:
                        selected_stones.remove((i, j))
                    else:
                        selected_stones.append((i, j))
                    if not selected_stones:
                        selected_pile = None
                    warning_message = ""
                else:
                    warning_message = f"En fazla {MAX_SELECTABLE_STONES} taş seçebilirsiniz!"
                    player_score -= 5
                return

def confirm_selection():
    global current_player, game_over, winner, selected_stones, selected_pile, player_score, opponent_score
    if not selected_stones:
        warning_message = "Taş seçmediniz!"
        player_score -= 5
        return

    total_stones_before_move = sum(piles)
    for pile_index, stone_index in selected_stones:
        piles[pile_index] -= 1

    is_final_move = total_stones_before_move == len(selected_stones)
    if is_final_move:
        player_score += 20
        game_over = True
        winner = current_player
    else:
        player_score += 10

    if mode == "multiplayer" and client_socket:
        send_game_state()
    selected_stones.clear()
    selected_pile = None
    current_player = 2 if current_player == 1 else 1

def ai_move():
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

def send_game_state():
    global client_socket
    state = f"{piles[0]},{piles[1]},{piles[2]},{player_score},{opponent_score},{current_player},{int(game_over)},{winner or 0}"
    client_socket.send(state.encode())

def receive_game_state():
    global piles, player_score, opponent_score, current_player, game_over, winner
    data = client_socket.recv(1024).decode()
    p1, p2, p3, ps, os, cp, go, w = data.split(",")
    piles = [int(p1), int(p2), int(p3)]
    player_score, opponent_score = int(ps), int(os)
    current_player = int(cp)
    game_over = bool(int(go))
    winner = int(w) if w != "0" else None

def start_server():
    global server_socket, client_socket, is_server, connection_link
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("0.0.0.0", 5555))
    server_socket.listen(1)
    ip = socket.gethostbyname(socket.gethostname())
    connection_link = f"nim://{ip}:5555"
    is_server = True
    client_socket, addr = server_socket.accept()

def start_client(ip):
    global client_socket, connection_link
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((ip, 5555))
    connection_link = ""

def mode_selection_screen():
    global mode, input_active, input_text
    single_rect = pygame.Rect(250, 200, 300, 60)  # Daha büyük butonlar
    multi_host_rect = pygame.Rect(250, 280, 300, 60)
    multi_join_rect = pygame.Rect(250, 360, 300, 60)

    while mode is None:
        screen.fill(WHITE)
        draw_text("Mod Seçimi", 300, 100, BLACK, "large")
        pygame.draw.rect(screen, BLUE, single_rect)
        pygame.draw.rect(screen, BLUE, multi_host_rect)
        pygame.draw.rect(screen, BLUE, multi_join_rect)
        draw_text("Tek Oyunculu", 340, 215, WHITE, "medium")  # Daha küçük font
        draw_text("Sunucu Ol", 340, 295, WHITE, "medium")
        draw_text("Bağlan", 340, 375, WHITE, "medium")

        if connection_link:
            draw_text(f"Link: {connection_link}", 50, 500, BLACK)
        if input_active:  # Input kutusu ve bağlan butonu sadece aktifken görünecek
            pygame.draw.rect(screen, BLACK, input_rect, 2)
            draw_text(input_text, 310, 460, BLACK)
            pygame.draw.rect(screen, BLUE, connect_rect)
            draw_text("Bağlan", 360, 515, WHITE, "medium")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if single_rect.collidepoint(mouse_x, mouse_y):
                    mode = "single"
                elif multi_host_rect.collidepoint(mouse_x, mouse_y):
                    mode = "multiplayer"
                    threading.Thread(target=start_server, daemon=True).start()
                elif multi_join_rect.collidepoint(mouse_x, mouse_y):
                    input_active = True
                elif input_active and connect_rect.collidepoint(mouse_x, mouse_y) and input_text:
                    mode = "multiplayer"
                    ip = input_text.split("://")[1].split(":")[0] if "://" in input_text else input_text
                    threading.Thread(target=start_client, args=(ip,), daemon=True).start()
            if event.type == pygame.KEYDOWN and input_active:
                if event.key == pygame.K_RETURN and input_text:
                    mode = "multiplayer"
                    ip = input_text.split("://")[1].split(":")[0] if "://" in input_text else input_text
                    threading.Thread(target=start_client, args=(ip,), daemon=True).start()
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode

        pygame.display.flip()

def main():
    global warning_message, piles, player_score, opponent_score, current_player, game_over, winner, selected_stones, mode
    clock = pygame.time.Clock()

    mode_selection_screen()

    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'Rakip'}", 20, 20, BLUE)
        draw_text(f"Oyuncu Puanı: {player_score}", 20, 60, RED)
        draw_text(f"Rakip Puanı: {opponent_score}", 20, 100, RED)
        draw_piles()
        draw_button()

        if warning_message:
            draw_text(warning_message, 200, 450, RED)
        if connection_link:
            draw_text(f"Link: {connection_link}", 50, 550, BLACK)

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: {'Oyuncu' if winner == 1 else 'Rakip'}", 200, 100, GREEN, "large")
            draw_text(f"Son Puan: {player_score} - {opponent_score}", 200, 200, BLUE, "large")
            draw_restart_button()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and current_player == 1 and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_x, mouse_y):
                    confirm_selection()
                else:
                    select_stone(mouse_x, mouse_y)
            if game_over and event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if restart_rect.collidepoint(mouse_x, mouse_y):
                    piles = [3, 5, 7]
                    player_score = 0
                    opponent_score = 0
                    current_player = 1
                    game_over = False
                    winner = None
                    selected_stones.clear()
                    warning_message = ""
                    if mode == "multiplayer" and client_socket:
                        send_game_state()

        if mode == "single" and current_player == 2 and not game_over:
            ai_move()
        elif mode == "multiplayer" and current_player == 2 and not game_over and not is_server:
            threading.Thread(target=receive_game_state, daemon=True).start()

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()