"""Interactive graphical representation of the CRT simulation.

Run ``python main.py`` to open the animation, or ``python main.py --smoke``
to run the simulation without a graphical display.
"""

import argparse
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from simulation import (
    CRT,
    DEFLECTING_FIELD_FORCE_DIRECTION,
    DEFLECTING_FIELD_FORCE_POTENTIAL,
    DEFLECTING_FIELD_HEIGHT,
    DEFLECTING_FIELD_LENGTH,
    DEFLECTING_FIELD_ORIGIN,
    TIMESTAMP_SPAWNER_COUNTER,
)


CANVAS_WIDTH = 1000
CANVAS_HEIGHT = 600
PADDING = 50
FRAME_INTERVAL_MS = 30
TIME_DELTA = 0.1
POSITION_COUNTER = 9
SOURCE_LENGTH = 10_000
VIEW_X_MIN = -5.0
VIEW_Y_LIMIT = max(
    30.0,
    max(
        abs(DEFLECTING_FIELD_ORIGIN.y),
        abs(DEFLECTING_FIELD_ORIGIN.y + DEFLECTING_FIELD_HEIGHT),
    )
    + abs(DEFLECTING_FIELD_FORCE_POTENTIAL) * DEFLECTING_FIELD_LENGTH
    + 10.0,
)
VIEW_Y_MIN = -VIEW_Y_LIMIT
VIEW_Y_MAX = VIEW_Y_LIMIT


def create_simulation(*, start_immediately: bool = False) -> CRT:
    """Create a CRT that emits one particle at each emission interval."""
    crt = CRT(
        source=[1] * SOURCE_LENGTH,
        time_delta=TIME_DELTA,
        position_counter=POSITION_COUNTER,
    )
    if start_immediately:
        crt.timestamp_spawner_count = 0
    return crt


def world_to_canvas(x: float, y: float, screen_x: float) -> tuple[float, float]:
    """Convert simulation coordinates to canvas coordinates."""
    view_x_max = screen_x + 5.0
    canvas_x = PADDING + (x - VIEW_X_MIN) / (view_x_max - VIEW_X_MIN) * (
        CANVAS_WIDTH - 2 * PADDING
    )
    canvas_y = PADDING + (VIEW_Y_MAX - y) / (VIEW_Y_MAX - VIEW_Y_MIN) * (
        CANVAS_HEIGHT - 2 * PADDING
    )
    return canvas_x, canvas_y


def draw_static_scene(canvas, crt: CRT) -> None:
    """Draw the gun, deflection field, and phosphor screen."""
    field_left, field_top = world_to_canvas(
        DEFLECTING_FIELD_ORIGIN.x,
        DEFLECTING_FIELD_ORIGIN.y + DEFLECTING_FIELD_HEIGHT,
        crt.screen_x,
    )
    field_right, field_bottom = world_to_canvas(
        DEFLECTING_FIELD_ORIGIN.x + DEFLECTING_FIELD_LENGTH,
        DEFLECTING_FIELD_ORIGIN.y,
        crt.screen_x,
    )
    canvas.create_rectangle(
        field_left,
        field_top,
        field_right,
        field_bottom,
        fill="#11294a",
        outline="#67b7ff",
        width=2,
        tags="static",
    )
    canvas.create_text(
        (field_left + field_right) / 2,
        field_top - 15,
        text=(
            "deflection field "
            f"({DEFLECTING_FIELD_LENGTH} x {DEFLECTING_FIELD_HEIGHT}, "
            f"sawtooth potential: +/-{DEFLECTING_FIELD_FORCE_POTENTIAL}, "
            f"cycle: {crt.position_counter} emissions)"
        ),
        fill="#9fd3ff",
        tags="static",
    )

    gun_x, gun_y = world_to_canvas(0, 0, crt.screen_x)
    canvas.create_oval(
        gun_x - 8,
        gun_y - 8,
        gun_x + 8,
        gun_y + 8,
        fill="#ffbd59",
        outline="",
        tags="static",
    )
    canvas.create_text(
        gun_x,
        gun_y + 22,
        text="electron gun",
        fill="#ffdc9e",
        tags="static",
    )

    screen_x, screen_top = world_to_canvas(crt.screen_x, VIEW_Y_MAX, crt.screen_x)
    _, screen_bottom = world_to_canvas(crt.screen_x, VIEW_Y_MIN, crt.screen_x)
    canvas.create_line(
        screen_x,
        screen_top,
        screen_x,
        screen_bottom,
        fill="#95ff8c",
        width=4,
        tags="static",
    )
    canvas.create_text(
        screen_x - 8,
        screen_top + 14,
        text="phosphor screen",
        anchor="ne",
        fill="#b8ffb2",
        tags="static",
    )


