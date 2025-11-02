import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Set up the game window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)

# Player settings
player_width = 50
player_height = 40
player_x = WIDTH // 2 - player_width // 2
player_y = HEIGHT - player_height - 20
player_speed = 8
player_lives = 3  # <<< Yeni: Oyuncu can sayısı
initial_player_lives = 3 # <<< Yeni: Oyuna yeniden başlarken canları sıfırlamak için

# Bullet settings
bullet_width = 5
bullet_height = 15
bullet_speed = 10
bullets = []

# Enemy settings
enemy_width = 40
enemy_height = 40
enemy_speed = 3
enemies = []
enemy_spawn_rate = 30  # frames between enemy spawns
enemy_types = ["normal", "fast", "tough"]  # Different enemy types

# Power-up settings
powerup_width = 30
powerup_height = 30
powerup_speed = 2
powerups = []
powerup_spawn_rate = 300  # frames between powerup spawns
active_powerup = None
powerup_duration = 300  # frames

# Game settings
score = 0
font = pygame.font.SysFont(None, 36)
clock = pygame.time.Clock()
frame_count = 0
game_over = False

def draw_player(x, y):
    """Draw the player's spaceship"""
    pygame.draw.rect(screen, GREEN, [x, y, player_width, player_height])
    # Draw the cockpit
    pygame.draw.rect(screen, BLUE, [x + player_width//2 - 5, y, 10, 10])

def draw_bullet(x, y):
    """Draw a bullet"""
    pygame.draw.rect(screen, WHITE, [x, y, bullet_width, bullet_height])

def draw_enemy(x, y, enemy_type="normal"):
    """Draw an enemy based on its type"""
    if enemy_type == "normal":
        color = RED
    elif enemy_type == "fast":
        color = BLUE
    elif enemy_type == "tough":
        color = PURPLE
    else:
        color = RED

    pygame.draw.rect(screen, color, [x, y, enemy_width, enemy_height])
    # Draw enemy details
    pygame.draw.rect(screen, WHITE, [x + 5, y + 10, 10, 5])
    pygame.draw.rect(screen, WHITE, [x + enemy_width - 15, y + 10, 10, 5])

def check_collision(bullet_x, bullet_y, enemy_x, enemy_y):
    """Check if a bullet has hit an enemy"""
    # Check horizontal overlap
    if (bullet_x + bullet_width > enemy_x and bullet_x < enemy_x + enemy_width):
        # Check vertical overlap
        if (bullet_y + bullet_height > enemy_y and bullet_y < enemy_y + enemy_height):
             return True
    return False

def check_player_collision(player_x, player_y, enemy_x, enemy_y):
    """Check if an enemy has hit the player"""
    if (player_x < enemy_x + enemy_width and
        player_x + player_width > enemy_x and
        player_y < enemy_y + enemy_height and
        player_y + player_height > enemy_y):
        return True
    return False

def draw_game_over():
    """Display game over message"""
    game_over_text = font.render("GAME OVER", True, RED)
    score_text = font.render(f"Final Score: {score}", True, WHITE)
    restart_text = font.render("Press R to restart or Q to quit", True, WHITE)

    screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 50))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
    screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))

