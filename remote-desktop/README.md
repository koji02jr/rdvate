# My Remote Desktop

A small personal app for checking on your computer when you're away. You can see your screen live and use your mouse and keyboard from your phone, a tablet or another computer, at home or anywhere else.

- **Runs on your computer.** It works on Windows, macOS and Linux.
- **You use it in a browser.** There's nothing to install on your phone. You can also add it to your home screen so it opens like an app.
- **It installs on your phone and tablet** as its own app icon and opens full screen. See step 4.
- **Your phone works as a trackpad.** Slide a finger to move the pointer, tap to click, and use the big **Left click / Right click** buttons, just like a laptop.
- **You can type like you do at your computer**, including shortcuts. There's a row of Ctrl / ⌘ Cmd / ⌥ Option / Shift / Esc / Tab / arrow keys above your phone's keyboard.
- **It's password protected.** After 5 wrong passwords it locks out for 5 minutes, and it never stores your password in plain text.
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

## 4. Install it on your phone and tablet

For the best result, first give it a secure `https://` address. On the computer, run this once in Terminal:

```
tailscale serve --bg 8765
```

It prints an address like `https://kojis-macbook-pro.tail1234.ts.net`. Use that address on your phone and tablet from now on.

- **iPhone / iPad:** open the address in **Safari** and sign in. Tap the **Share** button (square with an arrow), then **Add to Home Screen**.
- **Android:** open the address in **Chrome** and sign in. Tap **⋮**, then **Install app** (or **Add to Home screen**).

You'll get a **My Desktop** icon. Tap it and your computer opens full screen like any other app.

> These are home-screen apps, not App Store / Play Store downloads. Putting it in the stores needs paid developer accounts and Apple/Google review, and you get the same app either way.

## How to use it on your phone

**Trackpad mode** is the default. It feels like a laptop touchpad:

| Do this | To |
| --- | --- |
| Slide one finger anywhere | Move the pointer (slow = precise, fast = far) |
| Tap | Left click |
| Tap twice quickly | Double click (open a file or app) |
| Tap, then touch again and slide | Drag (move windows, select text) |
| **Left click** / **Right click** buttons | Click. Hold **Left click** with one thumb and slide with the other finger to drag |
| Two-finger tap | Right click |
| Two fingers up / down | Scroll |
| Pinch out | Zoom in on part of the screen (the view follows the pointer) |

**Typing:** tap the **⌨** button. Type normally on your phone's keyboard and it goes straight to the computer. For shortcuts, tap **⌘ Cmd** (or Ctrl / Option / Shift) in the row above the keyboard, then the letter. For example, **⌘ Cmd** then **c** copies, and **⌘ Cmd** then **Tab** switches apps. A Bluetooth keyboard paired with your tablet works too.

Prefer tapping directly on things? Open ⚙ Settings → **On a touch screen** → **Tap where I touch**.

The **Keys** menu at the top has more: Copy, Paste, Undo, Select all, F5, Home/End, volume and play/pause.

## 5. Start it automatically when the computer turns on (optional)

- **Windows:** press `Win + R`, type `shell:startup`, and press Enter. Put a **shortcut** to `start-windows.bat` in that folder.
- **Mac:** open System Settings → General → **Login Items**, click **+** and add `start-mac-linux.sh`. If it won't run that way, wrap it in an Automator "Application" first.
- **Linux:** add `start-mac-linux.sh` to your desktop's "Startup Applications".

Also set your computer to **never sleep** while plugged in. The screen turning off is fine.

---

## Your MacBook: settings checklist

1. **System Settings → Battery → Options…** → turn on **"Prevent automatic sleeping on power adapter when the display is off"**, and keep it plugged in.
2. **Keep the lid open.** A MacBook sleeps when the lid is closed.
3. **System Settings → Lock Screen** → set **"Require password after screen saver begins or display is turned off"** to a long delay or **Never**. The app can't get past the Mac's lock screen. Only do this where you trust who's around your Mac.
4. **System Settings → Privacy & Security** → turn on **Screen Recording** and **Accessibility** for Terminal, then restart the app.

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
