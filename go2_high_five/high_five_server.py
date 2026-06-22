#!/usr/bin/env python3
"""High five action server for the GO2 robot."""

import time

from go2_high_five.action import HighFive
from go2_high_five.controller import GO2Controller

import rclpy
from rclpy.action import ActionServer, CancelResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from sensor_msgs.msg import JointState

from std_msgs.msg import Float64MultiArray


class HighFiveServer(Node):
    """Execute a high five behaviour using a ROS2 action server.

    The server tracks the robot joint state, publishes joint position commands,
    sends feedback during each phase, and supports cancellation and recovery.
    """

    def __init__(self) -> None:
        """Initialize the high five action server."""
        super().__init__('high_five_server')
        self.declare_parameter(
            'namespace',
            'robot1',
        )
        self.declare_parameter(
            'joint_states_topic',
            '/robot1/joint_states',
        )
        self.declare_parameter(
            'joint_command_topic',
            '/robot1/joint_group_controller/commands'
        )

        self.declare_parameter('high_five.raise_duration', 0.6)
        self.declare_parameter('high_five.extend_duration', 0.6)
        self.declare_parameter('high_five.retract_duration', 0.6)
        self.declare_parameter('high_five.lower_duration', 0.6)

        namespace = self.get_parameter('namespace').value
        joint_states_topic = self.get_parameter('joint_states_topic').value
        joint_command_topic = self.get_parameter('joint_command_topic').value

        self._controller = GO2Controller(namespace)
        self._current_joints = {}

        self._joint_state_sub = self.create_subscription(
            JointState,
            joint_states_topic,
            self._joint_state_callback,
            10,
        )

        self._joint_cmd_pub = self.create_publisher(
            Float64MultiArray,
            joint_command_topic,
            10,
        )

        self._action_server = ActionServer(
            self,
            HighFive,
            'high_five',
            self._execute_callback,
            cancel_callback=self._cancel_callback,
        )

        self.get_logger().info('High five action server started')

    def _joint_state_callback(self, msg: JointState) -> None:
        """Store latest joint states by joint name.

        Args:
            msg: JointState message containing current joint positions
        """
        self._current_joints = dict(zip(msg.name, msg.position))

    def _publish_joint_positions(
        self,
        positions: list[float],
    ) -> None:
        """Publish joint positions to the joint controller.

        Args:
            positions: Joint position values in controller order.
        """
        msg = Float64MultiArray()
        msg.data = positions
        self._joint_cmd_pub.publish(msg)

    def _build_command_pose(self) -> list[float]:
        """Build command array in joint controller order."""
        return [
            self._current_joints['rf_hip_joint'],
            self._current_joints['rf_upper_leg_joint'],
            self._current_joints['rf_lower_leg_joint'],
            self._current_joints['lf_hip_joint'],
            self._current_joints['lf_upper_leg_joint'],
            self._current_joints['lf_lower_leg_joint'],
            self._current_joints['rh_hip_joint'],
            self._current_joints['rh_upper_leg_joint'],
            self._current_joints['rh_lower_leg_joint'],
            self._current_joints['lh_hip_joint'],
            self._current_joints['lh_upper_leg_joint'],
            self._current_joints['lh_lower_leg_joint'],
        ]

    def _check_cancelled(
        self,
        goal_handle,
        recovery_pose: list[float] | None = None
    ) -> bool:
        """Check whether the current goal has been cancelled.

        Args:
            goal_handle: Action goal handle being executed
            recovery_pose: Joint positions used to restore a safe pose.

        Returns:
            True if the goal was cancelled, False otherwise.
        """
        if goal_handle.is_cancel_requested:
            self.get_logger().info('High five cancelled')

            if recovery_pose is not None:
                self._publish_joint_positions(recovery_pose)

            goal_handle.canceled()
            return True

        return False

    def _cancel_callback(self, goal_handle) -> CancelResponse:
        """Accept cancellation requests for the high five action."""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    @property
    def is_ready(self) -> bool:
        """Check if the server is ready to execute a high five.

        Returns:
            True if the behaviour service is available and joint states
            have been received.
        """
        service_ready = self._controller._behavior_client.service_is_ready()
        joints_received = len(self._current_joints) > 0
        return service_ready and joints_received

    def _execute_callback(self, goal_handle) -> HighFive.Result:
        """Execute the high five behavior."""
        raise_duration = self.get_parameter(
            'high_five.raise_duration'
        ).value
        extend_duration = self.get_parameter(
            'high_five.extend_duration'
        ).value
        retract_duration = self.get_parameter(
            'high_five.retract_duration'
        ).value
        lower_duration = self.get_parameter(
            'high_five.lower_duration'
        ).value
        step_time = 0.01

        target_height = goal_handle.request.target_height
        hold_seconds = goal_handle.request.hold_seconds

        self.get_logger().info(
            f'Executing high five: height={target_height}, hold={hold_seconds}'
        )

        result = HighFive.Result()
        feedback_msg = HighFive.Feedback()

        if not self.is_ready:
            result.success = False
            result.message = 'High five server not ready'
            goal_handle.abort()
            return result

        try:
            self._controller.high_five()
            time.sleep(0.2)

            self._controller.freeze_async()
            time.sleep(0.3)

            start_pose = self._build_command_pose()
            high_five_pose = start_pose.copy()

            # Front-right command indexes:
            # 0 = FR hip
            # 1 = FR upper
            # 2 = FR lower
            upper_leg_offset = target_height
            lower_leg_offset = target_height * 0.2

            lift_pose = start_pose.copy()
            lift_pose[1] = start_pose[1] - upper_leg_offset
            lift_pose[2] = start_pose[2]

            high_five_pose = lift_pose.copy()
            high_five_pose[2] = start_pose[2] + lower_leg_offset

            feedback_msg.phase = 'raising'
            feedback_msg.progress = 0.2
            goal_handle.publish_feedback(feedback_msg)

            self._publish_joint_positions(lift_pose)

            for _ in range(int(raise_duration / step_time)):
                if self._check_cancelled(goal_handle, start_pose):
                    result.success = False
                    result.message = 'High five cancelled'
                    return result

                time.sleep(step_time)

            feedback_msg.phase = 'extending'
            feedback_msg.progress = 0.4
            goal_handle.publish_feedback(feedback_msg)

            self._publish_joint_positions(high_five_pose)

            for _ in range(int(extend_duration / step_time)):
                if self._check_cancelled(goal_handle, start_pose):
                    result.success = False
                    result.message = 'High five cancelled'
                    return result

                time.sleep(step_time)

            feedback_msg.phase = 'ready'
            feedback_msg.progress = 0.5
            goal_handle.publish_feedback(feedback_msg)

            end_time = time.time() + hold_seconds

            while time.time() < end_time:
                if self._check_cancelled(goal_handle, start_pose):
                    result.success = False
                    result.message = 'High five cancelled'
                    return result

                self._publish_joint_positions(high_five_pose)
                time.sleep(step_time)

            feedback_msg.phase = 'retracting'
            feedback_msg.progress = 0.7
            goal_handle.publish_feedback(feedback_msg)

            self._publish_joint_positions(lift_pose)

            for _ in range(int(retract_duration / step_time)):
                if self._check_cancelled(goal_handle, start_pose):
                    result.success = False
                    result.message = 'High five cancelled'
                    return result

                time.sleep(step_time)

            feedback_msg.phase = 'lowering'
            feedback_msg.progress = 0.9
            goal_handle.publish_feedback(feedback_msg)

            self._publish_joint_positions(start_pose)

            for _ in range(int(lower_duration / step_time)):
                if self._check_cancelled(goal_handle, start_pose):
                    result.success = False
                    result.message = 'High five cancelled'
                    return result

                time.sleep(step_time)

            feedback_msg.phase = 'complete'
            feedback_msg.progress = 1.0
            goal_handle.publish_feedback(feedback_msg)

            result.success = True
            result.message = 'High five complete!'
            goal_handle.succeed()
            return result

        finally:
            self._controller.unfreeze_async()


def main(args=None) -> None:
    """Start the high five action server.

    Args:
        args: Optional ROS2 command-line arguments.
    """
    rclpy.init(args=args)
    server = HighFiveServer()

    executor = MultiThreadedExecutor()
    executor.add_node(server)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        server._controller.destroy_node()
        server.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
