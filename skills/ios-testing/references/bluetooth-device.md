# Bluetooth Device

The Simulator has no Bluetooth. Prove the protocol with small scripts on the Mac before you write app code.

## Before the first connection

1. Read the vendor protocol docs, and the matching firmware source if it is available.
2. Find each action that can stop a recording or delete data. A connection or a completed download can do this.
3. Check that the device is idle.
4. Stop if you cannot establish that the connection is safe.

## Order of work

1. **Identify:** read the model, firmware, battery, storage, and clock. Write nothing.
2. **Check the sources again** for the exact installed version. Stop if you cannot establish that a command is safe.
3. **Read the state again** just before each download.
4. **Prove a download** with a few seconds of disposable test data. Get approval first if the download can delete the source.
5. **Change one thing at a time,** for example the clock. Read it back.
6. **Update the firmware last.**
7. **Save test data** without private content, so that a fake device can replay it in automatic tests.

## Script rules

- Each script does one thing, has a list of permitted commands, and refuses all others.
- It refuses a model or firmware version that it does not know.
- It runs without questions, and saves a JSON result.
- Test it with a fake device before the first real run.

## Known traps

- **One connection:** many devices accept only one. Do not run two scripts at once, and close the vendor app.
- **A scan can miss the device.** Try several times before you report "not found".
- **A read can delete data.** Some firmware removes a file when its download completes.
- **A clock that is not set** can cause wrong times or lost recordings. Check it after each restart and update.
- **The first battery value can be a default.** Wait for a second value before a decision.
- **Connection can change behavior:** a device can stop its own recording while it is connected.
- **No pairing can mean no privacy.** Use an authorized second computer and disposable test data to check if the device requires authorization. Report the result early.

## Firmware update

1. Use only official files. Check the hardware, the present version, the hash, and the required version steps.
2. Show the person the full sequence, the data loss, what can break the device, and if there is a way back.
3. Get explicit approval for the sequence, and for each test that records the room.
4. Keep the device on its charger, near the Mac, with the Mac awake.
5. Read the device state just before each permanent step.
6. If the state differs from the approved sequence, stop and get new approval.
7. After each step, check the version, the clock, and a short recording. Stop at the first problem.

Write each trap and its app rule in the project design docs, so that the app handles it for real users.
