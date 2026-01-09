import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
GREEN = (34, 139, 34)
SAND = (194, 178, 128)
RED = (200, 50, 50)
BLUE = (50, 50, 200)
YELLOW = (200, 200, 50)
PURPLE = (150, 50, 150)
ORANGE = (200, 100, 50)

# Race Settings
TRACK_LENGTH_METERS = 200
PIXELS_PER_METER = 5
START_X = 50
FINISH_LINE_X = START_X + (TRACK_LENGTH_METERS * PIXELS_PER_METER)
LANE_HEIGHT = 100
TOP_MARGIN = 150

# Fonts
FONT_BIG = pygame.font.SysFont("malgungothic", 48)  # Korean support
FONT_MED = pygame.font.SysFont("malgungothic", 32)
FONT_SMALL = pygame.font.SysFont("malgungothic", 20)

class Animal:
    def __init__(self, name, image_path, lane_index):
        self.name = name
        self.lane_index = lane_index
        self.x = START_X
        self.y = TOP_MARGIN + (lane_index * LANE_HEIGHT) + (LANE_HEIGHT // 2)
        # Initial speed 5-10 m/s
        self.speed = random.uniform(5.0, 10.0) 
        self.base_speed = self.speed
        self.finished = False
        self.finish_time = 0
        self.rank = 0
        
        # Load and scale image
        try:
            raw_image = pygame.image.load(image_path).convert_alpha()
            # Remove white background if not properly transparent (simple threshold)
            # Actually, convert_alpha handles PNG transparency. 
            # If the generated image has white background, we might need to set colorkey or remove it.
            # Assuming generated images might have white background.
            # Let's try setting white as transparent key just in case.
            # But high quality PNG usually shouldn't rely on colorkey if alpha channel exists.
            # We will assume PNGs are standard. If white background exists, we might need more complex processing.
            # For now, let's just scale it.
            self.image = pygame.transform.smoothscale(raw_image, (64, 64))
        except Exception as e:
            print(f"Error loading {image_path}: {e}")
            self.image = pygame.Surface((40, 40))
            self.image.fill(BLACK)
            
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        
        # Animation state
        self.anim_offset_y = 0
        self.anim_timer = 0
        
        # Acceleration zones flags
        self.passed_50m = False
        self.passed_100m = False
        self.passed_150m = False

    def update(self, dt, current_time):
        if self.finished:
            return

        # Move
        # pixels = meters/sec * sec * pixels/meter
        move_amount = self.speed * dt * PIXELS_PER_METER
        self.x += move_amount

        # Calculate current meter
        current_meter = (self.x - START_X) / PIXELS_PER_METER

        # Check acceleration zones
        if current_meter >= 50 and not self.passed_50m:
            self.change_speed()
            self.passed_50m = True
        elif current_meter >= 100 and not self.passed_100m:
            self.change_speed()
            self.passed_100m = True
        elif current_meter >= 150 and not self.passed_150m:
            self.change_speed()
            self.passed_150m = True

        # Check Finish
        if self.x >= FINISH_LINE_X:
            self.x = FINISH_LINE_X
            self.finished = True
            self.finish_time = current_time

        # Animation (Bobbing)
        self.anim_timer += dt * 15 # Speed of bobbing
        self.anim_offset_y = -abs(5 * (self.anim_timer % 2 - 1)) # Simple bounce
        
        # Update rect for drawing
        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y + self.anim_offset_y)

    def change_speed(self):
        # Random acceleration or deceleration
        change = random.uniform(-2.0, 3.0) # slightly biased towards speed up
        self.speed += change
        # Clamp speed reasonable values
        self.speed = max(3.0, min(self.speed, 15.0))

    def draw(self, surface):
        # Draw Animal Image
        surface.blit(self.image, self.rect)
        
        # Draw Name
        text = FONT_SMALL.render(self.name, True, BLACK)
        text_rect = text.get_rect(midbottom=(self.x, self.rect.top - 5))
        surface.blit(text, text_rect)

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("동물 경주 게임")
    clock = pygame.time.Clock()

    # Create Animals
    # Ensure assets folder exists and images are there
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    
    animal_data = [
        ("Cheetah", "cheetah.png"),
        ("Horse", "horse.png"),
        ("Dog", "dog.png"),
        ("Cat", "cat.png"),
        ("Rabbit", "rabbit.png")
    ]
    
    animals = []
    for i, (name, img_file) in enumerate(animal_data):
        animals.append(Animal(name, os.path.join(assets_dir, img_file), i))

    player_choice = None
    state = "MENU" # MENU, RACING, FINISHED
    start_ticks = 0
    winner = None

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0 # Delta time in seconds
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            
            if state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    # Check animal selection
                    section_width = SCREEN_WIDTH // 5
                    for i, animal in enumerate(animals):
                        # Simple detection regions
                        if i * section_width < mx < (i + 1) * section_width:
                            player_choice = animal
                            state = "RACING"
                            start_ticks = pygame.time.get_ticks()
                            
                            # Reset animals just in case
                            for a in animals:
                                a.x = START_X
                                a.speed = random.uniform(5.0, 10.0)
                                a.finished = False

            elif state == "FINISHED":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        # Reset Game
                        state = "MENU"
                        player_choice = None
                        winner = None
                        for a in animals:
                            # Re-init
                            a.x = START_X
                            a.speed = random.uniform(5.0, 10.0)
                            a.base_speed = a.speed
                            a.finished = False
                            a.passed_50m = False
                            a.passed_100m = False
                            a.passed_150m = False
                            a.finish_time = 0
                            a.rank = 0

        # --- Logic ---
        if state == "RACING":
            current_time = (pygame.time.get_ticks() - start_ticks) / 1000.0
            all_finished = True
            for animal in animals:
                animal.update(dt, current_time)
                if not animal.finished:
                    all_finished = False
            
            if all_finished:
                state = "FINISHED"
                # Determine ranks
                sorted_animals = sorted(animals, key=lambda a: a.finish_time)
                for i, a in enumerate(sorted_animals):
                    a.rank = i + 1
                winner = sorted_animals[0]

        # --- Drawing ---
        screen.fill(SAND) # Background as sand/dirt

        if state == "MENU":
            screen.fill((240, 240, 255))
            title_surf = FONT_BIG.render("동물을 선택하세요!", True, BLACK)
            screen.blit(title_surf, (SCREEN_WIDTH//2 - title_surf.get_width()//2, 50))
            
            section_width = SCREEN_WIDTH // 5
            for i, animal in enumerate(animals):
                # Draw selection box
                rect = pygame.Rect(i * section_width, 150, section_width, 400)
                # Check hover
                mx, my = pygame.mouse.get_pos()
                if rect.collidepoint(mx, my):
                    pygame.draw.rect(screen, (200, 200, 250), rect)
                else:
                    pygame.draw.rect(screen, WHITE, rect)
                pygame.draw.rect(screen, BLACK, rect, 2)
                
                # Draw Animal Large
                large_img = pygame.transform.scale(animal.image, (128, 128))
                img_rect = large_img.get_rect(center=(i * section_width + section_width//2, 250))
                screen.blit(large_img, img_rect)
                
                name_surf = FONT_MED.render(animal.name, True, BLACK)
                screen.blit(name_surf, (i * section_width + section_width//2 - name_surf.get_width()//2, 100))
                
                # Draw 'Click to Select'
                hint_surf = FONT_SMALL.render("Click", True, BLACK)
                screen.blit(hint_surf, (i * section_width + section_width//2 - hint_surf.get_width()//2, 350))

        else: # RACING or FINISHED
            # Draw Track
            header_height = 100
            pygame.draw.rect(screen, GREEN, (0, 0, SCREEN_WIDTH, header_height)) # Grass area at top
            
            # Draw Lanes
            for i in range(5):
                y = TOP_MARGIN + i * LANE_HEIGHT
                pygame.draw.line(screen, WHITE, (0, y), (SCREEN_WIDTH, y), 2)
                pygame.draw.line(screen, WHITE, (0, y + LANE_HEIGHT), (SCREEN_WIDTH, y + LANE_HEIGHT), 2)
                
                # Draw lane numbers
                num_surf = FONT_MED.render(str(i+1), True, BLACK)
                screen.blit(num_surf, (10, y + 30))

            # Draw Start/Finish Lines
            pygame.draw.line(screen, WHITE, (START_X, TOP_MARGIN), (START_X, TOP_MARGIN + 5 * LANE_HEIGHT), 5)
            pygame.draw.line(screen, RED, (FINISH_LINE_X, TOP_MARGIN), (FINISH_LINE_X, TOP_MARGIN + 5 * LANE_HEIGHT), 5)
            
            # Draw Distance Markers (50m, 100m, 150m)
            marker_y_start = TOP_MARGIN
            marker_y_end = TOP_MARGIN + 5 * LANE_HEIGHT
            for m in [50, 100, 150]:
                mx = START_X + m * PIXELS_PER_METER
                pygame.draw.line(screen, GRAY, (mx, marker_y_start), (mx, marker_y_end), 1)
                dist_surf = FONT_SMALL.render(f"{m}m", True, BLACK)
                screen.blit(dist_surf, (mx - 15, marker_y_start - 25))

            # Draw Animals
            for animal in animals:
                animal.draw(screen)

            # Draw UI status
            if player_choice:
                status_text = FONT_MED.render(f"당신의 선택: {player_choice.name}", True, WHITE)
                screen.blit(status_text, (20, 20))

            if state == "FINISHED":
                # Darken screen slightly
                s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                s.set_alpha(128)
                s.fill(BLACK)
                screen.blit(s, (0,0))
                
                # Winner text
                res_color = GREEN if winner == player_choice else RED
                res_msg = "승리!" if winner == player_choice else "패배..."
                
                win_text = FONT_BIG.render(f"1등: {winner.name}!", True, WHITE)
                res_text = FONT_BIG.render(res_msg, True, res_color)
                restart_text = FONT_MED.render("Space를 눌러 재시작", True, WHITE)
                
                # Show Winner Image
                win_img = pygame.transform.scale(winner.image, (128, 128))
                win_img_rect = win_img.get_rect(center=(SCREEN_WIDTH//2, 150))
                screen.blit(win_img, win_img_rect)
                
                screen.blit(win_text, (SCREEN_WIDTH//2 - win_text.get_width()//2, 250))
                screen.blit(res_text, (SCREEN_WIDTH//2 - res_text.get_width()//2, 350))
                screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 450))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
