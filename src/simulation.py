from constants import M_ELECTRON, Q_ELECTRON
from dataclasses import dataclass
from vector2 import Vector2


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
TIMESTAMP_SPAWNER_COUNTER = 40
SCREEN_X = DEFLECTING_FIELD_ORIGIN.x + 2 * DEFLECTING_FIELD_LENGTH
HORIZONTAL_SWEEP_FLYBACK_FRACTION = 0.08

class CRT:

    source: list[int] # input voltage for electrons gun
    particles: list[PointCharge]
    time_delta: float
    time_delta_counter: int = 0
    potential: float
    potential_cycle_steps: int
    timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER

    def __init__(self, source, time_delta, position_counter, screen_x: float = SCREEN_X) -> None:
        if position_counter <= 0:
            raise ValueError("position_counter must be positive")

        self.source = source
        self.time_delta = time_delta
        self.position_counter = position_counter
        self.screen_x = screen_x
        self.time_delta_counter = 0
        self.timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER
        self.potential_cycle_steps = position_counter * (TIMESTAMP_SPAWNER_COUNTER + 1)
        self.potential = 0.0
        self.update_potential()
        self.particles = []

    def spawn_charge(self, voltage: int):
        self.particles += [PointCharge()] * voltage

    def update_potential(self) -> None:
        """Set a sawtooth potential: slow ramp, then rapid flyback."""
        phase = (self.time_delta_counter % self.potential_cycle_steps) / self.potential_cycle_steps
        forward_fraction = 1.0 - HORIZONTAL_SWEEP_FLYBACK_FRACTION
        if phase < forward_fraction:
            sweep = phase / forward_fraction
        else:
            sweep = (1.0 - phase) / HORIZONTAL_SWEEP_FLYBACK_FRACTION
        self.potential = (
            -DEFLECTING_FIELD_FORCE_POTENTIAL
            + 2 * DEFLECTING_FIELD_FORCE_POTENTIAL * sweep
        )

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
        self.update_potential()

        if self.timestamp_spawner_count == 0:
            self.timestamp_spawner_count = TIMESTAMP_SPAWNER_COUNTER
            try:    
                voltage = self.source[self.time_delta_counter]
            except IndexError:
                voltage = 0
            self.spawn_charge(voltage)
        else:
            self.timestamp_spawner_count -= 1

        self.update_speed()
        self.update_position()
        self.time_delta_counter += 1
