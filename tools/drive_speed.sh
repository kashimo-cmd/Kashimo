#!/usr/bin/env bash
# K24: choose the drive cruise power on the Pi, then restart the controller.
# Usage: bash tools/drive_speed.sh 20|50|config   (config = use drive.pwm_at_speed from config/config.yaml)
set -eu
DROPIN=/etc/systemd/system/kashimo-controller.service.d/drive-speed.conf
case "${1:-}" in
  20) PWM=0.2 ;;
  50) PWM=0.5 ;;
  config) PWM="" ;;
  *) echo "usage: bash tools/drive_speed.sh 20|50|config" >&2; exit 2 ;;
esac
sudo mkdir -p "$(dirname "$DROPIN")"
if [ -n "$PWM" ]; then
  printf '[Service]\nEnvironment=KASHIMO_DRIVE_PWM=%s\n' "$PWM" | sudo tee "$DROPIN" >/dev/null
else
  sudo rm -f "$DROPIN"
fi
sudo systemctl daemon-reload
sudo systemctl restart kashimo-controller
sleep 3
echo "drive speed: ${1} ($(systemctl is-active kashimo-controller))"
