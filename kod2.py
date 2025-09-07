import pygame
import sys
import time

# Pygame başlatma
pygame.init()

# Ekran boyutları ve ayarlar
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Nim Oyunu - Animasyonlu")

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
current_player = 1  # 1: Oyuncu 1, 2: Oyuncu 2
game_over = False
winner = None

# Taş çizimi
def draw_piles():
    for i, pile in enumerate(piles):
        x, y = pile_positions[i]
        for j in range(pile):
            pygame.draw.circle(screen, RED, (x, y - j * 2 * stone_radius), stone_radius)

# Mesajları ekrana yazdır
def draw_text(text, x, y, color=BLACK, font_size="small"):
    fnt = font if font_size == "small" else large_font
    label = fnt.render(text, True, color)
    screen.blit(label, (x, y))

# Animasyonlu taş silme
def animate_removal(pile_index, stones_to_remove):
    x, y = pile_positions[pile_index]
    for _ in range(stones_to_remove):
        if piles[pile_index] > 0:
            piles[pile_index] -= 1
            screen.fill(WHITE)
            draw_piles()
            draw_text(f"Sıra: Oyuncu {current_player}", 20, 20, GREEN)
            pygame.display.flip()
            time.sleep(0.3)  # Animasyon süresi

# Hamle kontrolü
def make_move(pile_index):
    global game_over, winner, current_player
    if piles[pile_index] > 0:
        stones_to_remove = 1  # Taş başına tıklamada 1 taş silinir
        animate_removal(pile_index, stones_to_remove)
        # Oyun bitti mi kontrol et
        if sum(piles) == 0:
            game_over = True
            winner = current_player
        # Sırayı değiştir
        current_player = 2 if current_player == 1 else 1

# Ana oyun döngüsü
def main():
    global game_over
    clock = pygame.time.Clock()

    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: Oyuncu {current_player}", 20, 20, GREEN, "small")
        draw_piles()

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: Oyuncu {winner}", 200, 100, BLUE, "large")
            pygame.display.flip()
            pygame.time.wait(3000)
            pygame.quit()
            sys.exit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                for i, (x, y) in enumerate(pile_positions):
                    if abs(mouse_x - x) < 50 and piles[i] > 0:  # Yığını seç
                        make_move(i)

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
