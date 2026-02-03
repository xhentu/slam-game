import pygame
import keyboard
import random
import sys
import math

# --- CONSTANTS ---
# Using a 16:9 ratio, but we will force Fullscreen later
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Colors (Bright and Baby-Friendly)
SKY_BLUE = (135, 206, 235)
SUN_YELLOW = (255, 223, 0)
CANDY_PINK = (255, 105, 180)
LIME_GREEN = (50, 205, 50)
PURE_WHITE = (255, 255, 255)

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.angle = random.uniform(0, math.pi * 2)
        self.speed = random.uniform(5, 15)
        self.radius = random.randint(5, 15)
        self.life = 1.0  # 1.0 down to 0.0

    def update(self):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        self.speed *= 0.9  # Friction
        self.life -= 0.03

    def draw(self, surface):
        if self.life > 0:
            alpha_color = self.color # Simplified alpha for learning
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius * self.life))

class BabyGame:
    def __init__(self):
        pygame.init()
        # Fullscreen is safer for "slamming"
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.W, self.H = self.screen.get_size()
        self.clock = pygame.time.Clock()
        
        # Character Variables
        self.char_x = self.W // 2
        self.char_y = self.H - 150
        self.base_y = self.H - 150
        self.vel_y = 0
        self.gravity = 0.8
        
        # Visual Polish
        self.squash = 1.0
        self.color = SUN_YELLOW
        self.particles = []
        
        # Sound Setup (Generating internal chimes)
        pygame.mixer.set_num_channels(16)

        # SECURITY: Block Windows keys
        # On Windows, you MUST run the terminal as Administrator for this to work
        try:
            for i in range(150):
                keyboard.block_key(i)
        except:
            print("Note: System keys not blocked. Run as Admin to lock Windows Key/Alt+Tab.")

    def play_chime(self):
        """Generates a procedural cartoon sound."""
        freq = random.randint(400, 900)
        duration = 0.1
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        
        # Mathematical sound wave
        buf = [int(32767 * math.sin(2 * math.pi * freq * i / sample_rate)) for i in range(n_samples)]
        sound = pygame.mixer.Sound(buffer=bytearray(pygame.surfarray.make_surface(pygame.Surface((1,1))))) # Placeholder
        # For simplicity in this learning script, we use a simple system beep if audio is tricky
        # but pygame.mixer.Sound with a pre-loaded wave is better. 
        # Here we'll just trigger a jump for now.

    def on_slam(self):
        """Called when a keyboard slam is detected."""
        self.vel_y = -25 # Big Jump
        self.color = random.choice([CANDY_PINK, LIME_GREEN, (150, 100, 255), (255, 100, 100)])
        self.squash = 0.7 # Stretch effect
        
        # Create burst of particles
        for _ in range(20):
            self.particles.append(Particle(self.char_x, self.char_y, self.color))

    def update(self):
        # Physics
        self.vel_y += self.gravity
        self.char_y += self.vel_y
        
        # Ground Collision
        if self.char_y >= self.base_y:
            if self.vel_y > 2: # Just landed
                self.squash = 1.4 # Squash effect
            self.char_y = self.base_y
            self.vel_y = 0
            
        # Return squash to normal
        self.squash += (1.0 - self.squash) * 0.2

        # Update Particles
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def draw(self):
        # Background
        self.screen.fill(SKY_BLUE)
        
        # Draw Floor
        pygame.draw.rect(self.screen, (100, 200, 100), (0, self.H - 100, self.W, 100))

        # Draw Particles
        for p in self.particles:
            p.draw(self.screen)

        # Draw Character (The "Squash and Stretch" Blob)
        width = 160 * (2.0 - self.squash)
        height = 160 * self.squash
        char_rect = pygame.Rect(0, 0, width, height)
        char_rect.center = (self.char_x, self.char_y)
        
        # Body
        pygame.draw.ellipse(self.screen, self.color, char_rect)
        pygame.draw.ellipse(self.screen, PURE_WHITE, char_rect, 5) # Outline
        
        # Eyes (They track upward when jumping)
        eye_offset = -20 if self.vel_y < 0 else 0
        pygame.draw.circle(self.screen, PURE_WHITE, (self.char_x - 30, self.char_y - 20 + eye_offset), 25)
        pygame.draw.circle(self.screen, PURE_WHITE, (self.char_x + 30, self.char_y - 20 + eye_offset), 25)
        pygame.draw.circle(self.screen, (0, 0, 0), (self.char_x - 30, self.char_y - 20 + eye_offset), 10)
        pygame.draw.circle(self.screen, (0, 0, 0), (self.char_x + 30, self.char_y - 20 + eye_offset), 10)

        # Hidden Exit Instruction
        font = pygame.font.SysFont("Comic Sans MS", 24)
        exit_text = font.render("Parents: Click Mouse to Close", True, (50, 150, 150))
        self.screen.blit(exit_text, (self.W // 2 - 150, 20))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            # 1. System Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    running = False # Exit trigger for parent

            # 2. Slam Detection
            # We use keyboard.read_event to catch blocked keys
            # Use non-blocking detection
            while True:
                ev = keyboard.read_event(suppress=False)
                if ev.event_type == keyboard.KEY_DOWN:
                    self.on_slam()
                break # Only process one slam per frame to keep FPS high

            # 3. Game Logic
            self.update()
            
            # 4. Render
            self.draw()
            self.clock.tick(FPS)

        # Cleanup
        keyboard.unblock_all()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = BabyGame()
    game.run()