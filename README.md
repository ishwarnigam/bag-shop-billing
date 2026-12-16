# Bag Shop Billing

A simple, offline billing and inventory program for a small retail shop. Works on the shop's Windows computer and on phones connected to the same Wi-Fi. No internet and no monthly fee.

**Features:** quick billing, bulk stock by category, previous-date billing, daily reports, Excel reports (day / month / date range, with quantity left), built-in calculator, compact receipt printing (80 mm / 58 mm / A4 slips), payment mode (UPI / Cash / Other) on bills and in Excel, PIN protection with wrong-PIN lockout, shared data between computer and phone, and automatic backups to a pen drive or cloud folder.

## Download
Click the green **Code** button, then **Download ZIP**, and extract it.

## Set up (about 10 minutes)
Full step-by-step guide: see **README.txt** in this folder. In short:
1. Install Python from python.org (tick "Add python.exe to PATH").
2. Double-click `start-bagshop.bat` and keep the black window open.
3. Open `http://localhost:8000` on the shop computer (the first start asks you to choose a PIN; the owner changes it later with `set-pin.bat`).
4. On a phone on the same Wi-Fi, open the address shown in the black window.
5. Open `backup-folders.txt` and add a pen drive or cloud folder for automatic backups.

## Your data
Stored in `bagshop-data.json` next to `server.py`. It is never uploaded anywhere. Keep at least one automatic backup folder on a different drive.

## Securing a shop counter computer
See the section **SECURING THE POS COMPUTER** in `README.txt` (separate Windows accounts, locked program folder, PIN stored scrambled).

## Start automatically with Chrome
See **Start automatically when the computer starts - and open Chrome on the shop page** in `README.txt`.
