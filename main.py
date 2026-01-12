from pygame import Rect
import random
import math

WIDTH = 960
HEIGHT = 540
TITLE = "First Platformer Game"

GRAVITY = 1400
MOVE_SPEED = 260
JUMP_SPEED = 560

FLOOR_Y = 470

GAME_MENU = "menu"
GAME_PLAY = "play"
GAME_OVER = "over"


class SpriteAnimator:
    def __init__(self, idle_frames, walk_frames, fps=10):
        self.idle_frames = idle_frames
        self.walk_frames = walk_frames
        self.fps = fps
        self.time_acc = 0.0
        self.frame_index = 0

    def update(self, dt, is_walking):
        frames = self.walk_frames if is_walking else self.idle_frames
        self.time_acc += dt
        step = 1.0 / self.fps
        while self.time_acc >= step:
            self.time_acc -= step
            self.frame_index = (self.frame_index + 1) % len(frames)

    def current_image(self, is_walking):
        frames = self.walk_frames if is_walking else self.idle_frames
        return frames[self.frame_index]


class Entity:
    def __init__(self, x, y, animator):
        self.actor = Actor(animator.current_image(False), (x, y))
        self.animator = animator
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.walking = False
        self.bob_time = random.random() * 10.0

    def rect(self):
        return self.actor.rect

    def update_animation(self, dt):
        self.animator.update(dt, self.walking)
        self.actor.image = self.animator.current_image(self.walking)

    def apply_gravity(self, dt):
        self.vy += GRAVITY * dt

    def move_and_collide_floor(self, dt):
        self.actor.x += self.vx * dt
        self.actor.y += self.vy * dt

        if self.actor.y >= FLOOR_Y:
            self.actor.y = FLOOR_Y
            self.vy = 0.0
            self.on_ground = True
        else:
            self.on_ground = False


class Hero(Entity):
    def __init__(self, x, y):
        animator = SpriteAnimator(
            idle_frames=["hero_idle_0", "hero_idle_1", "hero_idle_2", "hero_idle_3"],
            walk_frames=["hero_walk_0", "hero_walk_1", "hero_walk_2", "hero_walk_3"],
            fps=10,
        )
        super().__init__(x, y, animator)
        self.lives = 1

    def handle_input(self):
        self.vx = 0.0
        if keyboard.left:
            self.vx = -MOVE_SPEED
            self.facing = -1
        elif keyboard.right:
            self.vx = MOVE_SPEED
            self.facing = 1

        self.walking = abs(self.vx) > 1

    def jump(self, sound_on):
        if self.on_ground:
            self.vy = -JUMP_SPEED
            if sound_on:
                sounds.jump.play()


class Enemy(Entity):
    def __init__(self, x, y, x_min, x_max, speed):
        animator = SpriteAnimator(
            idle_frames=["enemy_idle_0", "enemy_idle_1", "enemy_idle_2", "enemy_idle_3"],
            walk_frames=["enemy_walk_0", "enemy_walk_1", "enemy_walk_2", "enemy_walk_3"],
            fps=8,
        )
        super().__init__(x, y, animator)
        self.x_min = x_min
        self.x_max = x_max
        self.vx = speed
        self.walking = True

    def patrol(self):
        if self.actor.x <= self.x_min:
            self.actor.x = self.x_min
            self.vx = abs(self.vx)
        elif self.actor.x >= self.x_max:
            self.actor.x = self.x_max
            self.vx = -abs(self.vx)


game_state = GAME_MENU
sound_on = True
music_on = True

