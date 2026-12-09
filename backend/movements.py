
"""Movement presets for FRIDA."""

from controller import ServoController


# Servo channel for FRIDA's right arm
RIGHT_ARM = 2

# Angles used during the wave gesture
WAVE_LOW = 85
WAVE_HIGH = 105


def wave(controller: ServoController, cycles: int = 3) -> bool:
    """Wave FRIDA's right arm, then return it to its starting position."""

    if not isinstance(cycles, int) or cycles < 1:
        raise ValueError("cycles must be a positive integer")

    # Remember the arm's starting commanded position
    start_angle = controller.current_angles[RIGHT_ARM]

    for _ in range(cycles):
        for target in (WAVE_HIGH, WAVE_LOW):
            if not controller.move_smooth(RIGHT_ARM, target):
                return False

            if not controller.wait(0.25):
                return False

    # Return the arm to its original position
    if not controller.move_smooth(RIGHT_ARM, start_angle):
        return False

    return controller.wait(1.0)




def point(controller: ServoController) -> bool:
    """Move FRIDA's right arm into a pointing pose, then return."""

    start_angle = controller.current_angles[RIGHT_ARM]

    # Move into the pointing pose
    if not controller.move_smooth(RIGHT_ARM, 110):
        return False

    # Hold the pose briefly
    if not controller.wait(1.0):
        return False

    # Return to the starting position
    if not controller.move_smooth(RIGHT_ARM, start_angle):
        return False

    return controller.wait(0.5)


