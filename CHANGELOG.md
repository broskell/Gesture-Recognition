# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-06-26

### Added
- Complete offline hand gesture recognition pipeline.
- Dark-themed Tkinter GUI interface with Start, Stop, Pause, Resume, and Dataset Recording buttons.
- Rule-based gesture classifier driven by `models/gestures.yaml`.
- Normalized landmark coordinates and finger angles for robust rotation and scale invariance.
- Explain Mode ('E' key/button) which prints rule breakdown in terminal.
- Debug Mode showing frametime, CPU, Memory usage, and joint angles.
- Fully-documented custom architecture manuals.
- Core math unit test coverage.
