import pygame
import random
import math

# Initialization
pygame.init()

# variable declaration
# Screen
WIDTH = 800
HEIGHT = 600

elapsed_ms = 0
speed_multiplier = 1.0
max_multiplier = 2.7

# Magic energy bar calculation
magic_energy = 0
max_magic_energy = 8000  # milliseconds to fully charge
magic_energy_status = "charging"  # "charging" or "full"

title_font = pygame.font.SysFont(None, 36)

hud_font = pygame.font.SysFont(None, 32)

ticks_ms = pygame.time.get_ticks()

# creating title screen
tit_screen = pygame.display.set_mode((WIDTH, HEIGHT))

# creating the screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Creating a clock object
clock = pygame.time.Clock()


def load_scale_img(img1, img2, img3, scale):
    img_clo = pygame.image.load(img1).convert_alpha()
    img_nor = pygame.image.load(img2).convert_alpha()
    img_wid = pygame.image.load(img3).convert_alpha()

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
        self.img = pygame.image.load("fireball.png").convert_alpha()
        self.img = pygame.transform.scale(self.img, (120, 120))

        # Assigning invisible boxes around fireball for collision detection
        self.rect = pygame.Rect(self.x, self.y, 120, 120)


# Creating Shield class
class Shield:
    def __init__(self):
        self.x = 82
        self.y = 375
        # "inactive" means shield is turned off, "active" means shield is currently on
        self.state = "inactive"
        self.on_time = 0

        # Loading shield image
        self.img = pygame.image.load("shield.png").convert_alpha()
        self.img = pygame.transform.scale(self.img, (135, 135))

        # Assigning invisible boxes around shield for collision detection
        self.rect = pygame.Rect(self.x, player.y, 135, 135)

    def timer(self, dt):
        self.on_time += dt
        print(self.on_time)
        if self.on_time >= 5000:
            self.state = "inactive"
            self.on_time = 0

        return self.state, self.on_time

# Creating Parallax Layer class


class ParallaxLayer():
    def __init__(self, img, x1, x2, speed):
        self.img = img
        self.x1 = x1
        self.x2 = x2
        self.speed = speed
        self.BASE_SPEED = speed

    def update_draw_layer(self, target_screen, width, y=0):
        self.x1 -= self.speed
        self.x2 -= self.speed

        if self.x1 <= -width:
            self.x1 = self.x1 + width * 2
        if self.x2 <= -width:
            self.x2 = self.x2 + width * 2

        target_screen.blit(self.img, (self.x1, y))
        target_screen.blit(self.img, (self.x2, y))


# Loading background images
sky_img = pygame.image.load("bg_sky.jpeg").convert()
sky_img = pygame.transform.scale(sky_img, (WIDTH, HEIGHT))

trees_img = pygame.image.load("bg_trees.png").convert_alpha()
trees_img = pygame.transform.scale(trees_img, (WIDTH, HEIGHT))

ground_img = pygame.image.load("bg_ground.png").convert_alpha()
ground_img = pygame.transform.scale(ground_img, (WIDTH, HEIGHT))

# Background scrolling positions and speeds
sky_x1, sky_x2 = 0, WIDTH
trees_x1, trees_x2 = 0, WIDTH
ground_x1, ground_x2 = 0, WIDTH

sky_speed = 0.5
trees_speed = 2.0
ground_speed = 5.0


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
tit_screen_img = pygame.image.load("title_screen.jpeg").convert()
tit_screen_img = pygame.transform.scale(tit_screen_img, (WIDTH, HEIGHT))


# Caption and Icon

# Writing the window caption
pygame.display.set_caption("Wizard Runner")

# Loading icon image
icon = pygame.image.load("wizard.png")

# Assigning the icon image
pygame.display.set_icon(icon)


def magic_meter(dt, magic_energy, max_magic_energy, magic_energy_status):
    if magic_energy_status == "charging":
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
    global elapsed_ms, speed_multiplier, magic_energy, magic_energy_status, current_enemy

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


def title_screen(screen, tit_screen_img, font, ticks_ms):
    screen.blit(tit_screen_img, (0, 0))

    show_text = (ticks_ms//800) % 2 == 0

    if show_text:
        prompt_text = "Press Enter to continue"
        text_surf = font.render(prompt_text, True, (255, 255, 255))
        screen.blit(text_surf, (WIDTH//2 - 140, HEIGHT - 56))


def game_screen(events, dt):
    global current_enemy, magic_energy, magic_energy_status, running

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
            if event.key == pygame.K_x and magic_energy_status == "full" and player.is_grounded:
                fireball.state = "fire"
                magic_energy = 0
                magic_energy_status = "charging"
            if event.key == pygame.K_c and magic_energy_status == "full" and player.is_grounded:
                shield.state = "active"
                magic_energy = 0
                magic_energy_status = "charging"

    # Draw background
    sky.update_draw_layer(screen, WIDTH)
    trees.update_draw_layer(screen, WIDTH)
    ground.update_draw_layer(screen, WIDTH)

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
            print("Collision detected!")
            current_enemy, current_enemy_hitbox = respawn_enemy(current_enemy)

    elif fireball.state == "fire" and fireball.x >= WIDTH + 20:
        fireball.x = 135
        fireball.state = "ready"

    if shield.state == "active":
        shield.state, shield.on_time = shield.timer(dt)
        screen.blit(shield.img, (shield.x, player.y))

        shield.rect.topleft = (shield.x, player.y)
        shield_hitbox = shield.rect.inflate(-10, -10)

        if shield_hitbox.colliderect(current_enemy_hitbox):
            print("Player was protected by shield")
            current_enemy, current_enemy_hitbox = respawn_enemy(current_enemy)

    if player_hitbox.colliderect(current_enemy_hitbox) and shield.state == "inactive":
        print("Player hit by enemy!")
        screen.fill((255, 0, 0))  # Flash red on collision

    player.draw(player.x, player.y, player.run_frames[player.frame_index])

    # pygame.draw.rect(screen, (0, 255, 0), player_hitbox)

    draw_score(screen, hud_font, score)

    return running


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
    elif window_mode == "Game":
        running = game_screen(events, dt)

    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_KP_ENTER, pygame.K_RETURN):
                if window_mode == "Title":
                    reset_run()
                    window_mode = "Game"

    pygame.display.update()


pygame.quit()
