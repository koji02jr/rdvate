# My Remote Desktop

A small personal app for checking on your computer when you're away. You can see your screen live and use your mouse and keyboard from your phone, a tablet or another computer, at home or anywhere else.

- **Runs on your computer.** It works on Windows, macOS and Linux.
- **You use it in a browser.** There's nothing to install on your phone. You can also add it to your home screen so it opens like an app.
- **It's password protected.** After 5 wrong passwords it locks out for 5 minutes, and it never stores your password in plain text.
- On a phone: tap to click, hold to right-click, drag with one finger to drag, use two fingers to scroll, and pinch to zoom.
- It has a keyboard button for your phone's keyboard and a keys panel (Esc, Tab, Win/⌘, Copy/Paste, arrows, volume…).
- It works with more than one screen. The Data saver / Balanced / Sharp settings let you trade picture quality for speed.
- It keeps your computer awake while it's running.

---

## 1. Set it up on your computer (one time)

You need **Python 3.10 or newer**. Get it from [python.org/downloads](https://www.python.org/downloads/). On Windows, tick **"Add Python to PATH"** while installing.

Copy this `remote-desktop` folder onto the computer you want to reach. Then:

| Computer | Start it by |
| --- | --- |
| **Windows** | double-clicking `start-windows.bat` |
| **Mac / Linux** | running `./start-mac-linux.sh` in Terminal |

The first start installs what the app needs, then shows something like this:

```
 My Remote Desktop is running
  On this computer:  http://localhost:8765
  On your network:   http://192.168.1.20:8765
  Your password:     h3K9-xQ2mPzR
```

**Write the password down.** It's only shown once. To choose your own password:

```
python server.py --set-password          (Windows: .venv\Scripts\python server.py --set-password)
```

### Mac only: allow permissions
The first time, macOS will ask. If it doesn't, open **System Settings → Privacy & Security** and turn on your Terminal (or Python) under:
- **Screen Recording**, so it can see the screen
- **Accessibility**, so it can move the mouse and type

Then restart the app.

### Linux only
Use an **X11 / "Xorg"** session. Wayland blocks screen capture for apps like this one. On the login screen, pick "Ubuntu on Xorg" or a similar option.

---

## 2. Try it at home first

On your phone, connect to the same Wi-Fi and open the **"On your network"** address, for example `http://192.168.1.20:8765`. Sign in and you'll see your screen.

---

## 3. Reach it from anywhere (recommended: Tailscale)

[Tailscale](https://tailscale.com) is free for personal use. It puts your computer and phone on a private, encrypted network that only you can get into. You don't need to open ports or change your router.

1. Install Tailscale on **your computer** and sign in.
2. Install the Tailscale app on **your phone** (App Store / Google Play) and sign in with the **same account**.
3. Leave both turned on. On your phone, open:
   `http://<your-computer-name>:8765`
   (Tailscale's app shows the computer's name, or its 100.x.x.x address, which also works.)

Your connection now works over mobile data or any Wi-Fi.

**Optional, for a proper https:// address:** on the computer, run
`tailscale serve --bg 8765`
and then open `https://<computer-name>.<your-tailnet>.ts.net` from your phone.

> ⚠️ **Don't** port-forward 8765 on your router to put this on the open internet. Use Tailscale. It's safer and easier.

---

## 4. Start it automatically when the computer turns on (optional)

- **Windows:** press `Win + R`, type `shell:startup`, and press Enter. Put a **shortcut** to `start-windows.bat` in that folder.
- **Mac:** open System Settings → General → **Login Items**, click **+** and add `start-mac-linux.sh`. If it won't run that way, wrap it in an Automator "Application" first.
- **Linux:** add `start-mac-linux.sh` to your desktop's "Startup Applications".

Also set your computer to **never sleep** while plugged in. The screen turning off is fine.

---

## Good to know

- **Don't lock the computer (Win+L / Ctrl+Cmd+Q) when you walk away.** A locked screen is protected by the system, so this app can't see or type into it, and it will show black. Leave the computer unlocked (with the app running) or just let the display turn off. If you need to get in from the lock screen, a full remote-access product with a system service (Chrome Remote Desktop, RustDesk, etc.) can do that.
- **View-only mode:** start with `--view-only` to only watch the screen, or switch **Control** off in the toolbar.
- **Change the port:** `--port 9000`.
- **Sign out** with the button at the top right. A sign-in lasts 12 hours.
- Anyone with your password who can reach the address can control your computer, so pick a strong password.
- `config.json` holds only a *hash* of your password. Delete it to reset, and a new password will be created on the next start.

## Options

```
python server.py [--port 8765] [--host 0.0.0.0] [--view-only] [--set-password] [--no-keep-awake]
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Black screen on Mac | Turn on Screen Recording (see above), then restart the app |
| Can see but can't click (Mac) | Turn on Accessibility (see above) |
| Phone says "not reachable" | Is the computer awake, and is the app window still open? Is Tailscale on for both devices? |
| Windows Firewall pop-up | Click **Allow** (Private networks) |
| Choppy picture | Settings ⚙ → **Data saver** |
