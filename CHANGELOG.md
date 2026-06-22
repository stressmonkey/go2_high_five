# Changelog

All notable changes to this project are documented here.

## [1.0.0] - YYYY-MM-DD

### Added
- `GO2Controller` class: sit, stand, walk, move, stop
- `HighFive.action` — custom ROS2 action definition
- `HighFiveServer` — action server with Goal/Feedback/Result
- `HighFiveClient` — action client demo
- Action cancellation handling with safe robot recovery
- ROS2 parameter support via `config/go2_params.yaml`
- Launch file with topic remap support for sim-to-real
- Integration tests verifying full action sequence
- Unit tests with mocked ROS2 interfaces

### Technical Details
- Built on ROS2 Jazzy, Ubuntu 24.04 (WSL2)
- Tested with Gazebo Harmonic simulation
- Compatible with prgrobots/go2_ros2_sim_py