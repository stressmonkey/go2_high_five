"""GO2 robot controller module.

This module provides a high-level interface for controlling the Unitree GO2
robot via ROS2 services and topics. It hides ROS2 service and publisher
details behind simple methods such as sit(), walk(), move() and stop().
"""

import time

from geometry_msgs.msg import Twist

from quadropted_msgs.srv import RobotBehaviorCommand

import rclpy
from rclpy.node import Node


class GO2Controller(Node):
    """High-level controller for GO2 robot.

    The controller encapsulates ROS2 communication details for behaviour
    commands and velocity commands.

    Attributes:
        _namespace: Robot namespace for topics/services
    """

    def __init__(self, namespace: str = 'robot1') -> None:
        """Initialize the GO2 controller.

        Args:
            namespace: Robot namespace for ROS2 topics/services.
        """
        super().__init__('go2_controller')

        self._namespace = namespace

        self._behavior_client = self.create_client(
            RobotBehaviorCommand,
            f'/{namespace}/robot_behavior_command',
        )

        self._cmd_vel_pub = self.create_publisher(
            Twist,
            f'/{namespace}/cmd_vel',
            10,
        )

        self._wait_for_service()

    def _wait_for_service(self, timeout_sec: float = 5.0) -> bool:
        """Wait for behavior service to become available.

        Args:
            timeout_sec: Maximum time to wait in seconds.

        Returns:
            True if service is available, False otherwise.
        """
        self.get_logger().info(
            f'Waiting for behavior service on /{self._namespace}...'
        )

        return self._behavior_client.wait_for_service(timeout_sec)

    def _call_behavior(self, command: str, timeout_sec: float = 5.0) -> bool:
        """Call the robot behavior service.

        This is a private method (starts with `_`) that encapsulates
        the complexity of making async ROS2 service calls.

        Args:
            command: Behavior command ('sit', 'walk', 'up').
            timeout_sec: Maximum time to wait for the service response.

        Returns:
            True if command was accepted, False otherwise.
        """
        if not self._behavior_client.service_is_ready():
            self.get_logger().warning(
                f'Service not ready, waiting {timeout_sec}s...'
            )

            if not self._wait_for_service(timeout_sec):
                self.get_logger().error('Service still not available')
                return False

        request = RobotBehaviorCommand.Request()
        request.command = command

        try:
            future = self._behavior_client.call_async(request)

            rclpy.spin_until_future_complete(
                self,
                future,
                timeout_sec=timeout_sec,
            )

            if future.done() and future.result() is not None:
                self.get_logger().info(f'Behavior "{command}" executed')
                return True

            self.get_logger().error(f'Behavior "{command}" timed out')
            return False

        except Exception as e:
            self.get_logger().error(f'Behavior "{command}" failed: {e}')
            return False

    def _call_behavior_async(self, command: str):
        """Call the robot behaviour service asynchronously.

        Args:
            command: Behavior command ('sit', 'walk', 'up').

        Returns:
            A future for the async service call, or None if unavailable.
        """
        if not self._behavior_client.service_is_ready():
            self.get_logger().error(
                f'Cannot call "{command}" because behavior service is '
                'not ready'
            )
            return None

        request = RobotBehaviorCommand.Request()
        request.command = command
        return self._behavior_client.call_async(request)

    def sit(self) -> bool:
        """Make the robot sit down.

        Returns:
            True if successful, False otherwise.
        """
        return self._call_behavior('sit')

    def stand(self) -> bool:
        """Make the robot stand up (locked position, no walking).

        Returns:
            True if successful, False otherwise.
        """
        return self._call_behavior('up')

    def walk(self) -> bool:
        """Enable walking mode (TROT).

        After calling this, use move() to control the robot.

        Returns:
            True if successful, False otherwise.
        """
        return self._call_behavior('walk')

    def sit_async(self):
        """Make the robot sit down asynchronously.

        Returns:
            A future for the async service call, or None if unavailable.
        """
        return self._call_behavior_async('sit')

    def stand_async(self):
        """Make the robot stand up asynchronously.

        Returns:
            A future for the async service call, or None if unavailable.
        """
        return self._call_behavior_async('up')

    def walk_async(self):
        """Enable walking mode asynchronously.

        Returns:
            A future for the async service call, or None if unavailable.
        """
        return self._call_behavior_async('walk')

    def freeze_async(self):
        """Freeze the simulator controller asynchronously.

        Returns:
            A future for the async service call, or None if unavailable.
        """
        return self._call_behavior_async('freeze')

    def unfreeze_async(self):
        """Unfreeze the simulator controller asynchronously.

        Returns:
            A future for the async service call, or None if unavailable.
        """
        return self._call_behavior_async('unfreeze')

    def move(self, linear_x: float = 0.0, angular_z: float = 0.0) -> None:
        """Send a velocity command to the robot.

        Robot must be in walk mode first.

        Args:
            linear_x: Forward/backward speed in m/s (positive = forward).
            angular_z: Rotation rate in rad/s (positive = left).
        """
        msg = Twist()

        msg.linear.x = linear_x
        msg.angular.z = angular_z

        self._cmd_vel_pub.publish(msg)

        self.get_logger().info(
            f'Moving: linear_x={linear_x}, angular_z={angular_z}'
        )

    def stop(self) -> None:
        """Bring the robot to a complete stop."""
        self.move(linear_x=0.0, angular_z=0.0)

        self.get_logger().info('Robot stopped')

    def high_five(self) -> None:
        """Prepare the robot for the high five action."""
        self.walk_async()

    def turn_left(
        self,
        duration: float = 1.0,
        angular_speed: float = 0.5,
    ) -> None:
        """Turn the robot left for a set duration.

        Args:
            duration: How long to turn for in seconds.
            angular_speed: Rotation speed in rad/s.
        """
        self.walk()
        self.move(linear_x=0.0, angular_z=angular_speed)
        time.sleep(duration)
        self.stop()

    def turn_right(
        self,
        duration: float = 1.0,
        angular_speed: float = 0.5,
    ) -> None:
        """Turn the robot right for a set duration.

        Args:
            duration: How long to turn for in seconds.
            angular_speed: Rotation speed in rad/s.
        """
        self.walk()
        self.move(linear_x=0.0, angular_z=-angular_speed)
        time.sleep(duration)
        self.stop()

    def move_forward(
        self,
        duration: float = 1.0,
        speed: float = 0.2,
    ) -> None:
        """Move the robot forward for a set duration.

        Args:
            duration: How long to move forward in seconds.
            speed: Forward speed in m/s.
        """
        self.walk()
        self.move(linear_x=speed, angular_z=0.0)
        time.sleep(duration)
        self.stop()
