# Firmware releases

The ESP32 compiles the contents of `src/secrets.h` into its firmware. Keep the
header and every device image private. GitHub Actions compiles the example
header for a build check and publishes nothing.

## The controller's hourly check

Keep the repository public and preserve the [manifest](https://raw.githubusercontent.com/sowoky/pool-temp/main/website/static/firmware/latest.json).
A device on 1.1.3 sees its own version and skips the download. The URL field
must be present even when the version matches. The 1.1.3 image is withdrawn.
Older devices cannot fetch it. Leave the manifest at 1.1.3 until a public
image can reconnect without containing credentials.

## Private updates

1. Prepare an ignored `src/secrets.h` from `src/secrets.example.h` with the
   device's networks. Use the local PlatformIO environment to build
   `pio run -e esp32dev`. Keep the result under `.pio/`.
2. Before a local upload, disable automatic updates in the device's admin
   page if the new version will differ from the public manifest. The ESP32
   attempts any different version, including older ones.
3. With the controller reachable on the LAN, use
   `pio run -e esp32dev_ota -t upload`. On Windows,
   `tools/publish-firmware.ps1 -OTA` builds and uploads locally.
4. Check the running version and confirm a fresh reading reaches its receiver.
