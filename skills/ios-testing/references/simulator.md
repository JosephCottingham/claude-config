# Simulator

## Tools

Use `mobilebuildmcp`. The project needs the `simulator` and `ui-automation` workflows in `.mobilebuildmcp/config.yaml`.

1. Select the Simulator by its identifier.
2. Build and run the requested revision. Reuse an installed build only if you can verify its revision.
3. Read the screen with `snapshot_ui`.
4. Tap an element from the latest snapshot, not a fixed position.
5. Check the expected result after each action.
6. Take a new snapshot after each screen change.
7. Take a screenshot as evidence, not as the main way to find elements.

If the MCP server is not loaded, list the same tools with `npx -y mobilebuildmcp@2.7.1 tools`. Read the `--help` output of a command before you use it.

## Known traps

- **Web sign-in sheet:** the page can be on the screen, but not in the UI tree. Take a screenshot and convert its pixels to screen points. Tap with `axe tap --udid "$UDID" -x "$X" -y "$Y"`. Check that the field has the focus. Type with `axe type --udid "$UDID" --stdin`. Check the result.
- **"Searching for the server":** a React Native or Expo development build needs Metro. Start Metro, or use a Release build.
- **A red error screen after a code change:** the installed native build can be older than the JavaScript. Build the native app again.
- **No `ios/` folder in a new worktree (Expo):** install the packages, then run `npx expo prebuild --platform ios`.
- **`simulatorId is required` on the first call:** call `list_sims`, wait some seconds, and try again.
- **Port conflicts:** two agents cannot use the same Metro, API, or emulator port. Check the ports first, and never stop a process that you did not start.
- **Layout jumps:** a tap can miss when the layout moves. Wait for the element, then read its position again.
- **Shared Simulator:** a person or another agent can use the same one. Use a second Simulator for parallel work.
- **Mac sleep:** sleep stops the agent and its connections. Ask the person to keep the Mac awake for long runs.

## Coverage for a screen change

Check the default and the largest text size, light and dark mode, and one small iPhone. Check the empty, loading, offline, and error states.
