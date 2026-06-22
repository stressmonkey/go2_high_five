#!/usr/bin/env python3
"""Action client for sending high five goals to the GO2 robot."""

from go2_high_five.action import HighFive

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node


class HighFiveClient(Node):
    """Send high five goals to the HighFive action server."""

    def __init__(self) -> None:
        """Initialise the high five action client."""
        super().__init__('high_five_client')
        self._action_client = ActionClient(self, HighFive, 'high_five')

    def send_goal(
        self,
        target_height: float,
        hold_seconds: int = 2,
    ) -> None:
        """Send a high five goal to the action server.

        Args:
            target_height: Target height used for the high five motion
            hold_seconds: How long to hold the high five pose.
        """
        goal_msg = HighFive.Goal()
        goal_msg.target_height = target_height
        goal_msg.hold_seconds = hold_seconds

        self._action_client.wait_for_server()

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self._feedback_callback,
        )
        self._send_goal_future.add_done_callback(
            self._goal_response_callback)

    def _feedback_callback(self, feedback) -> None:
        """Log feedback received from the action server.

        Args:
            feedback: Feedback message from the high five action server.
        """
        phase = feedback.feedback.phase
        progress = feedback.feedback.progress
        self.get_logger().info(f'Feedback: {phase} ({progress:.0%})')

    def _goal_response_callback(self, future) -> None:
        """Handle the server response to the submitted goal.

        Args:
            future: Future containing the goal response.
        """
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return

        self._result_future = goal_handle.get_result_async()
        self._result_future.add_done_callback(self._result_callback)

    def _result_callback(self, future) -> None:
        """Handle the final result from the action server.

        Args:
            future: Future containing the action result.
        """
        result = future.result().result
        self.get_logger().info(f'Result: {result.message}')
        rclpy.shutdown()


def main(args=None) -> None:
    """Start the high five action client.

    Args:
        args: Optional ROS2 command-line arguments.
    """
    rclpy.init(args=args)
    client = HighFiveClient()
    client.send_goal(target_height=2.5, hold_seconds=2)
    rclpy.spin(client)


if __name__ == '__main__':
    main()
