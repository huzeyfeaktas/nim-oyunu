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
piles = [3, 5, 7]  # Başlangıç yığınları (test oyunundan sonra değişecek)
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


class AI:
    def __init__(self, difficulty):
        self.difficulty = difficulty

    def move(self, piles):
        if self.difficulty == "easy":
            return self.easy_move(piles)
        elif self.difficulty == "medium":
            return self.medium_move(piles)
        elif self.difficulty == "hard":
            return self.hard_move(piles)

    def easy_move(self, piles):
        non_empty_piles = [(i, pile) for i, pile in enumerate(piles) if pile > 0]
        if not non_empty_piles:
            return None, 0
        pile_index, pile_size = random.choice(non_empty_piles)
        stones_to_remove = random.randint(1, min(MAX_SELECTABLE_STONES, pile_size))
        return pile_index, stones_to_remove

    def medium_move(self, piles):
        nim_sum = 0
        for pile in piles:
            nim_sum ^= pile

        if nim_sum != 0 and random.random() < 0.7:
            for i, pile in enumerate(piles):
                target_pile = pile ^ nim_sum
                if target_pile < pile:
                    return i, min(pile - target_pile, MAX_SELECTABLE_STONES)
        return self.easy_move(piles)

    def hard_move(self, piles):
        nim_sum = 0
        for pile in piles:
            nim_sum ^= pile
        if nim_sum != 0:
            for i, pile in enumerate(piles):
                target_pile = pile ^ nim_sum
                if target_pile < pile:
                    return i, min(pile - target_pile, MAX_SELECTABLE_STONES)
        return self.easy_move(piles)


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
    global current_player, game_over, winner, selected_stones, selected_pile, warning_message, player_score, ai_score

    if not selected_stones:
        warning_message = "Taş seçmediniz!"
        player_score -= 5
        return

    total_stones_before_move = sum(piles)

    for pile_index, stone_index in selected_stones:
        piles[pile_index] -= 1

    is_final_move = total_stones_before_move == len(selected_stones)

    if is_final_move:
        if current_player == 1:
            player_score += 20
        else:
            ai_score += 20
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



def test_game():
    test_piles = [3, 5, 7]
    test_player_score = 0
    test_current_player = 1
    test_selected_stones = []
    test_selected_pile = None
    test_warning_message = ""
    test_game_over = False

    while not test_game_over:
        screen.fill(WHITE)
        draw_text("Zorluk Belirleme Testi", 250, 20, BLUE, "large")
        draw_text(f"Puanınız: {test_player_score}", 20, 60, RED)

        for i, pile in enumerate(test_piles):
            x, y = pile_positions[i]
            for j in range(pile):
                color = GREEN if (i, j) in test_selected_stones else (139, 69, 19)
                pygame.draw.circle(screen, color, (x, y - j * 2 * stone_radius), stone_radius)

        draw_button()

        if test_warning_message:
            draw_text(test_warning_message, 200, 450, RED)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and test_current_player == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_x, mouse_y):
                    if not test_selected_stones:
                        test_warning_message = "Taş seçmediniz!"
                        test_player_score -= 5
                    else:
                        for pile_index, stone_index in test_selected_stones:
                            test_piles[pile_index] -= 1
                        test_player_score += len(test_selected_stones) * 2
                        test_selected_stones.clear()
                        test_selected_pile = None
                        test_warning_message = ""

                        if sum(test_piles) == 0:
                            test_game_over = True
                        else:
                            test_current_player = 2
                else:
                    for i, (x, y) in enumerate(pile_positions):
                        for j in range(test_piles[i]):
                            stone_x, stone_y = x, y - j * 2 * stone_radius
                            if abs(mouse_x - stone_x) < stone_radius and abs(mouse_y - stone_y) < stone_radius:
                                if test_selected_pile is None:
                                    test_selected_pile = i
                                if i != test_selected_pile:
                                    test_warning_message = "Sadece bir yığından..."
                                    test_player_score -= 5
                                    break
                                if len(test_selected_stones) < MAX_SELECTABLE_STONES or (i, j) in test_selected_stones:
                                    if (i, j) in test_selected_stones:
                                        test_selected_stones.remove((i, j))
                                    else:
                                        test_selected_stones.append((i, j))
                                    if not test_selected_stones:
                                        test_selected_pile = None
                                    test_warning_message = ""
                                else:
                                    test_warning_message = f"En fazla {MAX_SELECTABLE_STONES}..."
                                    test_player_score -= 5
                                    break

            elif test_current_player == 2:
                time.sleep(0.5)
                pile_index, stones_to_remove = AI("easy").move(test_piles)
                if pile_index is not None:
                    test_piles[pile_index] -= stones_to_remove
                test_current_player = 1

        pygame.display.flip()

    return test_player_score

def show_difficulty_screen(difficulty):
    screen.fill(WHITE)
    draw_text("Zorluk Seviyesi Belirlendi!", 200, 100, BLUE, "large")
    draw_text(f"Zorluk: {difficulty}", 300, 200, GREEN, "large")

    start_button_rect = pygame.Rect(300, 300, 200, 50)
    pygame.draw.rect(screen, BLUE, start_button_rect)
    draw_text("Başla", 360, 310, WHITE, "small")

    pygame.display.flip()

    waiting_for_start = True
    while waiting_for_start:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if start_button_rect.collidepoint(mouse_x, mouse_y):
                    waiting_for_start = False


def main():
    global warning_message, piles, player_score, ai_score, current_player, game_over, winner, ai, selected_stones, selected_pile

    clock = pygame.time.Clock()

    test_score = test_game()

    if test_score >= 20:
        difficulty = "hard"
    elif test_score >= 10:
        difficulty = "medium"
    else:
        difficulty = "easy"

    ai = AI(difficulty)
    print(f"Test Oyunu Puanınız: {test_score}, Zorluk Seviyesi: {difficulty}")

    show_difficulty_screen(difficulty)

    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'AI'}", 20, 20, BLUE)
        draw_text(f"Oyuncu Puanı: {player_score}", 20, 60, RED)
        draw_text(f"AI Puanı: {ai_score}", 20, 100, RED)
        draw_text(f"Zorluk: {difficulty}", 20, 140, GREEN)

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
                    selected_stones = []
                    selected_pile = None
                    warning_message = ""
                    main()
                    return

        if current_player == 2 and not game_over:
            time.sleep(1)
            pile_index, stones_to_remove = ai.move(piles)
            if pile_index is not None:
                piles[pile_index] -= stones_to_remove

            if sum(piles) == 0:
                ai_score += 20
                game_over = True
                winner = 2
            else:
                ai_score += 10
            current_player = 1

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()