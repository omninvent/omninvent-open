# Template: SO-ARM101 companion kit

A kit of add-ons for a desktop robot arm. Omninvent takes a proven open design and re-engineers what sits around it into your own setup. The arm itself stays exactly as it is. The kit adds mounts, fingers, a base and a build-and-calibrate guide.

Built on [SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) (Apache-2.0), pinned at commit 141aea7 (2026-11-20).

## You can change

Camera mounts (wrist and overhead), gripper fingers, the base and how it clamps to a desk, colours.

## Kept fixed for reliability

The whole arm: every printed part and link length, the six STS3215 bus servos, the servo adapter board, and the LeRobot driver and calibration flow.

## Change with care

Moving to 12 V servos. The power supply has to change with them.

## Out of scope

Changing link lengths, adding or removing joints, other servos.

## Status

This is a template definition. No finished device has been built from it. It covers the add-ons only, because the arm has no microcontroller firmware or pin map of its own to define. The folder contains no firmware or CAD files.

The same definition, for programs, is in [`template.json`](template.json).
