import pygame

# Initialization
pygame.init()

# variable declaration
# Screen
WIDTH = 800
HEIGHT = 600

# Player
player_x = 82
ground_y = 375
player_y = ground_y
player_y_velocity = 0
gravity = 0.78
jump_stength = -18
is_grounded = True


# Enemy1
enemy1_x = 700
enemy1_y = 383
enemy1_x_change = -6


# Fireball
fireball_x = 135
fireball_y = 365
fireball_x_change = 6
# "ready" means fireball is ready to be fired, "fire" means fireball is currently moving
fireball_state = "ready"


# creating the screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))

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

# Loading fireball image
fireball_img = pygame.image.load("fireball.png").convert_alpha()
fireball_img = pygame.transform.scale(fireball_img, (120, 120))


# Caption and Icon

# Writing the window caption
pygame.display.set_caption("Wizard Runner")

# Loading icon image
icon = pygame.image.load("wizard.png")

# Assigning the icon image
pygame.display.set_icon(icon)


def load_scale_img(img1, img2, img3, scale):
    img_clo = pygame.image.load(img1).convert_alpha()
    img_nor = pygame.image.load(img2).convert_alpha()
    img_wid = pygame.image.load(img3).convert_alpha()

    img_clo = pygame.transform.scale(img_clo, (scale, scale))
    img_nor = pygame.transform.scale(img_nor, (scale, scale))
    img_wid = pygame.transform.scale(img_wid, (scale, scale))

    return img_clo, img_nor, img_wid


# Player image load and scale
player_img_clo, player_img_nor, player_img_wid = load_scale_img(
    "wizard_closed.png", "wizard_normal.png", "wizard_wide.png", 135)

# Smooth 3-frame player running sequence
player_run_frames = [player_img_wid,
                     player_img_nor, player_img_clo, player_img_nor]
player_frame_index = 0
player_anim_timer = 0
player_anim_delay = 95  # milliseconds between frames


# Enemy1 image load and scale
enemy1_img_clo, enemy1_img_nor, enemy1_img_wid = load_scale_img(
    "enemy1_closed.png", "enemy1_normal.png", "enemy1_wide.png", 110)


# Smooth 3-frame enemy1 running sequence
enemy1_run_frames = [enemy1_img_wid,
                     enemy1_img_nor, enemy1_img_clo, enemy1_img_nor]
enemy1_frame_index = 0
enemy1_anim_timer = 0
enemy1_anim_delay = 95  # milliseconds between frames

# Magic energy bar calculation
magic_energy = 0
max_magic_energy = 8000  # milliseconds to fully charge
magic_energy_status = "charging"  # "charging" or "full"


def magic_meter(dt, magic_energy, max_magic_energy, magic_energy_status):
    if magic_energy_status == "charging":
        magic_energy += dt
        if magic_energy >= max_magic_energy:
            magic_energy = max_magic_energy
            magic_energy_status = "full"
    return magic_energy, magic_energy_status


clock = pygame.time.Clock()


def fire(fireball_state):
    fireball_state = "fire"

    return fireball_state


def player(x, y, frame):
    screen.blit(frame, (x, y))


def enemy1(x, y, frame):
    screen.blit(frame, (x, y))

# Update running animation automatically


def run_anim(dt, anim_timer, anim_delay, frame_index, run_frames):
    anim_timer += dt
    if anim_timer >= anim_delay:
        anim_timer = 0
        frame_index = (frame_index + 1) % len(run_frames)
    return anim_timer, frame_index


def update_draw_layer(target_screen, img, x1, x2, speed, width, y=0):
    x1 -= speed
    x2 -= speed

    if x1 <= -width:
        x1 = x1 + width * 2
    if x2 <= -width:
        x2 = x2 + width * 2

    target_screen.blit(img, (x1, y))
    target_screen.blit(img, (x2, y))

    return x1, x2


running = True

# Game loop
while running:
    dt = clock.tick(60)
    screen.fill((16, 22, 48))

    magic_energy, magic_energy_status = magic_meter(
        dt, magic_energy, max_magic_energy, magic_energy_status)
    # print(f"Magic Energy: {magic_energy}, Status: {magic_energy_status}")

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and is_grounded:
                player_y_velocity = jump_stength
                is_grounded = False
            if event.key == pygame.K_x and magic_energy_status == "full" and is_grounded:
                fireball_state = fire(fireball_state)
                magic_energy = 0
                magic_energy_status = "charging"

    # Draw background
    sky_x1, sky_x2 = update_draw_layer(
        screen, sky_img, sky_x1, sky_x2, sky_speed, WIDTH)
    trees_x1, trees_x2 = update_draw_layer(
        screen, trees_img, trees_x1, trees_x2, trees_speed, WIDTH)
    ground_x1, ground_x2 = update_draw_layer(
        screen, ground_img, ground_x1, ground_x2, ground_speed, WIDTH)

    player_y_velocity += gravity
    player_y += player_y_velocity

    if player_y >= ground_y:
        player_y = ground_y
        player_y_velocity = 0
        is_grounded = True

    if fireball_state == "fire" and fireball_x < WIDTH + 20:
        screen.blit(fireball_img, (fireball_x, fireball_y))
        fireball_x += fireball_x_change

    elif fireball_state == "fire" and fireball_x >= WIDTH + 20:
        fireball_x = 135
        fireball_state = "ready"

    # Player running animation
    if is_grounded:
        player_anim_timer, player_frame_index = run_anim(
            dt, player_anim_timer, player_anim_delay, player_frame_index, player_run_frames)
    else:
        player_frame_index = 0

    # Enemy1 running animation
    enemy1_anim_timer, enemy1_frame_index = run_anim(
        dt, enemy1_anim_timer, enemy1_anim_delay, enemy1_frame_index, enemy1_run_frames
    )

    enemy1_x += enemy1_x_change

    player(player_x, player_y, player_run_frames[player_frame_index])

    enemy1(enemy1_x, enemy1_y, enemy1_run_frames[enemy1_frame_index])

    pygame.display.update()

pygame.quit()
