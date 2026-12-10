# Template: Walking mini quadruped

[中文](README.zh-CN.md)

A small four-legged robot with eight servos and a tiny screen for a face. Omninvent takes a proven open design and re-engineers it into your own device. The legs, the frame and the gait stay as they are. The head, the colours and the expressions are yours.

Built on [Sesame Robot](https://github.com/dorianborian/sesame-robot) (Apache-2.0), pinned at commit dcd1b8e (2026-12-08).

## You can change

The top cover (ears, head shape), magnetic hats, colours and faces. You can also add new moves next to the existing ones.

## Kept fixed for reliability

The eight leg parts, the inner frame and the bottom cover. MG90S 180° servos. Ten pins. Every walking motion. Only the hand-wired version (Lolin S2 Mini) is covered.

## Change with care

The battery, the buck converter, another brand of MG90S, extra sensors.

Weight is the main limit. Keep the whole robot at or under 350 g and anything added on top at or under 60 g. Both figures are estimated from the servos' rated torque and have not been tried.

## Out of scope

Changing leg length or joint positions, other servo types, scaling the body, the optional custom circuit board.

## Status

This is a template definition. No finished device has been built from it. The folder holds the definition only and contains no firmware or CAD files.

The same definition, for programs, is in [`template.json`](template.json).
