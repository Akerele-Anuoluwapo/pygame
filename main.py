import pygame
import random
import sys
import math

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neuro Virtual Reality")

clock = pygame.time.Clock()

title_font = pygame.font.SysFont("Arial", 70)
menu_font = pygame.font.SysFont("Arial", 40)
small_font = pygame.font.SysFont("Arial", 26)

# =========================
# LOAD ASSETS
# =========================
background = pygame.image.load("assets/background.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

character_img = pygame.image.load("assets/character_no_bg.png").convert_alpha()
monster_img = pygame.image.load("assets/hero_no_bg.png").convert_alpha()

character_img = pygame.transform.scale(character_img, (260, 260))
monster_img = pygame.transform.scale(monster_img, (260, 260))
monster_img = pygame.transform.flip(monster_img, True, False)

try:
    click_sound = pygame.mixer.Sound("assets/victory.mp3")
except:
    click_sound = None

# =========================
# STATES
# =========================
MENU = "menu"
DIFFICULTY = "difficulty"
PLAYING = "playing"
GAME_OVER = "game_over"

game_state = MENU
difficulty = "medium"

# =========================
# LEVEL SYSTEM
# =========================
current_level = 1
max_level = 3
monster_max_health = 0

# =========================
# CHARACTER POSITION
# =========================
char_x = 150
char_y = HEIGHT // 2 - 130

# =========================
# RESET FUNCTION
# =========================
def reset_game():
    global calm_level, aura_power, monster_health
    global monster_x, player_health, boss_mode
    global win, monster_max_health, attack_timer

    calm_level = 60
    aura_power = 70
    player_health = 100
    attack_timer = 0

    boss_mode = True if current_level == 3 else False

    base_health = 150 + (current_level * 50)

    if difficulty == "easy":
        monster_health = base_health
    elif difficulty == "medium":
        monster_health = base_health + 50
    else:
        monster_health = base_health + 100

    if boss_mode:
        monster_health += 200

    monster_max_health = monster_health
    monster_x = WIDTH - 350
    win = False

reset_game()

# =========================
# BUTTON CLASS
# =========================
class Button:
    def __init__(self, text, x, y):
        self.text = text
        self.rect = pygame.Rect(x, y, 300, 60)

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()

        if self.rect.collidepoint(mouse_pos):
            color = (80, 80, 80)
            rect = self.rect.inflate(10, 5)
        else:
            color = (40, 40, 40)
            rect = self.rect

        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, (255,255,255), rect, 2)

        txt = menu_font.render(self.text, True, (255,255,255))
        screen.blit(txt, (
            rect.x + rect.width//2 - txt.get_width()//2,
            rect.y + rect.height//2 - txt.get_height()//2
        ))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)