def draw_powerup(x, y):
    """Draw a power-up"""
    pygame.draw.rect(screen, YELLOW, [x, y, powerup_width, powerup_height])
    # Draw a star shape inside
    points = [
        (x + powerup_width // 2, y + 5),
        (x + powerup_width // 2 + 5, y + powerup_height // 2 - 5),
        (x + powerup_width - 5, y + powerup_height // 2),
        (x + powerup_width // 2 + 5, y + powerup_height // 2 + 5),
        (x + powerup_width // 2, y + powerup_height - 5),
        (x + powerup_width // 2 - 5, y + powerup_height // 2 + 5),
        (x + 5, y + powerup_height // 2),
        (x + powerup_width // 2 - 5, y + powerup_height // 2 - 5),
    ]
    pygame.draw.polygon(screen, WHITE, points)

def check_powerup_collision(player_x, player_y, powerup_x, powerup_y):
    """Check if player has collected a powerup"""
    if (player_x < powerup_x + powerup_width and
        player_x + player_width > powerup_x and
        player_y < powerup_y + powerup_height and
        player_y + player_height > powerup_y):
        return True
    return False

def reset_game():
    """Reset the game state"""
    global player_x, player_y, bullets, enemies, powerups, score, game_over, frame_count, active_powerup, player_lives # <<< Değişiklik: player_lives eklendi
    player_x = WIDTH // 2 - player_width // 2
    player_y = HEIGHT - player_height - 20
    bullets = []
    enemies = []
    powerups = []
    score = 0
    game_over = False
    frame_count = 0
    active_powerup = None
    player_lives = initial_player_lives # <<< Yeni: Canları başlangıç değerine sıfırla

# Main game loop
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                # Fire a bullet
                bullet_x = player_x + player_width // 2 - bullet_width // 2
                bullet_y = player_y
                # <<< Değişiklik: Rapid fire powerup kontrolü
                if active_powerup and active_powerup["type"] == "rapid_fire":
                    bullets.append([bullet_x - 5, bullet_y]) # Biraz sola
                    bullets.append([bullet_x + 5, bullet_y]) # Biraz sağa
                else:
                    bullets.append([bullet_x, bullet_y])

            if game_over and event.key == pygame.K_r:
                reset_game()

            if game_over and event.key == pygame.K_q:
                pygame.quit()
                sys.exit()

    if not game_over:
        # Player movement
        keys = pygame.key.get_pressed()
        current_player_speed = player_speed
        # <<< Değişiklik: Extra speed powerup kontrolü
        if active_powerup and active_powerup["type"] == "extra_speed":
            current_player_speed = 12 # Geçici olarak hızı artır
        else:
            current_player_speed = player_speed # Normal hıza dön

        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= current_player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - player_width:
            player_x += current_player_speed

        # Move bullets
        for bullet in bullets[:]:
            bullet[1] -= bullet_speed
            if bullet[1] < 0:
                bullets.remove(bullet)

        # Spawn enemies
        frame_count += 1
        if frame_count % enemy_spawn_rate == 0:
            enemy_x = random.randint(0, WIDTH - enemy_width)
            enemy_y = -enemy_height # Başlangıçta ekranın hemen üstünde
            enemy_type = random.choice(enemy_types)
            enemies.append([enemy_x, enemy_y, enemy_type, enemy_height]) # <<< Değişiklik: Düşman yüksekliğini de sakla

        # Spawn powerups occasionally
        if frame_count % powerup_spawn_rate == 0:
            powerup_x = random.randint(0, WIDTH - powerup_width)
            powerup_y = -powerup_height # Başlangıçta ekranın hemen üstünde
            powerups.append([powerup_x, powerup_y])

        # Handle active powerup timer
        if active_powerup:
            active_powerup["duration"] -= 1
            if active_powerup["duration"] <= 0:
                active_powerup = None
                # <<< Yeni: Extra speed bittiğinde hızı normale döndür
                # Bu kontrol player movement kısmına taşındı, burada gerek yok.

        # Move enemies
        for enemy in enemies[:]:
            # Adjust speed based on enemy type
            current_speed = enemy_speed
            if enemy[2] == "fast":
                current_speed = enemy_speed * 1.5
            elif enemy[2] == "tough":
                current_speed = enemy_speed * 0.8

            enemy[1] += current_speed

            # Check if enemy reached bottom
            if enemy[1] > HEIGHT:
                enemies.remove(enemy) # Düşmanı kaldır
                # <<< Değişiklik: Can azaltma
                if not (active_powerup and active_powerup["type"] == "shield"): # Kalkan aktif değilse can azalt
                    player_lives -= 1
                if player_lives <= 0:
                    game_over = True
                continue # Bu düşmanla işimiz bitti, sonraki adıma geç

            # Check collision with player
            # <<< Değişiklik: Kalkan kontrolü eklendi
            if check_player_collision(player_x, player_y, enemy[0], enemy[1]):
                if active_powerup and active_powerup["type"] == "shield":
                    # Kalkan aktif, düşmanı yok et, can gitmesin
                    if enemy in enemies:
                        enemies.remove(enemy)
                else:
                    # Kalkan yok, can azalt ve düşmanı yok et
                    player_lives -= 1
                    if enemy in enemies:
                         enemies.remove(enemy)
                    if player_lives <= 0:
                        game_over = True
                    # Çarpışma sonrası kısa bir bekleme veya görsel efekt eklenebilir (isteğe bağlı)
                continue # Bu düşmanla işimiz bitti (ya yok oldu ya da kalkanla engellendi)


            # Check collision with bullets
            bullet_hit_enemy = False # <<< Yeni: Kurşun isabet etti mi kontrolü
            for bullet in bullets[:]:
                # <<< Değişiklik: check_collision fonksiyonu düzeltildi ve kullanıldı
                if check_collision(bullet[0], bullet[1], enemy[0], enemy[1]):
                    if bullet in bullets:
                        bullets.remove(bullet) # Kurşunu kaldır

                    # Tough enemies take two hits
                    is_tough = enemy[2] == "tough"
                    if is_tough and len(enemy) == 4: # Henüz vurulmamışsa 'hit' ekle
                        enemy.append("hit")  # Mark as hit once
                        # <<< Yeni: Tough enemy vurulduğunda renk değişimi (isteğe bağlı)
                        # Görsel geri bildirim için düşmanın rengini biraz değiştirebiliriz.
                        # Bu kısım draw_enemy fonksiyonunda ele alınabilir veya burada geçici renk atanabilir.
                    else: # Ya tough değil ya da ikinci vuruş
                        if enemy in enemies:
                            enemies.remove(enemy)
                            if is_tough: # İkinci vuruşta kaldırıldıysa
                                score += 20
                            elif enemy[2] == "fast":
                                score += 15
                            else: # Normal enemy
                                score += 10
                        bullet_hit_enemy = True # <<< Yeni: Düşman bu kurşunla yok edildi
                        break # Bu kurşun bir düşmanı vurdu, diğer düşmanları kontrol etmesine gerek yok

            if bullet_hit_enemy: # <<< Yeni: Eğer düşman bir kurşunla yok edildiyse, diğer kurşunları bu düşman için kontrol etme
                 continue


        # Move powerups
        for powerup in powerups[:]:
            powerup[1] += powerup_speed

            # Remove if off screen
            if powerup[1] > HEIGHT:
                powerups.remove(powerup)
                continue

            # Check collision with player
            if check_powerup_collision(player_x, player_y, powerup[0], powerup[1]):
                powerups.remove(powerup)
                # Activate random powerup
                powerup_type = random.choice(["rapid_fire", "shield", "extra_speed"])
                active_powerup = {
                    "type": powerup_type,
                    "duration": powerup_duration
                }
                # <<< Değişiklik: Extra speed hemen uygulanmıyor, player movement içinde kontrol ediliyor.
                # Apply powerup effect immediately
                # if powerup_type == "extra_speed":
                #     player_speed = 12  # Temporarily increase speed # Bu satır kaldırıldı

    # --- Drawing ---
    # Clear the screen
    screen.fill(BLACK)

    # Draw stars in the background
    for i in range(50):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        pygame.draw.circle(screen, WHITE, (x, y), 1)

    # Draw score
    score_display = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_display, (10, 10))

    # <<< Yeni: Canları göster
    lives_display = font.render(f"Lives: {player_lives}", True, WHITE)
    screen.blit(lives_display, (WIDTH - lives_display.get_width() - 10, 10))

    # Draw active powerup status if any
    if active_powerup:
        powerup_text = font.render(f"Power-up: {active_powerup['type']} ({active_powerup['duration']//60}s)", True, YELLOW)
        screen.blit(powerup_text, (10, 50))

    # Draw player (with shield effect if active)
    draw_player(player_x, player_y)
    if active_powerup and active_powerup["type"] == "shield":
        pygame.draw.circle(screen, BLUE, (player_x + player_width//2, player_y + player_height//2),
                          player_width//1.5, 2)  # Draw shield as circle

    # Draw bullets
    for bullet in bullets:
        draw_bullet(bullet[0], bullet[1])

    # Draw enemies
    for enemy in enemies:
        # <<< Değişiklik: Düşman listesinde 4 veya 5 eleman olabilir (tough enemy için)
        draw_enemy(enemy[0], enemy[1], enemy[2])

    # Draw powerups
    for powerup in powerups:
        draw_powerup(powerup[0], powerup[1])

    # Draw game over screen if game is over
    if game_over:
        draw_game_over()

    # Update the display
    pygame.display.flip()

    # Set the frame rate
    clock.tick(60)