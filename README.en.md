# 💪 Eu Quero Eu Posso

[🇧🇷 Português](README.md) | 🇺🇸 English

**A simple Windows app that downloads videos and music from several places, all organized by category — in a single executable, with nothing to install.**

> "Eu quero, eu posso" is Portuguese for "I want it, I can do it"! 💪

## 💚 100% free, non-profit software

> **This program makes no profit of any kind — and it must never do so.** It is free, has no ads, sells nothing and charges nobody. **Selling this program or charging any amount for it is forbidden.** If anyone tries to charge you for Eu Quero Eu Posso, do not pay: it is free, right here in this repository.

> ⚖️ **Responsible use:** only download content you have the right to download — your own videos and music, public domain content, freely licensed content, or content with the creator's permission. Respect each platform's terms of use and artists' copyrights. This app is free, has no ads, and is not affiliated with any of the platforms mentioned.

---

## ⚠️ IMPORTANT WARNING: DO NOT USE A VPN

> **Do not download with a VPN on!** With a VPN, YouTube (and other sites) may think you are a bot and block the download with this error:
>
> `Sign in to confirm you're not a bot`
>
> Turn your VPN off before downloading. If the error still shows up without a VPN, sign in to YouTube using Edge or Firefox, close the browser and try again — the app automatically retries using your browser login.

---

## ✨ What the app does

### 🎬 Videos
Download from **YouTube, TikTok, Instagram and X** (formerly Twitter):

- Video or playlist in **MP4**
- Audio only in **MP3 320 kbps**
- Each platform saves to its own folder: `YouTube\Videos`, `TikTok\Videos`, `Instagram\Videos`, `X\Videos` (and the same for audios)

### 🎵 Spotify
- A single **song**, a whole **playlist** or an **album**
- MP3 quality of your choice: **320k, 256k, 192k or 128k**
- spotDL web interface for those who prefer pasting links in the browser
- Playlists and albums go into subfolders named after them

### 🛠️ Tools
- Download and update dependencies with one click
- Repair the installation if something goes wrong
- See the installed versions
- Change the folder where downloads are saved

### 💡 Details that make a difference
- **A real progress bar**, with percentage, speed and time remaining
- **Completion pop-up with the Windows notification sound** when a download finishes
- If a site asks for login, the app **automatically retries** using your browser login
- Dark, simple interface organized by category

---

## 🎥 See it in action

https://github.com/user-attachments/assets/8c976633-f282-46bb-a836-f9e7dcf7be09

---

## 🚀 How to use

1. Download **`EuQueroEuPosso.exe`** from the [Releases](../../releases) page.
   - 🎒 **Portable mode:** download **`EuQueroEuPosso-PORTATIL.zip`**, extract it to a folder or a USB drive and open the executable inside. It keeps everything in a small folder next to itself, without installing anything on the computer.
2. Double-click it. **No need to install Python or anything else** — the executable already carries everything inside it.
3. The first time, it sets itself up in under a minute and downloads what is missing (FFmpeg and Deno). After that, it opens right away.
4. Pick a category, paste the link and click **Download** ("Baixar"). That is it!

> 💡 Since the executable has no digital signature, Windows may show the blue SmartScreen warning the first time. Click **"More info" → "Run anyway"**.

> 🇧🇷 Note: the app interface is currently in Portuguese, but it is simple and organized by category: **Vídeos** (Videos), **Spotify** and **Ferramentas** (Tools).

### Requirements
- 64-bit Windows
- Internet connection (to download files and, the first time, the dependencies)
- **No VPN on** while downloading (see the warning at the top)

---

## ❓ Common problems

**"Sign in to confirm you're not a bot"**
YouTube asked for login. Turn off your VPN, sign in to YouTube using Edge or Firefox, close the browser and try again. The app automatically retries with your login.

**Instagram did not download**
Private content or content that requires login may not download. Sign in to Instagram in your browser and try again.

**Windows blocked the executable**
That is SmartScreen, because the app is new and unsigned. Click "More info" → "Run anyway".

**Something stopped working**
Go to **Ferramentas (Tools) → Atualizar tudo (Update everything)**. If it persists, use **Ferramentas → Reparar instalação (Repair installation)**.

---

## 🔧 For those who want to see the code

- `app.py` — the app (Python + Tkinter), organized into the Videos, Spotify and Tools categories
- `launcher.c` — the single-executable launcher: on first run, it extracts the embedded app to `AppData\Local` and opens it with no CMD window

---

## 🙏 Credits and references

**Eu Quero Eu Posso** was born by joining `.bat` files that already used commands from open source projects. The app organizes everything into a simple interface, but the heavy lifting of downloading is done by these projects — all credit to the people who created and maintain them:

| Project | What it does here | GitHub / official site |
|---|---|---|
| **yt-dlp** | Downloads videos and audios from YouTube, TikTok, Instagram and X | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **spotDL** | Downloads songs, playlists and albums from Spotify | [github.com/spotDL/spotify-downloader](https://github.com/spotDL/spotify-downloader) |
| **FFmpeg** | Converts and merges video and audio, and creates the MP3s | [ffmpeg.org](https://ffmpeg.org) · [github.com/FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) |
| **Deno** | JavaScript runtime yt-dlp uses to talk to YouTube | [github.com/denoland/deno](https://github.com/denoland/deno) |
| **Python + Tkinter** | The language and the app's interface library | [python.org](https://www.python.org) |
| **miniz** | Library that extracts the app embedded in the executable | [github.com/richgel999/miniz](https://github.com/richgel999/miniz) |

Huge thanks to everyone who creates and maintains these projects! 💪

Each project's license is gathered in [LICENCAS.md](LICENCAS.md) (in Portuguese).

---

## ⚖️ Notice

Only use the app to download content you have the right to download: your own content, public domain content, freely licensed content (such as Creative Commons) or content with the creator's permission. Respect each platform's terms of use and the copyrights of artists and creators. Whoever uses the app is responsible for the content they download with it.