btn_start = Rect((WIDTH // 2 - 140, 220), (280, 55))
btn_audio = Rect((WIDTH // 2 - 140, 290), (280, 55))
btn_exit = Rect((WIDTH // 2 - 140, 360), (280, 55))

hero = None
enemies = []
bg_scroll = 0.0


def start_music():
    if music_on:
        music.play("bgm")
        music.set_volume(0.55)
    else:
        music.stop()


def new_game():
    global hero, enemies, bg_scroll, game_state
    hero = Hero(120, FLOOR_Y)
    bg_scroll = 0.0

    enemies = []
    lanes = [(360, 520), (590, 840), (200, 330)]
    for i in range(3):
        x_min, x_max = lanes[i]
        x = random.randint(x_min + 20, x_max - 20)
        speed = random.choice([120, 150, 180]) * random.choice([-1, 1])
        enemies.append(Enemy(x, FLOOR_Y, x_min, x_max, speed))

    game_state = GAME_PLAY
    start_music()


def toggle_audio():
    global sound_on, music_on
    sound_on = not sound_on
    music_on = sound_on
    start_music()


def exit_game():
    raise SystemExit


def draw_button(r, label):
    screen.draw.filled_rect(r, (30, 30, 30))
    screen.draw.rect(r, (220, 220, 220))
    screen.draw.text(label, center=r.center, fontsize=34, color="white")


def update(dt):
    global bg_scroll, game_state

    if game_state != GAME_PLAY:
        return

    bg_scroll = (bg_scroll + 40 * dt) % WIDTH

    hero.handle_input()
    hero.apply_gravity(dt)
    hero.move_and_collide_floor(dt)
    hero.update_animation(dt)

    for e in enemies:
        e.apply_gravity(dt)
        e.move_and_collide_floor(dt)
        e.patrol()
        e.update_animation(dt)

        if hero.actor.colliderect(e.actor):
            if sound_on:
                sounds.hit.play()
            game_state = GAME_OVER
            music.stop()
            break


def on_key_down(key):
    if game_state == GAME_PLAY and key == keys.SPACE:
        hero.jump(sound_on)
    elif game_state == GAME_OVER and key == keys.RETURN:
        new_game()


def on_mouse_down(pos):
    global game_state

    if game_state == GAME_MENU:
        if btn_start.collidepoint(pos):
            new_game()
        elif btn_audio.collidepoint(pos):
            toggle_audio()
        elif btn_exit.collidepoint(pos):
            exit_game()
    elif game_state == GAME_OVER:
        game_state = GAME_MENU


def draw():
    screen.clear()

    # fundo
    screen.blit("bg", (-bg_scroll, 0))
    screen.blit("bg", (WIDTH - bg_scroll, 0))

    # chão
    screen.draw.filled_rect(Rect((0, FLOOR_Y + 25), (WIDTH, HEIGHT - (FLOOR_Y + 25))), (20, 60, 20))

    if game_state == GAME_MENU:
        screen.draw.text("Tiny Patrol Platformer", center=(WIDTH // 2, 130), fontsize=56, color="white")
        draw_button(btn_start, "Start Game")
        draw_button(btn_audio, f"Audio: {'ON' if sound_on else 'OFF'}")
        draw_button(btn_exit, "Exit")

        screen.draw.text(
            "Controls: LEFT/RIGHT + SPACE to jump",
            center=(WIDTH // 2, 440),
            fontsize=28,
            color="white",
        )

    elif game_state == GAME_PLAY:
        for e in enemies:
            e.actor.draw()

        # leve “respiração” visual no idle usando math (não troca sprites, só dá vida)
        hero_bob = 2.5 * math.sin(hero.bob_time)
        hero.bob_time += 0.08
        hero.actor.y += hero_bob
        hero.actor.draw()
        hero.actor.y -= hero_bob

        screen.draw.text("Avoid enemies. SPACE jumps.", topleft=(20, 20), fontsize=28, color="white")

    elif game_state == GAME_OVER:
        for e in enemies:
            e.actor.draw()
        hero.actor.draw()

        screen.draw.text("Game Over!", center=(WIDTH // 2, 190), fontsize=72, color="red")
        screen.draw.text("ENTER: restart | Click: menu", center=(WIDTH // 2, 260), fontsize=36, color="white")
