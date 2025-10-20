import pygame
import sys
import math

pygame.init()

# --- Constants ---
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60
GROUND_Y = SCREEN_HEIGHT - 120
LANES = [SCREEN_WIDTH//2 - 100, SCREEN_WIDTH//2, SCREEN_WIDTH//2 + 100]
PLAYER_SIZE = 60
COIN_SIZE = 30
OBSTACLE_SIZE = 60
BG_COLOR = (40, 30, 20)
PATH_COLOR = (80, 60, 40)
COIN_COLOR = (255, 215, 0)
OBSTACLE_COLOR = (120, 60, 20)
PLAYER_COLOR = (0, 180, 255)
TEXT_COLOR = (255, 255, 255)
SKY_COLOR = (70, 120, 200)
CLOUD_COLOR = (255, 255, 255)
KM_PER_FRAME = 0.01
SLIDE_DURATION = 30  # frames

font = pygame.font.SysFont("arial", 32)
small_font = pygame.font.SysFont("arial", 20)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Temple Run: Python Edition")
clock = pygame.time.Clock()

# --- Game State ---
player_lane = 1  # 0=left, 1=center, 2=right
player_y = GROUND_Y - PLAYER_SIZE//2
player_jump = False
player_slide = False
jump_vel = 0
score = 0
km = 0.0
game_over = False
frame_count = 0
slide_timer = 0

# Precompute coin and obstacle patterns (no random)
coins = []
obstacles = []
for i in range(200):
    # Coins: every 5th step, alternate lanes
    lane = (i % 3)
    y = -i * 180
    coins.append({'lane': lane, 'y': y, 'collected': False})
    # Obstacles: every 7th step, alternate lanes
    if i % 7 == 0:
        obs_lane = (2 - lane)
        obs_y = y - 90
        obstacles.append({'lane': obs_lane, 'y': obs_y, 'hit': False})

# --- Add this block here ---
holes = []
fires = []
waters = []
for i in range(40):
    # Holes: every 5th step, center lane
    if i % 5 == 2:
        holes.append({'lane': 1, 'y': -i*400, 'width': 80})
    # Fire barcode: every 7th step, left or right lane
    if i % 7 == 3:
        fires.append({'lane': i % 2, 'y': -i*400, 'height': 60})
    # Water path: every 6th step, right lane
    if i % 6 == 4:
        waters.append({'lane': 2, 'y': -i*400, 'width': 80})

# --- Background clouds (pattern, not random) ---
clouds = []
for i in range(6):
    clouds.append({'x': 100 + i*120, 'y': 80 + 30*math.sin(i), 'speed': 0.3 + 0.1*(i%3)})

def draw_background(scroll_y):
    # Sky
    screen.fill(SKY_COLOR)
    # Distant trees
    for i in range(0, SCREEN_WIDTH, 80):
        pygame.draw.rect(screen, (34, 80, 34), (i, 60, 30, 180))
        pygame.draw.circle(screen, (34,139,34), (i+15, 60), 40)
    # Vines
    for i in range(0, SCREEN_WIDTH, 160):
        pygame.draw.line(screen, (0,100,0), (i+40, 0), (i+60, 200), 8)
    # Clouds
    for cloud in clouds:
        cx = int(cloud['x'])
        cy = int(cloud['y'] + (scroll_y*cloud['speed'])%SCREEN_HEIGHT)
        pygame.draw.ellipse(screen, CLOUD_COLOR, (cx, cy, 80, 40))
    # Path (layered for 3D effect)
    pygame.draw.rect(screen, (60, 40, 20), (SCREEN_WIDTH//2-200, 0, 400, SCREEN_HEIGHT))
    pygame.draw.rect(screen, PATH_COLOR, (SCREEN_WIDTH//2-180, 0, 360, SCREEN_HEIGHT))
    pygame.draw.rect(screen, (100,80,60), (SCREEN_WIDTH//2-120, 0, 240, SCREEN_HEIGHT))
    # Path lines
    for i in range(0, SCREEN_HEIGHT, 80):
        pygame.draw.line(screen, (120,100,80), (SCREEN_WIDTH//2-180, i+int(scroll_y)%80), (SCREEN_WIDTH//2+180, i+int(scroll_y)%80), 4)

def draw_player():
    x = LANES[player_lane]
    if player_slide:
        # Slide pose: head lower, arms back, legs forward
        pygame.draw.circle(screen, (255, 220, 180), (x, player_y+45), 24)
        pygame.draw.arc(screen, (120, 80, 40), (x-24, player_y+21, 48, 32), math.pi, 2*math.pi, 8)
        pygame.draw.circle(screen, (0,0,0), (x-8, player_y+52), 4)
        pygame.draw.circle(screen, (0,0,0), (x+8, player_y+52), 4)
        pygame.draw.circle(screen, (255,255,255), (x-8, player_y+51), 2)
        pygame.draw.circle(screen, (255,255,255), (x+8, player_y+51), 2)
        pygame.draw.arc(screen, (200, 100, 100), (x-10, player_y+56, 20, 10), math.pi/8, math.pi-math.pi/8, 2)
        pygame.draw.rect(screen, (0, 180, 255), (x-18, player_y+69, 36, 18))
        pygame.draw.line(screen, (255, 220, 180), (x-18, player_y+75), (x-38, player_y+80), 6)
        pygame.draw.line(screen, (255, 220, 180), (x+18, player_y+75), (x+38, player_y+80), 6)
        pygame.draw.line(screen, (80, 80, 120), (x-7, player_y+87), (x-7, player_y+105), 7)
        pygame.draw.line(screen, (80, 80, 120), (x+7, player_y+87), (x+7, player_y+105), 7)
        pygame.draw.circle(screen, (0,0,0), (x-7, player_y+107), 5)
        pygame.draw.circle(screen, (0,0,0), (x+7, player_y+107), 5)
    else:
        # Normal running pose (your previous code)
        pygame.draw.circle(screen, (255, 220, 180), (x, player_y+25), 24)
        pygame.draw.arc(screen, (120, 80, 40), (x-24, player_y+1, 48, 32), math.pi, 2*math.pi, 8)
        pygame.draw.circle(screen, (0,0,0), (x-8, player_y+32), 4)
        pygame.draw.circle(screen, (0,0,0), (x+8, player_y+32), 4)
        pygame.draw.circle(screen, (255,255,255), (x-8, player_y+31), 2)
        pygame.draw.circle(screen, (255,255,255), (x+8, player_y+31), 2)
        pygame.draw.arc(screen, (200, 100, 100), (x-10, player_y+36, 20, 10), math.pi/8, math.pi-math.pi/8, 2)
        pygame.draw.rect(screen, (0, 180, 255), (x-12, player_y+49, 24, 28))
        pygame.draw.line(screen, (255, 220, 180), (x-12, player_y+55), (x-28, player_y+70), 6)
        pygame.draw.line(screen, (255, 220, 180), (x+12, player_y+55), (x+28, player_y+70), 6)
        pygame.draw.line(screen, (80, 80, 120), (x-7, player_y+77), (x-7, player_y+95), 7)
        pygame.draw.line(screen, (80, 80, 120), (x+7, player_y+77), (x+7, player_y+95), 7)
        pygame.draw.circle(screen, (0,0,0), (x-7, player_y+97), 5)
        pygame.draw.circle(screen, (0,0,0), (x+7, player_y+97), 5)

def draw_coins(scroll_y):
    for coin in coins:
        if not coin['collected']:
            cy = coin['y'] + scroll_y
            if -COIN_SIZE < cy < SCREEN_HEIGHT:
                x = LANES[coin['lane']]
                pygame.draw.circle(screen, COIN_COLOR, (x, int(cy)), COIN_SIZE//2)
                pygame.draw.circle(screen, (255,255,255), (x, int(cy)), COIN_SIZE//4, 2)

def draw_obstacles(scroll_y):
    for obs in obstacles:
        if not obs['hit']:
            oy = obs['y'] + scroll_y
            if -OBSTACLE_SIZE < oy < SCREEN_HEIGHT:
                x = LANES[obs['lane']]
                pygame.draw.rect(screen, OBSTACLE_COLOR, (x-OBSTACLE_SIZE//2, int(oy), OBSTACLE_SIZE, OBSTACLE_SIZE))
                pygame.draw.rect(screen, (0,0,0), (x-OBSTACLE_SIZE//4, int(oy)+OBSTACLE_SIZE//2, OBSTACLE_SIZE//2, OBSTACLE_SIZE//4))

def draw_holes(scroll_y):
    for hole in holes:
        hy = hole['y'] + scroll_y
        if -40 < hy < SCREEN_HEIGHT:
            x = LANES[hole['lane']]
            pygame.draw.rect(screen, (0,0,0), (x-40, int(hy), hole['width'], 30))

def draw_fires(scroll_y):
    for fire in fires:
        fy = fire['y'] + scroll_y
        if -60 < fy < SCREEN_HEIGHT:
            x = LANES[fire['lane']]
            # Fire barcode
            pygame.draw.rect(screen, (255,80,0), (x-20, int(fy), 40, fire['height']))
            for i in range(5):
                pygame.draw.line(screen, (255,220,0), (x-20+i*8, int(fy)), (x-20+i*8, int(fy)+fire['height']), 3)

def draw_waters(scroll_y):
    for water in waters:
        wy = water['y'] + scroll_y
        if -40 < wy < SCREEN_HEIGHT:
            x = LANES[water['lane']]
            pygame.draw.rect(screen, (0,180,255), (x-40, int(wy), water['width'], 30))
            pygame.draw.ellipse(screen, (0,220,255), (x-40, int(wy)-10, water['width'], 20))

def draw_ui():
    coin_text = font.render(f"Coins: {score}", True, TEXT_COLOR)
    km_text = font.render(f"Distance: {km:.2f} km", True, TEXT_COLOR)
    screen.blit(coin_text, (20, 20))
    screen.blit(km_text, (20, 60))
    help_text = small_font.render("Arrows/A-D: Move | Space/Up: Jump | ESC: Quit", True, TEXT_COLOR)
    screen.blit(help_text, (20, SCREEN_HEIGHT-40))

def draw_game_over():
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(160)
    overlay.fill((0,0,0))
    screen.blit(overlay, (0,0))
    msg = font.render("Game Over!", True, (255,0,0))
    score_text = font.render(f"Coins: {score}  Distance: {km:.2f} km", True, TEXT_COLOR)
    restart_text = small_font.render("Press R to restart or ESC to quit", True, TEXT_COLOR)
    screen.blit(msg, (SCREEN_WIDTH//2-120, SCREEN_HEIGHT//2-80))
    screen.blit(score_text, (SCREEN_WIDTH//2-160, SCREEN_HEIGHT//2-20))
    screen.blit(restart_text, (SCREEN_WIDTH//2-160, SCREEN_HEIGHT//2+40))

# --- Main Loop ---
scroll_y = 0
while True:
    clock.tick(FPS)
    if not game_over:
        frame_count += 1
        scroll_y += 8
        km += KM_PER_FRAME
        # Move clouds
        for cloud in clouds:
            cloud['x'] += cloud['speed']
            if cloud['x'] > SCREEN_WIDTH+80:
                cloud['x'] = -80
        # Jump logic
        if player_jump:
            player_y -= jump_vel
            jump_vel -= 1.2
            if player_y >= GROUND_Y - PLAYER_SIZE//2:
                player_y = GROUND_Y - PLAYER_SIZE//2
                player_jump = False

        # Coin collection
        for coin in coins:
            if not coin['collected']:
                cy = coin['y'] + scroll_y
                if abs(cy - (player_y+PLAYER_SIZE//2)) < COIN_SIZE and coin['lane'] == player_lane:
                    coin['collected'] = True
                    score += 1

        # Obstacle collision
        for obs in obstacles:
            if not obs['hit']:
                oy = obs['y'] + scroll_y
                if abs(oy - (player_y+PLAYER_SIZE//2)) < OBSTACLE_SIZE//2 and obs['lane'] == player_lane:
                    obs['hit'] = True
                    game_over = True

        # Holes: must jump
        for hole in holes:
            hy = hole['y'] + scroll_y
            if abs(hy - (player_y+PLAYER_SIZE//2)) < 30 and hole['lane'] == player_lane:
                if not player_jump:
                    game_over = True

        # Fire barcode: must slide
        for fire in fires:
            fy = fire['y'] + scroll_y
            if abs(fy - (player_y+PLAYER_SIZE//2)) < fire['height'] and fire['lane'] == player_lane:
                if not player_slide:
                    game_over = True

        # Water: must jump
        for water in waters:
            wy = water['y'] + scroll_y
            if abs(wy - (player_y+PLAYER_SIZE//2)) < 30 and water['lane'] == player_lane:
                if not player_jump:
                    game_over = True

    # --- Drawing ---
    draw_background(scroll_y)
    draw_holes(scroll_y)
    draw_fires(scroll_y)
    draw_waters(scroll_y)
    draw_coins(scroll_y)
    draw_obstacles(scroll_y)
    draw_player()
    draw_ui()
    if game_over:
        draw_game_over()
    pygame.display.flip()

    # --- Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if game_over and event.key == pygame.K_r:
                # Restart
                player_lane = 1
                player_y = GROUND_Y - PLAYER_SIZE//2
                player_jump = False
                player_slide = False
                jump_vel = 0
                score = 0
                km = 0.0
                game_over = False
                frame_count = 0
                scroll_y = 0
                for coin in coins:
                    coin['collected'] = False
                for obs in obstacles:
                    obs['hit'] = False
            if not game_over:
                if event.key in [pygame.K_LEFT, pygame.K_a]:
                    player_lane = max(0, player_lane-1)
                if event.key in [pygame.K_RIGHT, pygame.K_d]:
                    player_lane = min(2, player_lane+1)
                if event.key in [pygame.K_SPACE, pygame.K_UP]:
                    if not player_jump and not player_slide:
                        player_jump = True
                        jump_vel = 18
                if event.key in [pygame.K_DOWN, pygame.K_s]:
                    if not player_slide and not player_jump:
                        player_slide = True
                        slide_timer = SLIDE_DURATION
    if player_slide:
        slide_timer -= 1
        if slide_timer <= 0:
            player_slide = False
