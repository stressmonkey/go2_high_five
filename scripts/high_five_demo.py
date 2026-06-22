#!/usr/bin/env python3
"""Demo script for GO2Controller.

Demonstrates basic robot control using the GO2Controller class.
"""
import time

from go2_high_five.controller import GO2Controller

import rclpy


def main():
    """Run the GO2 controller demo."""
    rclpy.init()
    controller = None

    try:
        controller = GO2Controller('robot1')

        print('Controller initialized!')

        print('\n--- Standing up ---')
        controller.stand()
        time.sleep(2)

        print('\n--- Sitting down ---')
        controller.sit()
        time.sleep(2)

        print('\n--- Enabling walk mode ---')
        controller.walk()
        time.sleep(1)

        print('\n--- Moving forward ---')
        controller.move(linear_x=0.2)
        time.sleep(2)

        print('\n--- Stopping ---')
        controller.stop()
        time.sleep(1)

        print('\n--- Sitting down ---')
        controller.sit()

        print('nDemo complete!')

    except KeyboardInterrupt:
        print('\nDemo interrupted')

    finally:
        if controller is not None:
            controller.destroy_node()

        rclpy.shutdown()


if __name__ == '__main__':
    main()
