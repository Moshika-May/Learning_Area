import math
import random

import pygame

WIDTH, HEIGHT = 800, 600
FPS = 60
BACKGROUND = (12, 12, 28)
SCREEN_RECT = pygame.Rect(0, 0, WIDTH, HEIGHT)


def draw_hud(surface, font, score, hp):
    surface.blit(font.render(f"Score {score}", True, (255, 255, 255)), (12, 10))
    hp_img = font.render(f"HP {hp}", True, (255, 120, 120))
    surface.blit(hp_img, (WIDTH - hp_img.get_width() - 12, 10))


def draw_text(surface, font, text, color, center):
    img = font.render(text, True, color)
    surface.blit(img, img.get_rect(center=center))


# =============================================================================
class Health:
    """Owns a health value and guarantees 0 <= current <= maximum."""

    def __init__(self, maximum):
        if maximum <= 0:
            raise ValueError("maximum health must be positive")
        self._maximum = maximum
        self._current = maximum

    @property
    def current(self):
        return self._current

    @current.setter
    def current(self, value):
        self._current = max(0, min(self._maximum, int(value)))

    @property
    def maximum(self):
        return self._maximum

    @property
    def is_dead(self):
        return self._current == 0

    def damage(self, amount):
        if amount < 0:
            raise ValueError("damage must not be negative")
        self.current -= amount

    def heal(self, amount):
        if amount < 0:
            raise ValueError("heal amount must not be negative")
        self.current += amount


# =============================================================================
class Weapon:
    """Fire-rate rules live here, not in the Player."""

    def __init__(self, cooldown_ms=250):
        self.cooldown_ms = cooldown_ms          # goes through validating setter
        self._last_fired = -10**9

    @property
    def cooldown_ms(self):
        return self._cooldown_ms

    @cooldown_ms.setter
    def cooldown_ms(self, value):
        # TODO (Question 4):
        #   - Reject cooldown_ms <= 0 with ValueError
        #   - Otherwise store in self._cooldown_ms
        if (value <= 0):
            raise ValueError("cooldown can not less than 0")
        self._cooldown_ms = value
        # raise NotImplementedError("Question 4 TODO")

    def can_fire(self, now_ms):
        # TODO (Question 4):
        #   - True when at least cooldown_ms have passed since _last_fired
        return (now_ms - self._last_fired >= self._cooldown_ms)
        # raise NotImplementedError("Question 4 TODO")

    def fire(self, now_ms):
        # TODO (Question 4):
        #   - Remember the time of this shot in _last_fired
        self._last_fired = now_ms
        # raise NotImplementedError("Question 4 TODO")


class ScoreBoard:
    """Keeps the score. Nobody else may change it directly."""

    def __init__(self):
        self._score = 0

    @property
    def score(self):
        return self._score

    def add(self, points):
        # TODO (Question 4):
        #   - Raise ValueError for negative points
        #   - Otherwise add them to self._score
        if (points < 0):
            raise ValueError("point can not be negative")
        self._score += points
        # raise NotImplementedError("Question 4 TODO")

    def reset(self):
        self._score = 0







# =============================================================================


# =============================================================================
class Bullet:
    SPEED = 600

    def __init__(self, x, y):
        self._pos = pygame.Vector2(x, y)
        self._rect = pygame.Rect(0, 0, 6, 16)
        self._rect.center = (x, y)
        self._color = (255, 255, 120)
        self._alive = True

    @property
    def pos(self):
        return self._pos

    @property
    def rect(self):
        return self._rect

    @property
    def color(self):
        return self._color

    @property
    def alive(self):
        return self._alive

    def kill(self):
        self._alive = False

    def update(self, dt):
        self._pos.y -= self.SPEED * dt
        self._rect.center = (round(self._pos.x), round(self._pos.y))

    def is_offscreen(self):
        return not SCREEN_RECT.inflate(160, 160).colliderect(self._rect)

    def draw(self, surface):
        pygame.draw.rect(surface, self._color, self._rect)


# =============================================================================
class Enemy:
    """A hostile ship."""

    def __init__(self, x, y, speed=120, score_value=10, hp=1, color=(255, 90, 90)):
        self._pos = pygame.Vector2(x, y)
        self._rect = pygame.Rect(0, 0, 36, 36)
        self._rect.center = (x, y)
        self._color = color
        self._alive = True
        self._speed = speed
        self._hp = hp
        self._score_value = score_value

    @property
    def pos(self):
        return self._pos

    @property
    def rect(self):
        return self._rect

    @property
    def color(self):
        return self._color

    @property
    def alive(self):
        return self._alive

    def kill(self):
        self._alive = False

    @property
    def speed(self):
        return self._speed

    @property
    def hp(self):
        return self._hp

    @property
    def score_value(self):
        return self._score_value

    def take_damage(self, amount):
        if amount < 0:
            raise ValueError("damage must not be negative")
        self._hp -= amount
        if self._hp <= 0:
            self._alive = False

    def update(self, dt):
        self._pos.y += self._speed * dt
        self._rect.center = (round(self._pos.x), round(self._pos.y))

    def is_offscreen(self):
        return not SCREEN_RECT.inflate(160, 160).colliderect(self._rect)

    def draw(self, surface):
        pygame.draw.rect(surface, self._color, self._rect)






