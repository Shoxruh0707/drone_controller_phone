# Android drone controller

The app talks directly to Wokwi for VS Code over TCP port 4000. Build and run the updated Lesson 14 firmware before opening the app. The station can stay connected for telemetry.

Install `build/soc3050-drone.apk` on an Android phone and join the laptop's Wi-Fi. Open **SOC3050 Drone**, enter the laptop's Wi-Fi IPv4 address, and tap **Connect**. Wait for telemetry, tap **Take Off**, then steer with the joystick. Release the joystick to hold position. **Land** starts a descent. Disconnecting during a phone-controlled flight triggers landing after one second of simulated time without a valid stick update. Connect again and explicitly tap **Take Off** once it is disarmed.

Build on Windows with a JDK and Android SDK Platform and Build Tools 36. Set `ANDROID_HOME` and optionally `JAVA_HOME`, then run `powershell -ExecutionPolicy Bypass -File build.ps1`. You can also pass `-Sdk` and `-JavaHome` explicitly. The script runs the protocol tests and verifies the signed debug APK.

Use **Move** to fly horizontally. On **Rotate / Height**, drag left or right to turn, or up and down to climb and descend. Release the stick to hold the new heading and altitude. Use **Land** to come all the way down.

The app sends checksummed `PHONE,TAKEOFF`, `PHONE,LAND`, and `PHONE,STICK,x,y,yaw,climb` serial frames. Stick values are integers from −100 to 100, sent approximately every 100 ms during phone-controlled flight. Earlier stick frames still work, with any omitted axes treated as neutral. The STM32 owns the timer and landing decision. Use this simulator link on your local network.
