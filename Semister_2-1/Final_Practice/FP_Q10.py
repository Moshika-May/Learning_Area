import math
import random
from abc import ABC, abstractmethod
from collections import defaultdict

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

    def __init__(self, bus=None):
        self._score = 0
        if bus is not None:
            bus.subscribe("enemy_destroyed", self._on_enemy_destroyed)

    @property
    def score(self):
        return self._score

    def add(self, points):
        if points < 0:
            raise ValueError("points must not be negative")
        self._score += points

    def reset(self):
        self._score = 0

    def _on_enemy_destroyed(self, source, **_):
        self.add(source.score_value)


# =============================================================================
class EventBus:
    """Publishers know only the bus; subscribers know only event names."""

    def __init__(self):
        self._handlers = defaultdict(list)

    def subscribe(self, event_name, handler):
        self._handlers[event_name].append(handler)

    def publish(self, event_name, **data):
        for handler in list(self._handlers[event_name]):
            handler(**data)


# =============================================================================
class Scorable(ABC):
    """Contract: anything that can award points must declare score_value."""

    @property
    @abstractmethod
    def score_value(self): ...


# =============================================================================
class GameObject(ABC):
    """Shared state and behaviour for everything that lives in the arena."""

    def __init__(self, x, y, width, height, color):
        self._pos = pygame.Vector2(x, y)
        self._rect = pygame.Rect(0, 0, width, height)
        self._color = color
        self._alive = True
        self._sync_rect()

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
        self._pos.x += dx
        self._pos.y += dy
        self._sync_rect()

    def move_to(self, x, y):
        self._pos.update(x, y)
        self._sync_rect()

    def clamp_to(self, bounds):
        self._rect.clamp_ip(bounds)
        self._pos.update(self._rect.center)

    def is_offscreen(self):
        return not SCREEN_RECT.inflate(160, 160).colliderect(self._rect)

    def draw(self, surface):
        pygame.draw.rect(surface, self._color, self._rect)

    @abstractmethod
    def update(self, dt): ...


# =============================================================================
class Bullet(GameObject):
    SPEED = 600

    def __init__(self, x, y):
        super().__init__(x, y, 6, 16, (255, 255, 120))


    def update(self, dt):
        self.move_by(0, -self.SPEED * dt)



# =============================================================================
class Enemy(GameObject, Scorable):
    """A hostile ship."""

    def __init__(self, x, y, speed=120, score_value=10, hp=1, color=(255, 90, 90)):
        super().__init__(x, y, 36, 36, color)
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



class DriftEnemy(Enemy):
    """Falls straight down."""

    def __init__(self, x, y):
        super().__init__(x, y)

    def update(self, dt):
        self.move_by(0, self.speed * dt)


class ZigZagEnemy(Enemy):
    """Falls in a sine wave and needs two hits."""

    def __init__(self, x, y):
        super().__init__(x, y, speed=100, score_value=20, hp=2, color=(255, 160, 60))
        self._origin_x = x
        self._age = 0.0

    def update(self, dt):
        self._age += dt
        x = self._origin_x + math.sin(self._age * 3) * 80
        self.move_to(x, self.pos.y + self.speed * dt)

    def draw(self, surface):
        pygame.draw.ellipse(surface, self.color, self.rect)


# =============================================================================
class Player(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 40, 40, (80, 200, 255))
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
        r = self.rect
        pygame.draw.polygon(surface, self.color, [r.midtop, r.bottomleft, r.bottomright])


# =============================================================================
class CollisionManager:
    """Detects collisions and PUBLISHES events. It never changes score or health itself."""

    def __init__(self, bus):
        self._bus = bus

    def process(self, objects):
        bullets = [o for o in objects if isinstance(o, Bullet)]
        enemies = [o for o in objects if isinstance(o, Enemy)]
        players = [o for o in objects if isinstance(o, Player)]
        for bullet in bullets:
            for enemy in enemies:
                if bullet.alive and enemy.alive and bullet.rect.colliderect(enemy.rect):
                    bullet.kill()
                    enemy.take_damage(1)
                    if not enemy.alive:
                        self._bus.publish("enemy_destroyed", source=enemy)
        for player in players:
            for enemy in enemies:
                if enemy.alive and player.rect.colliderect(enemy.rect):
                    enemy.kill()
                    self._bus.publish("player_hit", source=enemy)


