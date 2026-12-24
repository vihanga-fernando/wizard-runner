import pygame
import random
import os
import json
import sys

# Initialization
pygame.init()

sound_enabled = True

try:
    pygame.mixer.init()
except pygame.error:
    sound_enabled = False


def resource_path(relative_path):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def get_save_path(filename="highscore.json"):
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, filename)


HIGHSCORE = get_save_path("highscore.json")

# variable declaration
# Screen
WIDTH = 800
HEIGHT = 600

elapsed_ms = 0
speed_multiplier = 1.0
max_multiplier = 2.7

game_pause = False

game_over = False


# Magic energy bar calculation
magic_energy = 0
max_magic_energy = 8000  # milliseconds to fully charge
magic_energy_status = "charging"  # "charging" or "full"

overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

title_font = pygame.font.SysFont(None, 36)

hud_font = pygame.font.SysFont(None, 32)

pause_font = pygame.font.SysFont(None, 85)

ticks_ms = pygame.time.get_ticks()

# creating title screen
tit_screen = pygame.display.set_mode((WIDTH, HEIGHT))

# creating the screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Creating a clock object
clock = pygame.time.Clock()


def load_sound(path, volume=0.5):
    if not sound_enabled or not os.path.exists(path):
        return None
    snd = pygame.mixer.Sound(path)
    snd.set_volume(volume)
    return snd


sounds = {
    "jump": load_sound(resource_path("jump.wav"), 0.45),
    "shield": load_sound(resource_path("shield.wav"), 0.6),
    "fireball": load_sound(resource_path("fireball.wav"), 0.55),
    "gameover": load_sound(resource_path("gameover.wav"), 0.7)
}


def play_sound(name):
    snd = sounds.get(name)
    if snd is not None:
        snd.play()


def load_highscore():
    if not os.path.exists(HIGHSCORE):
        return 0
    try:
        with open(HIGHSCORE, "r") as f:
            data = json.load(f)
            return data.get("highscore", 0)
    except (OSError, ValueError, TypeError):
        return 0


def save_highscore(score):
    try:
        with open(HIGHSCORE, "w") as f:
            json.dump({"highscore": int(score)}, f, indent=2)
    except OSError:
        pass


def load_scale_img(img1, img2, img3, scale):
    img_clo = pygame.image.load(resource_path(img1)).convert_alpha()
    img_nor = pygame.image.load(resource_path(img2)).convert_alpha()
    img_wid = pygame.image.load(resource_path(img3)).convert_alpha()

    img_clo = pygame.transform.scale(img_clo, (scale, scale))
    img_nor = pygame.transform.scale(img_nor, (scale, scale))
    img_wid = pygame.transform.scale(img_wid, (scale, scale))

    return img_clo, img_nor, img_wid


# Creating Player class
class Player:
    def __init__(self):
        self.x = 82
        self.ground_y = 375
        self.y = self.ground_y
        self.y_velocity = 0
        self.gravity = 0.78
        self.jump_strength = -16
        self.is_grounded = True

        # Player image load and scale
        self.img_clo, self.img_nor, self.img_wid = load_scale_img(
            "wizard_closed.png", "wizard_normal.png", "wizard_wide.png", 135)

        # Smooth 3-frame player running sequence
        self.run_frames = [self.img_wid,
                           self.img_nor, self.img_clo, self.img_nor]
        self.frame_index = 0
        self.anim_timer = 0
        self.anim_delay = 95  # milliseconds between frames

        # Assigning invisible boxes around player for collision detection
        self.rect = pygame.Rect(self.x, self.y, 135, 135)

    def draw(self, x, y, frame):
        screen.blit(frame, (x, y))

# Creating Enemy class


