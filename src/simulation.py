from constants import M_ELECTRON, Q_ELECTRON
from dataclasses import dataclass
from vector2 import Vector2
import numpy as np


ELECTRON_GUN_VELOCITY = Vector2(10, 0)

Position = Vector2

@dataclass
class PointCharge:
    position: Position = Position(0, 0)
    velocity: Vector2 = ELECTRON_GUN_VELOCITY
    mass: float = M_ELECTRON
    charge: float = Q_ELECTRON


DEFLECTING_FIELD_LENGTH = 20   # [0, length]
DEFLECTING_FIELD_HEIGHT = 20   # [0, height]
DEFLECTING_FIELD_ORIGIN = Position(0, -10)
DEFLECTING_FIELD_FORCE_DIRECTION = Vector2(0, 1)
DEFLECTING_FIELD_FORCE_POTENTIAL = 3
TIMESTAMP_SPAWNER_COUNTER = 50
SCREEN_X = DEFLECTING_FIELD_ORIGIN.x + 2 * DEFLECTING_FIELD_LENGTH

class CRT:

    source: list[int] # input voltage for electrons gun
    particles: list[PointCharge]
    time_delta: float
    time_delta_counter: int = 0
    time_delta_potential: list[int]
    potential: float
    timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER

    def __init__(self, source, time_delta, position_counter, screen_x: float = SCREEN_X) -> None:
        self.source = source
        self.time_delta = time_delta
        self.position_counter = position_counter
        self.screen_x = screen_x
        self.time_delta_potential = np.linspace(-DEFLECTING_FIELD_FORCE_POTENTIAL, DEFLECTING_FIELD_FORCE_POTENTIAL, position_counter)
        self.potential_index = 0
        self.potential = float(self.time_delta_potential[self.potential_index])
        self.particles = []

    def spawn_charge(self, voltage: int):
        self.particles += [PointCharge()] * voltage

    def calculate_force(self, particle) -> Vector2:
        x, y = particle.position.x, particle.position.y
        fx, fy = DEFLECTING_FIELD_ORIGIN.x, DEFLECTING_FIELD_ORIGIN.y
        if fx < x < fx + DEFLECTING_FIELD_LENGTH and fy < y < fy + DEFLECTING_FIELD_HEIGHT:
            return DEFLECTING_FIELD_FORCE_DIRECTION * self.potential
        return Vector2(0, 0)

    def update_speed(self):
        for particle in self.particles:
            if particle.position.x >= self.screen_x:
                particle.velocity = Vector2(0, 0)
                continue

            particle.velocity += self.calculate_force(particle) * self.time_delta

    def update_position(self):
        for particle in self.particles:
            if particle.velocity.x > 0:
                time_to_screen = (self.screen_x - particle.position.x) / particle.velocity.x
                if time_to_screen <= self.time_delta:
                    particle.position = Position(
                        self.screen_x,
                        particle.position.y + particle.velocity.y * time_to_screen,
                    )
                    particle.velocity = Vector2(0, 0)
                else:
                    particle.position += particle.velocity * self.time_delta
            else:
                particle.position += particle.velocity * self.time_delta

    def next_timestamp(self):
        if self.timestamp_spawner_count == 0:
            self.timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER
            try:    
                voltage = self.source[self.time_delta_counter]
            except IndexError:
                voltage = 0
            self.spawn_charge(voltage)
            self.potential = float(self.time_delta_potential[self.potential_index])
            self.potential_index = (self.potential_index + 1) % self.position_counter
        else:
            self.timestamp_spawner_count -= 1

        self.update_speed()
        self.update_position()
        self.time_delta_counter += 1
