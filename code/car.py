import math
from pygame.locals import *


class Car:
    def __init__(self, x, y, angle=0.0):
        self.x, self.y, self.angle = x, y, angle
        self.vx = self.vy = 0.0
        self.accel = 400.0        # px/s²
        self.max_speed = 350.0    # на трассе
        self.offroad_max = 100.0  # на земле
        self.drag_on = 0.8        # затухание скорости на трассе
        self.drag_off = 3.0       # затухание на земле (сильное)
        self.turn_rate = 3.5      # rad/s
        self.reverse_factor = 0.5

    def update(self, dt, keys, track):
        on_track = track.is_track(self.x, self.y)
        max_speed = self.max_speed if on_track else self.offroad_max
        drag = self.drag_on if on_track else self.drag_off

        # Газ / тормоз
        throttle = 0.0
        if keys[K_UP] or keys[K_w]:
            throttle = 1.0
        elif keys[K_DOWN] or keys[K_s]:
            throttle = -self.reverse_factor

        fx, fy = math.cos(self.angle), math.sin(self.angle)
        self.vx += fx * throttle * self.accel * dt
        self.vy += fy * throttle * self.accel * dt

        # Экспоненциальное трение — стабильно при любом dt
        decay = math.exp(-drag * dt)
        self.vx *= decay
        self.vy *= decay

        # Ограничение максимальной скорости
        speed = math.hypot(self.vx, self.vy)
        if speed > max_speed:
            k = max_speed / speed
            self.vx *= k
            self.vy *= k

        # Руль — эффективность растёт со скоростью (нельзя крутиться на месте)
        turn = 0.0
        if keys[K_LEFT] or keys[K_a]:
            turn += 1.0
        if keys[K_RIGHT] or keys[K_d]:
            turn -= 1.0
        if speed > 5.0:
            steer_eff = min(1.0, speed / 80.0)
            self.angle += turn * self.turn_rate * dt * steer_eff

        # Интегрирование позиции
        self.x += self.vx * dt
        self.y += self.vy * dt