class Enemy:
    def __init__(self, img_name, scale, y, hitbox_inflate, hitbox_scale=110):
        # Random starting position for Enemy1
        self.x = random.randint(900, 1100)
        self.y = y
        self.x_change = -6
        self.BASE_SPEED = -6

        # Enemy image load and scale
        closed_png = img_name + "_closed.png"
        normal_png = img_name + "_normal.png"
        wide_png = img_name + "_wide.png"

        self.img_clo, self.img_nor, self.img_wid = load_scale_img(
            closed_png, normal_png, wide_png, scale)

        # Smooth 3-frame enemy running sequence
        self.run_frames = [self.img_wid,
                           self.img_nor, self.img_clo, self.img_nor]
        self.frame_index = 0
        self.anim_timer = 0
        self.anim_delay = 95  # milliseconds between frames

        # Assigning invisible boxes around enemy for collision detection
        self.rect = pygame.Rect(self.x, self.y, hitbox_scale, hitbox_scale)

        # Assigning hitbox shrink value
        self.hitbox_inflate = hitbox_inflate

    def draw(self, x, y, frame):
        screen.blit(frame, (x, y))


# Creating FireBall class
class FireBall:
    def __init__(self):
        self.x = 135
        self.y = 365
        self.x_change = 15
        # "ready" means fireball is ready to be fired, "fire" means fireball is currently moving
        self.state = "ready"

        # Loading fireball image
        self.img = pygame.image.load(
            resource_path("fireball.png")).convert_alpha()
        self.img = pygame.transform.scale(self.img, (120, 120))

        # Assigning invisible boxes around fireball for collision detection
        self.rect = pygame.Rect(self.x, self.y, 120, 120)


# Creating Shield class
class Shield:
    def __init__(self, duration=6000, warn_duration=1800, blinks=3):
        self.x = 82
        self.y = 375
        # "inactive" means shield is turned off, "active" means shield is currently on
        self.state = "inactive"
        self.on_time = 0
        self.duration = duration
        self.warn_duration = warn_duration
        self.blinks = blinks

        # Loading shield image
        self.img = pygame.image.load(
            resource_path("shield.png")).convert_alpha()
        self.img = pygame.transform.scale(self.img, (135, 135))

        # Assigning invisible boxes around shield for collision detection
        self.rect = pygame.Rect(self.x, self.y, 135, 135)

    def timer(self, dt):
        self.on_time += dt
        # print(self.on_time)
        if self.on_time >= self.duration:
            self.state = "inactive"
            self.on_time = 0

        return self.state, self.on_time

    def draw(self, target_screen, player_y):

        warn_start = self.duration - self.warn_duration
        if self.on_time >= warn_start:
            cycle_ms = self.warn_duration / self.blinks
            phase = (self.on_time - warn_start) % cycle_ms
            # print(phase)
            if phase < cycle_ms * 0.5:
                return

        target_screen.blit(self.img, (self.x, player_y))

# Creating Parallax Layer class


class ParallaxLayer():
    def __init__(self, img, x1, x2, speed):
        self.img = img
        self.x1 = x1
        self.x2 = x2
        self.speed = speed
        self.BASE_SPEED = speed

    def update_draw_layer(self, target_screen, width, game_pause, y=0):
        if game_pause == False:
            self.x1 -= self.speed
            self.x2 -= self.speed

            if self.x1 <= -width:
                self.x1 = self.x1 + width * 2
            if self.x2 <= -width:
                self.x2 = self.x2 + width * 2

        target_screen.blit(self.img, (self.x1, y))
        target_screen.blit(self.img, (self.x2, y))


# Loading background images
sky_img = pygame.image.load(resource_path("bg_sky.jpeg")).convert()
sky_img = pygame.transform.scale(sky_img, (WIDTH, HEIGHT))

trees_img = pygame.image.load(resource_path("bg_trees.png")).convert_alpha()
trees_img = pygame.transform.scale(trees_img, (WIDTH, HEIGHT))

ground_img = pygame.image.load(resource_path("bg_ground.png")).convert_alpha()
ground_img = pygame.transform.scale(ground_img, (WIDTH, HEIGHT))

# Background scrolling positions and speeds
sky_x1, sky_x2 = 0, WIDTH
trees_x1, trees_x2 = 0, WIDTH
ground_x1, ground_x2 = 0, WIDTH

