# Install Kashimo on a new SD card

Rule: nothing is configured by hand on the Pi. What matters is in `setup.sh` or `config/config.yaml`.

## 1. Keep the old card
Back it up as an image (Win32DiskImager or `dd`), or simply store the card. Copy `runs/` to the PC if you need the recordings.

## 2. Flash the new card
Raspberry Pi Imager: Raspberry Pi OS **Lite 64-bit, Bookworm**. Set hostname `kashimo`, user `pi`, Wi-Fi, SSH.
Reserve the same fixed IP on the router.

## 3. Install (on the Pi)
```
sudo apt update && sudo apt install -y git
git clone https://github.com/kashimo-cmd/Kashimo.git ~/kashimo
cd ~/kashimo
bash setup.sh
sudo reboot
```

## 4. Model (from the PC, only if you use the ONNX model)
```
scp -r model pi@kashimo.local:~/kashimo/
```
It is not in Git. See [ai/README.md](../ai/README.md).

## 5. Start and check (on the Pi)
```
cd ~/kashimo
bash setup.sh --enable
bash tools/deploy_check.sh
```
`--enable` starts the controller, which drives the motors on command: keep the tracks off the ground the first time.
Aim for no FAIL. SKIP appears only on a PC. WARN needs a human decision.
