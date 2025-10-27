"""
Morning Dew Valley - A cozy 2D farming simulation game
Inspired by Stardew Valley

Controls:
- WASD or Arrow Keys: Move player
- E: Interact with NPCs/Shop
- T: Till soil (prepare for planting)
- P: Plant seeds (on tilled soil)
- H: Harvest crops
- Space: Advance time (simulate day progression)
"""

import pygame
import sys
from enum import Enum
from typing import List, Optional, Tuple

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
TILE_SIZE = 40
FPS = 60

# Colors (Pixel art style palette)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
LIGHT_GREEN = (144, 238, 144)
YELLOW = (255, 215, 0)
GOLD = (255, 193, 37)
BLUE = (70, 130, 180)
LIGHT_BLUE = (135, 206, 250)
ORANGE = (255, 140, 0)
WHEAT = (245, 222, 179)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
NIGHT_BLUE = (25, 25, 112)
PURPLE = (147, 112, 219)
PINK = (255, 182, 193)

# Game States
class GameState(Enum):
    PLAYING = 1
    DIALOGUE = 2
    SHOP = 3

# Time of Day
class TimeOfDay(Enum):
    MORNING = 1
    AFTERNOON = 2
    EVENING = 3
    NIGHT = 4

# Crop Growth Stages
class GrowthStage(Enum):
    SEED = 0
    SPROUT = 1
    GROWING = 2
    MATURE = 3

# Tile Types
class TileType(Enum):
    GRASS = 1
    DIRT = 2
    TILLED = 3
    PATH = 4

