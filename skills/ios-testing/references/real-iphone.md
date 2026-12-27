# Real iPhone

## Before each install, launch, or stop

1. Check that the app has no active recording, upload, or other unfinished work. List the files of its containers with `devicectl device info files`, because this needs no tap.
2. Stop if you cannot verify this. Ask the owner before you continue.

## Before the install

1. Run `xcrun devicectl list devices`. The phone must be connected and trusted, with Developer Mode on. It must be unlocked for a launch and for taps.
2. Get the approval of the owner for the install.
3. Back up the user data, as the next section describes.
4. Choose the build. A React Native or Expo development build needs Metro on the Mac. A Release build does not.
5. Check the server address of the build.

## Back up the user data

1. Identify the app container and each app group that stores user data.
2. List the files of each container with `xcrun devicectl device info files`.
3. Copy each container to its own empty folder on the Mac.
4. Compare the relative paths and the file sizes with the list from the phone.
5. Stop if you cannot verify all user data.

```sh
xcrun devicectl device copy from \
  --device "$DEVICE" \
  --domain-type appDataContainer \
  --domain-identifier "$BUNDLE_ID" \
  --source . \
  --destination "$BACKUP"
```

For an app group, use `--domain-type appGroupDataContainer` with the group identifier.

## Install

1. Build and sign with the team of the project.
2. Install over the present app. Never uninstall it first.
3. Launch the app.
4. Observe it for 30 seconds.
5. Check for a crash.
6. Compare the user data with the backup.

`mobilebuildmcp` can build, install, launch, stop, and test on a device when the project enables the `device` workflow.

## Known traps

- **`errSecInternalComponent` during signing:** check the signing identity first. A frequent cause is that macOS does not let a background shell use the key. A person can then run one build in Terminal and decide on the key prompt. **Always Allow** is permanent, so explain that first.
- **The launch is refused:** read the exact error. A locked phone is a frequent cause. The install can still be complete, so check the installed version before you install again.
- **The device is "unavailable":** check the lock state, the cable, the trust, Developer Mode, and if the Mac slept.
- **A launch can end the app first:** `launch_app_device` stops a running app, and with it a recording. `mobile_launch_app` keeps the process.
- **`mobile_launch_app` reports a timeout:** the app can still have started. Check the process before you try again.
- **Two device identifiers:** `list_devices` can show the CoreDevice identifier as "UDID". `mobile-mcp` needs the hardware UDID.
- **`build_device` refuses a `deviceId` argument:** set it with `session_set_defaults`, without `persist`. Do not commit it.
- **`localhost` in the app:** it is the phone, not the Mac. Use an address that the phone can reach.
- **The Mac address changed:** a development build can keep an old Metro address.
- **Developer Mode is missing in Settings:** it appears after the phone connects to Xcode.

## Control the screen

`mobilebuildmcp` cannot tap or take screenshots on a real iPhone. Use `mobile-mcp`. Its server entry sets `MOBILEMCP_DISABLE_TELEMETRY=1`. Without this variable, the server sends usage data.

The tool needs a helper app on the phone, "Device Kit" (`com.mobilenext.devicekit-iosUITests.xctrunner`). It needs no `sudo` and no separate tunnel. Get approval before you install it.

### Set up one time

1. Connect the phone with a cable.
2. Turn on Developer Mode.
3. Get a wildcard development profile that includes the phone. To make one, build an empty iOS app with no capabilities for the phone, with automatic signing. Do not install that app.
4. Find the profile named `iOS Team Provisioning Profile: *` in `~/Library/Developer/Xcode/UserData/Provisioning Profiles/`.
5. Install the helper:

   ```sh
   export MOBILEMCP_DISABLE_TELEMETRY=1
   npx -y -p @mobilenext/mobile-mcp@1.0.24 mobilecli devices
   npx -y -p @mobilenext/mobile-mcp@1.0.24 mobilecli agent install \
     --device "$UDID" --provisioning-profile "$PROFILE"
   ```

6. Ask the person to unlock the phone and stay near it.
7. Call `mobile_list_available_devices` and select the hardware UDID. Then call `mobile_get_foreground_app` with this `device`.
8. The person enters the passcode when iOS shows "Enable UI Automation" for XCTest. Never ask for the passcode.

### Use

1. Call `mobile_list_available_devices`. Pass the hardware UDID as `device` to each call.
2. Call `mobile_get_foreground_app`. Stop if the app is not in front.
3. Call `mobile_list_elements_on_screen`. Find the element by its `id` or label.
4. Tap its `ref` with `mobile_click_on_screen_at_coordinates`.
5. List the elements again and check the result. A `ref` is valid only until the screen changes.
6. Use `mobile_take_screenshot` for evidence. It can show private data, also from the lock screen.

### Limits

- `timed out waiting for DeviceKit agent to be ready` usually means that the passcode sheet waits or the phone is locked.
- Never call the `mobile-mcp` tools that install or uninstall an app, or clear its data, on a phone with user data.
- Do not use the cloud device tools without approval. They cost money.

### Remove

1. Get approval to remove Device Kit.
2. Check the hardware UDID and the bundle ID of the helper.
3. Remove only the helper:

   ```sh
   npx -y -p @mobilenext/mobile-mcp@1.0.24 mobilecli agent uninstall --device "$UDID"
   ```

4. Stop the daemon with `npx -y -p @mobilenext/mobile-mcp@1.0.24 mobilecli daemon stop` only if no other session uses it.
5. Keep `~/.mobilecli`, because other sessions share it.

## Give a person the manual test

Give numbered steps with the expected result of each one. Ask for the step number and the exact error text, never for a password.
