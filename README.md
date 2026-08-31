<div align="center">

<img src="static/img/logo.webp" width="340" alt="فندرسکی" />

# فندرسکی — Fenderesky

**A real-time Persian party game for a room full of friends and their phones. Three games, one room code, no install.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![WebSockets](https://img.shields.io/badge/WebSockets-real--time-E9C46A?style=flat-square)](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
[![License: MIT](https://img.shields.io/badge/License-MIT-6B0F0D?style=flat-square)](LICENSE)

[**Live Demo**](#) · [**Report a Bug**](../../issues) · [**Request a Feature**](../../issues)

</div>

---

## What is فندرسکی?

فندرسکی (Fenderesky) is a **Persian party game** you play out loud, in one room, with everyone on their own phone. The host makes a room, shares the code, and picks one of three games:

- **<span dir="rtl">فازتومیم</span>** — one player gets a secret *mood* and a random sentence, says it out loud in that mood, and everyone else guesses which of the 26 moods it was. Inspired by the viral trend where people say the same line sarcastic, flirty, villainous, drunk, or in an Isfahani accent.
- **<span dir="rtl">کدوم‌تون؟</span>** — "who's most likely to still check their ex's stories?" Everyone votes for someone in the room; the winner collects a shame point.
- **<span dir="rtl">خط کیه؟</span>** — two awkward scenarios appear, everyone writes one line that fits both, and the room votes anonymously for the funniest.
- **<span dir="rtl">دکتر فندرسکی</span>** — one player is handed a completely invented profession ("international golf-glove instructor") and has three minutes to convince a room of interrogators they're the real thing. Then everyone rates the performance 1–10, one at a time, 15 seconds each, out loud, with a reason.

Nothing is recorded and nothing is uploaded — the screen just holds the secret, takes the votes, and lands the reveal. No app download needed. Works on any phone browser.

---

## Features

- 🎭 **Four games in one room** — <span dir="rtl">فازتومیم</span> (act out a mood), <span dir="rtl">کدوم‌تون؟</span> (who's most likely to…), <span dir="rtl">خط کیه؟</span> (write the funniest line), and <span dir="rtl">دکتر فندرسکی</span> (bluff your way through a fake profession)
- ⏱ **Server-authoritative timers** — the 3-minute performance clock and the 15-second voting turns live on the server, so every phone agrees on when time is up
- 🧑‍🎤 **Ten avatars** — every player gets a different costumed version of the apple mascot (crown, shades, horns, monocle, halo…), built from one image with CSS filters and inline SVG props, so they cost no extra download
- 🍎 **26 moods** — from *Sarcastic* and *Flirty* to *Drunk*, *Villain*, *Sigma*, and *someone just farted*
- 🎟 **Share to invite** — one tap opens the phone's share sheet with a link that drops friends straight into the room; they only type a name
- ⌨️ **Code-first entry** — type the 4-letter code, then your name. Two fields, in the order people actually arrive
- 📱 **Mobile-first** — designed for phones, no install required
- ⚡ **Real-time** — WebSocket-powered, results appear the instant the last player votes
- 🔔 **Join / leave notices** — a toast with the player's avatar when someone arrives or walks out, queued so two at once don't overwrite each other
- 🔄 **Survives dropped connections** — losing signal never removes you from a room. The client retries with exponential backoff, forever, and reconnects the moment the network or the screen comes back; refreshing restores you too. You only leave when you press the exit button — and the invite link brings you straight back
- 🏆 **Dual scoring** — actor earns points for each correct guess; correct guessers earn a point too
- 🎊 **Confetti + rank card** — personalized medal (🥇🥈🥉) and confetti burst on the results screen
- ⚙️ **Customizable rounds** — the host sets the length of every game mode
- 🌐 **Zero external requests** — fonts, images, CSS and JS are all self-hosted; works offline on a local network
- 🎪 **1970s Iranian game-show look** — velvet curtain, gold marquee trim, bulb-lit frames, and a tongue-out apple as the host

---

## Moods

All 26, in the deep jewel tones of the redesign:

| Mood | | Mood | |
|------|---|------|---|
| کنایی | 🙄 | فلرت | 😏 |
| عصبانی | 😡 | غمگین | 😢 |
| هیجان‌زده | 🤩 | رسمی | 🧐 |
| ریحانه | 🍼 | شرور | 😈 |
| دیوا | 💅 | مست | 🥴 |
| ترسیده | 😱 | دراماتیک | 🎭 |
| مغرور | 👑 | جن‌زده | 👻 |
| گریون | 😭 | پشیمون | 🫠 |
| خواب‌آلود | 🥱 | بی‌خیال | 🫥 |
| سیگما | 🗿 | موجی | 📈 |
| خرخون | 📚 | سردرگم | 💀 |
| تازه به دوران رسیده | 🪙 | منتظر معجزه | 🕯️ |
| یکی همین الان گوزیده | 💨 | از زنت طلاق گرفتی | 💔 |

---

## How to Play

1. **One player creates a room** — then taps **دعوت رفیقا** to share the join link (or reads out the 4-letter code)
2. **Everyone joins** — tapping the link fills in the code for them; they just type a name
3. **The host picks a game** and sets its length
4. **Play the round** — someone performs, everyone votes, the reveal lands
5. **Rotate**, then see the final leaderboard with confetti 🎊
6. **Back to the lobby** — pick a different game; scores carry over as a running total

---

## Quick Start

### Requirements

- Python 3.10+
- `pip`

### Install & Run

```bash
# Clone the repo
git clone https://github.com/AMIR-SHAHROKH/Faztomime.git
cd faztoumim

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

### Play on your local network

Find your machine's local IP:

```bash
# Linux / macOS
hostname -I | awk '{print $1}'

# Windows
ipconfig
```

Share `http://YOUR_LOCAL_IP:8000` with everyone on the same Wi-Fi. No internet needed — fonts and images ship with the app.

---

## Project Structure

```
fenderesky/
├── main.py          # FastAPI app — HTTP routes, /static mount, WebSocket game loop
├── game.py          # Game state machine — rooms, players, scoring, moods, questions, scenarios
├── requirements.txt
├── static/
│   ├── fonts/       # Lalezar + Vazirmatn (OFL 1.1), self-hosted woff2 subsets
│   └── img/         # logo lockup, apple mascot, favicon
└── templates/
    └── index.html   # Single-page frontend — all 19 screens, CSS, and JS
```

| File | Responsibility |
|------|---------------|
| `main.py` | FastAPI server, WebSocket connections, message dispatch, and the round/turn timers for <span dir="rtl">دکتر فندرسکی</span> |
| `game.py` | `Room` dataclass with all game logic for the four modes: `begin_game`, `submit_guess`, `do_reveal`, `who_*`, `wl_*`, `dr_*` |
| `templates/index.html` | Self-contained frontend: all CSS, JS and HTML in one file |
| `static/` | Fonts and artwork, served locally — the page makes no third-party requests |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) |
| Real-time | [WebSockets](https://websockets.readthedocs.io/) (via `websockets` library) |
| Frontend | Vanilla JS + hand-written CSS (no frameworks, no CDN) |
| Type | [Lalezar](https://fonts.google.com/specimen/Lalezar) (display) + [Vazirmatn](https://github.com/rastikerdar/vazirmatn) (text), self-hosted |
| State | In-memory Python dataclasses (no database) |
| Session | `localStorage` for refresh-safe reconnection |

---

## Game Architecture

```
Browser (Player A)                  FastAPI Server                 Browser (Player B)
        │                                  │                               │
        │──── POST /api/create ───────────>│                               │
        │<─── {room_id, player_id} ────────│                               │
        │                                  │                               │
        │──── WS /ws/{room}/{id} ─────────>│<── WS /ws/{room}/{id} ───────│
        │                                  │                               │
        │──── {action: "start"} ──────────>│                               │
        │                                  │──── broadcast state ─────────>│
        │<─── state + secret_mood ─────────│   (no secret_mood for B)      │
        │                                  │                               │
        │──── {action: "actor_done"} ─────>│──── broadcast "guessing" ────>│
        │                                  │                               │
        │                                  │<─── {action: "guess"} ────────│
        │                                  │  (last guess → auto-reveal)   │
        │<─── reveal state ────────────────│──── reveal state ────────────>│
```

Key design decisions:
- **Timers live on the server** — `arm_dr_timer()` holds the deadline and performs the state transition; clients receive only *seconds remaining* and run a local countdown, so phone clock skew is irrelevant. Every transition bumps a token so a late-firing timer becomes a no-op
- **Secret mood** is only included in the WebSocket message sent to the actor, never broadcast
- **Players are not removed on disconnect** — only on explicit `exit` action — enabling refresh-safe sessions
- **Instant reveal** — `submit_guess()` returns `True` when the last guesser votes, triggering `do_reveal()` immediately in the same message cycle

---

## Contributing

Pull requests are welcome. For major changes, open an issue first.

```bash
# Fork → clone your fork
git clone https://github.com/YOUR_USERNAME/faztoumim.git

# Create a feature branch
git checkout -b feature/your-feature

# Make changes, then push
git push origin feature/your-feature

# Open a pull request on GitHub
```

---

## License

[MIT](LICENSE) — do whatever you want with it.

---

<div align="center">

Built with ❤️ for game nights — no app store, no login, just a link.

</div>
