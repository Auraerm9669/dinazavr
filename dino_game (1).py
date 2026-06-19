import tkinter as tk
import random
import math

# ─── Constants ────────────────────────────────────────────────────────────────
W, H          = 900, 500
GROUND_Y      = 400
DINO_X        = 120
DINO_W, DINO_H = 50, 60
JUMP_VEL      = -17
GRAVITY       = 0.8
WIN_SCORE     = 1000

SKY_TOP    = "#87CEEB"
SKY_BOT    = "#D0F0FF"
GROUND_COL = "#5D8A3C"
DIRT_COL   = "#8B6914"
SUN_COL    = "#FFD700"


# ─── Game ─────────────────────────────────────────────────────────────────────
class DinoGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🦕 Cute Dino Adventure")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=W, height=H, highlightthickness=0)
        self.canvas.pack()

        self.root.bind("<space>", self.on_space)
        self.root.bind("<r>",     self.restart)
        self.root.bind("<R>",     self.restart)

        self.init_state()
        self.draw_frame()

    # ── State ──────────────────────────────────────────────────────────────────
    def init_state(self):
        self.dino_y    = GROUND_Y - DINO_H
        self.vel_y     = 0
        self.on_ground = True

        self.score     = 0
        self.level     = 1
        self.speed     = 5
        self.frame_n   = 0
        self.running   = True
        self.game_over = False
        self.victory   = False

        self.obstacles = []   # list of {'x': int, 'variant': 0|1}
        self.clouds    = [{"x": random.randint(0, W), "y": random.randint(40, 140)} for _ in range(4)]

        self.spawn_timer = 0
        self.spawn_gap   = 90   # frames between spawns

        self.after_id = None

    # ── Input ──────────────────────────────────────────────────────────────────
    def on_space(self, _=None):
        if self.game_over or self.victory:
            self.restart()
            return
        if self.on_ground:
            self.vel_y     = JUMP_VEL
            self.on_ground = False

    def restart(self, _=None):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.init_state()
        self.draw_frame()

    # ── Main loop ──────────────────────────────────────────────────────────────
    def draw_frame(self):
        if not self.running:
            return

        if not (self.game_over or self.victory):
            self.update_physics()
            self.update_score()

        self.render()

        if not (self.game_over or self.victory):
            self.after_id = self.root.after(16, self.draw_frame)   # ~60 fps

    # ── Physics / Logic ────────────────────────────────────────────────────────
    def update_physics(self):
        self.frame_n += 1

        # Dino gravity
        self.vel_y += GRAVITY
        self.dino_y += self.vel_y
        if self.dino_y >= GROUND_Y - DINO_H:
            self.dino_y    = GROUND_Y - DINO_H
            self.vel_y     = 0
            self.on_ground = True

        # Clouds (slow parallax)
        for c in self.clouds:
            c["x"] -= self.speed * 0.3
            if c["x"] < -120:
                c["x"] = W + random.randint(0, 200)
                c["y"] = random.randint(40, 140)

        # Spawn obstacles
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_gap:
            self.spawn_timer = 0
            self.spawn_gap   = random.randint(60, 110)
            self.obstacles.append({"x": W + 20, "variant": random.randint(0, 1)})

        # Move obstacles
        for obs in self.obstacles:
            obs["x"] -= self.speed

        # Remove off-screen
        self.obstacles = [o for o in self.obstacles if o["x"] > -80]

        # Collision
        dx, dy = DINO_X, int(self.dino_y)
        for obs in self.obstacles:
            ox = obs["x"]
            # cactus bounding box: 40w × 70h, ground-anchored
            if (dx + DINO_W - 8 > ox + 4 and
                dx + 8           < ox + 36 and
                dy + DINO_H - 4  > GROUND_Y - 70 and
                dy + 4           < GROUND_Y):
                self.game_over = True
                self.after_id = self.root.after(16, self.render_gameover_frame)
                return

        # Victory
        if self.score >= WIN_SCORE:
            self.victory = True
            self.after_id = self.root.after(16, self.render_victory_frame)

    def update_score(self):
        if self.frame_n % 6 == 0:
            self.score += 1
        self.level = 1 + self.score // 200
        self.speed = 5 + (self.level - 1) * 0.8

    # ── Render ─────────────────────────────────────────────────────────────────
    def render(self):
        c = self.canvas
        c.delete("all")
        self.draw_bg(c)
        self.draw_clouds(c)
        self.draw_ground(c)
        self.draw_obstacles(c)
        self.draw_dino(c, DINO_X, int(self.dino_y))
        self.draw_hud(c)

    def render_gameover_frame(self):
        self.render()
        self.draw_gameover(self.canvas)

    def render_victory_frame(self):
        self.render()
        self.draw_victory(self.canvas)

    # ── Background ─────────────────────────────────────────────────────────────
    def draw_bg(self, c):
        # Gradient sky (two-band approximation)
        c.create_rectangle(0, 0, W, H // 2, fill=SKY_TOP, outline="")
        c.create_rectangle(0, H // 2, W, GROUND_Y, fill=SKY_BOT, outline="")
        # Sun
        c.create_oval(820, 30, 870, 80, fill=SUN_COL, outline="#FFC200", width=2)
        for angle in range(0, 360, 30):
            r = math.radians(angle)
            sx = 845 + 32 * math.cos(r)
            sy = 55  + 32 * math.sin(r)
            ex = 845 + 42 * math.cos(r)
            ey = 55  + 42 * math.sin(r)
            c.create_line(sx, sy, ex, ey, fill=SUN_COL, width=2)

    def draw_clouds(self, c):
        for cl in self.clouds:
            x, y = cl["x"], cl["y"]
            c.create_oval(x, y + 10, x + 70, y + 40, fill="white", outline="")
            c.create_oval(x + 15, y, x + 60, y + 30, fill="white", outline="")
            c.create_oval(x + 35, y + 5, x + 85, y + 38, fill="white", outline="")

    def draw_ground(self, c):
        c.create_rectangle(0, GROUND_Y, W, GROUND_Y + 12, fill=GROUND_COL, outline="")
        c.create_rectangle(0, GROUND_Y + 12, W, H, fill=DIRT_COL, outline="")
        # dashed line
        for x in range(0, W, 40):
            c.create_line(x, GROUND_Y + 6, x + 22, GROUND_Y + 6,
                          fill="#4A7A2E", width=1)

    # ── Dino ───────────────────────────────────────────────────────────────────
    def draw_dino(self, c, x, y):
        # Body
        c.create_rectangle(x, y + 14, x + 42, y + 52,
                            fill="#4CAF50", outline="#2E7D32", width=2)
        # Belly
        c.create_oval(x + 8, y + 20, x + 36, y + 50,
                      fill="#A5D6A7", outline="")
        # Head
        c.create_rectangle(x + 16, y, x + 50, y + 26,
                            fill="#4CAF50", outline="#2E7D32", width=2)
        # Eye
        c.create_oval(x + 36, y + 5, x + 46, y + 15,
                      fill="white", outline="#2E7D32", width=1)
        c.create_oval(x + 38, y + 7, x + 44, y + 13,
                      fill="#1A237E", outline="")
        # Pupil shine
        c.create_oval(x + 40, y + 8, x + 42, y + 10, fill="white", outline="")
        # Nostril
        c.create_oval(x + 45, y + 16, x + 48, y + 19,
                      fill="#388E3C", outline="")
        # Smile
        c.create_arc(x + 30, y + 14, x + 52, y + 28,
                     start=200, extent=140, style="arc",
                     outline="#388E3C", width=2)
        # Tail
        tail = [x, y + 42, x - 18, y + 38, x - 22, y + 48, x, y + 52]
        c.create_polygon(tail, fill="#4CAF50", outline="#2E7D32", width=2)
        # Legs (animate on ground)
        leg_offset = 0
        if self.on_ground:
            leg_offset = 4 if (self.frame_n // 8) % 2 == 0 else 0
        c.create_rectangle(x + 8, y + 50, x + 18, y + 60 + leg_offset,
                           fill="#388E3C", outline="#2E7D32", width=1)
        c.create_rectangle(x + 24, y + 50, x + 34, y + 60 - leg_offset,
                           fill="#388E3C", outline="#2E7D32", width=1)
        # ── Cute bow tie (bantik) ──
        bx, by = x + 18, y - 6
        # left wing
        c.create_polygon(bx, by, bx - 10, by - 6, bx - 10, by + 6,
                         fill="#FF4081", outline="#C2185B", width=1)
        # right wing
        c.create_polygon(bx + 6, by, bx + 16, by - 6, bx + 16, by + 6,
                         fill="#FF4081", outline="#C2185B", width=1)
        # knot
        c.create_oval(bx - 1, by - 4, bx + 7, by + 4,
                      fill="#FF80AB", outline="#C2185B", width=1)

    # ── Flowering Cactus ───────────────────────────────────────────────────────
    def draw_obstacles(self, c):
        for obs in self.obstacles:
            self.draw_cactus(c, obs["x"], obs["variant"])

    def draw_cactus(self, c, x, variant):
        gy = GROUND_Y
        # Main stem
        c.create_rectangle(x + 10, gy - 70, x + 30, gy,
                            fill="#388E3C", outline="#1B5E20", width=2)
        if variant == 0:
            # Left arm
            c.create_rectangle(x, gy - 50, x + 12, gy - 38,
                                fill="#388E3C", outline="#1B5E20", width=2)
            c.create_rectangle(x, gy - 62, x + 12, gy - 50,
                                fill="#388E3C", outline="#1B5E20", width=2)
            # Right arm
            c.create_rectangle(x + 28, gy - 44, x + 40, gy - 32,
                                fill="#388E3C", outline="#1B5E20", width=2)
            c.create_rectangle(x + 28, gy - 56, x + 40, gy - 44,
                                fill="#388E3C", outline="#1B5E20", width=2)
        else:
            # Single tall arm
            c.create_rectangle(x - 4, gy - 54, x + 12, gy - 42,
                                fill="#388E3C", outline="#1B5E20", width=2)
            c.create_rectangle(x - 12, gy - 70, x + 0, gy - 54,
                                fill="#388E3C", outline="#1B5E20", width=2)

        # ── Pretty flower on top ──
        fx, fy = x + 20, gy - 74
        petal_colors = ["#FF4081", "#FF80AB", "#F50057", "#FF6D00", "#FF9100"]
        for i, angle in enumerate(range(0, 360, 60)):
            r = math.radians(angle)
            px = fx + 10 * math.cos(r)
            py = fy + 10 * math.sin(r)
            col = petal_colors[i % len(petal_colors)]
            c.create_oval(px - 5, py - 5, px + 5, py + 5,
                          fill=col, outline="#C2185B", width=1)
        # Center
        c.create_oval(fx - 5, fy - 5, fx + 5, fy + 5,
                      fill="#FFD700", outline="#FF6F00", width=1)
        # Tiny dots
        for angle in range(0, 360, 90):
            r = math.radians(angle)
            c.create_oval(fx + 2*math.cos(r) - 1, fy + 2*math.sin(r) - 1,
                          fx + 2*math.cos(r) + 1, fy + 2*math.sin(r) + 1,
                          fill="#FF6F00", outline="")

    # ── HUD ────────────────────────────────────────────────────────────────────
    def draw_hud(self, c):
        # Score box
        c.create_rectangle(10, 10, 200, 50, fill="#1565C0",
                           outline="#90CAF9", width=1)
        c.create_text(108, 30, text=f"⭐ Score: {self.score}",
                      font=("Arial", 16, "bold"), fill="white")
        # Level box
        c.create_rectangle(210, 10, 360, 50, fill="#1565C0",
                           outline="#90CAF9", width=1)
        c.create_text(285, 30, text=f"🏆 Level: {self.level}",
                      font=("Arial", 16, "bold"), fill="#FFD700")
        # Win goal
        remaining = max(0, WIN_SCORE - self.score)
        c.create_text(W - 10, 30, text=f"🎯 Goal: {remaining} pts",
                      font=("Arial", 13), fill="#E3F2FD", anchor="e")
        # Controls hint
        c.create_text(W // 2, H - 18, text="SPACE — jump  |  R — restart",
                      font=("Arial", 10), fill="#78909C")

        # Progress bar toward win
        bar_x, bar_y, bar_w, bar_h = 10, 56, 340, 10
        ratio = min(self.score / WIN_SCORE, 1.0)
        c.create_rectangle(bar_x, bar_y, bar_x + bar_w, bar_y + bar_h,
                           fill="#CFD8DC", outline="", )
        c.create_rectangle(bar_x, bar_y, bar_x + int(bar_w * ratio), bar_y + bar_h,
                           fill="#66BB6A", outline="")

    # ── Game Over ──────────────────────────────────────────────────────────────
    def draw_gameover(self, c):
        # Overlay
        c.create_rectangle(W//2 - 200, H//2 - 110, W//2 + 200, H//2 + 120,
                           fill="#212121", outline="#EF5350", width=3)
        c.create_text(W//2, H//2 - 70,
                      text="💥  GAME OVER  💥",
                      font=("Arial", 26, "bold"), fill="#EF5350")
        c.create_text(W//2, H//2 - 28,
                      text=f"Score: {self.score}   Level: {self.level}",
                      font=("Arial", 15), fill="white")
        # Sad dino icon (small)
        self.draw_dino(c, W//2 - 22, H//2 + 0)
        c.create_text(W//2, H//2 + 75,
                      text="Press  SPACE  or  R  to restart",
                      font=("Arial", 13), fill="#FFCDD2")

    # ── Victory ────────────────────────────────────────────────────────────────
    def draw_victory(self, c):
        # Overlay
        c.create_rectangle(W//2 - 230, H//2 - 140, W//2 + 230, H//2 + 150,
                           fill="#1A237E", outline="#FFD700", width=4)
        c.create_text(W//2, H//2 - 100,
                      text="🎉  YOU WIN!  🎉",
                      font=("Arial", 30, "bold"), fill="#FFD700")
        c.create_text(W//2, H//2 - 55,
                      text=f"Final Score: {self.score}  •  Level: {self.level}",
                      font=("Arial", 15), fill="white")
        # Gold trophy
        self.draw_trophy(c, W//2, H//2 + 20)
        c.create_text(W//2, H//2 + 110,
                      text="Press  SPACE  or  R  to play again",
                      font=("Arial", 13), fill="#C5CAE9")

    def draw_trophy(self, c, cx, cy):
        # Cup body
        c.create_polygon(cx - 35, cy - 50,
                         cx + 35, cy - 50,
                         cx + 25, cy,
                         cx - 25, cy,
                         fill="#FFD700", outline="#FF8F00", width=2)
        # Base stem
        c.create_rectangle(cx - 8, cy, cx + 8, cy + 18,
                           fill="#FFB300", outline="#FF8F00", width=2)
        # Base plate
        c.create_rectangle(cx - 28, cy + 18, cx + 28, cy + 28,
                           fill="#FFD700", outline="#FF8F00", width=2)
        # Handles
        c.create_arc(cx + 24, cy - 40, cx + 48, cy - 10,
                     start=270, extent=180, style="arc",
                     outline="#FF8F00", width=3)
        c.create_arc(cx - 48, cy - 40, cx - 24, cy - 10,
                     start=270, extent=-180, style="arc",
                     outline="#FF8F00", width=3)
        # Star on cup
        c.create_text(cx, cy - 25, text="★", font=("Arial", 22), fill="#FF8F00")


# ─── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    game = DinoGame(root)
    root.mainloop()
