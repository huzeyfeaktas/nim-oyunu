import pygame
import sys
import time
import random

# Pygame başlatma
pygame.init()

# Ekran ayarları
HEADER_HEIGHT = 80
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
large_font = pygame.font.SysFont("Arial", 48)

# Yığınlar ve taşlar
pile_positions = [(200, 300 + HEADER_HEIGHT), (400, 300 + HEADER_HEIGHT), (600, 300 + HEADER_HEIGHT)]
piles = [3, 5, 7]
stone_radius = 20

# Diğer değişkenler
current_player = 1
game_over = False
winner = None
selected_stones = []
selected_pile = None
MAX_SELECTABLE_STONES = 3
player_score = 0
ai_score = 0
button_rect = pygame.Rect(350, 420, 100, 50)  # Test için yukarıda, main'de aşağıda olacak
restart_rect = pygame.Rect(300, 300 + HEADER_HEIGHT, 200, 50)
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
        return pile_index, random.randint(1, min(MAX_SELECTABLE_STONES, pile_size))

    def medium_move(self, piles):
        nim_sum = 0
        for pile in piles:
            nim_sum ^= pile
        if nim_sum != 0 and random.random() < 0.7:
            for i, pile in enumerate(piles):
                target = pile ^ nim_sum
                if target < pile:
                    return i, min(pile - target, MAX_SELECTABLE_STONES)
        return self.easy_move(piles)

    def hard_move(self, piles):
        nim_sum = 0
        for pile in piles:
            nim_sum ^= pile
        if nim_sum != 0:
            for i, pile in enumerate(piles):
                target = pile ^ nim_sum
                if target < pile:
                    return i, min(pile - target, MAX_SELECTABLE_STONES)
        return self.easy_move(piles)


def draw_piles(current_piles, selected):
    for i, pile in enumerate(current_piles):
        x, y = pile_positions[i]
        for j in range(pile):
            color = GREEN if (i, j) in selected else (139, 69, 19)
            stone_y = y - j * 2 * stone_radius
            pygame.draw.circle(screen, color, (x, stone_y), stone_radius)


def draw_text(text, x, y, color=BLACK, size="small"):
    fnt = font if size == "small" else large_font
    label = fnt.render(text, True, color)
    screen.blit(label, (x, y))

def draw_button(rect):
    pygame.draw.rect(screen, BLACK, rect)
    draw_text("Onayla", rect.x + 10, rect.y + 10, WHITE)


def draw_restart_button():
    pygame.draw.rect(screen, BLUE, restart_rect)
    draw_text("Yeniden Oyna", 330, 310 + HEADER_HEIGHT, WHITE, "small")



def select_stone(mx, my, current_piles, current_selected_stones, current_selected_pile):
    global stone_radius, MAX_SELECTABLE_STONES

    for i, (x, y) in enumerate(pile_positions):
        for j in range(current_piles[i]):
            sx, sy = x, y - j * 2 * stone_radius
            if abs(mx - sx) < stone_radius and abs(my - sy) < stone_radius:
                if current_selected_pile is None:
                    current_selected_pile = i
                if i != current_selected_pile:
                    return "wrong_pile", current_selected_stones, current_selected_pile

                if len(current_selected_stones) < MAX_SELECTABLE_STONES or (i, j) in current_selected_stones:
                    if (i, j) in current_selected_stones:
                        current_selected_stones.remove((i, j))
                    else:
                        current_selected_stones.append((i, j))
                    if not current_selected_stones:
                        current_selected_pile = None
                    return "ok", current_selected_stones, current_selected_pile
                else:
                    return "too_many", current_selected_stones, current_selected_pile
    return None, current_selected_stones, current_selected_pile



