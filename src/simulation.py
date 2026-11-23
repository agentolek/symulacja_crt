from dataclasses import dataclass
import numpy as np

Vector3 = np.ndarray


@dataclass
class PointCharge:
    mass: float
    charge: float
    position: Vector3


class DeflectingPlate:
    """
    literally a brick in 3d space with potential, just like me :)
    """
    potential: float
    center: Vector3
    normal: Vector3  # unit vector, points towards field. Parallel to one of the sides.
    dimensions: Vector3  # length, width, height (x, y, z)

    def get_normal_plane(self) -> tuple[Vector3]:
        """
        Returns the four corners of the Plate which determine where it
        generates its electric field in space.
        """
        pass


def calc_lorentz_force(charge: PointCharge) -> Vector3:
    pass


def model_field_ideal(
    charge: PointCharge, plate_pair: tuple[DeflectingPlate, DeflectingPlate]
) -> Vector3:
    # check if pair of plates has opposite normals, if not error
    if plate_pair[0].normal != -1 * plate_pair[1].normal:
        raise ArithmeticError(
            "Non-parallel plates cannot be used for model field calculation!"
        )
    # calc where field applies

    # calc force applied to charge


def calc_magnetic_field():
    pass


def calc_initial_speed():
    pass
