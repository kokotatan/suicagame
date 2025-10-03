"""
Suika Game Clone - Web版 (Pyodide用)
"""

import pygame
import pymunk
import pymunk.pygame_util
import random
import math
from typing import List, Tuple, Optional
from enum import Enum

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BOX_WIDTH = 400
BOX_HEIGHT = 500
BOX_X = (SCREEN_WIDTH - BOX_WIDTH) // 2
BOX_Y = 50

# Physics constants
GRAVITY = 981  # pixels per second squared
PHYSICS_STEPS = 10  # Number of physics sub-steps per frame

# Ball sizes and colors (10種類)
BALL_SIZES = [10, 15, 20, 25, 30, 35, 40, 45, 50, 55]
BALL_COLORS = [
    (255, 100, 100),  # Red
    (255, 150, 100),  # Orange
    (255, 255, 100),  # Yellow
    (100, 255, 100),  # Green
    (100, 255, 255),  # Cyan
    (100, 100, 255),  # Blue
    (255, 100, 255),  # Magenta
    (255, 200, 200),  # Light Pink
    (200, 255, 200),  # Light Green
    (200, 200, 255),  # Light Blue
]

class GameState(Enum):
    PLAYING = "playing"
    GAME_OVER = "game_over"
    PAUSED = "paused"

