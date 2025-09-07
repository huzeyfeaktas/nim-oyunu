import pygame
import sys
import time
import random

# Pygame başlatma
pygame.init()

# Ekran boyutları ve ayarlar
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Nim Oyunu - Ödül ve Ceza Sistemi")

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)

# Fontlar
font = pygame.font.SysFont("Arial", 28)
large_font = pygame.font.SysFont("Arial", 48)

# Taş yığınları
pile_positions = [(200, 300), (400, 300), (600, 300)]
piles = [3, 5, 7]
stone_radius = 20

# Oyuncu sırası
current_player = 1  # 1: Oyuncu, 2: AI
game_over = False
winner = None
selected_stones = []

# Ödül-Ceza Sistemi
player_score = 0  # Oyuncu puanı

# Buton Ayarları
button_rect = pygame.Rect(350, 500, 100, 50)


def draw_piles():
    for i, pile in enumerate(piles):
        x, y = pile_positions[i]
        for j in range(pile):
            stone_color = YELLOW if (i, j) in selected_stones else RED
            pygame.draw.circle(screen, stone_color, (x, y - j * 2 * stone_radius), stone_radius)


def draw_text(text, x, y, color=BLACK, font_size="small"):
    fnt = font if font_size == "small" else large_font
    label = fnt.render(text, True, color)
    screen.blit(label, (x, y))


def draw_button():
    pygame.draw.rect(screen, GREEN, button_rect)
    draw_text("Onayla", 360, 510, WHITE, "small")


def select_stone(mouse_x, mouse_y):
    for i, (x, y) in enumerate(pile_positions):
        for j in range(piles[i]):
            stone_x, stone_y = x, y - j * 2 * stone_radius
            if abs(mouse_x - stone_x) < stone_radius and abs(mouse_y - stone_y) < stone_radius:
                if (i, j) not in selected_stones:
                    selected_stones.append((i, j))
                else:
                    selected_stones.remove((i, j))
                return


def confirm_selection():
    global current_player, player_score
    if not selected_stones:  # Hiç taş seçilmediyse ceza uygula
        player_score -= 5  # Ceza: -5 puan
        current_player = 2 if current_player == 1 else 1
        return

    for pile_index, stone_index in selected_stones:
        piles[pile_index] -= 1
    selected_stones.clear()
    player_score += 10  # Ödül: +10 puan taş seçimi için
    if sum(piles) == 0:
        global game_over, winner
        game_over = True
        winner = current_player
    current_player = 2 if current_player == 1 else 1


def ai_move():
    global current_player
    time.sleep(1)
    non_empty_piles = [(i, pile) for i, pile in enumerate(piles) if pile > 0]
    pile_index, pile_size = random.choice(non_empty_piles)
    stones_to_remove = random.randint(1, pile_size)
    piles[pile_index] -= stones_to_remove
    if sum(piles) == 0:
        global game_over, winner
        game_over = True
        winner = 2
    current_player = 1


def main():
    global game_over
    clock = pygame.time.Clock()
    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'AI'}", 20, 20, BLUE)
        draw_text(f"Puan: {player_score}", 20, 60, GREEN)
        draw_piles()
        draw_button()

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: {'Oyuncu' if winner == 1 else 'AI'}", 200, 100, GREEN, "large")
            draw_text(f"Son Puan: {player_score}", 300, 200, BLUE, "large")
            pygame.display.flip()
            pygame.time.wait(3000)
            pygame.quit()
            sys.exit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and current_player == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_x, mouse_y):
                    confirm_selection()
                else:
                    select_stone(mouse_x, mouse_y)

        if current_player == 2 and not game_over:
            ai_move()

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()
