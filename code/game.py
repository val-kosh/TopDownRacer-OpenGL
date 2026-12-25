import os
import json
import math
import pygame
from pygame.locals import *
from OpenGL.GL import *

from track import Track, TILE_SIZE
from car import Car
from renderer import Renderer

BEST_FILE = "best_times.json"


class Game:
    def __init__(self, screen_w=1024, screen_h=768):
        self.screen_w = screen_w
        self.screen_h = screen_h

        self.renderer = Renderer(screen_w, screen_h)
        self.renderer.load_texture("track",  "sprites/track.png")
        self.renderer.load_texture("ground", "sprites/ground.png")
        self.renderer.load_texture("car",    "sprites/car.png")

        self.tracks = [
            Track.load("tracks/track1.txt"),
            Track.load("tracks/track2.txt"),
        ]
        self.track_index = 0
        self.track = self.tracks[0]

        self.best_times = self._load_best()
        self.reset()
        self._setup_gl()

    def _setup_gl(self):
        glViewport(0, 0, self.screen_w, self.screen_h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0, self.screen_w, 0, self.screen_h, -1, 1)
        glMatrixMode(GL_MODELVIEW)

    # --- персистентность рекордов ---
    def _load_best(self):
        if os.path.exists(BEST_FILE):
            try:
                with open(BEST_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_best(self):
        with open(BEST_FILE, "w") as f:
            json.dump(self.best_times, f, indent=2)

    # --- жизненный цикл ---
    def reset(self):
        sx, sy = self.track.start_pos
        self.car = Car(sx, sy, 0.0)
        self.timer = 0.0
        self.state = "ready"       # ready → racing → finished
        self.left_start = False
        self.new_record = False

    def handle_event(self, event):
        if event.type != KEYDOWN:
            return
        if event.key == K_t:
            self.track_index = (self.track_index + 1) % len(self.tracks)
            self.track = self.tracks[self.track_index]
            self.reset()
        elif event.key == K_r:
            self.reset()

    # --- игровой тик ---
    def update(self, dt):
        keys = pygame.key.get_pressed()

        if self.state == "ready":
            drive = (K_UP, K_DOWN, K_LEFT, K_RIGHT, K_w, K_a, K_s, K_d)
            if any(keys[k] for k in drive):
                self.state = "racing"

        if self.state == "racing":
            self.timer += dt
            self.car.update(dt, keys, self.track)
            tile = self.track.get_tile(self.car.x, self.car.y)
            if tile != 'S':
                self.left_start = True
            elif self.left_start:
                self._finish()

    def _finish(self):
        self.state = "finished"
        prev = self.best_times.get(self.track.name)
        if prev is None or self.timer < prev:
            self.best_times[self.track.name] = self.timer
            self._save_best()
            self.new_record = True

    # --- отрисовка ---
    def render(self):
        glClearColor(0.10, 0.12, 0.10, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()

        # Камера: центрируем на машине
        cam_x, cam_y = self.car.x, self.car.y
        glTranslatef(self.screen_w / 2 - cam_x, self.screen_h / 2 - cam_y, 0)

        # Диапазон видимых тайлов
        half_w, half_h = self.screen_w / 2, self.screen_h / 2
        min_tx = int((cam_x - half_w) // TILE_SIZE) - 1
        max_tx = int((cam_x + half_w) // TILE_SIZE) + 2
        min_ty = int((cam_y - half_h) // TILE_SIZE) - 1
        max_ty = int((cam_y + half_h) // TILE_SIZE) + 2

        for ty in range(min_ty, max_ty):
            for tx in range(min_tx, max_tx):
                cx = (tx + 0.5) * TILE_SIZE
                cy = (ty + 0.5) * TILE_SIZE
                if 0 <= ty < self.track.height and 0 <= tx < self.track.width:
                    tile = self.track.grid[ty][tx]
                else:
                    tile = '.'
                key = "track" if tile in ('#', 'S') else "ground"
                self.renderer.draw_quad(key, cx, cy, TILE_SIZE)

        # Машина — 48×48, поворот в градусах
        self.renderer.draw_quad(
            "car", self.car.x, self.car.y, 48,
            math.degrees(self.car.angle),
        )

        # --- HUD в экранных координатах ---
        glLoadIdentity()
        y = 20
        self.renderer.draw_text(f"Track: {self.track.name}", 20, y, 24)
        y += 32
        self.renderer.draw_text(f"Time: {self.timer:6.2f}s", 20, y, 28)
        y += 36
        best = self.best_times.get(self.track.name)
        best_str = f"Best: {best:6.2f}s" if best is not None else "Best: --"
        self.renderer.draw_text(best_str, 20, y, 28, (200, 255, 200))

        if self.state == "ready":
            self.renderer.draw_text("Press arrows / WASD to start",
                                    self.screen_w / 2 - 180,
                                    self.screen_h / 2,
                                    32, (255, 255, 100))
        elif self.state == "finished":
            msg = "NEW RECORD!" if self.new_record else "FINISHED!"
            self.renderer.draw_text(msg, self.screen_w / 2 - 100,
                                    self.screen_h / 2 - 40, 48, (255, 255, 100))
            self.renderer.draw_text(f"Time: {self.timer:.2f}s",
                                    self.screen_w / 2 - 80,
                                    self.screen_h / 2, 32)
            self.renderer.draw_text("R — restart   T — switch track",
                                    self.screen_w / 2 - 170,
                                    self.screen_h / 2 + 40, 24)