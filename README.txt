BAG SHOP BILLING - USING IT ON THE POS COMPUTER AND ON YOUR PHONE
==================================================================

What this does
--------------
The POS computer (Windows) runs a small program. It keeps ONE shared data file.
The POS computer and your phone both open the website from it, so stock and bills
are always the same on both. Your data stays in your shop. Nothing goes on the internet.

It works when the phone is on the SAME router / shop Wi-Fi as the POS computer.
(The POS computer can be on the Ethernet cable - that is fine.)


ONE-TIME SETUP (about 10 minutes)
---------------------------------
1. Install Python on the POS computer
   - Open https://www.python.org/downloads/ and click the yellow Download button.
   - Run the file. On the FIRST screen tick "Add python.exe to PATH", then click "Install Now".

2. Put the files in a folder
   - Right-click the zip file -> Extract All. Open the folder. It contains:
       bag-shop-billing-7th-iteration.html
       server.py
       start-bagshop.bat
       set-pin.bat   (owner only: choose or change the PIN)
       README.txt   (this file)
     (after the first start, the program creates pin.hash, backup-folders.txt and bagshop-data.json)
   - Keep all of them together. You can move the folder, for example to C:\BagShop

3. Start the server
   - Double-click  start-bagshop.bat
   - The very first time, the black window asks you to choose a PIN (type it twice). Choose something
     other people cannot guess. It is stored scrambled, so nobody can read it back from a file.
   - A black window opens and shows two addresses. Keep this window open (you can minimise it).
   - The first time, Windows asks about the firewall. Tick "Private networks" and click "Allow access".

4. Open the website on the POS computer
   - In Chrome type:   http://localhost:8000
   - It asks for the PIN you chose in step 3.

5. Open it on your phone
   - Connect the phone to the shop Wi-Fi (not mobile data).
   - In Chrome on the phone type the address shown in the black window, e.g.  http://192.168.1.20:8000
   - Enter the PIN. In Chrome's menu you can choose "Add to Home screen" for a shortcut.


IMPORTANT SETTINGS
------------------
Change the PIN  (owner only)
   Double-click set-pin.bat (on a locked-down computer: right-click -> Run as administrator),
   type the new PIN twice. Devices will ask for the new PIN the next time they connect.
   After 8 wrong PIN tries, that device is blocked for 5 minutes.

Keep the phone address from changing
   The router can give the computer a new address after a restart, and then the old address
   on your phone stops working. To stop this:
   - Open the router's settings page in a browser (often 192.168.1.1 or 192.168.0.1;
     the login is usually printed on a sticker on the router).
   - Look for "DHCP reservation", "Address reservation" or "IP and MAC binding".
   - Choose the POS computer and save. (Ask the person who installed your internet if unsure.)

Start automatically when the computer starts - and open Chrome on the shop page
   Putting only a Chrome shortcut in Startup often fails: Chrome opens before the server is ready and
   shows "This site can't be reached". Use one launcher file that starts the server, waits until it
   is ready, and then opens Chrome.

   1. Open Notepad and paste exactly this:

        @echo off
        cd /d "%~dp0"
        start "" /min "%~dp0start-bagshop.bat"
        set tries=0
        :wait
        set /a tries+=1
        if %tries% gtr 30 goto open
        curl -s -o nul http://localhost:8000/
        if errorlevel 1 (
          timeout /t 1 /nobreak >nul
          goto wait
        )
        :open
        start "" chrome --app=http://localhost:8000

   2. Save it as  start-shop-and-chrome.bat  inside the BagShop folder (in "Save as type" choose
      "All files", so Windows does not add .txt). If you locked the folder (see SECURING THE POS
      COMPUTER), save it while signed in as the owner.
   3. Right-click that file -> Show more options -> Send to -> Desktop (create shortcut).
   4. Press the Windows key + R, type   shell:startup   and press Enter. Move the shortcut into the
      folder that opened.
   5. Right-click the shortcut -> Properties -> Run: Minimized -> OK.
   Next time the computer starts and the counter account signs in, the server starts minimized and a
   few seconds later Chrome opens on http://localhost:8000.

   Options
   - "--app=" opens a clean Chrome window with no address bar and no tabs, which suits a counter.
     For a normal Chrome window, change the last line to:  start "" chrome http://localhost:8000
   - If Chrome is not found, use its full path, usually:
     "C:\Program Files\Google\Chrome\Application\chrome.exe"
   - If Chrome opens before the page is ready (slow computer), change  30  to  60  to wait longer.
   - To stop staff removing the startup shortcut, the owner can put it in the folder opened by
     shell:common startup  (needs administrator permission; applies to every account).

   Start with no one typing a password after switching on the computer
   - Press the Windows key + R, type   netplwiz   and press Enter.
   - Untick "Users must enter a user name and password" and choose the COUNTER account
     (never the owner account).
   - Anyone who switches the computer on then reaches the counter screen. The shop PIN still protects
     the data. Lock the screen (Windows key + L) whenever you leave the counter.

