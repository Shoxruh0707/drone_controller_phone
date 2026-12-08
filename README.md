# Wi-Fi Drone Controller · SOC3050 Track B

An Android phone controls the simulated STM32 drone over Wi-Fi. Wokwi runs the firmware and the flight model. The PC station displays telemetry in a chase camera or top-down map. The firmware lands if it stops receiving valid stick updates for one second of simulated time.

## Run the demo on Windows

You need VS Code with the Wokwi extension set up, `uv` for the station, and an Android phone on the same Wi-Fi network as the laptop. The firmware and Android APK are included, so you can run the demo without rebuilding them or connecting a physical controller.

### 1. Start Wokwi

Open the project folder in VS Code. Press **Ctrl+Shift+P**, run **Wokwi: Select Config File**, and choose [the Lesson 14 configuration](projects2026_arm/14_Drone_Missions/wokwi.toml). Open the Command Palette again and run **Wokwi: Start Simulator**. Keep Wokwi running. It loads the included firmware and opens TCP port `4000`.

### 2. Open the station

In a PowerShell terminal at the project root (the folder containing this README), run:

```powershell
uv run tools/station/station.py --view mission3d
```

The station connects to Wokwi automatically and opens the 3D chase view with buildings and streets. The buildings are visual landmarks. Use `--view mission` for the top-down map.

If you don't have `uv`, you can use Python 3.12 or newer with Tk installed:

```powershell
python -m pip install -r requirements.txt
python tools/station/station.py --view mission3d
```

### 3. Connect your phone

1. Copy [soc3050-drone.apk](deliverables/soc3050-drone.apk) to your Android phone and install it.
2. Connect the phone and laptop to the same Wi-Fi network. Run `ipconfig` in PowerShell on the laptop and find **IPv4 Address** under **Wireless LAN adapter Wi-Fi**. Check it again after switching networks.
3. Open **SOC3050 Drone**, enter that IPv4 address, and tap **Connect**. The app uses port `4000` automatically. Wait for telemetry before tapping **Take Off**.

### 4. Fly and land

- **Move** flies forward, backward, left, or right relative to the drone's heading.
- **Rotate / Height** turns left or right and climbs or descends when pushed up or down. Release the sticks to hold position, heading, and height.
- **Land** brings the drone back down. To demonstrate the link-loss failsafe, switch off the phone's Wi-Fi while hovering and watch for `PHONE_LOST`, `LAND`, and `DISARMED` in the station.

If the station stays on **Waiting for Lesson 14 telemetry**, check that the simulator is running with the Lesson 14 config. If the station works but the phone can't connect, recheck the laptop's Wi-Fi IPv4 address and confirm both devices are on the same network. From the laptop, `Test-NetConnection -ComputerName localhost -Port 4000` checks whether Wokwi is listening locally.

## Rebuild and test

- **STM32:** Put the course's xPack ARM toolchain in `tools/arm-toolchain`, or set `ARM_TOOLCHAIN` to its folder. From `projects2026_arm/14_Drone_Missions`, run `build.bat`. Keep the checkout path free of CMD special characters such as `&`. The firmware next to `wokwi.toml` is the copy Wokwi loads. The ELF and HEX under `deliverables/` are the packaged demo binaries.
- **Host tests:** Run `host\run.bat` from the lesson folder with MinGW GCC and Python on PATH, or `sh host/run.sh` on a GCC-equipped Unix system. `evidence/host-tests.txt` records the equivalent test sequence run from this copy with Zig's C compiler.
- **Android:** See `projects2026_arm/14_Drone_Missions/phone/README.md` for SDK and JDK setup. The supplied APK is debug-signed. The local signing key is excluded.

## Before submitting

Use `Report-Draft.pdf` as the starting point. Add team names, actual phone demo evidence, Track B measurements, the 60-second runtime evidence, and the measured results slide. The course requires the final PDF and repository commit tagged `final` before the demo. Confirm the portal and deadline with the instructor. This folder is a prepared copy, not a tagged submission.