class Ball:
    """Represents a ball in the game"""
    
    def __init__(self, x: float, y: float, size: int, space: pymunk.Space):
        self.size = size
        self.radius = size
        self.mass = size * 0.1  # Mass proportional to size
        self.color = BALL_COLORS[min(size // 5, len(BALL_COLORS) - 1)]
        
        # Create physics body
        self.body = pymunk.Body()
        self.body.position = x, y
        
        # Create shape
        self.shape = pymunk.Circle(self.body, self.radius)
        self.shape.mass = self.mass
        self.shape.friction = 0.7
        self.shape.elasticity = 0.3
        
        # Add to space
        space.add(self.body, self.shape)
        
        # Track if this ball should be removed
        self.to_remove = False

class SuikaGame:
    """Main game class"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Suika Game Clone - Web版")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.state = GameState.PLAYING
        self.score = 0
        self.dropper_x = BOX_X + BOX_WIDTH // 2
        self.balls: List[Ball] = []
        
        # Physics setup
        self.space = pymunk.Space()
        self.space.gravity = (0, GRAVITY)
        
        # Create box boundaries
        self._create_box()
        
        # Font for UI
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Physics debug drawer
        self.draw_options = pymunk.pygame_util.DrawOptions(self.screen)
        
    def _create_box(self):
        """Create the box boundaries using pymunk static bodies"""
        # Bottom
        bottom = pymunk.Segment(
            self.space.static_body,
            (BOX_X, BOX_Y + BOX_HEIGHT),
            (BOX_X + BOX_WIDTH, BOX_Y + BOX_HEIGHT),
            5
        )
        bottom.friction = 0.7
        bottom.elasticity = 0.3
        
        # Left wall
        left_wall = pymunk.Segment(
            self.space.static_body,
            (BOX_X, BOX_Y),
            (BOX_X, BOX_Y + BOX_HEIGHT),
            5
        )
        left_wall.friction = 0.7
        left_wall.elasticity = 0.3
        
        # Right wall
        right_wall = pymunk.Segment(
            self.space.static_body,
            (BOX_X + BOX_WIDTH, BOX_Y),
            (BOX_X + BOX_WIDTH, BOX_Y + BOX_HEIGHT),
            5
        )
        right_wall.friction = 0.7
        right_wall.elasticity = 0.3
        
        # Add walls to space
        self.space.add(bottom, left_wall, right_wall)
    
    def spawn_ball(self, x: float, y: float) -> Ball:
        """Spawn a new ball at the given position"""
        # Random size from available sizes (最初の3種類から)
        size = random.choice(BALL_SIZES[:3])  # Start with smaller balls
        ball = Ball(x, y, size, self.space)
        self.balls.append(ball)
        return ball
    
    def check_collisions(self):
        """Check for ball collisions and handle merging"""
        # Group balls by size for efficient collision checking
        balls_by_size = {}
        for ball in self.balls:
            if ball.size not in balls_by_size:
                balls_by_size[ball.size] = []
            balls_by_size[ball.size].append(ball)
        
        # Check collisions within each size group
        for size, balls in balls_by_size.items():
            if len(balls) < 2:
                continue
                
            for i in range(len(balls)):
                for j in range(i + 1, len(balls)):
                    ball1, ball2 = balls[i], balls[j]
                    
                    if ball1.to_remove or ball2.to_remove:
                        continue
                    
                    # Check if balls are colliding
                    distance = math.sqrt(
                        (ball1.body.position.x - ball2.body.position.x) ** 2 +
                        (ball1.body.position.y - ball2.body.position.y) ** 2
                    )
                    
                    if distance < (ball1.radius + ball2.radius) * 0.8:  # 80% overlap threshold
                        self._merge_balls(ball1, ball2)
    
    def _merge_balls(self, ball1: Ball, ball2: Ball):
        """Merge two balls of the same size into a larger one"""
        # Calculate new position (average of both positions)
        new_x = (ball1.body.position.x + ball2.body.position.x) / 2
        new_y = (ball1.body.position.y + ball2.body.position.y) / 2
        
        # Calculate new size (next size up)
        current_size_index = BALL_SIZES.index(ball1.size)
        if current_size_index < len(BALL_SIZES) - 1:
            new_size = BALL_SIZES[current_size_index + 1]
        else:
            new_size = ball1.size + 5  # Custom size if at max
        
        # Remove old balls
        ball1.to_remove = True
        ball2.to_remove = True
        self.space.remove(ball1.body, ball1.shape)
        self.space.remove(ball2.body, ball2.shape)
        
        # Create new merged ball
        new_ball = Ball(new_x, new_y, new_size, self.space)
        self.balls.append(new_ball)
        
        # Update score (exponential scoring)
        points = ball1.size * 10
        self.score += points
        
        print(f"Merged balls! Size: {ball1.size} -> {new_size}, Points: {points}")
    
    def check_game_over(self) -> bool:
        """Check if the game should end (ball overflow)"""
        if not self.balls:
            return False
            
        # Find the highest ball
        highest_y = min(ball.body.position.y for ball in self.balls if not ball.to_remove)
        
        # Game over if any ball is above the box
        return highest_y < BOX_Y + 20  # 20 pixel buffer
    
    def update_physics(self, dt: float):
        """Update physics simulation with fixed sub-steps"""
        # Fixed timestep for stable physics
        sub_dt = dt / PHYSICS_STEPS
        
        for _ in range(PHYSICS_STEPS):
            self.space.step(sub_dt)
    
    def cleanup_balls(self):
        """Remove balls marked for removal"""
        self.balls = [ball for ball in self.balls if not ball.to_remove]
    
    def handle_input(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_SPACE and self.state == GameState.PLAYING:
                    self.spawn_ball(self.dropper_x, BOX_Y + 20)
                elif event.key == pygame.K_r and self.state == GameState.GAME_OVER:
                    self.restart_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and self.state == GameState.PLAYING:
                if event.button == 1:  # Left click
                    self.spawn_ball(self.dropper_x, BOX_Y + 20)
        
        # Handle continuous input
        if self.state == GameState.PLAYING:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.dropper_x = max(BOX_X + 20, self.dropper_x - 5)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.dropper_x = min(BOX_X + BOX_WIDTH - 20, self.dropper_x + 5)
            
            # Mouse movement for dropper
            mouse_x, _ = pygame.mouse.get_pos()
            if BOX_X < mouse_x < BOX_X + BOX_WIDTH:
                self.dropper_x = mouse_x
        
        return True
    
    def restart_game(self):
        """Restart the game"""
        # Clear all balls
        for ball in self.balls:
            self.space.remove(ball.body, ball.shape)
        self.balls.clear()
        
        # Reset game state
        self.state = GameState.PLAYING
        self.score = 0
        self.dropper_x = BOX_X + BOX_WIDTH // 2
    
    def update(self, dt: float):
        """Update game logic"""
        if self.state != GameState.PLAYING:
            return
        
        # Update physics
        self.update_physics(dt)
        
        # Check collisions
        self.check_collisions()
        
        # Clean up removed balls
        self.cleanup_balls()
        
        # Check game over
        if self.check_game_over():
            self.state = GameState.GAME_OVER
    
    def draw(self):
        """Draw the game"""
        self.screen.fill((50, 50, 50))  # Dark background
        
        # Draw box
        pygame.draw.rect(self.screen, (255, 255, 255), 
                        (BOX_X, BOX_Y, BOX_WIDTH, BOX_HEIGHT), 3)
        
        # Draw balls
        for ball in self.balls:
            if not ball.to_remove:
                pygame.draw.circle(self.screen, ball.color,
                                 (int(ball.body.position.x), int(ball.body.position.y)),
                                 ball.radius)
                # Draw ball outline
                pygame.draw.circle(self.screen, (0, 0, 0),
                                 (int(ball.body.position.x), int(ball.body.position.y)),
                                 ball.radius, 2)
        
        # Draw dropper
        if self.state == GameState.PLAYING:
            pygame.draw.circle(self.screen, (255, 255, 255),
                             (int(self.dropper_x), BOX_Y + 20), 8)
            pygame.draw.circle(self.screen, (0, 0, 0),
                             (int(self.dropper_x), BOX_Y + 20), 8, 2)
        
        # Draw UI
        self._draw_ui()
        
        pygame.display.flip()
    
    def _draw_ui(self):
        """Draw user interface elements"""
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        
        # Controls
        controls = [
            "Controls:",
            "←/→ or A/D - Move dropper",
            "SPACE or Click - Drop ball",
            "ESC - Quit"
        ]
        
        for i, control in enumerate(controls):
            color = (200, 200, 200) if i == 0 else (150, 150, 150)
            text = self.small_font.render(control, True, color)
            self.screen.blit(text, (10, SCREEN_HEIGHT - 100 + i * 20))
        
        # Game over screen
        if self.state == GameState.GAME_OVER:
            # Semi-transparent overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # Game over text
            game_over_text = self.font.render("GAME OVER", True, (255, 100, 100))
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, text_rect)
            
            # Final score
            final_score_text = self.font.render(f"Final Score: {self.score}", True, (255, 255, 255))
            score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score_text, score_rect)
            
            # Restart instruction
            restart_text = self.small_font.render("Press R to restart", True, (200, 200, 200))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, restart_rect)

# グローバル変数
game = None
game_running = False

def init_game():
    """ゲームを初期化"""
    global game
    game = SuikaGame()

def update_game(dt):
    """ゲームを更新"""
    global game
    if game:
        game.update(dt)

def draw_game():
    """ゲームを描画"""
    global game
    if game:
        game.draw()

def handle_input():
    """入力を処理"""
    global game, game_running
    if game:
        game_running = game.handle_input()
    return game_running

def spawn_ball():
    """ボールを生成"""
    global game
    if game and game.state == GameState.PLAYING:
        game.spawn_ball(game.dropper_x, BOX_Y + 20)

def move_dropper(direction):
    """ドロッパーを移動"""
    global game
    if game and game.state == GameState.PLAYING:
        if direction == "left":
            game.dropper_x = max(BOX_X + 20, game.dropper_x - 5)
        elif direction == "right":
            game.dropper_x = min(BOX_X + BOX_WIDTH - 20, game.dropper_x + 5)

def restart_game():
    """ゲームをリスタート"""
    global game
    if game:
        game.restart_game()

def get_score():
    """スコアを取得"""
    global game
    return game.score if game else 0

def get_game_state():
    """ゲーム状態を取得"""
    global game
    return game.state.value if game else "not_initialized"