def confirm_selection(current_piles, current_selected_stones):
    if not current_selected_stones:
        return "no_stones", current_piles, 0  # Taş seçilmediyse puan değişimi yok

    for i, j in current_selected_stones:
        current_piles[i] -= 1

    num_stones = len(current_selected_stones)
    return "ok", current_piles, num_stones  # Seçilen taş sayısı döndürülüyor.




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

        draw_piles(test_piles, test_selected_stones)
        draw_button(button_rect)

        # Uyarı mesajı konumu (butonun altı)
        if test_warning_message:
            draw_text(test_warning_message, 200, button_rect.y + button_rect.height + 20, RED)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and test_current_player == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_x, mouse_y):
                    result, test_piles, num_stones = confirm_selection(test_piles, test_selected_stones)
                    if result == "no_stones":
                        test_warning_message = "Taş seçmediniz!"
                        test_player_score -= 5
                    elif result == "ok":
                        test_player_score += num_stones * 2 #Taş sayısına göre puan
                        test_selected_stones = []
                        test_selected_pile = None
                        test_warning_message = ""
                        if sum(test_piles) == 0:
                            test_game_over = True
                        else:
                            test_current_player = 2

                else:
                    result, test_selected_stones, test_selected_pile = select_stone(
                        mouse_x, mouse_y, test_piles, test_selected_stones, test_selected_pile
                    )
                    if result == "wrong_pile":
                        test_warning_message = "Sadece 1 yığın!"
                        test_player_score -= 5
                    elif result == "too_many":
                        test_warning_message = f"En fazla {MAX_SELECTABLE_STONES} taş!"
                        test_player_score -= 5
                    elif result == "ok":
                        test_warning_message = ""

            elif test_current_player == 2:
                time.sleep(0.5)
                ai_move = AI("easy").move(test_piles)
                if ai_move[0] is not None:
                    test_piles[ai_move[0]] -= ai_move[1]
                test_current_player = 1

        test_player_score = max(0, test_player_score)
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
    global warning_message, piles, player_score, ai_score, current_player, game_over, winner, ai, selected_stones, selected_pile, button_rect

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
    button_rect = pygame.Rect(350, 500 + HEADER_HEIGHT, 100, 50)  # Oyun başladığında buton aşağıda

    while True:
        screen.fill(WHITE)
        draw_text(f"Sıra: {'Oyuncu' if current_player == 1 else 'AI'}", 20, 20, BLUE)
        draw_text(f"Oyuncu Puanı: {player_score}", 20, 50, RED)
        draw_text(f"AI Puanı: {ai_score}", 260, 20, RED)
        draw_text(f"Zorluk: {difficulty}", 260, 50, GREEN)

        draw_piles(piles, selected_stones)
        draw_button(button_rect)

        if warning_message:
            draw_text(warning_message, 200, 450 + HEADER_HEIGHT, RED)

        if game_over:
            draw_text(f"Oyun Bitti! Kazanan: {'Oyuncu' if winner == 1 else 'AI'}", 150, 100, GREEN, "large")
            draw_text(f"Son Puan: {player_score} - {ai_score}", 200, 200, BLUE, "large")
            draw_restart_button()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and current_player == 1 and not game_over:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_x, mouse_y):
                    result, piles, num_stones = confirm_selection(piles, selected_stones) #num_stones eklendi
                    if result == "no_stones":
                        warning_message = "Taş seçmediniz!"
                        player_score -= 5
                    elif result == "ok":
                        player_score += num_stones * 2 # Taş sayısına göre puan
                        selected_stones = []
                        selected_pile = None
                        warning_message = ""
                        if sum(piles) == 0:
                            game_over = True
                            winner = current_player
                        else:
                            current_player = 2

                else:
                    result, selected_stones, selected_pile = select_stone(
                        mouse_x, mouse_y, piles, selected_stones, selected_pile
                    )
                    if result == "wrong_pile":
                        warning_message = "Sadece 1 yığın!"
                        player_score -= 5
                    elif result == "too_many":
                        warning_message = f"En fazla {MAX_SELECTABLE_STONES} taş!"
                        player_score -= 5
                    elif result == "ok":
                        warning_message = ""

            if game_over and event.type == pygame.MOUSEBUTTONDOWN:  # Yeniden Oyna düzeltmesi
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
                    button_rect = pygame.Rect(350, 420, 100, 50)  # Test için buton yukarı
                    test_score = test_game()  # Test oyununu tekrar başlat
                    if test_score >= 20:
                        difficulty = "hard"
                    elif test_score >= 10:
                        difficulty = "medium"
                    else:
                        difficulty = "easy"
                    ai = AI(difficulty)  # Yeni zorluk seviyesine göre AI
                    print(f"Test Oyunu Puanınız: {test_score}, Zorluk Seviyesi: {difficulty}")
                    show_difficulty_screen(difficulty) #Zorluk ekranını göster.
                    button_rect = pygame.Rect(350, 500 + HEADER_HEIGHT, 100, 50)  # Oyun başladığında butonu aşağı al
                    return # main fonksiyonunu tekrar başlatmamak için


        if current_player == 2 and not game_over:
            time.sleep(1)
            pile_index, stones_to_remove = ai.move(piles)
            if pile_index is not None:
                piles[pile_index] -= stones_to_remove
            if sum(piles) == 0:
                game_over = True
                winner = 2
            current_player = 1

        player_score = max(0, player_score)
        ai_score = max(0, ai_score)
        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()