import pygame
import sys
import random

# Pygame başlatma
pygame.init()

# Ekran boyutları ve ayarlar
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Görsel Nim Oyunu")

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Fontlar
font = pygame.font.SysFont("Arial", 28)
large_font = pygame.font.SysFont("Arial", 48)

# Taş yığınları
pile_positions = [(200, 300), (400, 300), (600, 300)]  # Yığın merkez konumları
piles = [3, 5, 7]  # Başlangıçtaki taş sayıları
stone_radius = 20  # Taşların boyutu

# Oyuncu sırası
current_player = 1  # 1: İnsan Oyuncu, 2: AI
game_over = False
winner = None

# Taş çizimi
def draw_piles():
    for i, pile in enumerate(piles):
        x, y = pile_positions[i]
        for j in range(pile):
            pygame.draw.circle(screen, BLUE, (x, y - j * 2 * stone_radius), stone_radius)

# Mesajları ekrana yazdır
def draw_text(text, x, y, color=BLACK, font_size="small"):
    fnt = font if font_size == "small" else large_font
    label = fnt.render(text, True, color)
    screen.blit(label, (x, y))

# Hamle kontrolü
def make_move(pile_index, stones_to_remove):
    global game_over, winner, current_player
    if 0 <= pile_index < len(piles) and stones_to_remove > 0 and stones_to_remove <= piles[pile_index]:
        piles[pile_index] -= stones_to_remove
        if sum(piles) == 0:  # Oyun bitti mi kontrol et
            game_over = True
            winner = 2 if current_player == 1 else 1
        current_player = 2 if current_player == 1 else 1

# AI (Basit Stratejik Hamle)
def ai_move():
    non_empty_piles = [(i, p) for i, p in enumerate(piles) if p > 0]
    pile_index, pile_size = random.choice(non_empty_piles)
    stones_to_remove = random.randint(1, pile_size)
    make_move(pile_index, stones_to_remove)

# Ana oyun döngüsü
def main():
    global game_over
    clock = pygame.time.Clock()
    selected_pile = None

    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: {'AI' if current_player == 2 else 'Oyuncu 1'}", 20, 20, RED, "small")
        draw_piles()

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: {'AI' if winner == 2 else 'Oyuncu 1'}", 200, 100, GREEN, "large")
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
                for i, (x, y) in enumerate(pile_positions):
                    if abs(mouse_x - x) < 50 and piles[i] > 0:  # Yığını seç
                        selected_pile = i
            if event.type == pygame.KEYDOWN and selected_pile is not None and current_player == 1:
                if event.key == pygame.K_1:
                    make_move(selected_pile, 1)
                    selected_pile = None
                elif event.key == pygame.K_2 and piles[selected_pile] >= 2:
                    make_move(selected_pile, 2)
                    selected_pile = None
                elif event.key == pygame.K_3 and piles[selected_pile] >= 3:
                    make_move(selected_pile, 3)
                    selected_pile = None

        # AI hamlesi
        if current_player == 2 and not game_over:
            pygame.time.wait(1000)
            ai_move()

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
