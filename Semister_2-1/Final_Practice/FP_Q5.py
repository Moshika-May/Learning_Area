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
        if value <= 0:
            raise ValueError("cooldown must be positive")
        self._cooldown_ms = value

    def can_fire(self, now_ms):
        return now_ms - self._last_fired >= self._cooldown_ms

    def fire(self, now_ms):
        self._last_fired = now_ms


class ScoreBoard:
    """Keeps the score. Nobody else may change it directly."""

    def __init__(self):
        self._score = 0

    @property
    def score(self):
        return self._score

    def add(self, points):
        if points < 0:
            raise ValueError("points must not be negative")
        self._score += points

    def reset(self):
        self._score = 0







# =============================================================================
class GameObject:
    """Shared state and behaviour for everything that lives in the arena."""

    def __init__(self, x, y, width, height, color):
        # TODO (Question 5):
        #   - self._pos = Vector2(x, y), self._rect = Rect(0, 0, width, height)
        #   - self._color = color, self._alive = True
        #   - finish with self._sync_rect()
        self._pos = pygame.Vector2(x, y)
        self._rect = pygame.Rect(0, 0, width, height)
        self._color = color
        self._alive = True
        self._sync_rect()
        # raise NotImplementedError("Question 5 TODO")

    def _sync_rect(self):
        self._rect.center = (round(self._pos.x), round(self._pos.y))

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

    def move_by(self, dx, dy):
        # TODO (Question 5):
        #   - Add dx and dy to self._pos
        #   - Then call self._sync_rect()
        self._pos.x += dx
        self._pos.y += dy
        self._sync_rect()
        # raise NotImplementedError("Question 5 TODO")

    def move_to(self, x, y):
        self._pos.update(x, y)
        self._sync_rect()

    def clamp_to(self, bounds):
        # TODO (Question 5):
        #   - Keep the whole rect inside bounds (Rect.clamp_ip)
        #   - Copy rect centre back into self._pos
        self._rect.clamp_ip(bounds)
        self._pos.update(self._rect.center)
        # raise NotImplementedError("Question 5 TODO")

    def is_offscreen(self):
        # TODO (Question 5):
        #   - Return True when the rect no longer touches SCREEN_RECT.inflate(160, 160)
        return not (SCREEN_RECT.inflate(160, 160).colliderect(self._rect))
        # raise NotImplementedError("Question 5 TODO")

    def draw(self, surface):
        pygame.draw.rect(surface, self._color, self._rect)


# =============================================================================
class Bullet(GameObject):
    SPEED = 600

    def __init__(self, x, y):
        # TODO (Question 5):
        #   - Call super().__init__(x, y, 6, 16, (255, 255, 120)) - delete duplicated setup
        super().__init__(x, y, 6, 16, (255, 255, 120))
        # raise NotImplementedError("Question 5 TODO")


    def update(self, dt):
        self.move_by(0, -self.SPEED * dt)



# =============================================================================
class Enemy(GameObject):
    """A hostile ship."""

    def __init__(self, x, y, speed=120, score_value=10, hp=1, color=(255, 90, 90)):
        # TODO (Question 5):
        #   - Call super().__init__(x, y, 36, 36, color) - delete duplicated setup
        super().__init__(x, y, 36, 36, color)
        # raise NotImplementedError("Question 5 TODO")
        self._speed = speed
        self._hp = hp
        self._score_value = score_value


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
        self.move_by(0, self._speed * dt)






# =============================================================================
class Player(GameObject):
    def __init__(self, x, y):
        # TODO (Question 5):
        #   - Call super().__init__(x, y, 40, 40, (80, 200, 255)) - delete duplicated setup
        super().__init__(x, y, 40, 40, (80, 200, 255))
        # raise NotImplementedError("Question 5 TODO")
        self._speed = 300
        self._health = Health(5)
        self._weapon = Weapon(250)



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
        if not self.weapon.can_fire(now_ms):
            return None
        self.weapon.fire(now_ms)
        return Bullet(self.rect.centerx, self.rect.top)

    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self.move_by(dx * self.speed * dt, dy * self.speed * dt)
        self.clamp_to(SCREEN_RECT)

    def draw(self, surface):
        super().draw(surface)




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