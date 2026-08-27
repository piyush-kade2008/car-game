"""
Piyush's Bike vs Cars - Python Desktop Game (with Grand Prix Racing Mode)
A high-performance action racing & dodge game built in Python using Tkinter.

Features:
- Modes: 🏁 Grand Prix Racing Mode & 🛣️ Highway Dodge Mode
- Player Vehicle: Bike named 'Piyush' (Space Bar Booster up to 200 m/s, steer physics, particle exhaust)
- Competitors / Obstacles: Blue Car and Yellow Car with AI speed adaptation & overtake logic
- Grand Prix Racing Mode: 3000m Race Track, Turbo Booster (SPACE BAR), Live Leaderboard (1st, 2nd, 3rd), Race Progress Tracker, and Checkered Finish Line!
"""

import tkinter as tk
import random
import math
import time

# --- CONSTANTS & CONFIGURATION ---
GAME_TITLE = "Piyush's Bike Racing Grand Prix"
SCREEN_WIDTH = 650
SCREEN_HEIGHT = 780
FPS = 60
FRAME_DELAY = int(1000 / FPS)

ROAD_WIDTH = 360
ROAD_LEFT = (SCREEN_WIDTH - ROAD_WIDTH) // 2
ROAD_RIGHT = ROAD_LEFT + ROAD_WIDTH
LANE_WIDTH = ROAD_WIDTH // 3

# Colors
COLOR_BG = "#0f172a"          # Midnight Dark Slate
COLOR_GRASS = "#064e3b"       # Deep Emerald Grass
COLOR_ROAD = "#334155"        # Slate Gray Road
COLOR_ROAD_LINE = "#f8fafc"   # Pure White Lane Lines
COLOR_GRASS_STRIPE = "#047857"

# Vehicle Colors
COLOR_BIKE_BODY = "#ec4899"   # Vibrant Pink/Magenta for Piyush
COLOR_BIKE_ACCENT = "#38bdf8" # Electric Cyan
COLOR_BLUE_CAR = "#3b82f6"   # Electric Blue Car
COLOR_YELLOW_CAR = "#eab308" # Vibrant Yellow Car

RACE_DISTANCE_GOAL = 3000.0  # 3000 meters race track length

class Particle:
    def __init__(self, x, y, vx, vy, color, size, lifetime):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.age = 0

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.age += 1
        self.size = max(0, self.size - 0.18)
        return self.age < self.lifetime and self.size > 0