# =============================================================================
class Player:
    def __init__(self, x, y):
        self._pos = pygame.Vector2(x, y)
        self._rect = pygame.Rect(0, 0, 40, 40)
        self._rect.center = (x, y)
        self._color = (80, 200, 255)
        self._alive = True
        self._speed = 300
        self._health = Health(5)
        self._weapon = Weapon(250)

    @property
    def pos(self):
        return self._pos

    @property
    def rect(self):
        return self._rect

    @property
    def color(self):
        return self._color

    @property
    def alive(self):
        return self._alive

    def kill(self):
        self._alive = False


    @property
    def speed(self):
        return self._speed

    @speed.setter
    def speed(self, value):
        if not (1 <= value <= 800):
            raise ValueError("speed must be between 1 and 800")
        self._speed = value

    @property
    def health(self):
        return self._health

    @property
    def weapon(self):
        return self._weapon

    def try_shoot(self, now_ms):
        """Return a new Bullet at the ship's nose, or None while cooling down."""
        # TODO (Question 4):
        #   - Ask self.weapon.can_fire(now_ms) - if not allowed, return None
        #   - Otherwise call self.weapon.fire(now_ms)
        #   - Return a new Bullet(self.rect.centerx, self.rect.top)
        if not (self.weapon.can_fire(now_ms)):
            return (None)
        self.weapon.fire(now_ms)
        return (Bullet(self.rect.centerx, self.rect.top))
        # raise NotImplementedError("Question 4 TODO")

    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self._pos.x += dx * self.speed * dt
        self._pos.y += dy * self.speed * dt
        self._rect.center = (round(self._pos.x), round(self._pos.y))
        self._rect.clamp_ip(SCREEN_RECT)
        self._pos.update(self._rect.center)

    def draw(self, surface):
        pygame.draw.rect(surface, self._color, self._rect)




# =============================================================================
class World:
    """Owns every object in the arena and runs one frame of game logic."""

    def __init__(self):
        self.player = Player(WIDTH // 2, HEIGHT - 60)
        self.bullets = []
        self.enemies = []
        self.enemy_types = [Enemy]
        self.scoreboard = ScoreBoard()
        self.spawn_timer = 0.0
        self.over = False

    def update(self, dt):
        now = pygame.time.get_ticks()
        if pygame.key.get_pressed()[pygame.K_SPACE]:
            bullet = self.player.try_shoot(now)
            if bullet:
                self.bullets.append(bullet)

        self.player.update(dt)
        for bullet in self.bullets:
            bullet.update(dt)
        for enemy in self.enemies:
            enemy.update(dt)

        self.spawn_timer += dt
        if self.spawn_timer >= 1.0:
            self.spawn_timer = 0.0
            enemy = random.choice(self.enemy_types)(random.randint(40, WIDTH - 40), -20)
            self.enemies.append(enemy)

        bullets, enemies = self.bullets, self.enemies
        for bullet in bullets:
            for enemy in enemies:
                if bullet.alive and enemy.alive and bullet.rect.colliderect(enemy.rect):
                    bullet.kill()
                    enemy.take_damage(1)
                    if not enemy.alive:
                        self.scoreboard.add(enemy.score_value)
        for enemy in enemies:
            if enemy.alive and self.player.rect.colliderect(enemy.rect):
                enemy.kill()
                self.player.health.damage(1)
                if self.player.health.is_dead:
                    self.over = True

        self.bullets = [b for b in self.bullets if b.alive and not b.is_offscreen()]
        self.enemies = [e for e in self.enemies if e.alive and not e.is_offscreen()]


    def draw(self, surface, font):
        surface.fill(BACKGROUND)
        for bullet in self.bullets:
            bullet.draw(surface)
        for enemy in self.enemies:
            enemy.draw(surface)
        self.player.draw(surface)
        draw_hud(surface, font, self.scoreboard.score, self.player.health.current)




# =============================================================================
class Game:
    """Owns the window and the main loop."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Star Collector Arena")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.running = True
        self.world = World()

    def run(self, max_frames=None):
        frames = 0
        while self.running and (max_frames is None or frames < max_frames):
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            self.world.update(dt)
            self.world.draw(self.screen, self.font)
            if self.world.over:
                print("Game over! Score:", self.world.scoreboard.score)
                self.running = False
            pygame.display.flip()
            frames += 1
        pygame.quit()


if __name__ == "__main__":
    Game().run()