# =============================================================================
class World:
    """Owns every object in the arena and runs one frame of game logic."""

    def __init__(self):
        self.player = Player(WIDTH // 2, HEIGHT - 60)
        self.objects = [self.player]
        self.enemy_types = [DriftEnemy, ZigZagEnemy]
        self.spawn_timer = 0.0
        self.over = False
        self.bus = EventBus()
        self.scoreboard = ScoreBoard(self.bus)
        self.collisions = CollisionManager(self.bus)
        self.bus.subscribe("player_hit", self._on_player_hit)
        self.bus.subscribe("player_died", self._on_player_died)

    def update(self, dt):
        now = pygame.time.get_ticks()
        if pygame.key.get_pressed()[pygame.K_SPACE]:
            bullet = self.player.try_shoot(now)
            if bullet:
                self.objects.append(bullet)

        for obj in self.objects:
            obj.update(dt)

        self.spawn_timer += dt
        if self.spawn_timer >= 1.0:
            self.spawn_timer = 0.0
            enemy = random.choice(self.enemy_types)(random.randint(40, WIDTH - 40), -20)
            self.objects.append(enemy)

        self.collisions.process(self.objects)

        self.objects = [o for o in self.objects if o.alive and not o.is_offscreen()]

    def _on_player_hit(self, source, **_):
        self.player.health.damage(1)
        if self.player.health.is_dead:
            self.bus.publish("player_died")

    def _on_player_died(self, **_):
        self.over = True

    def draw(self, surface, font):
        surface.fill(BACKGROUND)
        for obj in self.objects:
            obj.draw(surface)
        draw_hud(surface, font, self.scoreboard.score, self.player.health.current)


# =============================================================================
class GameState(ABC):
    """Contract every game state must honour."""

    def __init__(self, game):
        self.game = game

    def enter(self):
        pass

    def exit(self):
        pass

    @abstractmethod
    def handle_event(self, event): ...

    @abstractmethod
    def update(self, dt): ...

    @abstractmethod
    def draw(self, surface): ...


class MenuState(GameState):
    def handle_event(self, event):
        # TODO (Question 10):
        #   - On KEYDOWN + K_RETURN: self.game.change_state(PlayingState(self.game))
        #   - On KEYDOWN + K_ESCAPE: set self.game.running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.game.change_state(PlayingState(self.game))
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.running = False
        # raise NotImplementedError("Question 10 TODO")

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(BACKGROUND)
        draw_text(surface, self.game.big_font, "STAR COLLECTOR ARENA", (255, 220, 60), (WIDTH // 2, 220))
        draw_text(surface, self.game.font, "ENTER - start     ESC - quit", (220, 220, 240), (WIDTH // 2, 320))
        draw_text(surface, self.game.font, "Move: arrows / WASD     Shoot: SPACE", (140, 140, 170), (WIDTH // 2, 370))


class PlayingState(GameState):
    def __init__(self, game):
        super().__init__(game)
        # TODO (Question 10):
        #   - self.world = World()
        #   - Subscribe self._on_player_died to "player_died" on self.world.bus
        self.world = World()
        self.world.bus.subscribe("player_died", self._on_player_died)
        # raise NotImplementedError("Question 10 TODO")

    def _on_player_died(self, **_):
        # TODO (Question 10):
        #   - Switch to GameOverState(self.game, self.world.scoreboard.score)
        self.game.change_state(GameOverState(self.game, self.world.scoreboard.score))
        # raise NotImplementedError("Question 10 TODO")

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.world.update(dt)

    def draw(self, surface):
        self.world.draw(surface, self.game.font)


class GameOverState(GameState):
    def __init__(self, game, final_score):
        super().__init__(game)
        self.final_score = final_score

    def enter(self):
        # TODO (Question 10):
        #   - Raise self.game.high_score to self.final_score when it is higher
        if (self.final_score > self.game.high_score):
            self.game.high_score = self.final_score
        # raise NotImplementedError("Question 10 TODO")

    def handle_event(self, event):
        # TODO (Question 10):
        #   - KEYDOWN + K_RETURN: start a fresh PlayingState
        #   - KEYDOWN + K_ESCAPE: go back to MenuState
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.game.change_state(PlayingState(self.game))
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.change_state(MenuState(self.game))
        # raise NotImplementedError("Question 10 TODO")

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(BACKGROUND)
        draw_text(surface, self.game.big_font, "GAME OVER", (255, 90, 90), (WIDTH // 2, 220))
        draw_text(surface, self.game.font, f"Score {self.final_score}     Best {self.game.high_score}",
                  (255, 255, 255), (WIDTH // 2, 300))
        draw_text(surface, self.game.font, "ENTER - play again     ESC - menu", (200, 200, 220), (WIDTH // 2, 360))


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
        self.big_font = pygame.font.Font(None, 64)
        self.high_score = 0
        self.state = None
        self.change_state(MenuState(self))

    def change_state(self, new_state):
        # TODO (Question 10):
        #   - If there is a current state, call its exit()
        #   - Store new_state in self.state
        #   - Call enter() on it
        if (self.state):
            self.state.exit()
        self.state = new_state
        self.state.enter()
        # raise NotImplementedError("Question 10 TODO")

    def run(self, max_frames=None):
        frames = 0
        while self.running and (max_frames is None or frames < max_frames):
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.state.handle_event(event)
            self.state.update(dt)
            self.state.draw(self.screen)
            pygame.display.flip()
            frames += 1
        pygame.quit()


if __name__ == "__main__":
    Game().run()