Stop the computer from sleeping
   - Windows Settings -> System -> Power -> Screen and sleep.
   - Set "When plugged in, put my device to sleep after" to Never.
   If the computer sleeps, the phone cannot connect.


SECURING THE POS COMPUTER  (recommended for a shop counter)
-----------------------------------------------------------
A desktop shortcut does not hide anything: anyone can right-click it -> "Open file location" and see
the folder. Hiding the folder does not protect it either. What really protects the PIN and the program
is Windows itself: separate accounts, plus a locked program folder. About 15 minutes, once.

1. Two Windows accounts
   - Owner account: Administrator, with a strong password that only you know.
   - Counter account: "Standard user", used every day at the POS.
     (Windows Settings -> Accounts -> Other users -> Add account; then change the account type to
     Standard user.) Staff sign in with the counter account, never with the owner account.

2. Install Python for ALL users
   - While running the Python installer choose "Customize installation" and tick
     "Install for all users" (the first screen: also tick "Add python.exe to PATH").
     Otherwise the counter account cannot start the program.

3. Two folders
   - C:\BagShop       = the program (extract the zip here, not on the Desktop or in Documents).
   - C:\BagShopData   = the shop data. Create this empty folder.
   - In C:\BagShop make a text file called  data-folder.txt  with ONE line:   C:\BagShopData
   - If you already have data: close the server window, then move  bagshop-data.json  and the
     "backups" folder into C:\BagShopData.

4. Lock the program folder  (do this while signed in as the OWNER)
   - Right-click C:\BagShop -> Properties -> Security -> Edit.
   - Click "Users": tick ONLY "Read & execute", "List folder contents" and "Read". Untick Modify and Write.
   - If "Authenticated Users" is in the list, do the same for it (or remove it).
   - OK. Now the counter account can run the program but cannot change server.py, the page, the
     PIN or backup-folders.txt, and cannot swap in a copy without a PIN check.
   - C:\BagShopData stays writable for the counter account (the program must save bills there).

5. Choose the PIN as the owner
   - Right-click set-pin.bat -> Run as administrator -> type the owner password if asked -> type the
     PIN twice. Do this BEFORE the counter account first starts the program.
   - The PIN is stored scrambled in pin.hash. Staff cannot read it, and cannot change it
     (they get "access denied").

6. Automatic backups
   - As the owner, edit backup-folders.txt (inside the locked C:\BagShop folder) and add your pen
     drive / OneDrive / Google Drive folder. Staff cannot remove it.

7. The shortcut for staff
   - Right-click start-bagshop.bat -> Show more options -> Send to -> Desktop (create shortcut).
   - Right-click the shortcut -> Properties -> Run: Minimized -> OK.
   - Staff double-click the shortcut. If the black window is closed by mistake, the phone loses
     connection: just start the shortcut again, no data is lost.

What this does NOT protect (please know this)
   - Staff who know the PIN can use every function in the program, including Cancel bill, Delete
     category and Restore from backup. Give the PIN only to people you trust with that.
   - The counter account can still delete files inside C:\BagShopData. That is why the automatic
     backup to a pen drive / cloud folder matters: keep the pen drive somewhere safe, and check
     the cloud copy now and then.
   - Anyone who knows the owner password, or who can start the computer from another system,
     can get around these protections. Windows BitLocker (disk encryption) helps against that.
   - Lock the screen (Windows key + L) whenever you leave the counter.

YOUR DATA AND BACKUPS  (please read - this protects a year of records)
---------------------------------------------------------------------
Where the data lives
- All data is in ONE file on the POS computer:  bagshop-data.json  (same folder as server.py, or the folder named in data-folder.txt).
  It is NOT in browser cookies. Clearing the browser or using a different phone cannot erase it.
- Every save is written safely (to a temporary file first), so a power cut in the middle of a
  save cannot damage the data.