class Tile:
    """Represents a single tile on the game map"""
    def __init__(self, x: int, y: int, tile_type: TileType):
        self.x = x
        self.y = y
        self.tile_type = tile_type
        self.crop: Optional['Crop'] = None  # Will hold a Crop object if planted
    
    def draw(self, screen: pygame.Surface, camera_x: int = 0, camera_y: int = 0):
        """Draw the tile on screen"""
        screen_x = self.x * TILE_SIZE - camera_x
        screen_y = self.y * TILE_SIZE - camera_y
        
        # Choose color based on tile type
        color = GREEN  # Default color
        if self.tile_type == TileType.GRASS:
            color = GREEN
        elif self.tile_type == TileType.DIRT:
            color = BROWN
        elif self.tile_type == TileType.TILLED:
            color = DARK_BROWN
        elif self.tile_type == TileType.PATH:
            color = WHEAT
        
        pygame.draw.rect(screen, color, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
        # Draw grid lines for clarity
        pygame.draw.rect(screen, DARK_GREEN, (screen_x, screen_y, TILE_SIZE, TILE_SIZE), 1)
        
        # Draw crop if exists
        if self.crop:
            self.crop.draw(screen, screen_x, screen_y)

class Crop:
    """Represents a planted crop that grows over time"""
    def __init__(self, crop_type: str, x: int, y: int):
        self.crop_type = crop_type  # e.g., "wheat", "carrot", "tomato"
        self.x = x
        self.y = y
        self.stage = GrowthStage.SEED
        self.time_planted = 0
        self.growth_time_needed = self.get_growth_time()
        self.sell_price = self.get_sell_price()
    
    def get_growth_time(self) -> int:
        """Different crops take different times to grow (in game time units)"""
        growth_times = {
            "wheat": 3,
            "carrot": 2,
            "tomato": 4,
            "potato": 2,
        }
        return growth_times.get(self.crop_type, 3)
    
    def get_sell_price(self) -> int:
        """Price when selling harvested crops"""
        prices = {
            "wheat": 25,
            "carrot": 30,
            "tomato": 40,
            "potato": 20,
        }
        return prices.get(self.crop_type, 20)
    
    def update(self, current_time: int):
        """Update crop growth based on time passed"""
        time_since_planted = current_time - self.time_planted
        
        # Determine growth stage based on time
        if time_since_planted >= self.growth_time_needed:
            self.stage = GrowthStage.MATURE
        elif time_since_planted >= self.growth_time_needed * 0.66:
            self.stage = GrowthStage.GROWING
        elif time_since_planted >= self.growth_time_needed * 0.33:
            self.stage = GrowthStage.SPROUT
        else:
            self.stage = GrowthStage.SEED
    
    def is_harvestable(self) -> bool:
        """Check if crop is ready to harvest"""
        return self.stage == GrowthStage.MATURE
    
    def draw(self, screen: pygame.Surface, x: int, y: int):
        """Draw the crop at different growth stages"""
        offset = TILE_SIZE // 4
        
        if self.stage == GrowthStage.SEED:
            # Small brown dot (seed)
            pygame.draw.circle(screen, DARK_BROWN, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 3)
        
        elif self.stage == GrowthStage.SPROUT:
            # Small green sprout
            pygame.draw.rect(screen, LIGHT_GREEN, (x + offset + 5, y + offset + 10, 10, 10))
        
        elif self.stage == GrowthStage.GROWING:
            # Larger growing plant
            pygame.draw.rect(screen, GREEN, (x + offset, y + offset + 5, 20, 20))
        
        elif self.stage == GrowthStage.MATURE:
            # Full grown crop with color based on type
            crop_colors = {
                "wheat": GOLD,
                "carrot": ORANGE,
                "tomato": (220, 20, 60),  # Red
                "potato": WHEAT,
            }
            color = crop_colors.get(self.crop_type, YELLOW)
            pygame.draw.rect(screen, GREEN, (x + offset - 2, y + offset + 5, 24, 15))
            pygame.draw.circle(screen, color, (x + TILE_SIZE // 2, y + offset + 5), 8)

class Inventory:
    """Player's inventory system to hold seeds, crops, and money"""
    def __init__(self):
        self.money = 100  # Starting money
        self.seeds = {
            "wheat": 5,
            "carrot": 3,
            "tomato": 2,
            "potato": 3,
        }
        self.harvested_crops = {
            "wheat": 0,
            "carrot": 0,
            "tomato": 0,
            "potato": 0,
        }
    
    def add_seeds(self, seed_type: str, amount: int):
        """Add seeds to inventory"""
        if seed_type in self.seeds:
            self.seeds[seed_type] += amount
        else:
            self.seeds[seed_type] = amount
    
    def use_seed(self, seed_type: str) -> bool:
        """Use one seed (returns False if not enough)"""
        if self.seeds.get(seed_type, 0) > 0:
            self.seeds[seed_type] -= 1
            return True
        return False
    
    def add_crop(self, crop_type: str, amount: int = 1):
        """Add harvested crop to inventory"""
        if crop_type in self.harvested_crops:
            self.harvested_crops[crop_type] += amount
        else:
            self.harvested_crops[crop_type] = amount
    
    def sell_crop(self, crop_type: str, amount: int, price: int) -> bool:
        """Sell crops for money"""
        if self.harvested_crops.get(crop_type, 0) >= amount:
            self.harvested_crops[crop_type] -= amount
            self.money += price * amount
            return True
        return False
    
    def add_money(self, amount: int):
        """Add money to inventory"""
        self.money += amount
    
    def spend_money(self, amount: int) -> bool:
        """Spend money (returns False if not enough)"""
        if self.money >= amount:
            self.money -= amount
            return True
        return False

class Player:
    """Player character that can move around and interact with the world"""
    def __init__(self, x: int, y: int):
        self.x = x  # Grid position
        self.y = y
        self.color = BLUE
        self.selected_seed = "wheat"  # Current seed type to plant
    
    def move(self, dx: int, dy: int, map_width: int, map_height: int):
        """Move player by dx, dy (validates boundaries)"""
        new_x = self.x + dx
        new_y = self.y + dy
        
        # Check boundaries
        if 0 <= new_x < map_width and 0 <= new_y < map_height:
            self.x = new_x
            self.y = new_y
    
    def get_facing_tile(self, dx: int, dy: int) -> Tuple[int, int]:
        """Get the tile coordinates the player is facing"""
        return (self.x + dx, self.y + dy)
    
    def draw(self, screen: pygame.Surface, camera_x: int = 0, camera_y: int = 0):
        """Draw the player character"""
        screen_x = self.x * TILE_SIZE - camera_x
        screen_y = self.y * TILE_SIZE - camera_y
        
        # Draw player as a simple character
        # Body
        pygame.draw.rect(screen, self.color, (screen_x + 8, screen_y + 12, 24, 20))
        # Head
        pygame.draw.circle(screen, PINK, (screen_x + 20, screen_y + 12), 8)
        # Eyes
        pygame.draw.circle(screen, BLACK, (screen_x + 17, screen_y + 10), 2)
        pygame.draw.circle(screen, BLACK, (screen_x + 23, screen_y + 10), 2)

class NPC:
    """Non-player character that player can interact with"""
    def __init__(self, name: str, x: int, y: int, color: tuple, dialogues: List[str]):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.dialogues = dialogues
        self.dialogue_index = 0
    
    def get_dialogue(self) -> str:
        """Get current dialogue and cycle to next"""
        dialogue = self.dialogues[self.dialogue_index]
        self.dialogue_index = (self.dialogue_index + 1) % len(self.dialogues)
        return dialogue
    
    def draw(self, screen: pygame.Surface, camera_x: int = 0, camera_y: int = 0):
        """Draw the NPC"""
        screen_x = self.x * TILE_SIZE - camera_x
        screen_y = self.y * TILE_SIZE - camera_y
        
        # Draw NPC character
        pygame.draw.rect(screen, self.color, (screen_x + 8, screen_y + 12, 24, 20))
        pygame.draw.circle(screen, WHEAT, (screen_x + 20, screen_y + 12), 8)
        # Hat or accessory
        pygame.draw.rect(screen, self.color, (screen_x + 12, screen_y + 4, 16, 6))
        
        # Name tag
        font = pygame.font.Font(None, 20)
        name_surface = font.render(self.name, True, WHITE)
        name_bg = pygame.Surface((name_surface.get_width() + 4, name_surface.get_height() + 2))
        name_bg.fill(BLACK)
        screen.blit(name_bg, (screen_x + 20 - name_surface.get_width() // 2 - 2, screen_y - 10))
        screen.blit(name_surface, (screen_x + 20 - name_surface.get_width() // 2, screen_y - 9))

class Shop:
    """Shop system for buying seeds and selling crops"""
    def __init__(self):
        self.seed_prices = {
            "wheat": 10,
            "carrot": 15,
            "tomato": 20,
            "potato": 12,
        }
        self.is_open = False
        self.selected_item = 0
        self.mode = "buy"  # "buy" or "sell"
    
    def get_seed_list(self) -> List[Tuple[str, int]]:
        """Get list of seeds available for purchase"""
        return list(self.seed_prices.items())
    
    def buy_seed(self, seed_type: str, inventory: Inventory, quantity: int = 5) -> bool:
        """Buy seeds"""
        cost = self.seed_prices.get(seed_type, 0) * quantity
        if inventory.spend_money(cost):
            inventory.add_seeds(seed_type, quantity)
            return True
        return False
    
    def sell_crop(self, crop_type: str, inventory: Inventory, quantity: int = 1) -> bool:
        """Sell crops"""
        # Price is based on crop's sell price
        crop = Crop(crop_type, 0, 0)
        return inventory.sell_crop(crop_type, quantity, crop.sell_price)

class DialogueBox:
    """Dialogue box for NPC interactions"""
    def __init__(self):
        self.active = False
        self.text = ""
        self.speaker = ""
    
    def show(self, speaker: str, text: str):
        """Display dialogue"""
        self.active = True
        self.speaker = speaker
        self.text = text
    
    def hide(self):
        """Hide dialogue"""
        self.active = False
    
    def draw(self, screen: pygame.Surface):
        """Draw dialogue box"""
        if not self.active:
            return
        
        # Draw dialogue box background
        box_height = 150
        box_y = SCREEN_HEIGHT - box_height - 10
        pygame.draw.rect(screen, BLACK, (10, box_y, SCREEN_WIDTH - 20, box_height))
        pygame.draw.rect(screen, WHITE, (10, box_y, SCREEN_WIDTH - 20, box_height), 3)
        
        # Draw speaker name
        font_name = pygame.font.Font(None, 32)
        font_text = pygame.font.Font(None, 28)
        
        name_surface = font_name.render(self.speaker, True, GOLD)
        screen.blit(name_surface, (25, box_y + 10))
        
        # Draw text (with word wrapping)
        words = self.text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            current_line.append(word)
            test_line = ' '.join(current_line)
            if font_text.size(test_line)[0] > SCREEN_WIDTH - 60:
                current_line.pop()
                lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        y_offset = box_y + 50
        for line in lines[:3]:  # Max 3 lines
            text_surface = font_text.render(line, True, WHITE)
            screen.blit(text_surface, (25, y_offset))
            y_offset += 30
        
        # Draw "Press E to continue" hint
        hint_font = pygame.font.Font(None, 20)
        hint_surface = hint_font.render("Press E to close", True, GRAY)
        screen.blit(hint_surface, (SCREEN_WIDTH - 150, box_y + box_height - 25))

class Game:
    """Main game class that manages all game systems"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Morning Dew Valley")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Game state
        self.state = GameState.PLAYING
        
        # Time system
        self.game_time = 0  # Game time units
        self.time_of_day = TimeOfDay.MORNING
        
        # Create map (grid of tiles)
        self.map_width = 25
        self.map_height = 20
        self.tiles = self.create_map()
        
        # Create player
        self.player = Player(5, 5)
        
        # Create inventory
        self.inventory = Inventory()
        
        # Create NPCs
        self.npcs = [
            NPC("Farmer Joe", 15, 5, ORANGE, [
                "Howdy! Welcome to Morning Dew Valley!",
                "The crops are looking mighty fine today.",
                "Remember to water your plants... oh wait, we don't have that mechanic yet!",
                "Press T to till soil, P to plant, and H to harvest!",
            ]),
            NPC("Shopkeeper May", 20, 8, PURPLE, [
                "Welcome to my shop! Press E when near me to open the shop.",
                "I sell seeds and buy your harvested crops!",
                "Good luck with your farming!",
            ])
        ]
        
        # Create shop
        self.shop = Shop()
        
        # Create dialogue box
        self.dialogue_box = DialogueBox()
        
        # Camera (for scrolling map if needed)
        self.camera_x = 0
        self.camera_y = 0
        
        # UI elements
        self.font = pygame.font.Font(None, 24)
        self.font_large = pygame.font.Font(None, 36)
        
        # Instructions flag
        self.show_instructions = True
    
    def create_map(self) -> List[List[Tile]]:
        """Create the game map with tiles"""
        tiles = []
        for y in range(self.map_height):
            row = []
            for x in range(self.map_width):
                # Create paths
                if x == 10 or y == 10:
                    tile_type = TileType.PATH
                # Farmable area in top-left quadrant
                elif x < 9 and y < 9:
                    tile_type = TileType.DIRT
                # Rest is grass
                else:
                    tile_type = TileType.GRASS
                
                row.append(Tile(x, y, tile_type))
            tiles.append(row)
        
        return tiles
    
    def update_time(self):
        """Update game time and time of day"""
        self.game_time += 1
        
        # Update time of day based on game time
        time_cycle = self.game_time % 16
        if time_cycle < 4:
            self.time_of_day = TimeOfDay.MORNING
        elif time_cycle < 8:
            self.time_of_day = TimeOfDay.AFTERNOON
        elif time_cycle < 12:
            self.time_of_day = TimeOfDay.EVENING
        else:
            self.time_of_day = TimeOfDay.NIGHT
        
        # Update all crops
        for row in self.tiles:
            for tile in row:
                if tile.crop:
                    tile.crop.update(self.game_time)
    
    def handle_input(self):
        """Handle player input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                # Close instructions
                if event.key == pygame.K_F1:
                    self.show_instructions = not self.show_instructions
                
                # State-specific input
                if self.state == GameState.DIALOGUE:
                    if event.key == pygame.K_e:
                        self.dialogue_box.hide()
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.SHOP:
                    self.handle_shop_input(event.key)
                
                elif self.state == GameState.PLAYING:
                    # Movement (WASD and Arrow keys)
                    if event.key in [pygame.K_w, pygame.K_UP]:
                        self.player.move(0, -1, self.map_width, self.map_height)
                    elif event.key in [pygame.K_s, pygame.K_DOWN]:
                        self.player.move(0, 1, self.map_width, self.map_height)
                    elif event.key in [pygame.K_a, pygame.K_LEFT]:
                        self.player.move(-1, 0, self.map_width, self.map_height)
                    elif event.key in [pygame.K_d, pygame.K_RIGHT]:
                        self.player.move(1, 0, self.map_width, self.map_height)
                    
                    # Farming actions
                    elif event.key == pygame.K_t:
                        self.till_soil()
                    elif event.key == pygame.K_p:
                        self.plant_seed()
                    elif event.key == pygame.K_h:
                        self.harvest_crop()
                    
                    # Interact with NPCs/Shop
                    elif event.key == pygame.K_e:
                        self.interact()
                    
                    # Advance time
                    elif event.key == pygame.K_SPACE:
                        self.update_time()
                    
                    # Change selected seed (1-4 keys)
                    elif event.key == pygame.K_1:
                        self.player.selected_seed = "wheat"
                    elif event.key == pygame.K_2:
                        self.player.selected_seed = "carrot"
                    elif event.key == pygame.K_3:
                        self.player.selected_seed = "tomato"
                    elif event.key == pygame.K_4:
                        self.player.selected_seed = "potato"
    
    def handle_shop_input(self, key):
        """Handle input when shop is open"""
        if key == pygame.K_ESCAPE or key == pygame.K_e:
            self.shop.is_open = False
            self.state = GameState.PLAYING
        elif key == pygame.K_UP or key == pygame.K_w:
            self.shop.selected_item = max(0, self.shop.selected_item - 1)
        elif key == pygame.K_DOWN or key == pygame.K_s:
            max_items = 4 if self.shop.mode == "buy" else 4
            self.shop.selected_item = min(max_items - 1, self.shop.selected_item + 1)
        elif key == pygame.K_TAB:
            # Toggle between buy and sell mode
            self.shop.mode = "sell" if self.shop.mode == "buy" else "buy"
            self.shop.selected_item = 0
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            # Make purchase or sale
            if self.shop.mode == "buy":
                seed_list = self.shop.get_seed_list()
                if self.shop.selected_item < len(seed_list):
                    seed_type, _ = seed_list[self.shop.selected_item]
                    self.shop.buy_seed(seed_type, self.inventory, 5)
            else:  # sell mode
                crop_types = ["wheat", "carrot", "tomato", "potato"]
                if self.shop.selected_item < len(crop_types):
                    crop_type = crop_types[self.shop.selected_item]
                    if self.inventory.harvested_crops.get(crop_type, 0) > 0:
                        self.shop.sell_crop(crop_type, self.inventory, 1)
    
    def till_soil(self):
        """Till soil on current tile"""
        tile = self.tiles[self.player.y][self.player.x]
        if tile.tile_type == TileType.DIRT:
            tile.tile_type = TileType.TILLED
    
    def plant_seed(self):
        """Plant seed on current tile"""
        tile = self.tiles[self.player.y][self.player.x]
        if tile.tile_type == TileType.TILLED and tile.crop is None:
            # Check if player has seeds
            if self.inventory.use_seed(self.player.selected_seed):
                crop = Crop(self.player.selected_seed, self.player.x, self.player.y)
                crop.time_planted = self.game_time
                tile.crop = crop
    
    def harvest_crop(self):
        """Harvest crop on current tile"""
        tile = self.tiles[self.player.y][self.player.x]
        if tile.crop and tile.crop.is_harvestable():
            # Add to inventory
            self.inventory.add_crop(tile.crop.crop_type, 1)
            # Remove crop and reset tile
            tile.crop = None
            tile.tile_type = TileType.DIRT
    
    def interact(self):
        """Interact with NPCs or shop"""
        # Check if near any NPC
        for npc in self.npcs:
            distance = abs(self.player.x - npc.x) + abs(self.player.y - npc.y)
            if distance <= 1:  # Adjacent or same tile
                if npc.name == "Shopkeeper May":
                    # Open shop
                    self.shop.is_open = True
                    self.shop.selected_item = 0
                    self.state = GameState.SHOP
                else:
                    # Show dialogue
                    dialogue = npc.get_dialogue()
                    self.dialogue_box.show(npc.name, dialogue)
                    self.state = GameState.DIALOGUE
                return
    
    def draw(self):
        """Draw everything on screen"""
        # Apply day/night tint
        if self.time_of_day == TimeOfDay.MORNING:
            tint = (255, 250, 220, 0)  # Slight yellow
        elif self.time_of_day == TimeOfDay.AFTERNOON:
            tint = (255, 255, 255, 0)  # Normal
        elif self.time_of_day == TimeOfDay.EVENING:
            tint = (255, 200, 150, 30)  # Orange tint
        else:  # NIGHT
            tint = (100, 100, 150, 100)  # Blue/dark tint
        
        self.screen.fill(tint[:3])
        
        # Draw all tiles
        for row in self.tiles:
            for tile in row:
                tile.draw(self.screen, self.camera_x, self.camera_y)
        
        # Draw NPCs
        for npc in self.npcs:
            npc.draw(self.screen, self.camera_x, self.camera_y)
        
        # Draw player
        self.player.draw(self.screen, self.camera_x, self.camera_y)
        
        # Draw UI overlay with semi-transparent background
        self.draw_ui()
        
        # Draw dialogue box if active
        if self.state == GameState.DIALOGUE:
            self.dialogue_box.draw(self.screen)
        
        # Draw shop if open
        if self.state == GameState.SHOP:
            self.draw_shop()
        
        # Draw instructions if enabled
        if self.show_instructions:
            self.draw_instructions()
        
        # Apply night overlay
        if self.time_of_day in [TimeOfDay.EVENING, TimeOfDay.NIGHT]:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(NIGHT_BLUE)
            alpha = 60 if self.time_of_day == TimeOfDay.EVENING else 120
            overlay.set_alpha(alpha)
            self.screen.blit(overlay, (0, 0))
        
        pygame.display.flip()
    
    def draw_ui(self):
        """Draw UI elements (inventory, time, etc.)"""
        # UI Background panel
        ui_bg = pygame.Surface((SCREEN_WIDTH, 100))
        ui_bg.fill(DARK_GRAY)
        ui_bg.set_alpha(200)
        self.screen.blit(ui_bg, (0, 0))
        
        # Money
        money_text = self.font_large.render(f"Money: ${self.inventory.money}", True, GOLD)
        self.screen.blit(money_text, (10, 10))
        
        # Time of day
        time_text = self.font.render(f"Time: {self.time_of_day.name} (Day {self.game_time // 16 + 1})", True, WHITE)
        self.screen.blit(time_text, (10, 50))
        
        # Selected seed
        seed_text = self.font.render(f"Selected: {self.player.selected_seed.capitalize()}", True, LIGHT_GREEN)
        self.screen.blit(seed_text, (10, 75))
        
        # Inventory (seeds and crops) - Right side
        inv_x = SCREEN_WIDTH - 400
        inv_y = 10
        
        inv_title = self.font.render("Seeds:", True, WHITE)
        self.screen.blit(inv_title, (inv_x, inv_y))
        
        x_offset = inv_x + 70
        for seed_type, count in self.inventory.seeds.items():
            color = LIGHT_GREEN if seed_type == self.player.selected_seed else WHITE
            seed_text = self.font.render(f"{seed_type}: {count}", True, color)
            self.screen.blit(seed_text, (x_offset, inv_y))
            x_offset += 100
        
        # Harvested crops
        inv_y = 40
        crop_title = self.font.render("Crops:", True, WHITE)
        self.screen.blit(crop_title, (inv_x, inv_y))
        
        x_offset = inv_x + 70
        for crop_type, count in self.inventory.harvested_crops.items():
            if count > 0:
                crop_text = self.font.render(f"{crop_type}: {count}", True, GOLD)
                self.screen.blit(crop_text, (x_offset, inv_y))
                x_offset += 100
        
        # Help hint
        help_text = self.font.render("Press F1 for controls", True, GRAY)
        self.screen.blit(help_text, (SCREEN_WIDTH - 200, 75))
    
    def draw_shop(self):
        """Draw shop interface"""
        # Shop background
        shop_width = 500
        shop_height = 400
        shop_x = SCREEN_WIDTH // 2 - shop_width // 2
        shop_y = SCREEN_HEIGHT // 2 - shop_height // 2
        
        pygame.draw.rect(self.screen, BLACK, (shop_x, shop_y, shop_width, shop_height))
        pygame.draw.rect(self.screen, GOLD, (shop_x, shop_y, shop_width, shop_height), 4)
        
        # Title
        title = self.font_large.render("Shop - Shopkeeper May", True, GOLD)
        self.screen.blit(title, (shop_x + 20, shop_y + 10))
        
        # Mode indicator
        mode_text = self.font.render(f"Mode: {self.shop.mode.upper()} (Tab to switch)", True, WHITE)
        self.screen.blit(mode_text, (shop_x + 20, shop_y + 50))
        
        # Items list
        y_offset = shop_y + 90
        
        if self.shop.mode == "buy":
            # Show seeds for sale
            for i, (seed_type, price) in enumerate(self.shop.get_seed_list()):
                color = LIGHT_GREEN if i == self.shop.selected_item else WHITE
                item_text = self.font.render(f"{seed_type.capitalize()} Seeds (x5) - ${price * 5}", True, color)
                self.screen.blit(item_text, (shop_x + 40, y_offset))
                
                if i == self.shop.selected_item:
                    pygame.draw.rect(self.screen, LIGHT_GREEN, (shop_x + 20, y_offset - 2, 460, 30), 2)
                
                y_offset += 35
        else:  # sell mode
            # Show crops to sell
            crop_types = ["wheat", "carrot", "tomato", "potato"]
            for i, crop_type in enumerate(crop_types):
                count = self.inventory.harvested_crops.get(crop_type, 0)
                price = Crop(crop_type, 0, 0).sell_price
                
                color = GOLD if i == self.shop.selected_item else WHITE
                item_text = self.font.render(f"{crop_type.capitalize()} - ${price} each (You have: {count})", True, color)
                self.screen.blit(item_text, (shop_x + 40, y_offset))
                
                if i == self.shop.selected_item:
                    pygame.draw.rect(self.screen, GOLD, (shop_x + 20, y_offset - 2, 460, 30), 2)
                
                y_offset += 35
        
        # Instructions
        instructions = [
            "Arrow Keys/WASD: Navigate",
            "Tab: Switch Buy/Sell",
            "Enter/Space: Confirm",
            "E/ESC: Close Shop"
        ]
        
        y_offset = shop_y + shop_height - 120
        for instruction in instructions:
            inst_text = self.font.render(instruction, True, GRAY)
            self.screen.blit(inst_text, (shop_x + 20, y_offset))
            y_offset += 25
    
    def draw_instructions(self):
        """Draw game instructions"""
        inst_width = 350
        inst_height = 300
        inst_x = SCREEN_WIDTH - inst_width - 10
        inst_y = SCREEN_HEIGHT - inst_height - 10
        
        # Background
        pygame.draw.rect(self.screen, BLACK, (inst_x, inst_y, inst_width, inst_height))
        pygame.draw.rect(self.screen, WHITE, (inst_x, inst_y, inst_width, inst_height), 2)
        
        # Title
        title = self.font_large.render("Controls", True, GOLD)
        self.screen.blit(title, (inst_x + 10, inst_y + 5))
        
        # Instructions
        instructions = [
            "WASD/Arrows: Move",
            "T: Till soil (on dirt)",
            "P: Plant seed (on tilled soil)",
            "H: Harvest crop (when mature)",
            "E: Interact with NPC/Shop",
            "Space: Advance time",
            "1-4: Select seed type",
            "F1: Toggle this help",
        ]
        
        y_offset = inst_y + 45
        for instruction in instructions:
            inst_text = self.font.render(instruction, True, WHITE)
            self.screen.blit(inst_text, (inst_x + 10, y_offset))
            y_offset += 28
    
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_input()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

# Run the game
if __name__ == "__main__":
    game = Game()
    game.run()
