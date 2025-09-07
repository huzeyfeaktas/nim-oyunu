import pygame
import sys
import time
import random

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
YELLOW = (255, 255, 0)  # Kullanılmayan bir renk, dilerseniz kullanabilirsiniz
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
selected_pile = None  # Taş seçilen yığın
MAX_SELECTABLE_STONES = 3  # Bir hamlede seçilebilecek maksimum taş sayısı

# Puanlar
player_score = 0
ai_score = 0

# Butonlar
button_rect = pygame.Rect(350, 500, 100, 50)
restart_rect = pygame.Rect(300, 300, 200, 50)  # Yeniden oyna butonu

# Uyarı mesajı
warning_message = ""


def draw_piles():
    for i, pile in enumerate(piles):
        x, y = pile_positions[i]
        for j in range(pile):
            color = GREEN if (i, j) in selected_stones else (139, 69, 19)
            pygame.draw.circle(screen, color, (x, y - j * 2 * stone_radius), stone_radius)


def draw_text(text, x, y, color=BLACK, size="small"):
    fnt = font if size == "small" else large_font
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
                    player_score -= 5  # Ceza puanı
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
                    player_score -= 5  # Ceza puanı
                return


def confirm_selection():
    global current_player, game_over, winner, selected_stones, selected_pile, warning_message, player_score, ai_score

    if not selected_stones:
        warning_message = "Taş seçmediniz!"
        player_score -= 5  # Ceza puanı
        return

    total_stones_before_move = sum(piles)

    for pile_index, stone_index in selected_stones:
        piles[pile_index] -= 1

    is_final_move = total_stones_before_move == len(selected_stones)

    if is_final_move:
        if current_player == 1:
            player_score += 20  # Son taş için 20 puan
        else:
            ai_score += 20  # Son taş için 20 puan
        game_over = True
        winner = current_player
    else:
        if current_player == 1:
            player_score += 10
        else:
            ai_score += 10

    selected_stones.clear()
    selected_pile = None

    if not game_over:
        current_player = 2 if current_player == 1 else 1
        warning_message = ""


def ai_move():
    """AI'nin kurallara uyarak stratejik bir hamle yapmasını sağlar."""
    global current_player, game_over, winner, ai_score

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

                if total_stones_before_move == stones_to_remove:  # Son taşı alırsa
                    ai_score += 20
                    game_over = True
                    winner = 2
                else:
                    ai_score += 10
                break  # Hamleyi yaptıktan sonra döngüden çık
    else:  # Eğer kazanma stratejisi yoksa rastgele hamle yap
        non_empty_piles = [(i, pile) for i, pile in enumerate(piles) if pile > 0]
        pile_index, pile_size = random.choice(non_empty_piles)
        stones_to_remove = random.randint(1, min(MAX_SELECTABLE_STONES, pile_size))
        piles[pile_index] -= stones_to_remove

        if total_stones_before_move == stones_to_remove:
            ai_score += 20
            game_over = True
            winner = 2

        else:
            ai_score += 10

    current_player = 1


def main():
    global warning_message, piles, player_score, ai_score, current_player, game_over, winner, selected_stones
    clock = pygame.time.Clock()

    while True:
        screen.fill(WHITE)

        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'AI'}", 20, 20, BLUE)
        draw_text(f"Oyuncu Puanı: {player_score}", 20, 60, RED)
        draw_text(f"AI Puanı: {ai_score}", 20, 100, RED)

        draw_piles()
        draw_button()

        if warning_message:
            draw_text(warning_message, 200, 450, RED)

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: {'Oyuncu' if winner == 1 else 'AI'}", 200, 100, GREEN, "large")
            draw_text(f"Son Puan: {player_score} - {ai_score}", 200, 200, BLUE, "large")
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
                    ai_score = 0
                    current_player = 1
                    game_over = False
                    winner = None
                    selected_stones.clear()
                    warning_message = ""


        if current_player == 2 and not game_over:
            ai_move()

        pygame.display.flip()
        clock.tick(30)


if __name__ == "__main__":
    main()