sky_speed = 0.5
trees_speed = 2.0
ground_speed = 5.0

highscore = load_highscore()
highscore_saved = False


# Creating player object
player = Player()

# Creating enemy1 object
enemy1 = Enemy("enemy1", 110, 383, (-50, -15))

# Creating enemy2 object
enemy2 = Enemy("enemy2", 110, 383, (-50, -15))

# Creating enemy3 object
enemy3 = Enemy("enemy3", 50, 443, (-5, -10), 50)

# Creating enemy4 object
enemy4 = Enemy("enemy4", 110, 350, (-50, -15))

# Creating enemy5 object
enemy5 = Enemy("enemy5", 65, 310, (-5, -35), 65)


enemy_list_simple = [enemy1, enemy2, enemy3]
enemy_list_hard = [enemy1, enemy2, enemy3, enemy4, enemy5]

# Creating fireball object
fireball = FireBall()

# Creating shield object
shield = Shield()

# Creating sky object
sky = ParallaxLayer(sky_img, sky_x1, sky_x2, sky_speed)

# Creating trees object
trees = ParallaxLayer(trees_img, trees_x1, trees_x2, trees_speed)

# Creating ground object
ground = ParallaxLayer(ground_img, ground_x1, ground_x2, ground_speed)


# Loading title screen
tit_screen_img = pygame.image.load(
    resource_path("title_screen.jpeg")).convert()
tit_screen_img = pygame.transform.scale(tit_screen_img, (WIDTH, HEIGHT))


# Caption and Icon

# Writing the window caption
pygame.display.set_caption("Wizard Runner")

# Loading icon image
icon = pygame.image.load(resource_path("wizard.png"))

# Assigning the icon image
pygame.display.set_icon(icon)


def magic_meter(dt, magic_energy, max_magic_energy, magic_energy_status):
    if magic_energy_status == "charging" and shield.state == "inactive" and fireball.state == "ready":
        magic_energy += dt
        if magic_energy >= max_magic_energy:
            magic_energy = max_magic_energy
            magic_energy_status = "full"
    return magic_energy, magic_energy_status


def score_calculator():
    score_multiplier = min(max_multiplier, (1.0 + (elapsed_ms/1000) * 0.05))
    score = (elapsed_ms/500) * score_multiplier
    return round(score)


def draw_score(target_screen, font, score):
    prompt = f"Score: {score}"
    score_surf = font.render(prompt, True, (255, 244, 214))
    rect = score_surf.get_rect(topright=(WIDTH-20, 16))
    target_screen.blit(score_surf, rect.topleft)


# Update running animation automatically
def run_anim(dt, anim_timer, anim_delay, frame_index, run_frames):
    anim_timer += dt
    if anim_timer >= anim_delay:
        anim_timer = 0
        frame_index = (frame_index + 1) % len(run_frames)
    return anim_timer, frame_index


def select_current_enemy(enemy_list_simple, enemy_list_hard):
    if elapsed_ms < 25000:
        return random.choice(enemy_list_simple)
    else:
        return random.choice(enemy_list_hard)


def update_speed(dt, max_multiplier, current_enemy):
    global elapsed_ms, speed_multiplier

    elapsed_ms += dt
    speed_multiplier = min(max_multiplier, (1.0 + (elapsed_ms/1000) * 0.02))

    sky.speed = sky.BASE_SPEED * (1.0 + (speed_multiplier - 1.0) * 0.25)
    trees.speed = trees.BASE_SPEED * (1.0 + (speed_multiplier - 1.0) * 0.7)
    ground.speed = ground.BASE_SPEED * speed_multiplier

    current_enemy.x_change = current_enemy.BASE_SPEED * speed_multiplier


def respawn_enemy(current_enemy):
    current_enemy.x = random.randint(1400, 2000)
    current_enemy = select_current_enemy(enemy_list_simple, enemy_list_hard)
    current_enemy.x = random.randint(900, 1100)
    current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
    current_enemy_hitbox = current_enemy.rect.inflate(
        *current_enemy.hitbox_inflate)

    return current_enemy, current_enemy_hitbox