# =========================
# BUTTONS
# =========================
start_button = Button("START", WIDTH//2 - 150, 350)
easy_button = Button("EASY", WIDTH//2 - 150, 300)
medium_button = Button("MEDIUM", WIDTH//2 - 150, 380)
hard_button = Button("HARD", WIDTH//2 - 150, 460)
retry_button = Button("RETRY", WIDTH//2 - 150, 420)
quit_button = Button("QUIT", WIDTH//2 - 150, 500)
next_button = Button("NEXT LEVEL", WIDTH//2 - 150, 350)

# =========================
# DRAW BAR
# =========================
def draw_bar(x, y, value, color, max_value, label):
    text = small_font.render(label, True, (255,255,255))
    screen.blit(text, (x, y - 25))

    pygame.draw.rect(screen, (255,255,255), (x, y, 300, 25), 2)

    fill = (value / max_value) * 296
    pygame.draw.rect(screen, color, (x+2, y+2, fill, 21))

# =========================
# MAIN LOOP
# =========================
running = True
bg_offset = 0

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()

            if game_state == MENU:
                if start_button.clicked(mouse_pos):
                    game_state = DIFFICULTY

            elif game_state == DIFFICULTY:
                if easy_button.clicked(mouse_pos):
                    difficulty = "easy"
                elif medium_button.clicked(mouse_pos):
                    difficulty = "medium"
                elif hard_button.clicked(mouse_pos):
                    difficulty = "hard"
                else:
                    continue

                reset_game()
                game_state = PLAYING

            elif game_state == GAME_OVER:
                if retry_button.clicked(mouse_pos):
                    current_level = 1
                    reset_game()
                    game_state = PLAYING
                elif quit_button.clicked(mouse_pos):
                    running = False
                elif win and current_level < max_level:
                    if next_button.clicked(mouse_pos):
                        current_level += 1
                        reset_game()
                        game_state = PLAYING

    screen.fill((0,0,0))

    # =========================
    # MENU
    # =========================
    if game_state == MENU:
        screen.blit(background, (0,0))

        title = title_font.render("Neuro VR", True, (255,255,255))
        subtitle = menu_font.render("Can You Control Your Fear?", True, (200,200,200))

        screen.blit(title, (WIDTH//2 - title.get_width()//2, 200))
        screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 270))

        start_button.draw()

    # =========================
    # DIFFICULTY
    # =========================
    elif game_state == DIFFICULTY:
        screen.blit(background, (0,0))

        title = title_font.render("Select Difficulty", True, (255,255,255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 180))

        easy_button.draw()
        medium_button.draw()
        hard_button.draw()

    # =========================
    # PLAYING
    # =========================
    elif game_state == PLAYING:

        screen.blit(background, (0,0))
        keys = pygame.key.get_pressed()

        # Calm / Fear
        if keys[pygame.K_c]:
            calm_level += 0.4
        if keys[pygame.K_f]:
            calm_level -= 0.6

        calm_level = max(0, min(100, calm_level))

        # HOLD C to attack
        if keys[pygame.K_c] and calm_level > 60:
            aura_power += 0.4
            monster_health -= 0.8
        else:
            aura_power -= 0.2

        aura_power = max(0, min(100, aura_power))

        # Monster attack
        attack_timer += 1
        if attack_timer > 90:
            attack_timer = 0
            damage = 8
            if keys[pygame.K_c]:
                damage *= 0.4
            player_health -= damage

        # Win / Lose
        if monster_health <= 0:
            win = True
            game_state = GAME_OVER

        if player_health <= 0:
            win = False
            game_state = GAME_OVER

        # Character
        screen.blit(character_img, (char_x, char_y))

        # Fire aura
        if keys[pygame.K_c]:
            for i in range(15):
                pygame.draw.circle(screen,
                    (255, random.randint(80,150), 0),
                    (char_x + 130 + random.randint(-40,40),
                     char_y + 130 + random.randint(-60,60)),
                    random.randint(4,8))

        # Monster
        screen.blit(monster_img, (monster_x, char_y))

        # UI
        draw_bar(50, 50, player_health, (0,200,255), 100, "Player Strength")
        draw_bar(50, 90, aura_power, (0,255,0), 100, "Aura Power")
        draw_bar(WIDTH - 350, 50, monster_health, (255,0,0), monster_max_health, "Monster Strength")

        # Instructions
        screen.blit(small_font.render("Hold C = Attack", True, (200,255,200)), (50, HEIGHT-70))
        screen.blit(small_font.render("Press F = Panic", True, (255,200,200)), (50, HEIGHT-40))

    # =========================
    # GAME OVER
    # =========================
    elif game_state == GAME_OVER:

        screen.blit(background, (0,0))

        result = "YOU WON!" if win else "FEAR HAS CONSUMED YOU"
        result_text = title_font.render(result, True, (255,255,255))
        screen.blit(result_text, (WIDTH//2 - result_text.get_width()//2, 220))

        retry_button.draw()
        quit_button.draw()

    pygame.display.flip()

pygame.quit()
sys.exit()