- Once a day a copy of the previous data goes into the "backups" folder next to it (last 60 days).
  NOTE: this folder is on the SAME computer, so it does not help if the computer or its disk dies.

AUTOMATIC BACKUP TO ANOTHER DRIVE  (do this once - no weekly manual work after that)
- Open  backup-folders.txt  with Notepad. Add one folder per line, for example:
      E:\BagShopBackup                                  <- a pen drive / external hard disk
      C:\Users\YourName\OneDrive\BagShopBackup           <- OneDrive (needs the OneDrive app signed in)
      C:\Users\YourName\Google Drive\BagShopBackup       <- Google Drive for desktop
  Remove any # at the start of the line, and use YOUR drive letter and name. Save the file and
  restart the server (close the black window, double-click start-bagshop.bat again).
- From then on, within about 30 seconds of ANY change (every bill, every stock change) the data is
  copied to each folder:
      bagshop-latest.json        always the newest copy
      bagshop-2026-12-14.json    one copy for each day (the last state of that day), kept for 400 days
  Each copy is read back and checked after writing.
- BEST SETUP: use TWO places - one pen drive/external disk that stays plugged in, AND a cloud
  folder (OneDrive or Google Drive). Then even a fire, theft or a dead computer cannot lose the data.
- If a drive is unplugged or full, the black window shows a WARNING and it is written to
  backup-log.txt. When you plug it back in, backups continue by themselves. Look at the black
  window / backup-log.txt once a week to be sure no warning is waiting.
- Also, once a month: Excel Reports -> Download all sales, and keep the Excel file somewhere safe.
  It is readable even without this program.

IF THE COMPUTER BREAKS OR THE DATA IS DAMAGED - HOW TO RESTORE
  1. On the new / repaired computer: install Python, extract the BagShop folder (as in setup).
  2. Plug in the backup drive (or let the cloud folder sync).
  3. Copy  bagshop-latest.json  into the BagShop folder and rename it to  bagshop-data.json
     (to go back to an earlier day, copy that day's file instead, e.g. bagshop-2026-12-14.json).
  4. Double-click start-bagshop.bat. All categories, stock and bills are back.
- Practise this once now with a spare folder, so you know it works before you need it.

You can still use Settings & Backup -> Download backup file inside the website as an extra copy.

Moving your old data into the shop computer (do this ONCE, before billing on the phone)
   The older versions keep their data inside the Chrome browser of the computer where you used
   them. The shop server starts empty, so the phone shows "No categories yet" until you move it:
   1. On the shop computer, open the OLD file (the file you used before)
      in the same Chrome as before -> Settings & Backup -> Download backup file.
   2. Open  http://localhost:8000  -> a yellow box says "This shop computer has no data yet".
      Click "Restore my old data from a backup file" and choose the file you just downloaded.
      (Or: Settings & Backup -> Restore from backup file.)
   3. Check that categories, stock and the shop name are there. The phone will
      show the same within a few seconds.
   The old file and its data stay untouched, so nothing is lost if you do this step again.

Updating to a newer version later
   Extract the new zip INTO THE SAME FOLDER and replace the files. Your data (bagshop-data.json),
   pin.hash, backup-folders.txt, data-folder.txt and your data are not in the zip, so they stay as they are.
   Then close the black window and start start-bagshop.bat again.

If two people bill at the same moment
   The data is checked on every save. If another device saved a moment earlier, you get a message
   "your last action was NOT saved" and the screen shows the latest data. Just repeat the action.
   Stock can never go wrong because of this.


IF SOMETHING DOES NOT WORK
--------------------------
Phone cannot open the address
   - Is the phone on the shop Wi-Fi (not mobile data, not a "guest" Wi-Fi)?
   - Is the black server window still open on the POS computer, and is the computer awake?
   - Did the address change? Look at the black window again for the new address.
   - Firewall: Windows Security -> Firewall & network protection -> Allow an app through firewall
     -> Change settings -> find "Python" -> tick Private -> OK.

The black window says the port is in use
   The server is probably already running in another window. Close it, or use that one.

Forgot the PIN
   The PIN cannot be read back (it is stored scrambled). The owner chooses a new one: right-click
   set-pin.bat -> Run as administrator. Your data is not affected.

Page says "Too many wrong PIN attempts"
   Wait 5 minutes and try again with the correct PIN.

The website only works inside the shop. To use it from home as well, ask me and we can set up
a safe private link.
