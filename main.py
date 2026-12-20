import pygame
import random
import math

# Initialization
pygame.init()

# variable declaration
# Screen
WIDTH = 800
HEIGHT = 600

# Magic energy bar calculation
magic_energy = 0
max_magic_energy = 8000  # milliseconds to fully charge
magic_energy_status = "charging"  # "charging" or "full"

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
        self.jump_strength = -18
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

    def timer(self, dt):
        self.on_time += dt
        print(self.on_time)
        if self.on_time >= 5000:
            self.state = "inactive"
            self.on_time = 0

        return self.state, self.on_time


# Creating player object
player = Player()

# Creating enemy1 object
enemy1 = Enemy("enemy1", 110, 383, (-50, -15))

# Creating enemy2 object
enemy2 = Enemy("enemy2", 110, 383, (-50, -15))

# Creating enemy3 object
enemy3 = Enemy("enemy3", 50, 443, (-10, -5))

# Creating enemy4 object
enemy4 = Enemy("enemy4", 110, 350, (-50, -15))

# Creating enemy5 object
enemy5 = Enemy("enemy5", 65, 290, (-20, -35), 65)


enemy_list = [enemy1, enemy2, enemy3, enemy4, enemy5]

# Creating fireball object
fireball = FireBall()

# Creating shield object
shield = Shield()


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


def iscollision(enemy_x, enemy_y, obj_x, obj_y, threshold=27):
    distance = math.sqrt(((enemy_x - obj_x) ** 2) + ((enemy_y - obj_y) ** 2))
    if distance < threshold:
        return True
    else:
        return False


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


def select_current_enemy(enemy_list):
    return random.choice(enemy_list)


current_enemy = select_current_enemy(enemy_list)

running = True

# Game loop
while running:
    dt = clock.tick(60)
    screen.fill((16, 22, 48))

    player.rect.topleft = (player.x, player.y)
    current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
    fireball.rect.topleft = (fireball.x, fireball.y)

    # Optional: slightly tighter hitboxes to ignore empty PNG padding
    player_hitbox = player.rect.inflate(-100, -20)
    current_enemy_hitbox = current_enemy.rect.inflate(-50, -15)
    fireball_hitbox = fireball.rect.inflate(-40, -30)

    magic_energy, magic_energy_status = magic_meter(
        dt, magic_energy, max_magic_energy, magic_energy_status)
    # print(f"Magic Energy: {magic_energy}, Status: {magic_energy_status}")

    for event in pygame.event.get():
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
    sky_x1, sky_x2 = update_draw_layer(
        screen, sky_img, sky_x1, sky_x2, sky_speed, WIDTH)
    trees_x1, trees_x2 = update_draw_layer(
        screen, trees_img, trees_x1, trees_x2, trees_speed, WIDTH)
    ground_x1, ground_x2 = update_draw_layer(
        screen, ground_img, ground_x1, ground_x2, ground_speed, WIDTH)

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

    if current_enemy.x < -100:  # Reset enemy position when it goes off-screen
        current_enemy.x = random.randint(900, 1100)
        current_enemy = select_current_enemy(enemy_list)
        current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
        current_enemy_hitbox = current_enemy.rect.inflate(-50, -15)

    if fireball.state == "fire" and fireball.x < WIDTH + 20:
        screen.blit(fireball.img, (fireball.x, fireball.y))
        fireball.x += fireball.x_change

        fireball.rect.topleft = (fireball.x, fireball.y)
        fireball_hitbox = fireball.rect.inflate(-40, -30)

        if fireball_hitbox.colliderect(current_enemy_hitbox):
            print("Collision detected!")
            current_enemy.x = random.randint(900, 1100)
            current_enemy = select_current_enemy(enemy_list)
            current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
            current_enemy_hitbox = current_enemy.rect.inflate(-50, -15)

    elif fireball.state == "fire" and fireball.x >= WIDTH + 20:
        fireball.x = 135
        fireball.state = "ready"

    if shield.state == "active":
        shield.state, shield.on_time = shield.timer(dt)

    if player_hitbox.colliderect(current_enemy_hitbox) and shield.state == "inactive":
        print("Player hit by enemy!")
        screen.fill((255, 0, 0))  # Flash red on collision

    elif player_hitbox.colliderect(current_enemy_hitbox) and shield.state == "active":
        print("Player was protected by shield")
        current_enemy.x = random.randint(900, 1100)
        current_enemy = select_current_enemy(enemy_list)
        current_enemy.rect.topleft = (current_enemy.x, current_enemy.y)
        current_enemy_hitbox = current_enemy.rect.inflate(-50, -15)

    player.draw(player.x, player.y, player.run_frames[player.frame_index])

    pygame.display.update()

pygame.quit()
