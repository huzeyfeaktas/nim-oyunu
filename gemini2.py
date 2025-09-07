import pygame
import random

# Renkler
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Ekran boyutları
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Taş yığınları
heap_counts = [3, 5, 7]
heap_positions = [(100, 200), (300, 200), (500, 200)]  # Taş yığınlarının pozisyonları
stone_radius = 20
selected_stones = [[False] * count for count in heap_counts] # Seçilen taşları takip etmek için

# Buton
button_x = 300
button_y = 400
button_width = 200
button_height = 50


def draw_stones():
    for i, (x, y) in enumerate(heap_positions):
        for j in range(heap_counts[i]):
            color = RED if selected_stones[i][j] else WHITE  # Seçili taşlar kırmızı
            pygame.draw.circle(screen, color, (x + j * (stone_radius * 2 + 5), y), stone_radius)

def draw_button():
    pygame.draw.rect(screen, GREEN, (button_x, button_y, button_width, button_height))
    font = pygame.font.Font(None, 30)
    text = font.render("Onayla", True, BLACK)
    text_rect = text.get_rect(center=(button_x + button_width // 2, button_y + button_height // 2))
    screen.blit(text, text_rect)

def check_button_click(pos):
    return button_x <= pos[0] <= button_x + button_width and button_y <= pos[1] <= button_y + button_height

def computer_turn():
    total_stones = sum(heap_counts)
    nim_sum = 0
    for count in heap_counts:
        nim_sum ^= count
    
    if nim_sum != 0:
        for i in range(len(heap_counts)):
            target_size = heap_counts[i] ^ nim_sum
            if target_size < heap_counts[i]:
                take = self.heap_counts[i] - target_size
                remove_stones(i, take)
                break
    else:
        non_empty_heaps = [i for i, count in enumerate(heap_counts) if count > 0]
        if non_empty_heaps: # Boş olmayan yığın varsa
            heap_index = random.choice(non_empty_heaps)
            take = random.randint(1, min(3, heap_counts[heap_index]))
            remove_stones(i, take)

def remove_stones(heap_index, num_stones):
    global heap_counts
    heap_counts[heap_index] = max(0, heap_counts[heap_index] - num_stones)


def game_over():
    return all(count == 0 for count in heap_counts)


pygame.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Nim Oyunu")

running = True
player_turn = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and player_turn:
            for i, (x, y) in enumerate(heap_positions):
                for j in range(heap_counts[i]):
                    stone_x = x + j * (stone_radius * 2 + 5)
                    stone_y = y
                    distance = ((event.pos[0] - stone_x)**2 + (event.pos[1] - stone_y)**2)**0.5
                    if distance <= stone_radius :
                         selected_stones[i][j] = not selected_stones[i][j]

            if check_button_click(event.pos):  # Butona tıklandı mı?
                for i, heap in enumerate(selected_stones):
                    removed_count = sum(heap)
                    remove_stones(i, removed_count)

                    # Seçilen taşları sıfırla
                    selected_stones = [[False] * count for count in heap_counts]

                if not game_over():
                    player_turn = False
                    computer_turn()
                    player_turn = True


    screen.fill(BLACK)
    draw_stones()
    draw_button()

    if game_over():
        font = pygame.font.Font(None, 70)
        if player_turn:
            text = font.render("Kaybettin!", True, WHITE)
        else:
            text = font.render("Kazandın!", True, WHITE)

        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        screen.blit(text, text_rect)


    pygame.display.flip()

pygame.quit()