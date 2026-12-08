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


DEFLECTING_FIELD_LENGTH = 40   # [0, length]
DEFLECTING_FIELD_HEIGHT = 20   # [0, height]
DEFLECTING_FIELD_ORIGIN = Position(0, -10)
DEFLECTING_FIELD_FORCE_DIRECTION = Vector2(0, 1)
DEFLECTING_FIELD_FORCE_POTENTIAL = 3
TIMESTAMP_SPAWNER_COUNTER = 50

class CRT:

    source: list[int] # input voltage for electrons gun
    particles: list[PointCharge]
    time_delta: float
    time_delta_counter: int = 0
    time_delta_potential: list[int]
    timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER

    def __init__(self, source, time_delta, position_counter) -> None:
        self.source = source
        self.time_delta = time_delta
        self.position_counter = position_counter
        self.time_delta_potential = np.linspace(-DEFLECTING_FIELD_FORCE_POTENTIAL, DEFLECTING_FIELD_FORCE_POTENTIAL, position_counter)
        self.potential_index = 0

    def spawn_charge(self, voltage: int):
        self.particles += [PointCharge()] * voltage

    def calculate_force(self, particle) -> Vector2:
        x, y = particle.position.x, particle.position.y
        fx, fy = DEFLECTING_FIELD_ORIGIN.x, DEFLECTING_FIELD_ORIGIN.y
        if fx < x < fx + DEFLECTING_FIELD_LENGTH and fy < y < fy + DEFLECTING_FIELD_HEIGHT:
            return DEFLECTING_FIELD_FORCE_DIRECTION * self.time_delta_potential[(self.time_delta_counter // TIMESTAMP_SPAWNER_COUNTER) %  ]

    def update_speed(self):
        for particle in self.particles:
            particle.velocity += self.calculate_force(particle) * self.time_delta

    def update_position(self):
        for particle in self.particles:
            particle.position += particle.velocity * self.time_delta

    def next_timestamp(self):
        if self.timestamp_spawner_count == 0:
            self.timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER
            try:    
                voltage = self.source[self.time_delta_counter]
            except IndexError:
                voltage = 0
            self.spawn_charge(voltage)
            self.potential = self.time_delta_potential[self.potential_index]
            self.potential_index = (self.potential_index + 1) % self.position_counter
        else:
            self.timestamp_spawner_count -= 1

        self.update_speed()
        self.update_position()
        self.time_delta_counter += 1