#!/usr/bin/env bash
set -uo pipefail
adb wait-for-device
for i in $(seq 1 60); do
  [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = "1" ] && break
  sleep 2
done
adb shell settings put global window_animation_scale 0 || true
adb shell settings put global transition_animation_scale 0 || true
adb shell settings put global animator_duration_scale 0 || true
adb shell input keyevent 82 || true

nohup appium --log-level warn > appium.log 2>&1 &
APPIUM_PID=$!
for i in $(seq 1 40); do
  curl -fsS http://127.0.0.1:4723/status > /dev/null 2>&1 && break
  sleep 2
done
curl -fsS http://127.0.0.1:4723/status || { echo "Appium did not start"; cat appium.log; exit 1; }

python -m pytest tests/mobile --junitxml=mobile.xml -v
RC=$?
kill "$APPIUM_PID" 2>/dev/null || true
echo "---- appium log tail ----"; tail -n 40 appium.log || true
exit $RC
