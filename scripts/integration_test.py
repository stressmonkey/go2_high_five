#!/usr/bin/env python3
"""Integration tests for the GO2 high five action package."""

import time

from go2_high_five.action import HighFive
from go2_high_five.controller import GO2Controller

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node


class HighFiveIntegrationTest(Node):
    """Integration test for GO2Controller and HighFive action server."""

    def __init__(self) -> None:
        """Initialise the integration test mode."""
        super().__init__('high_five_integration_test')

        self._action_client = ActionClient(self, HighFive, 'high_five')
        self._controller = GO2Controller('robot1')
        self.feedback_phases = []

    def _feedback_callback(self, feedback_msg) -> None:
        """Store and log feedback from the high five cation server.

        Args:
            feedback_msg: Feedback message from the action client.
        """
        phase = feedback_msg.feedback.phase
        progress = feedback_msg.feedback.progress

        self.feedback_phases.append(phase)
        self.get_logger().info(f'Feedback: {phase} ({progress:.2f})')

    def test_controller_stand_sit(self) -> None:
        """Verify GO2Controller can send stand and sit commands."""
        self.get_logger().info('Testing GO2Controller stand/sit...')

        if not self._controller.stand():
            raise RuntimeError('Controller stand() failed')

        time.sleep(1.0)

        if not self._controller.sit():
            raise RuntimeError('Controller sit() failed')

        time.sleep(1.0)

        if not self._controller.stand():
            raise RuntimeError('Controller stand() recovery failed')

        time.sleep(1.0)

        self.get_logger().info('GO2Controller stand/sit test passed')

    def test_high_five_success(self) -> None:
        """Send a high five goal and verify feedback/result."""
        self.get_logger().info('Testing successful high five action...')

        self.feedback_phases = []

        if not self._action_client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('High five action server not available')

        goal = HighFive.Goal()
        goal.target_height = 2.5
        goal.hold_seconds = 2

        send_future = self._action_client.send_goal_async(
            goal,
            feedback_callback=self._feedback_callback
        )

        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle.accepted:
            raise RuntimeError('High five goal was rejected')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result().result

        expected_phases = {
            'raising',
            'extending',
            'ready',
            'retracting',
            'lowering',
            'complete',
        }

        missing_phases = expected_phases - set(self.feedback_phases)

        if missing_phases:
            raise RuntimeError(f'Missing feedback phases: {missing_phases}')

        if not result.success:
            raise RuntimeError(f'High five failed: {result.message}')

        self.get_logger().info('Successful high five test passed')

    def test_high_five_cancel(self) -> None:
        """Send a high five goal, cancel it, then verify recovery."""
        self.get_logger().info('Testing high five cancellation...')

        self.feedback_phases = []

        if not self._action_client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('High five action server not available')

        goal = HighFive.Goal()
        goal.target_height = 2.5
        goal.hold_seconds = 5

        send_future = self._action_client.send_goal_async(
            goal,
            feedback_callback=self._feedback_callback
        )

        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle.accepted:
            raise RuntimeError('High five cancel test goal was rejected')

        cancel_at = time.time() + 0.5

        while time.time() < cancel_at:
            rclpy.spin_once(self, timeout_sec=0.05)

        cancel_future = goal_handle.cancel_goal_async()
        rclpy.spin_until_future_complete(self, cancel_future)

        cancel_response = cancel_future.result()

        if len(cancel_response.goals_canceling) == 0:
            raise RuntimeError('Cancel request was not accepted')

        self.get_logger().info('Cancel request accepted')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        result = result_future.result().result

        if result.success:
            raise RuntimeError('Cancelled high five returned success=True')

        self.get_logger().info(
            'Cancelled high five returned failure as expected'
        )

        time.sleep(1.0)

        self.get_logger().info('Testing recovery after cancellation...')
        self.test_high_five_success()

        self.get_logger().info('Cancellation and recovery test passed')

    def run_all_tests(self) -> None:
        """Run the full integration test sequence."""
        self.test_controller_stand_sit()
        self.test_high_five_success()
        self.test_high_five_cancel()

        self.get_logger().info('All integration tests passed')


def main() -> None:
    """Start the integration test runner."""
    rclpy.init()

    test_node = HighFiveIntegrationTest()

    try:
        test_node.run_all_tests()
    finally:
        test_node._controller.destroy_node()
        test_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
