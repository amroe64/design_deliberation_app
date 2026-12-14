# Running a class session from a Windows laptop

Your laptop is the server for the whole class. Students' phones open the app in their browser
from your laptop, and every action is saved to `team_session/data/session.sqlite3` on your laptop.

## 1. Get the latest version (pilot fixes)

The Dec 10 pilot fixes are on the `pilot-fixes` branch. In a terminal, in your copy of the repo:

```
git fetch
git checkout pilot-fixes
git pull
```

No copy yet? `git clone https://github.com/amroe64/design_deliberation_app` first, then the lines above.
Keep the repo outside OneDrive if you can. If it lives in OneDrive, pause OneDrive syncing during
class, since syncing can lock the live data file.

## 2. Install Python once

Install Python 3.11 or newer from python.org and tick "Add python.exe to PATH". Nothing else.

## 3. Add your ARC key (for the real AI mediator)

In `team_session`, copy `.env.example` to a new file named `.env` and put your key after
`ARC_API_KEY=`. `.env` is never committed. Without it, the rule-based stand-in mediator runs.

## 4. Start the server

Double-click `team_session\start_class.bat`. The first run sets things up and takes a minute.
When Windows Firewall asks about Python, allow it on **both private and public networks**, or phones
can't reach the laptop. The window shows your laptop's address. Keep that window open.

- Students: `http://<your address>:8000/`, or the QR code on the projector page
- Admin: `http://localhost:8000/admin` (PIN 1234; set `ADMIN_PIN=...` in `.env` to change it)

## Checklist before lecture day

1. **Test in the lecture hall.** Start the server there on campus Wi-Fi, then open the student page
   on your phone (Wi-Fi on, not cellular). If it won't load, campus Wi-Fi is blocking phones from
   reaching laptops. Ask VT IT, or use a different host.
2. **Test the AI.** Admin > AI status > Test the AI. It needs the VT network or VT VPN.
3. **Practice run.** Admin > add 100 simulated students > form teams > Auto-simulate. Then reset.
4. **Set the session.** Admin > Setup: class code, 2 rounds, deliberation types. Round 2 and later default to 3 minutes. To use a different time (for example the 5 minutes from the Dec 13 rehearsal), change **Later rounds** under Step timers and click **Save timers** before the round starts.
5. **Keep the laptop awake and plugged in.** Settings > System > Power: set screen and sleep to
   Never while plugged in. Turn off automatic Windows updates restarts for that day.
6. **Data.** After class: Admin > Saved sessions > Save as a folder, then copy `team_session\data\`
   somewhere safe. Check with the IRB that student data may be kept on your laptop.

## Study settings

Timers, the 10-character reason minimum, the incentive line (off), the summary board, role key
features, the brief questions and the post-study survey are all in `team_session/config/study.json`.
Restart the server after editing it.