class BikePlayer:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 34
        self.height = 68
        self.speed_x = 0
        self.speed_y = 0
        self.name = "Piyush"
        self.distance = 0.0
        self.nitro = 100.0  # 0 to 100
        self.is_nitro_active = False

    def draw(self, canvas):
        # Draw shadow
        canvas.create_oval(self.x - 14, self.y - 30 + 10, self.x + 14, self.y + 35 + 10, 
                          fill="#020617", outline="", tags="game_obj")
        
        # Tilt offset calculations
        tilt = self.speed_x * 1.5

        # Nitro fire visual underneath bike
        if self.is_nitro_active:
            canvas.create_polygon(
                self.x - 6 + tilt, self.y + 32,
                self.x + tilt, self.y + 55 + random.uniform(0, 15),
                self.x + 6 + tilt, self.y + 32,
                fill=random.choice(["#38bdf8", "#0284c7", "#ffffff"]), outline="", tags="game_obj"
            )

        # Wheels (Rear and Front)
        canvas.create_rectangle(self.x - 5 + tilt, self.y + 15, self.x + 5 + tilt, self.y + 32, 
                                fill="#09090b", outline="#71717a", width=1.5, tags="game_obj")
        canvas.create_rectangle(self.x - 4 + tilt, self.y - 30, self.x + 4 + tilt, self.y - 15, 
                                fill="#09090b", outline="#71717a", width=1.5, tags="game_obj")

        # Bike Chassis / Body (Piyush's Sport Bike)
        body_color = "#f43f5e" if self.is_nitro_active else COLOR_BIKE_BODY
        canvas.create_polygon(
            self.x + tilt, self.y - 25,
            self.x - 12 + tilt, self.y - 5,
            self.x - 8 + tilt, self.y + 20,
            self.x + 8 + tilt, self.y + 20,
            self.x + 12 + tilt, self.y - 5,
            fill=body_color, outline="#fb7185", width=2, tags="game_obj"
        )
        
        # Center Windshield & Tank
        canvas.create_oval(self.x - 7 + tilt, self.y - 18, self.x + 7 + tilt, self.y + 2,
                          fill=COLOR_BIKE_ACCENT, outline="#ffffff", width=1.5, tags="game_obj")

        # Handlebars
        canvas.create_line(self.x - 16 + tilt, self.y - 12, self.x + 16 + tilt, self.y - 12,
                          fill="#e2e8f0", width=3, capstyle=tk.ROUND, tags="game_obj")

        # Rider Helmet (Piyush)
        canvas.create_oval(self.x - 8 + tilt, self.y - 6, self.x + 8 + tilt, self.y + 10,
                          fill="#1e1b4b", outline="#a855f7", width=2, tags="game_obj")
        # Helmet Visor Gloss
        canvas.create_arc(self.x - 6 + tilt, self.y - 4, self.x + 6 + tilt, self.y + 6,
                          start=30, extent=120, fill="#38bdf8", outline="", tags="game_obj")

        # Name Tag Badge "Piyush" above bike
        badge_y = self.y - 45
        badge_bg = "#0284c7" if not self.is_nitro_active else "#9333ea"
        canvas.create_rectangle(self.x - 32, badge_y - 10, self.x + 32, badge_y + 8,
                                fill=badge_bg, outline="#38bdf8", width=1.5, tags="game_obj")
        canvas.create_text(self.x, badge_y, text=self.name, fill="#ffffff",
                           font=("Segoe UI", 10, "bold"), tags="game_obj")

    def get_bbox(self):
        return (self.x - self.width // 2, self.y - self.height // 2,
                self.x + self.width // 2, self.y + self.height // 2)

class CarRacer:
    def __init__(self, color_type, lane_x, name_label):
        self.color_type = color_type # 'blue' or 'yellow'
        self.name_label = name_label
        self.x = lane_x
        self.y = 200 # Relative Y on screen
        self.width = 44
        self.height = 82
        self.distance = 0.0 # Race distance progress
        self.base_speed = random.uniform(6.5, 8.2)
        self.current_speed = self.base_speed
        self.color = COLOR_BLUE_CAR if color_type == 'blue' else COLOR_YELLOW_CAR
        self.secondary_color = "#93c5fd" if color_type == 'blue' else "#fef08a"
        self.dark_color = "#1d4ed8" if color_type == 'blue' else "#ca8a04"
        self.target_lane_x = lane_x
        self.lane_change_timer = random.randint(100, 250)

    def update_racing_logic(self, player_speed, player_distance, lanes):
        # AI racing behavior for competitive battle against Piyush
        self.lane_change_timer -= 1
        if self.lane_change_timer <= 0:
            self.target_lane_x = random.choice(lanes)
            self.lane_change_timer = random.randint(120, 300)

        # Smooth AI steer towards target lane
        if abs(self.x - self.target_lane_x) > 2:
            if self.x < self.target_lane_x:
                self.x += 1.8
            else:
                self.x -= 1.8

        # AI Speed fluctuations for dramatic racing overtaking!
        speed_boost = random.uniform(-0.4, 0.6)
        self.current_speed = max(5.0, min(17.5, self.current_speed + speed_boost * 0.1))
        
        # Advance total distance progress in race
        self.distance += self.current_speed

        # Position relative to Piyush on screen
        # Distance delta converts to visual Y coordinate shift on highway
        dist_diff = self.distance - player_distance
        self.y = (SCREEN_HEIGHT - 120) - (dist_diff * 4.5)

    def update_dodge_mode(self, road_scroll_speed):
        self.y += road_scroll_speed + self.base_speed * 0.3

    def draw(self, canvas):
        # Only draw if on screen
        if self.y < -120 or self.y > SCREEN_HEIGHT + 120:
            return

        # Shadow
        canvas.create_rectangle(self.x - 24, self.y - 38 + 6, self.x + 24, self.y + 42 + 6,
                                fill="#020617", outline="", tags="game_obj")

        # Main Car Body
        canvas.create_rectangle(self.x - 22, self.y - 40, self.x + 22, self.y + 40,
                                fill=self.color, outline=self.dark_color, width=2, tags="game_obj")

        # Roof Top & Cabin
        canvas.create_rectangle(self.x - 17, self.y - 20, self.x + 17, self.y + 20,
                                fill=self.dark_color, outline="", tags="game_obj")

        # Windshield Front & Rear
        canvas.create_polygon(self.x - 15, self.y - 18, self.x + 15, self.y - 18,
                              self.x + 13, self.y - 5, self.x - 13, self.y - 5,
                              fill="#1e293b", outline=self.secondary_color, width=1, tags="game_obj")
        canvas.create_polygon(self.x - 13, self.y + 5, self.x + 13, self.y + 5,
                              self.x + 15, self.y + 18, self.x - 15, self.y + 18,
                              fill="#1e293b", outline=self.secondary_color, width=1, tags="game_obj")

        # Headlights / Tail lights
        canvas.create_rectangle(self.x - 19, self.y + 36, self.x - 11, self.y + 39,
                                fill="#ef4444", outline="", tags="game_obj")
        canvas.create_rectangle(self.x + 11, self.y + 36, self.x + 19, self.y + 39,
                                fill="#ef4444", outline="", tags="game_obj")

        # Side Mirrors
        canvas.create_rectangle(self.x - 25, self.y - 15, self.x - 22, self.y - 8,
                                fill=self.color, outline="", tags="game_obj")
        canvas.create_rectangle(self.x + 22, self.y - 15, self.x + 25, self.y - 8,
                                fill=self.color, outline="", tags="game_obj")

        # Label badge for racer identification
        badge_bg = "#1e3a8a" if self.color_type == 'blue' else "#854d0e"
        canvas.create_rectangle(self.x - 32, self.y - 54, self.x + 32, self.y - 38,
                                fill=badge_bg, outline="#ffffff", width=1, tags="game_obj")
        canvas.create_text(self.x, self.y - 46, text=self.name_label, fill="#ffffff",
                           font=("Segoe UI", 8, "bold"), tags="game_obj")

    def get_bbox(self):
        return (self.x - self.width // 2, self.y - self.height // 2,
                self.x + self.width // 2, self.y + self.height // 2)


class CarGameApp:
    def __init__(self, root):
        self.root = root
        self.root.title(GAME_TITLE)
        self.root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        self.root.resizable(False, False)

        # Center Window on screen
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - SCREEN_WIDTH) // 2
        y = (sh - SCREEN_HEIGHT) // 2
        self.root.geometry(f"+{x}+{y}")

        self.canvas = tk.Canvas(self.root, width=SCREEN_WIDTH, height=SCREEN_HEIGHT,
                                bg=COLOR_BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Game mode & state variables
        self.game_mode = "RACING" # "RACING" or "DODGE"
        self.state = "MENU"       # MENU, PLAYING, GAMEOVER, VICTORY
        self.score = 0
        self.high_score = 0
        self.dodged_cars = 0
        self.road_offset = 0
        self.base_speed = 7.0
        self.current_speed = self.base_speed
        self.race_rank = 1
        self.winner_name = ""

        # Controls input track
        self.keys = {"Left": False, "Right": False, "Up": False, "Down": False,
                     "Shift_L": False, "Shift_R": False, "space": False,
                     "a": False, "d": False, "w": False, "s": False, "1": False, "2": False}

        # Game Objects
        self.player = BikePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120)
        self.cars = []
        self.particles = []
        self.lanes = [
            ROAD_LEFT + LANE_WIDTH // 2,
            ROAD_LEFT + LANE_WIDTH + LANE_WIDTH // 2,
            ROAD_LEFT + 2 * LANE_WIDTH + LANE_WIDTH // 2
        ]

        # Bindings
        self.root.bind("<KeyPress>", self.on_key_down)
        self.root.bind("<KeyRelease>", self.on_key_up)

        self.game_loop()

    def reset_game(self):
        self.player = BikePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120)
        self.particles = []
        self.score = 0
        self.dodged_cars = 0
        self.current_speed = self.base_speed
        self.winner_name = ""
        
        # Spawn Blue Car and Yellow Car
        car_blue = CarRacer('blue', self.lanes[0], "BLUE CAR")
        car_yellow = CarRacer('yellow', self.lanes[2], "YELLOW CAR")

        if self.game_mode == "RACING":
            car_blue.y = SCREEN_HEIGHT - 220
            car_yellow.y = SCREEN_HEIGHT - 220
            car_blue.distance = 50.0
            car_yellow.distance = 60.0
            self.player.distance = 0.0
        else:
            car_blue.y = -120
            car_yellow.y = -380

        self.cars = [car_blue, car_yellow]
        self.state = "PLAYING"

    def on_key_down(self, event):
        key = event.keysym
        key_l = key.lower()
        if key in self.keys:
            self.keys[key] = True
        if key_l in self.keys:
            self.keys[key_l] = True
        if key in ["space", "Space"] or event.char == " ":
            self.keys["space"] = True
        if key == "Left": self.keys["Left"] = True
        if key == "Right": self.keys["Right"] = True
        if key == "Up": self.keys["Up"] = True
        if key == "Down": self.keys["Down"] = True
        if "Shift" in key: self.keys["Shift_L"] = True

        # Menu Selections
        if self.state == "MENU":
            if key == "1":
                self.game_mode = "RACING"
                self.reset_game()
            elif key == "2":
                self.game_mode = "DODGE"
                self.reset_game()
            elif key in ["space", "Space", "Return"] or event.char == " ":
                self.reset_game()

        elif self.state in ["GAMEOVER", "VICTORY"]:
            if key in ["space", "Space", "Return"] or event.char == " ":
                self.reset_game()
            elif key == "m" or key == "M":
                self.state = "MENU"

    def on_key_up(self, event):
        key = event.keysym
        key_l = key.lower()
        if key in self.keys:
            self.keys[key] = False
        if key_l in self.keys:
            self.keys[key_l] = False
        if key in ["space", "Space"] or event.char == " ":
            self.keys["space"] = False
        if key == "Left": self.keys["Left"] = False
        if key == "Right": self.keys["Right"] = False
        if key == "Up": self.keys["Up"] = False
        if key == "Down": self.keys["Down"] = False
        if "Shift" in key: self.keys["Shift_L"] = False

    def update_physics(self):
        if self.state != "PLAYING":
            return

        # Player Controls Handling
        dx = 0
        dy = 0
        move_speed = 6.8

        if self.keys["Left"] or self.keys["a"]:
            dx -= move_speed
        if self.keys["Right"] or self.keys["d"]:
            dx += move_speed

        # Accelerate / Brake / Space Bar Booster Boost
        is_nitro = (self.keys["space"] or self.keys["Shift_L"] or self.keys["Shift_R"]) and self.player.nitro > 2
        self.player.is_nitro_active = is_nitro

        if is_nitro:
            # Rapid booster acceleration up to top speed 200 m/s (20.0 internal speed)
            self.current_speed = min(20.0, self.current_speed + 0.4)
            self.player.nitro = max(0.0, self.player.nitro - 0.5)
            # Spawn Booster Particles
            for _ in range(3):
                px = self.player.x + random.uniform(-6, 6)
                py = self.player.y + 35
                self.particles.append(Particle(px, py, random.uniform(-1.5, 1.5), random.uniform(4, 9),
                                              random.choice(["#38bdf8", "#0284c7", "#f43f5e", "#ffffff"]), random.uniform(4, 9), 18))
        else:
            # Recharge Nitro slowly when not active
            self.player.nitro = min(100.0, self.player.nitro + 0.15)
            
            if self.keys["Up"] or self.keys["w"]:
                dy -= move_speed * 0.4
                self.current_speed = min(14.0, self.current_speed + 0.15)
            elif self.keys["Down"] or self.keys["s"]:
                dy += move_speed * 0.4
                self.current_speed = max(4.0, self.current_speed - 0.2)
            else:
                # Gradually return to base speed
                if self.current_speed > self.base_speed:
                    self.current_speed -= 0.08
                elif self.current_speed < self.base_speed:
                    self.current_speed += 0.08

        self.player.speed_x = dx
        self.player.x += dx
        if self.game_mode == "DODGE":
            self.player.y += dy

        # Keep player inside road boundaries
        margin = 24
        if self.player.x < ROAD_LEFT + margin:
            self.player.x = ROAD_LEFT + margin
        elif self.player.x > ROAD_RIGHT - margin:
            self.player.x = ROAD_RIGHT - margin

        if self.player.y < 120:
            self.player.y = 120
        elif self.player.y > SCREEN_HEIGHT - 60:
            self.player.y = SCREEN_HEIGHT - 60

        # Regular smoke particles
        if not is_nitro and random.random() < 0.7:
            px = self.player.x + random.uniform(-3, 3)
            py = self.player.y + 32
            self.particles.append(Particle(px, py, random.uniform(-0.5, 0.5), random.uniform(2, 4),
                                          "#94a3b8", random.uniform(3, 6), 16))

        # Update Road Scroll & Distance Progress
        self.road_offset = (self.road_offset + self.current_speed) % 60
        self.player.distance += self.current_speed
        self.score = int(self.player.distance)

        # Update Competitors / Cars
        if self.game_mode == "RACING":
            for car in self.cars:
                car.update_racing_logic(self.current_speed, self.player.distance, self.lanes)

            # Calculate Live Race Leaderboard Position for Piyush
            racers = [("Piyush", self.player.distance)] + [(c.name_label, c.distance) for c in self.cars]
            racers.sort(key=lambda item: item[1], reverse=True)
            self.race_rank = [r[0] for r in racers].index("Piyush") + 1

            # Check Finish Line Victory Condition (3000m)
            if self.player.distance >= RACE_DISTANCE_GOAL:
                self.winner_name = racers[0][0]
                if self.winner_name == "Piyush":
                    self.trigger_victory()
                else:
                    self.trigger_crash(reason=f"Finished #{self.race_rank}! {self.winner_name} won!")

        else: # DODGE MODE
            for car in self.cars:
                car.update_dodge_mode(self.current_speed)
                if car.y > SCREEN_HEIGHT + 120:
                    self.dodged_cars += 1
                    car.y = random.uniform(-380, -150)
                    other_car = [c for c in self.cars if c != car][0]
                    avail = [l for l in self.lanes if abs(l - other_car.x) > 20 or other_car.y > 200]
                    car.x = random.choice(avail if avail else self.lanes)
                    car.base_speed = random.uniform(4.5, 8.5)

        # Collision Detection
        p_box = self.player.get_bbox()
        for car in self.cars:
            if self.check_collision(p_box, car.get_bbox()):
                self.trigger_crash()
                break

        # Update visual particles
        self.particles = [p for p in self.particles if p.update()]

    def check_collision(self, b1, b2):
        margin = 6
        return not (b1[2] - margin < b2[0] + margin or 
                    b1[0] + margin > b2[2] - margin or 
                    b1[3] - margin < b2[1] + margin or 
                    b1[1] + margin > b2[3] - margin)

    def trigger_crash(self, reason="CRASH! GAME OVER"):
        self.state = "GAMEOVER"
        if self.score > self.high_score:
            self.high_score = self.score

        for _ in range(60):
            vx = random.uniform(-9, 9)
            vy = random.uniform(-9, 9)
            color = random.choice(["#ef4444", "#f97316", "#eab308", "#ffffff"])
            self.particles.append(Particle(self.player.x, self.player.y, vx, vy, color, random.uniform(4, 10), 40))

    def trigger_victory(self):
        self.state = "VICTORY"
        if self.score > self.high_score:
            self.high_score = self.score

        for _ in range(80):
            vx = random.uniform(-10, 10)
            vy = random.uniform(-10, 10)
            color = random.choice(["#eab308", "#38bdf8", "#ec4899", "#22c55e", "#ffffff"])
            self.particles.append(Particle(self.player.x, self.player.y, vx, vy, color, random.uniform(4, 9), 50))

    def draw_scene(self):
        self.canvas.delete("game_obj")

        # 1. Draw Grass Side Scenery
        self.canvas.create_rectangle(0, 0, ROAD_LEFT, SCREEN_HEIGHT, fill=COLOR_GRASS, outline="", tags="game_obj")
        self.canvas.create_rectangle(ROAD_RIGHT, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill=COLOR_GRASS, outline="", tags="game_obj")

        stripe_h = 40
        for y_pos in range(-80, SCREEN_HEIGHT + 80, stripe_h * 2):
            sy = y_pos + (self.road_offset % (stripe_h * 2))
            self.canvas.create_rectangle(0, sy, ROAD_LEFT, sy + stripe_h, fill=COLOR_GRASS_STRIPE, outline="", tags="game_obj")
            self.canvas.create_rectangle(ROAD_RIGHT, sy, SCREEN_WIDTH, sy + stripe_h, fill=COLOR_GRASS_STRIPE, outline="", tags="game_obj")

        # 2. Main Road & Edges
        self.canvas.create_rectangle(ROAD_LEFT, 0, ROAD_RIGHT, SCREEN_HEIGHT, fill=COLOR_ROAD, outline="", tags="game_obj")

        kerb_w = 8
        kerb_h = 30
        for y_pos in range(-60, SCREEN_HEIGHT + 60, kerb_h):
            ky = y_pos + (self.road_offset % kerb_h)
            color_k = "#ef4444" if (int(y_pos / kerb_h) % 2 == 0) else "#ffffff"
            self.canvas.create_rectangle(ROAD_LEFT - kerb_w, ky, ROAD_LEFT, ky + kerb_h, fill=color_k, outline="", tags="game_obj")
            self.canvas.create_rectangle(ROAD_RIGHT, ky, ROAD_RIGHT + kerb_w, ky + kerb_h, fill=color_k, outline="", tags="game_obj")

        # Lane Markers
        lane1_x = ROAD_LEFT + LANE_WIDTH
        lane2_x = ROAD_LEFT + 2 * LANE_WIDTH
        dash_len = 35
        gap_len = 25
        period = dash_len + gap_len

        for y_pos in range(-period, SCREEN_HEIGHT + period, period):
            ly = y_pos + (self.road_offset % period)
            self.canvas.create_line(lane1_x, ly, lane1_x, ly + dash_len, fill=COLOR_ROAD_LINE, width=4, tags="game_obj")
            self.canvas.create_line(lane2_x, ly, lane2_x, ly + dash_len, fill=COLOR_ROAD_LINE, width=4, tags="game_obj")

        # Draw Checkered Finish Line if near end in Racing Mode
        if self.game_mode == "RACING" and self.player.distance >= RACE_DISTANCE_GOAL - 300:
            finish_y = (SCREEN_HEIGHT - 120) - ((RACE_DISTANCE_GOAL - self.player.distance) * 4.5)
            if -50 < finish_y < SCREEN_HEIGHT + 50:
                sq_sz = 20
                for col in range(int(ROAD_WIDTH // sq_sz) + 1):
                    x_sq = ROAD_LEFT + col * sq_sz
                    for row in range(2):
                        c_fill = "#ffffff" if (col + row) % 2 == 0 else "#000000"
                        self.canvas.create_rectangle(x_sq, finish_y + row * sq_sz, x_sq + sq_sz, finish_y + (row+1)*sq_sz,
                                                    fill=c_fill, outline="", tags="game_obj")

        # 3. Draw Particles
        for p in self.particles:
            self.canvas.create_oval(p.x - p.size, p.y - p.size, p.x + p.size, p.y + p.size,
                                    fill=p.color, outline="", tags="game_obj")

        # 4. Draw Game Entities
        if self.state in ["PLAYING", "GAMEOVER", "VICTORY"]:
            for car in self.cars:
                car.draw(self.canvas)
            self.player.draw(self.canvas)

        # 5. Draw HUD & UI Overlay
        self.draw_hud()

    def draw_hud(self):
        if self.state == "MENU":
            self.canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#020617", outline="", tags="game_obj")
            
            # Header Title
            self.canvas.create_text(SCREEN_WIDTH // 2, 140, text="PIYUSH'S BIKE RACING",
                                   fill="#38bdf8", font=("Segoe UI", 30, "bold"), tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, 185, text="Select Your Game Mode to Play!",
                                   fill="#cbd5e1", font=("Segoe UI", 13, "bold"), tags="game_obj")

            # Mode 1 Card: GRAND PRIX RACING MODE
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 220, 230, SCREEN_WIDTH//2 + 220, 360,
                                        fill="#1e293b", outline="#ec4899", width=3, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, 260, text="🏁 1. GRAND PRIX RACING MODE",
                                   fill="#f43f5e", font=("Segoe UI", 16, "bold"), tags="game_obj")
            mode1_desc = (
                "Head-to-Head 3000m Race against Blue & Yellow Cars!\n"
                "• Press SPACE BAR for Turbo Booster (Top Speed 200 m/s)!\n"
                "• Compete for 1st Place Trophy on Live Leaderboard!"
            )
            self.canvas.create_text(SCREEN_WIDTH // 2, 310, text=mode1_desc, fill="#e2e8f0",
                                   font=("Segoe UI", 10), justify=tk.CENTER, tags="game_obj")

            # Mode 2 Card: HIGHWAY DODGE MODE
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 220, 380, SCREEN_WIDTH//2 + 220, 510,
                                        fill="#1e293b", outline="#3b82f6", width=2, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, 410, text="🛣️ 2. HIGHWAY DODGE MODE",
                                   fill="#60a5fa", font=("Segoe UI", 16, "bold"), tags="game_obj")
            mode2_desc = (
                "Endless Highway Survival!\n"
                "• Dodge endless traffic cars at super high speed!\n"
                "• Press SPACE BAR for Booster up to 200 m/s!"
            )
            self.canvas.create_text(SCREEN_WIDTH // 2, 460, text=mode2_desc, fill="#e2e8f0",
                                   font=("Segoe UI", 10), justify=tk.CENTER, tags="game_obj")

            # Start Prompt Buttons
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 200, 550, SCREEN_WIDTH//2 - 10, 600,
                                        fill="#be123c", outline="#fb7185", width=2, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH//2 - 105, 575, text="PRESS '1' FOR RACE",
                                   fill="#ffffff", font=("Segoe UI", 11, "bold"), tags="game_obj")

            self.canvas.create_rectangle(SCREEN_WIDTH//2 + 10, 550, SCREEN_WIDTH//2 + 200, 600,
                                        fill="#1d4ed8", outline="#60a5fa", width=2, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH//2 + 105, 575, text="PRESS '2' FOR DODGE",
                                   fill="#ffffff", font=("Segoe UI", 11, "bold"), tags="game_obj")

            self.canvas.create_text(SCREEN_WIDTH // 2, 640, text="Or press SPACE for default Grand Prix Race!",
                                   fill="#94a3b8", font=("Segoe UI", 10, "italic"), tags="game_obj")

        elif self.state == "PLAYING":
            # HUD Header Bar
            self.canvas.create_rectangle(15, 12, SCREEN_WIDTH - 15, 68, fill="#0f172a", outline="#334155", width=2, tags="game_obj")
            
            if self.game_mode == "RACING":
                # Leaderboard Rank Badge
                rank_str = "1st 🏆" if self.race_rank == 1 else ("2nd 🥈" if self.race_rank == 2 else "3rd 🥉")
                rank_col = "#eab308" if self.race_rank == 1 else "#cbd5e1"
                self.canvas.create_text(35, 40, text=f"RANK: {rank_str}", fill=rank_col,
                                       font=("Segoe UI", 13, "bold"), anchor=tk.W, tags="game_obj")
                
                # Race Track Distance Tracker
                rem_dist = max(0, int(RACE_DISTANCE_GOAL - self.player.distance))
                self.canvas.create_text(SCREEN_WIDTH // 2, 40, text=f"GOAL: {rem_dist}m LEFT", fill="#f43f5e",
                                       font=("Segoe UI", 12, "bold"), anchor=tk.CENTER, tags="game_obj")

            else: # DODGE MODE
                self.canvas.create_text(35, 40, text=f"SCORE: {self.score}", fill="#f8fafc",
                                       font=("Segoe UI", 12, "bold"), anchor=tk.W, tags="game_obj")
                self.canvas.create_text(SCREEN_WIDTH // 2, 40, text=f"CARS DODGED: {self.dodged_cars}", fill="#facc15",
                                       font=("Segoe UI", 12, "bold"), anchor=tk.CENTER, tags="game_obj")

            # Speedometer (unit in m/s)
            speed_ms = int(self.current_speed * 10)
            self.canvas.create_text(SCREEN_WIDTH - 35, 40, text=f"{speed_ms} m/s", fill="#38bdf8",
                                   font=("Segoe UI", 12, "bold"), anchor=tk.E, tags="game_obj")

            # Booster Gauge Bar at bottom
            bar_w = 260
            bar_h = 16
            bx = (SCREEN_WIDTH - bar_w) // 2
            by = SCREEN_HEIGHT - 35
            
            self.canvas.create_rectangle(bx - 2, by - 2, bx + bar_w + 2, by + bar_h + 2,
                                        fill="#020617", outline="#38bdf8", width=1.5, tags="game_obj")
            
            fill_w = (self.player.nitro / 100.0) * bar_w
            n_color = "#38bdf8" if self.player.nitro > 25 else "#ef4444"
            if fill_w > 0:
                self.canvas.create_rectangle(bx, by, bx + fill_w, by + bar_h, fill=n_color, outline="", tags="game_obj")
            
            self.canvas.create_text(SCREEN_WIDTH // 2, by + bar_h // 2, text="🚀 TURBO BOOSTER (HOLD SPACE BAR)",
                                   fill="#ffffff", font=("Segoe UI", 8, "bold"), tags="game_obj")

        elif self.state == "VICTORY":
            self.canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#020617", outline="", tags="game_obj")
            
            self.canvas.create_text(SCREEN_WIDTH // 2, 180, text="🏆 GRAND PRIX CHAMPION! 🏆",
                                   fill="#eab308", font=("Segoe UI", 26, "bold"), tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, 230, text="PIYUSH WON 1ST PLACE!",
                                   fill="#38bdf8", font=("Segoe UI", 20, "bold"), tags="game_obj")

            # Victory Trophy Stats Box
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 170, 280, SCREEN_WIDTH//2 + 170, 460,
                                        fill="#1e293b", outline="#eab308", width=3, tags="game_obj")
            
            vic_text = (
                f"🥇 1st Place: Piyush (Bike)\n"
                f"🥈 2nd Place: Blue Car\n"
                f"🥉 3rd Place: Yellow Car\n\n"
                f"Top Speed: {int(self.current_speed * 10)} m/s\n"
                f"Total Distance: {int(self.player.distance)}m"
            )
            self.canvas.create_text(SCREEN_WIDTH // 2, 370, text=vic_text, fill="#f8fafc",
                                   font=("Segoe UI", 13, "bold"), justify=tk.CENTER, tags="game_obj")

            btn_y = 520
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 150, btn_y - 25, SCREEN_WIDTH//2 + 150, btn_y + 25,
                                        fill="#16a34a", outline="#4ade80", width=2, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, btn_y, text="PRESS SPACE TO RACE AGAIN",
                                   fill="#ffffff", font=("Segoe UI", 12, "bold"), tags="game_obj")

        elif self.state == "GAMEOVER":
            self.canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#020617", outline="", tags="game_obj")
            
            self.canvas.create_text(SCREEN_WIDTH // 2, 190, text="CRASH! RACE OVER",
                                   fill="#ef4444", font=("Segoe UI", 30, "bold"), tags="game_obj")
            
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 160, 250, SCREEN_WIDTH//2 + 160, 430,
                                        fill="#1e293b", outline="#ef4444", width=2, tags="game_obj")
            
            stats_text = (
                f"Rider: Piyush\n\n"
                f"Distance: {int(self.player.distance)}m\n"
                f"Cars Dodged: {self.dodged_cars}\n"
                f"High Score: {self.high_score}"
            )
            self.canvas.create_text(SCREEN_WIDTH // 2, 340, text=stats_text,
                                   fill="#f8fafc", font=("Segoe UI", 14, "bold"), justify=tk.CENTER, tags="game_obj")

            btn_y = 490
            self.canvas.create_rectangle(SCREEN_WIDTH//2 - 140, btn_y - 25, SCREEN_WIDTH//2 + 140, btn_y + 25,
                                        fill="#be123c", outline="#fb7185", width=2, tags="game_obj")
            self.canvas.create_text(SCREEN_WIDTH // 2, btn_y, text="PRESS SPACE TO RESTART",
                                   fill="#ffffff", font=("Segoe UI", 13, "bold"), tags="game_obj")

    def game_loop(self):
        self.update_physics()
        self.draw_scene()
        self.root.after(FRAME_DELAY, self.game_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = CarGameApp(root)
    root.mainloop()
