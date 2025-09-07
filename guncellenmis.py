import pygame
import sys
import time
import random
import json
import os

# Pygame başlatma
pygame.init()

# Ekran ayarları
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Nim Oyunu - Öğrenen AI")

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Fontlar
font = pygame.font.SysFont("Arial", 28)
large_font = pygame.font.SysFont("Arial", 48)

# Yığınlar ve taşlar
pile_positions = [(200, 300), (400, 300), (600, 300)]
piles = [3, 5, 7]
stone_radius = 20

# Oyuncu sırası
current_player = 1
game_over = False
winner = None
selected_stones = []
selected_pile = None
MAX_SELECTABLE_STONES = 3

# Puanlar
player_score = 0
ai_score = 0

# Kullanıcı profili
player_name = ""
player_data = {}
profile_file = "player_profiles.json"

# Eğer profil dosyası yoksa oluştur
if not os.path.exists(profile_file):
    with open(profile_file, "w") as f:
        json.dump({}, f)

# Oyuncu profili yükleme/oluşturma
def load_profile():
    global player_data
    try:
        with open(profile_file, "r") as f:
            player_data = json.load(f)
    except:
        player_data = {}

def save_profile():
    with open(profile_file, "w") as f:
        json.dump(player_data, f, indent=4)

# Oyuncu giriş ekranı
def get_player_name():
    global player_name
    input_active = True
    input_text = ""
    
    while input_active:
        screen.fill(WHITE)
        draw_text("Kullanıcı Adınızı Girin:", 200, 200, BLACK)
        draw_text(input_text, 200, 250, BLUE)
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and input_text:
                    player_name = input_text
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode
    
    load_profile()
    if player_name not in player_data:
        player_data[player_name] = {"moves": []}
    save_profile()

def track_move(pile_index, stones_removed):
    if player_name:
        player_data[player_name]["moves"].append((pile_index, stones_removed))
        save_profile()

# AI hareketi (öğrenilmiş stratejiyi kullanarak)
def ai_move():
    global current_player, game_over, winner, ai_score
    time.sleep(1)

    if player_name in player_data and player_data[player_name]["moves"]:
        learned_moves = player_data[player_name]["moves"]
        for move in learned_moves:
            pile_index, stones = move
            if piles[pile_index] >= stones:
                piles[pile_index] -= stones
                ai_score += 10
                current_player = 1
                return
    
    # Eğer öğrenilmiş hamle yoksa normal AI stratejisi uygula
    nim_sum = 0
    for pile in piles:
        nim_sum ^= pile

    if nim_sum != 0:
        for i, pile in enumerate(piles):
            target_pile = pile ^ nim_sum
            if target_pile < pile:
                stones_to_remove = min(pile - target_pile, MAX_SELECTABLE_STONES)
                piles[i] -= stones_to_remove
                ai_score += 10
                break
    else:
        non_empty_piles = [(i, pile) for i, pile in enumerate(piles) if pile > 0]
        pile_index, pile_size = random.choice(non_empty_piles)
        stones_to_remove = random.randint(1, min(MAX_SELECTABLE_STONES, pile_size))
        piles[pile_index] -= stones_to_remove
        ai_score += 10
    
    current_player = 1

def main():
    global player_name, player_score, ai_score
    get_player_name()
    clock = pygame.time.Clock()

    while True:
        screen.fill(WHITE)
        draw_text(f"Oyuncu: {player_name}", 20, 20, BLUE)
        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'AI'}", 20, 60, BLUE)
        draw_text(f"Oyuncu Puanı: {player_score}", 20, 100, RED)
        draw_text(f"AI Puanı: {ai_score}", 20, 140, RED)
        draw_piles()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and current_player == 1 and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                select_stone(mouse_x, mouse_y)

        if current_player == 2 and not game_over:
            ai_move()

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