def draw_force_indicator(canvas, crt: CRT) -> None:
    """Draw the currently active signed deflection force inside the field."""
    force = DEFLECTING_FIELD_FORCE_DIRECTION * crt.potential
    centre_x = DEFLECTING_FIELD_ORIGIN.x + DEFLECTING_FIELD_LENGTH / 2
    centre_y = DEFLECTING_FIELD_ORIGIN.y + DEFLECTING_FIELD_HEIGHT / 2
    label_x, label_y = world_to_canvas(
        centre_x,
        DEFLECTING_FIELD_ORIGIN.y - 3,
        crt.screen_x,
    )

    if force.length == 0:
        canvas.create_text(
            label_x,
            label_y,
            text="current force: (0.0, 0.0)",
            fill="#d0d7de",
            tags="dynamic",
        )
        return

    arrow_length = min(DEFLECTING_FIELD_LENGTH, DEFLECTING_FIELD_HEIGHT) * 0.3
    end_x = centre_x + force.x / force.length * arrow_length
    end_y = centre_y + force.y / force.length * arrow_length
    start_canvas_x, start_canvas_y = world_to_canvas(centre_x, centre_y, crt.screen_x)
    end_canvas_x, end_canvas_y = world_to_canvas(end_x, end_y, crt.screen_x)
    colour = "#ff9d9d" if force.y < 0 else "#8fc7ff"
    canvas.create_line(
        start_canvas_x,
        start_canvas_y,
        end_canvas_x,
        end_canvas_y,
        arrow="last",
        arrowshape=(10, 12, 4),
        fill=colour,
        width=3,
        tags="dynamic",
    )
    canvas.create_text(
        label_x,
        label_y,
        text=f"current force: ({force.x:+.1f}, {force.y:+.1f})",
        fill=colour,
        tags="dynamic",
    )


def draw_particles(canvas, crt: CRT) -> None:
    """Redraw particles and the simulation status for the current frame."""
    canvas.delete("dynamic")
    draw_force_indicator(canvas, crt)
    for particle in crt.particles:
        x, y = world_to_canvas(particle.position.x, particle.position.y, crt.screen_x)
        radius = 4
        colour = "#95ff8c" if particle.velocity.length == 0 else "#ffffff"
        canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=colour,
            outline="",
            tags="dynamic",
        )

    canvas.create_text(
        PADDING,
        PADDING,
        anchor="nw",
        text=(
            f"step: {crt.time_delta_counter}    particles: {len(crt.particles)}"
            f"    potential: {crt.potential:+.1f}"
            "    (Esc to close)"
        ),
        fill="#e7edf7",
        tags="dynamic",
    )


def run_smoke_test() -> int:
    """Run a display-free check of the basic simulation path."""
    crt = create_simulation()
    steps = TIMESTAMP_SPAWNER_COUNTER + 1
    for _ in range(steps):
        crt.next_timestamp()

    if crt.time_delta_counter != steps:
        raise RuntimeError("Simulation did not advance by the expected number of steps.")
    if len(crt.particles) != 1:
        raise RuntimeError("Simulation did not spawn exactly one particle.")
    if crt.particles[0].position.x <= 0:
        raise RuntimeError("Spawned particle did not move forward.")

    print("CRT smoke test PASSED")
    return 0


def run_visualization() -> int:
    """Open the animated CRT view."""
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter is required to open the CRT visualization.")
        return 1

    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Unable to open the CRT visualization: {error}")
        return 1

    root.title("CRT simulation")
    root.resizable(False, False)
    canvas = tk.Canvas(
        root,
        width=CANVAS_WIDTH,
        height=CANVAS_HEIGHT,
        background="#06101f",
        highlightthickness=0,
    )
    canvas.pack()

    crt = create_simulation(start_immediately=True)
    draw_static_scene(canvas, crt)

    def advance_frame() -> None:
        crt.next_timestamp()
        draw_particles(canvas, crt)
        root.after(FRAME_INTERVAL_MS, advance_frame)

    root.bind("<Escape>", lambda _event: root.destroy())
    advance_frame()
    root.mainloop()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the CRT simulation visualizer.")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="run the display-free simulation check instead of opening the window",
    )
    arguments = parser.parse_args()
    return run_smoke_test() if arguments.smoke else run_visualization()


if __name__ == "__main__":
    raise SystemExit(main())