def reset_run():
    global elapsed_ms, speed_multiplier, magic_energy, magic_energy_status, current_enemy, highscore, highscore_saved

    elapsed_ms = 0
    speed_multiplier = 1.0

    magic_energy = 0
    magic_energy_status = "charging"

    current_enemy = select_current_enemy(enemy_list_simple, enemy_list_hard)
    current_enemy.x = random.randint(900, 1100)
    current_enemy.x_change = current_enemy.BASE_SPEED

    shield.state = "inactive"
    shield.on_time = 0

    fireball.x = 135
    fireball.state = "ready"

    player.y = player.ground_y
    player.y_velocity = 0
    player.is_grounded = True

    sky.speed = sky.BASE_SPEED
    trees.speed = trees.BASE_SPEED
    ground.speed = ground.BASE_SPEED

    highscore = load_highscore()
    highscore_saved = False


def pause(score, overlay, font1, font2, highscore, highscore_saved):
    # Draw background
    sky.update_draw_layer(screen, WIDTH, game_pause)
    trees.update_draw_layer(screen, WIDTH, game_pause)
    ground.update_draw_layer(screen, WIDTH, game_pause)

    current_enemy.draw(current_enemy.x, current_enemy.y,
                       current_enemy.run_frames[current_enemy.frame_index])

    if shield.state == "active":
        shield.draw(screen, player.y)

    if fireball.state == "fire" and fireball.x < WIDTH + 20:
        screen.blit(fireball.img, (fireball.x, fireball.y))

    player.draw(player.x, player.y, player.run_frames[player.frame_index])
    draw_magic_bar(screen, hud_font, magic_energy,
                   max_magic_energy, magic_energy_status)
    draw_score(screen, hud_font, score)

    if game_over == False:
        overlay.fill((8, 12, 24, 175))
        screen.blit(overlay, (0, 0))
        text = "Paused!"
        text_surf = font1.render(text, True, (255, 255, 255))
        screen.blit(text_surf, text_surf.get_rect(
            center=(WIDTH//2, HEIGHT//2 - 66)))

    if game_over == True:

        overlay_color = (8, 12, 24, 175)
        title_color = (255, 120, 120)
        score_color = (255, 244, 214)
        restart_text_color = (248, 250, 255)
        exit_text_color = (248, 250, 255)

        overlay.fill(overlay_color)
        screen.blit(overlay, (0, 0))
        title_surf = font1.render("Game Over!", True, title_color)
        score_surf = font2.render(
            f"Your Score: {score}", True, score_color)
        highscore_surf = font2.render(
            f"HighScore: {highscore}", True, score_color)
        restart_surf = font2.render(
            "Press Enter to restart", True, restart_text_color)
        exit_surf = font2.render("Press esc to exit", True, exit_text_color)

        screen.blit(title_surf, title_surf.get_rect(
            center=(WIDTH//2, HEIGHT//2 - 130)))

        if score >= highscore:
            if highscore_saved == False:
                save_highscore(score)
                highscore = score
                highscore_saved = True
                # print("Reached")
            # print(f"Reached score > highcore block")
            best_score_surf = font2.render(
                f"New Best! : {score}", True, score_color)
            screen.blit(best_score_surf, best_score_surf.get_rect(
                center=(WIDTH//2, HEIGHT//2 - 40)))
        elif score < highscore:
            # print("Reached score <= highscore block")
            screen.blit(score_surf, score_surf.get_rect(
                center=(WIDTH//2, HEIGHT//2 - 45)))
            screen.blit(highscore_surf, highscore_surf.get_rect(
                center=(WIDTH//2, HEIGHT//2 + 5)))

        box_color = (20, 10, 158)
        border_color = (8, 5, 51)

        restart_rect = restart_surf.get_rect(
            center=(WIDTH//2 - 175, HEIGHT//2 + 115))
        restart_box = restart_rect.inflate(40, 60)
        pygame.draw.rect(screen, box_color, restart_box, border_radius=12)
        pygame.draw.rect(screen, border_color, restart_box,
                         width=3, border_radius=12)
        screen.blit(restart_surf, restart_rect.topleft)
        exit_rect = exit_surf.get_rect(
            center=(WIDTH//2 + 175, HEIGHT//2 + 115))
        exit_box = exit_rect.inflate(40, 60)
        pygame.draw.rect(screen, box_color, exit_box, border_radius=12)
        pygame.draw.rect(screen, border_color, exit_box,
                         width=3, border_radius=12)
        screen.blit(exit_surf, exit_rect.topleft)
    return highscore, highscore_saved


def draw_magic_bar(target_screen, font, magic_energy, max_magic_energy, status):
    x, y = 20, 18
    width, height = 220, 22

    ratio = min(1.0, magic_energy/max_magic_energy)
    fill_width = (width - 4) * ratio

    # Backing box
    bg_rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(target_screen, (14, 20, 38), bg_rect, border_radius=6)

    # Fill color: charging blue vs ready cyan
    fill_color = (56, 189, 248) if status == "full" else (59, 130, 246)
    if fill_width > 0:
        fill_rect = pygame.Rect(x+2, y+2, fill_width, height - 4)
        pygame.draw.rect(target_screen, (fill_color),
                         fill_rect, border_radius=4)

    # Border (brighter when full)
    border_color = (186, 230, 253) if status == "full" else (90, 110, 150)
    pygame.draw.rect(target_screen, border_color,
                     bg_rect, width=2, border_radius=6)

    # small label next to the bar
    label = "Magic Ready (Press X for fire / Press C for shield)" if status == "full" else "Magic"
    text_color = (224, 242, 254) if status == "full" else (180, 198, 224)
    label_surf = font.render(label, True, text_color)
    target_screen.blit(label_surf, (x, y + height + 6))


def title_screen(screen, tit_screen_img, font, ticks_ms):
    screen.blit(tit_screen_img, (0, 0))

    show_text = (ticks_ms//800) % 2 == 0

    if show_text:
        prompt_text = "Press Enter to continue"
        text_surf = font.render(prompt_text, True, (255, 255, 255))
        screen.blit(text_surf, (WIDTH//2 - 140, HEIGHT - 56))


def game_screen(events, dt):
    global current_enemy, magic_energy, magic_energy_status, running, game_pause, game_over

    screen.fill((16, 22, 48))

    score = score_calculator()

    update_speed(dt, max_multiplier, current_enemy)

    player.rect.topleft = (player.x, player.y)

    current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
    fireball.rect.topleft = (fireball.x, fireball.y)
    shield.rect.topleft = (shield.x, player.y)

    # Optional: slightly tighter hitboxes to ignore empty PNG padding
    player_hitbox = player.rect.inflate(-100, -20)
    current_enemy_hitbox = current_enemy.rect.inflate(
        *current_enemy.hitbox_inflate)
    fireball_hitbox = fireball.rect.inflate(-40, -30)
    shield_hitbox = shield.rect.inflate(-10, -10)

    magic_energy, magic_energy_status = magic_meter(
        dt, magic_energy, max_magic_energy, magic_energy_status)
    # print(f"Magic Energy: {magic_energy}, Status: {magic_energy_status}")

    for event in events:
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and player.is_grounded:
                player.y_velocity = player.jump_strength
                player.is_grounded = False
                play_sound("jump")
            if event.key == pygame.K_x and magic_energy_status == "full" and player.is_grounded:
                fireball.state = "fire"
                magic_energy = 0
                magic_energy_status = "charging"
                play_sound("fireball")
            if event.key == pygame.K_c and magic_energy_status == "full" and player.is_grounded:
                shield.state = "active"
                magic_energy = 0
                magic_energy_status = "charging"
                play_sound("shield")

    # Draw background
    sky.update_draw_layer(screen, WIDTH, game_pause)
    trees.update_draw_layer(screen, WIDTH, game_pause)
    ground.update_draw_layer(screen, WIDTH, game_pause)

    player.y_velocity += player.gravity
    player.y += player.y_velocity

    if player.y >= player.ground_y:
        player.y = player.ground_y
        player.y_velocity = 0
        player.is_grounded = True

    # Player running animation
    if player.is_grounded:
        player.anim_timer, player.frame_index = run_anim(
            dt, player.anim_timer, player.anim_delay, player.frame_index, player.run_frames)
    else:
        player.frame_index = 0

    # Enemy1 running animation
    current_enemy.anim_timer, current_enemy.frame_index = run_anim(
        dt, current_enemy.anim_timer, current_enemy.anim_delay, current_enemy.frame_index, current_enemy.run_frames
    )

    current_enemy.x += current_enemy.x_change

    current_enemy.draw(current_enemy.x, current_enemy.y,
                       current_enemy.run_frames[current_enemy.frame_index])

    # pygame.draw.rect(screen, (0, 0, 255), current_enemy_hitbox)

    if current_enemy.x < -100:  # Reset enemy position when it goes off-screen

        current_enemy, current_enemy_hitbox = respawn_enemy(current_enemy)

    if fireball.state == "fire" and fireball.x < WIDTH + 20:
        screen.blit(fireball.img, (fireball.x, fireball.y))
        fireball.x += fireball.x_change

        fireball.rect.topleft = (fireball.x, fireball.y)
        fireball_hitbox = fireball.rect.inflate(-40, -30)

        if fireball_hitbox.colliderect(current_enemy_hitbox):
            # print("Collision detected!")
            current_enemy, current_enemy_hitbox = respawn_enemy(current_enemy)

    elif fireball.state == "fire" and fireball.x >= WIDTH + 20:
        fireball.x = 135
        fireball.state = "ready"

    if shield.state == "active":
        shield.state, shield.on_time = shield.timer(dt)
        shield.draw(screen, player.y)

        shield.rect.topleft = (shield.x, player.y)
        shield_hitbox = shield.rect.inflate(-10, -10)

        if shield_hitbox.colliderect(current_enemy_hitbox):
            # print("Player was protected by shield")
            current_enemy, current_enemy_hitbox = respawn_enemy(current_enemy)

    if player_hitbox.colliderect(current_enemy_hitbox) and shield.state == "inactive":
        # print("Player hit by enemy!")
        # screen.fill((255, 0, 0))  # Flash red on collision
        game_pause = True
        game_over = True
        play_sound("gameover")
        return running, score, game_pause, game_over

    player.draw(player.x, player.y, player.run_frames[player.frame_index])

    # pygame.draw.rect(screen, (0, 255, 0), player_hitbox)
    draw_magic_bar(screen, hud_font, magic_energy,
                   max_magic_energy, magic_energy_status)

    draw_score(screen, hud_font, score)

    return running, score, game_pause, game_over


window_mode = "Title"

current_enemy = select_current_enemy(enemy_list_simple, enemy_list_hard)


running = True

# Game loop
while running:
    dt = min(clock.tick(60), 100)
    events = pygame.event.get()

    if window_mode == "Title":
        ticks_ms = pygame.time.get_ticks()
        title_screen(screen, tit_screen_img, title_font, ticks_ms)
    elif window_mode == "Game" and game_pause == False:
        running, score, game_pause, game_over = game_screen(events, dt)
    elif window_mode == "Game" and game_pause == True:
        highscore, highscore_saved = pause(
            score, overlay, pause_font, hud_font, highscore, highscore_saved)

    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_KP_ENTER, pygame.K_RETURN):
                if window_mode == "Title":
                    reset_run()
                    window_mode = "Game"

                if window_mode == "Game" and game_over == True:
                    reset_run()
                    game_over = False
                    game_pause = False

            if (event.key == pygame.K_ESCAPE) and (game_over == True):
                running = False

            if (game_pause == False) and (event.key == pygame.K_p) and window_mode == "Game":
                game_pause = True
            elif (game_pause == True) and (event.key == pygame.K_p) and (game_over == False):
                game_pause = False

    pygame.display.update()


pygame.quit()
