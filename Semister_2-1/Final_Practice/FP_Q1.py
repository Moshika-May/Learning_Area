import random
from collections import defaultdict
import pygame

WIDTH, HEIGHT = 800, 600
BACKGROUND = (12, 12, 28)

# --- All game data lives in global variables -------------------------------
player_x, player_y = WIDTH / 2, HEIGHT - 60
player_size = 40
player_speed = 300
bullets = []            # every bullet is a bare [x, y] list
enemies = []            # every enemy is a bare [x, y] list
score = 0
last_shot_time = 0
enemy_timer = 0.0


def move_player(keys, dt):
    """Arrow keys or WASD move the ship; it must never leave the screen."""
    global player_x, player_y
    # TODO (Question 1):
    #   - dx = RIGHT - LEFT (or d - a) and dy = DOWN - UP (or s - w)
    #   - Move by speed * dt on both axes
    #   - Clamp so the whole square stays inside the window (player_size / 2 margin)
    dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
    dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
    player_x += player_speed * dx * dt
    player_y += player_speed * dy * dt
    player_x = max(player_size / 2, min(WIDTH - player_size / 2, player_x))
    player_y = max(player_size / 2, min(HEIGHT - player_size / 2, player_y))
    # raise NotImplementedError("Question 1 TODO")


def try_shoot(keys, now):
    """SPACE shoots, but at most one bullet every 250 ms."""
    global last_shot_time
    # TODO (Question 1):
    #   - If SPACE is held AND 250 ms have passed since last_shot_time
    #   - append [player_x, player_y - 20] to bullets
    #   - store `now` in last_shot_time
    if (keys[pygame.K_SPACE] and now - last_shot_time >= 250):
        bullets.append([player_x, player_y - 20])
        last_shot_time = now
    # raise NotImplementedError("Question 1 TODO")


def update_world(dt):
    """Spawn, move, collide and clean up."""
    global bullets, enemies, score, enemy_timer
    enemy_timer += dt
    if enemy_timer >= 1.0:
        enemy_timer = 0.0
        enemies.append([random.randint(40, WIDTH - 40), -20])
    for b in bullets:
        b[1] -= 600 * dt
    for e in enemies:
        e[1] += 120 * dt
    for b in bullets[:]:
        for e in enemies[:]:
            if abs(b[0] - e[0]) < 20 and abs(b[1] - e[1]) < 20:
                bullets.remove(b)
                enemies.remove(e)
                score += 10
                break
    bullets = [b for b in bullets if b[1] > -20]
    enemies = [e for e in enemies if e[1] < HEIGHT + 40]


def draw(screen, font):
    screen.fill(BACKGROUND)
    half = player_size / 2
    pygame.draw.rect(screen, (80, 200, 255), (player_x - half, player_y - half, player_size, player_size))
    for b in bullets:
        pygame.draw.rect(screen, (255, 255, 120), (b[0] - 3, b[1] - 8, 6, 16))
    for e in enemies:
        pygame.draw.rect(screen, (255, 90, 90), (e[0] - 18, e[1] - 18, 36, 36))
    screen.blit(font.render(f"Score {score}", True, (255, 255, 255)), (12, 10))


def main(max_frames=None):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star Collector Arena - Procedural Baseline")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)
    running, frames = True, 0
    while running and (max_frames is None or frames < max_frames):
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        keys = pygame.key.get_pressed()
        move_player(keys, dt)
        try_shoot(keys, pygame.time.get_ticks())
        update_world(dt)
        draw(screen, font)
        pygame.display.flip()
        frames += 1
    pygame.quit()


if __name__ == "__main__":
    main()