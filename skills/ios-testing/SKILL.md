---
name: ios-testing
description: >-
  Test an iOS app on the Simulator or on a real iPhone, install a build on an iPhone without data loss,
  and test Bluetooth hardware that works with the app. Use to run, tap through, or screenshot an iOS app,
  to install or launch a build on a connected iPhone, to fix a signing or launch failure, or to read, set up,
  or update a Bluetooth device. Not for web pages or Electron apps, which use chrome-devtools-mcp.
---

# iOS Testing

Prove app behavior on the cheapest target that can show it. Protect the data on real devices.

## 1. Choose the guide

Read only the guide that the task needs.

| Task | Guide |
|---|---|
| Run, tap, type, or take a screenshot in the Simulator | [references/simulator.md](references/simulator.md) |
| Install, launch, or test on a real iPhone | [references/real-iphone.md](references/real-iphone.md) |
| Connect to, read, or update a Bluetooth device | [references/bluetooth-device.md](references/bluetooth-device.md) |

## 2. Choose the target

| Behavior | Target |
|---|---|
| Layout, text size, dark mode, navigation, app logic | Simulator |
| Background audio, a locked phone, calls, the real microphone | Real iPhone |
| Bluetooth, the Action button, Siri, file protection | Real iPhone |
| The protocol of a Bluetooth device | A script on the Mac first, then a real iPhone |

A Simulator pass does not prove a behavior in the last three rows. Report it as `not run`, with the reason.

## 3. Rules for every target

1. Read the project instructions first.
2. If you use MobileBuildMCP, read `.mobilebuildmcp/config.yaml` for the scheme, the bundle ID, and the workflows. A session loads its MCP list at the start, so restart it after a config change. Use the command line if the server is not available.
3. Never uninstall an app from a real device, and never erase a device or Simulator, without explicit approval. An uninstall deletes the app data.
4. Ask before a recording of the room, a download of private audio, or a change that cannot be undone.
5. Approval covers the state that the person saw. Read the state again just before the action, and ask again if it changed.
6. Keep screenshots, recordings, and device logs in a folder that git ignores.
7. Wait for long commands in the foreground. A background job does not wake an agent.
8. Leave Docker, Metro, and the Simulator as you found them, and list what still runs.

## 4. Report

Give one row for each check: the target, the tested revision, the result (`pass`, `fail`, or `not run`), and the evidence. State what only a person or a real device can still prove.
