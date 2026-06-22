# go2_high_five Package

A ROS2 Python package for the Unitree GO2 quadruped robot, providing:

- A high-level `GO2Controller` class (wraps ROS2 services/topics)
- A `HighFiveServer` ROS2 action server for a custom high five behavior

## Overview

This package demonstrates:

- Object-oriented programming (encapsulation, methods, docstrings)
- ROS2 Actions (Goal/Feedback/Result for long-running behaviors)
- Integration with `go2_ros2_sim_py` simulation component
- Sim-to-real portability via topic remapping

## Installation

### Prerequisites

- ROS2 Jazzy (Ubuntu 24.04 in WSL2)
- Gazebo simulation (installed via `~/go_sim/go2_sim_setup.sh`)
- `quadropted_msgs` (included in `go2_ros2_sim_py`)

### Build

```bash
cd ~/go_sim/src
git clone https://github.com/stressmonkey/go2_high_five/ go2_high_five
cd ~/go_sim
colcon build --packages-select go2_high_five
source install/setup.bash
```

## Package Structure

```text
go2_high_five/
├── action/
│   └── HighFive.action
├── config/
│   └── go2_params.yaml
├── go2_high_five/
│   ├── __init__.py
│   ├── controller.py
│   └── high_five_server.py
├── launch/
│   └── high_five.launch.py
├── scripts/
│   ├── __init__.py
│   ├── high_five_client.py
│   ├── high_five_demo.py
│   └── integration_test.py
├── package.xml
├── CMakeLists.txt
├── setup.py
└── README.md
```

## GO2Controller

The `GO2Controller` class provides a simplified interface for controlling
the robot. It encapsulates ROS2 publishers and service clients behind a
simple object-oriented API.

Available methods:

- `sit()`
- `stand()`
- `walk()`
- `move()`
- `stop()`
- `turn_left()`
- `turn_right()`
- `move_forward()`

## High Five Action

The package defines a custom ROS2 Action called `HighFive`.

### Goal

| Field | Type | Description |
|---------|---------|---------|
| target_height | float32 | Height of the high five motion |
| hold_seconds | int32 | Time to hold the pose |

### Feedback

| Field | Type | Description |
|---------|---------|---------|
| phase | string | Current action phase |
| progress | float32 | Completion percentage |

### Result

| Field | Type | Description |
|---------|---------|---------|
| success | bool | Whether the action completed successfully |
| message | string | Result message |

## High Five Workflow

The high five behaviour executes the following sequence:

1. Place the robot into a stable standing mode.
2. Read current joint positions from `/robot1/joint_states`.
3. Save the current pose.
4. Raise the front-right leg.
5. Extend the lower leg into a high five pose.
6. Hold the pose for the requested duration.
7. Retract the leg.
8. Return the robot to its starting pose.
9. Report success through the action result.

## Running the System

### Start Simulation

```bash
source ~/go_sim/go2_sim.env
ros2 launch gazebo_sim launch.py
```

### Start High Five Action Server

```bash
ros2 run go2_high_five high_five_server
```

### Run Action Client

```bash
ros2 run go2_high_five high_five_client
```

## Configuration

Behavior parameters via config/go2_params.yaml:
```yaml
high_five_server:
    ros__parameters:
        namespace: "robot1"
        joint_states_topic: "/robot1/joint_states"
        joint_command_topic: "/robot1/joint_group_controller/commands"
        
        high_five.default_target_height: 2.5
        high_five.default_hold_seconds: 2
        high_five.raise_duration: 0.6
        high_five.extend_duration: 0.6
        high_five.lower_duration: 0.6
        high_five.retract_duration: 0.6
```

## Sim-to-Real Support

The package supports sim-to-real portability through ROS2 topic remapping.

The HighFiveServer uses a consistent internal ROS2 interface. Launch-time
remapping allows simulator topics to be redirected to equivalent real robot
topics without modifying the source code.

## Testing

### Integration Tests

```bash
python3 scripts/integration_test.py
```

### Package Tests

```bash
colcon test --packages-select go2_high_five
colcon test-result --verbose
```

## Dependencies

The package depends on:

- 'rclpy' — ROS2 Python client library
- 'geometry_msgs' — Twist for velocity commands
- 'sensor_msgs' — JointState messages
- 'quadropted_msgs' — Custom GO2 service definitions
- 'go2_ros2_sim_py' — Simulation runtime

## Author

Jamie Hathaway

## License

This project is licensed under the MIT License. See the LICENSE file for details.