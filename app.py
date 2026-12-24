#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Eu Quero Eu Posso - Vídeos + Spotify
Aplicativo simples e organizado por categorias, reunindo tudo o que
estava nos arquivos BAIXAR_PLAYLIST_SPOTIFY.bat e BAIXAR_TUDO.bat:

  Vídeos   -> YouTube, TikTok, Instagram e X em MP4 ou MP3 (yt-dlp)
  Spotify  -> música, playlist, álbum e interface web (spotDL)
  Ferramentas -> baixar/atualizar/reparar dependências e ver versões

Ao abrir, se faltar alguma dependência (spotDL, yt-dlp, FFmpeg, Deno),
o aplicativo baixa primeiro e só depois fica pronto para usar.
Quando um download termina, sobe um pop-up de notificação com som.
"""

import importlib.util
import json
import os
import platform
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ----------------------------------------------------------------------
# Aparencia
# ----------------------------------------------------------------------
BG = "#0f1117"
SIDEBAR = "#171a23"
CARD = "#1c202b"
CARD_BORDER = "#2a2f3f"
TEXT = "#f2f4f8"
MUTED = "#9aa3b2"
ACCENT = "#6c5ce7"
ACCENT_HOVER = "#7d6ef0"
YOUTUBE = "#e5484d"
YOUTUBE_HOVER = "#f2555a"
TIKTOK = "#25a7b8"
INSTAGRAM = "#d62976"
X_COLOR = "#536471"
SPOTIFY = "#1db954"
SPOTIFY_HOVER = "#25cc62"
SECONDARY = "#262b38"
SECONDARY_HOVER = "#313847"
LOG_BG = "#0b0d12"
FONT = "Segoe UI"

APP_DIR = Path(__file__).resolve().parent
CONFIG_FILE = APP_DIR / "config.json"
SPOTDL_DIR = Path.home() / ".spotdl"
BITRATES = ["320k", "256k", "192k", "128k"]

# ----------------------------------------------------------------------
# Idiomas: portugues (padrao) e ingles. O seletor PT/EN fica na barra
# lateral e a escolha fica salva no config.json. Na primeira vez, segue
# o idioma do Windows: portugues continua em portugues, o resto abre
# em ingles.
# ----------------------------------------------------------------------
LANG = "pt"

TR = {
    "Eu Quero Eu Posso - Vídeos + Spotify": "Eu Quero Eu Posso - Videos + Spotify",
    "Vídeos + Spotify": "Videos + Spotify",
    "▶   Vídeos": "▶   Videos",
    "⚙   Ferramentas": "⚙   Tools",
    "Tudo num aplicativo só,\norganizado por categorias.":
        "Everything in one app,\norganized by category.",
    "Salvando em:": "Saving to:",
    "Trocar pasta": "Change folder",
    "Abrir pasta": "Open folder",
    "Registro": "Log",
    "Cancelar": "Cancel",
    "Colar": "Paste",
    "Vídeos": "Videos",
    "YouTube, TikTok, Instagram e X — vídeo em MP4 ou áudio em MP3.":
        "YouTube, TikTok, Instagram and X — video in MP4 or audio in MP3.",
    "De onde você quer baixar?": "Where do you want to download from?",
    "O que você quer baixar?": "What do you want to download?",
    "Vídeo  MP4": "Video  MP4",
    "Áudio  MP3 320 kbps": "Audio  MP3 320 kbps",
    "Música, playlist ou álbum em MP3, organizado por categoria.":
        "Song, playlist or album in MP3, organized by category.",
    "Uma música": "One song",
    "Uma playlist": "One playlist",
    "Um álbum": "One album",
    "Link do Spotify": "Spotify link",
    "Qualidade:": "Quality:",
    "Playlists e álbuns vão para subpastas com o nome deles.":
        "Playlists and albums go into subfolders named after them.",
    "⬇   Baixar do Spotify": "⬇   Download from Spotify",
    "Abrir interface web do spotDL": "Open spotDL web interface",
    "Parar interface web": "Stop web interface",
    "Ferramentas": "Tools",
    "Dependências, atualizações e a pasta de destino.":
        "Dependencies, updates and the destination folder.",
    "O que está instalado": "What is installed",
    "verificando...": "checking...",
    "Manutenção": "Maintenance",
    "Baixar dependências": "Download dependencies",
    "Atualizar tudo": "Update everything",
    "Reparar instalação": "Repair installation",
    "Ver versões": "Check versions",
    "Pronto": "Ready",
    "Trabalhando...": "Working...",
    "Cancelado": "Cancelled",
    "Concluído": "Done",
    "Terminou com erro": "Finished with an error",
    "Fechar": "Close",
    "Download concluído!": "Download complete!",
    "Baixados": "Downloaded",
    "Nada baixado ainda.": "Nothing downloaded yet.",
    "Quando terminar, a pasta aparece aqui.":
        "When it finishes, the folder will show here.",
    "Salvo em:": "Saved to:",
    "Não consegui abrir a pasta:": "Could not open the folder:",
    "Download não concluído": "Download not completed",
    "Já tem uma tarefa rodando. Aguarde ou cancele.":
        "A task is already running. Please wait or cancel it.",
    "Cole o link do Spotify primeiro.": "Paste the Spotify link first.",
    "O link não parece ser do Spotify. Tentar mesmo assim?":
        "This link does not look like a Spotify link. Try anyway?",
    "Tudo pronto. Escolha uma categoria e cole o link.":
        "All set. Pick a category and paste the link.",
    "Vou baixar tudo o que precisa primeiro...":
        "Downloading everything needed first...",
    "Use Ferramentas > Baixar dependências.":
        "Use Tools > Download dependencies.",
    "Cancelando...": "Cancelling...",
    "Interface web do spotDL fechada.": "spotDL web interface closed.",
    "Pastas das categorias criadas: Vídeos e Spotify.":
        "Category folders created: Videos and Spotify.",
    "Onde deseja salvar os downloads?": "Where do you want to save downloads?",
    "Dependências faltando: ": "Missing dependencies: ",
    "Faltam dependências: ": "Missing dependencies: ",
    "Ver registro maior": "View larger log",
    "Salvar registro (.log)": "Save log (.log)",
    "Registro completo": "Full log",
    "Copiar tudo": "Copy all",
    "Salvar como .log": "Save as .log",
    "Registro salvo em:": "Log saved to:",
    "Não consegui salvar o registro:": "Could not save the log:",
    "música": "song",
    "álbum": "album",
}


def t(text: str) -> str:
    """Traduz um texto da interface para o idioma escolhido."""
    if LANG == "en":
        return TR.get(text, text)
    return text


def detect_language() -> str:
    """Portugues se o Windows estiver em portugues; ingles nos outros casos."""
    try:
        import locale
        name = (locale.getdefaultlocale()[0] or "").lower()
    except Exception:
        name = ""
    if not name:
        for var in ("LANG", "LC_ALL", "LANGUAGE"):
            name = os.environ.get(var, "").lower()
            if name:
                break
    return "pt" if name.startswith("pt") else "en"
APP_VERSION = "1.2.3"

# Plataformas da categoria Vídeos (todas baixadas com o yt-dlp)
PLATFORMS = {
    "youtube": {
        "name": "YouTube", "color": YOUTUBE, "folder": "YouTube",
        "domains": ("youtube.com", "youtu.be"),
        "hint": "Link de vídeo = 1 arquivo. Link de playlist = a lista toda, "
                "numa pastinha com o nome dela.",
        "hint_en": "Video link = 1 file. Playlist link = the whole list, in a folder named after it.",
    },
    "tiktok": {
        "name": "TikTok", "color": TIKTOK, "folder": "TikTok",
        "domains": ("tiktok.com",),
        "hint": "Cole o link do vídeo do TikTok. Dá para baixar o vídeo em MP4 "
                "ou só o áudio em MP3.",
        "hint_en": "Paste the TikTok video link. Download the video in MP4 or just the audio in MP3.",
    },
    "instagram": {
        "name": "Instagram", "color": INSTAGRAM, "folder": "Instagram",
        "domains": ("instagram.com",),
        "hint": "Cole o link do reels ou do vídeo. Conteúdo privado ou que "
                "pede login pode não baixar.",
        "hint_en": "Paste the reel or video link. Private content or content that requires login may not download.",
    },
    "x": {
        "name": "X", "color": X_COLOR, "folder": "X",
        "domains": ("x.com", "twitter.com"),
        "hint": "Cole o link do post do X (antigo Twitter) que tem o vídeo.",
        "hint_en": "Paste the link to the X (formerly Twitter) post with the video.",
    },
}


# ----------------------------------------------------------------------
# Funcoes de apoio (testaveis sem abrir a janela)
# ----------------------------------------------------------------------
def default_destino() -> Path:
    return APP_DIR / "downloads"


def load_config() -> dict:
    config = {"destino": str(default_destino()), "bitrate": "320k",
              "idioma": detect_language()}
    try:
        if CONFIG_FILE.exists():
            saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                config.update({k: v for k, v in saved.items() if k in config})
    except Exception:
        pass
    if config.get("bitrate") not in BITRATES:
        config["bitrate"] = "320k"
    if config.get("idioma") not in ("pt", "en"):
        config["idioma"] = detect_language()
    return config


def save_config(config: dict) -> None:
    try:
        CONFIG_FILE.write_text(
            json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


def category_folders(destino: Path) -> dict:
    folders = {
        "spotify_musicas": destino / "Spotify" / "Musicas",
        "spotify_playlists": destino / "Spotify" / "Playlists",
        "spotify_albuns": destino / "Spotify" / "Albuns",
        "spotify": destino / "Spotify",
    }
    for key, platform in PLATFORMS.items():
        folders[key] = destino / platform["folder"]
        folders[f"{key}_videos"] = destino / platform["folder"] / "Videos"
        folders[f"{key}_audios"] = destino / platform["folder"] / "Audios"
    return folders


def ensure_categories(destino: Path) -> dict:
    folders = category_folders(destino)
    for folder in folders.values():
        folder.mkdir(parents=True, exist_ok=True)
    return folders


def tools_dir() -> Path:
    """Pasta especifica do FFmpeg e do Deno.

    No modo portatil fica ao lado do aplicativo, dentro da pasta
    portatil (EuQueroEuPossoPortatil/ferramentas), para viajar junto
    no pendrive. Na versao normal, e a pasta do spotDL (~/.spotdl).
    """
    if os.environ.get("EUQUERO_PORTATIL") == "1":
        return APP_DIR.parent / "ferramentas"
    return SPOTDL_DIR


def find_tool(name: str):
    """Procura ffmpeg/deno na pasta de ferramentas e nos lugares antigos."""
    exe = name + (".exe" if os.name == "nt" else "")
    folders = (tools_dir(), APP_DIR.parent / ".spotdl", SPOTDL_DIR,
               APP_DIR, APP_DIR / "ferramentas")
    for folder in folders:
        candidate = folder / exe
        if candidate.exists():
            return candidate
    found = shutil.which(name)
    return Path(found) if found else None


def module_installed(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def missing_dependencies() -> list:
    missing = []
    if not module_installed("spotdl"):
        missing.append("spotDL")
    if not module_installed("yt_dlp"):
        missing.append("yt-dlp")
    if not find_tool("ffmpeg"):
        missing.append("FFmpeg")
    if not find_tool("deno"):
        missing.append("Deno")
    return missing


def video_command(url: str, kind: str, ffmpeg=None, cookies_browser=None) -> list:
    cmd = [
        sys.executable, "-u", "-m", "yt_dlp",
        "--newline", "--yes-playlist", "--ignore-errors",
        "--progress-template",
        "download:[download] %(progress._percent_str)s of "
        "%(progress._total_bytes_str)s at %(progress._speed_str)s "
        "ETA %(progress._eta_str)s",
        "--continue", "--no-check-certificates", "--sleep-requests", "1",
    ]
    if cookies_browser:
        cmd += ["--cookies-from-browser", cookies_browser]
    if ffmpeg:
        cmd += ["--ffmpeg-location", str(ffmpeg)]
    if kind == "audio":
        cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "320K"]
    else:
        cmd += ["-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best"]
    cmd += [
        "-o", "%(playlist_title,title)s/%(playlist_index)s - %(title)s.%(ext)s",
        url,
    ]
    return cmd


# Nome antigo, mantido para compatibilidade
youtube_command = video_command



def parse_progress_line(line: str, state: dict):
    """Extrai a porcentagem real das linhas do yt-dlp/spotDL.

    Devolve (porcentagem, detalhe) ou None quando a linha nao traz
    progresso. Em playlist, a porcentagem e do conjunto todo.
    """
    item = re.search(r"Downloading (?:item|video) (\d+) of (\d+)", line)
    if item:
        state["item"] = int(item.group(1))
        state["total_items"] = int(item.group(2))
        base = (state["item"] - 1) / state["total_items"] * 100
        return _clamp_progress(state, base,
                               f"item {state['item']} de {state['total_items']}")

    download = re.search(
        r"\[download\]\s+(\d+(?:\.\d+)?)%\s+of\s+\S+"
        r"(?:\s+at\s+(\S+))?(?:\s+ETA\s+(\S+))?", line)
    if download:
        percent = float(download.group(1))
        total = state.get("total_items") or 1
        current = state.get("item") or 1
        overall = ((current - 1) + percent / 100) / total * 100
        detail_bits = []
        if total > 1:
            detail_bits.append(f"item {current} de {total}")
        if download.group(2):
            detail_bits.append(download.group(2))
        if download.group(3):
            detail_bits.append(f"falta {download.group(3)}")
        return _clamp_progress(state, overall, " • ".join(detail_bits))

    found = re.search(r"Found (\d+) songs", line)
    if found:
        state["songs_total"] = int(found.group(1))
        state["songs_done"] = 0
        return _clamp_progress(state, 0.0, f"0 de {state['songs_total']} músicas")

    if line.startswith('Downloaded "') or line.startswith("Skipping "):
        total = state.get("songs_total")
        if total:
            state["songs_done"] = state.get("songs_done", 0) + 1
            percent = state["songs_done"] / total * 100
            return _clamp_progress(
                state, percent, f"{state['songs_done']} de {total} músicas")
        return _clamp_progress(state, 100.0, "")

    return None


def _clamp_progress(state: dict, percent: float, detail: str):
    # A barrinha nunca anda para tras (video e audio sao arquivos
    # separados e cada um recomeca do zero).
    percent = max(0.0, min(100.0, percent))
    percent = max(state.get("max_percent", 0.0), percent)
    state["max_percent"] = percent
    return percent, detail



def detect_browsers() -> list:
    """Navegadores instalados, na ordem em que vale tentar o login.

    O Firefox vem primeiro porque os cookies dele sao legiveis mesmo
    com o navegador aberto; Chrome/Edge as vezes nao deixam ler.
    """
    local = os.environ.get("LOCALAPPDATA", "")
    roaming = os.environ.get("APPDATA", "")
    candidates = [
        ("firefox", "Firefox", Path(roaming) / "Mozilla" / "Firefox" / "Profiles"),
        ("edge", "Edge", Path(local) / "Microsoft" / "Edge" / "User Data"),
        ("chrome", "Chrome", Path(local) / "Google" / "Chrome" / "User Data"),
        ("brave", "Brave", Path(local) / "BraveSoftware" / "Brave-Browser" / "User Data"),
        ("opera", "Opera", Path(roaming) / "Opera Software" / "Opera Stable"),
        ("vivaldi", "Vivaldi", Path(local) / "Vivaldi" / "User Data"),
    ]
    return [(key, name) for key, name, profile in candidates
            if str(profile) and profile.exists()]


LOGIN_ERROR_MARKERS = (
    "sign in to confirm", "login_required", "login required",
    "please log in", "you must log in", "age-restricted",
)


def spotify_command(link: str, kind: str, bitrate: str, ffmpeg=None) -> list:
    templates = {
        "musica": "./{artists} - {title}.{output-ext}",
        "playlist": "./{list-name}/{artists} - {title}.{output-ext}",
        "album": "./{list-name}/{artists} - {title}.{output-ext}",
    }
    cmd = [
        sys.executable, "-u", "-m", "spotdl", "download", link,
        "--bitrate", bitrate,
        "--output", templates.get(kind, templates["musica"]),
    ]
    # O spotDL ja sabe onde fica o FFmpeg dele; so apontamos um local
    # quando o dele nao existe (mesmo comportamento dos .bat).
    if ffmpeg and not (SPOTDL_DIR / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")).exists():
        cmd += ["--ffmpeg-location", str(ffmpeg)]
    return cmd


def free_port(start: int = 8800) -> int:
    for port in range(start, start + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return start


def open_folder(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        os.startfile(str(path))  # noqa: S606 - abrir pasta no Explorer
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def subprocess_env() -> dict:
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    # UTF-8 sempre: sem isso, nomes com simbolos (ex.: a nota musical
    # no nome de uma playlist do Spotify) quebram o registro no Windows,
    # que por padrao usa cp1252 e nao conhece esses caracteres.
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    extra = [str(tools_dir()), str(APP_DIR.parent / ".spotdl"),
             str(SPOTDL_DIR), str(APP_DIR / "ferramentas"), str(APP_DIR)]
    env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    return env


def no_window_kwargs() -> dict:
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}


# ----------------------------------------------------------------------
# Aplicativo
# ----------------------------------------------------------------------
class BaixadorApp(tk.Tk):
    def __init__(self, auto_setup: bool = True):
        super().__init__()
        self.config_data = load_config()
        global LANG
        LANG = self.config_data.get("idioma", "pt")
        self.title(t("Eu Quero Eu Posso - Vídeos + Spotify"))
        self.geometry("1040x760")
        self.minsize(900, 640)
        self.configure(bg=BG)

        icon = APP_DIR / "icon.png"
        if icon.exists():
            try:
                self._icon = tk.PhotoImage(file=str(icon))
                self.iconphoto(True, self._icon)
            except Exception:
                pass

        self.destino = tk.StringVar(value=self.config_data["destino"])
        self.bitrate = tk.StringVar(value=self.config_data["bitrate"])
        self.yt_kind = tk.StringVar(value="video")
        self.platform = tk.StringVar(value="youtube")
        self.spot_kind = tk.StringVar(value="playlist")
        self.status = tk.StringVar(value=t("Pronto"))
        self.current_page = tk.StringVar(value="youtube")

        self.events = queue.Queue()
        self.process = None
        self.web_process = None
        self.running = False
        self.cancelled = False
        self.current_notify = False
        self.current_folder = None
        self.last_download_folder = None
        self.downloaded_panel = None
        self.popup = None
        self.action_buttons = []
        self.nav_buttons = {}
        self.pages = {}
        self.version_labels = {}

        self._build_layout()
        self.show_page("youtube")

        # Marca d'água discretinha no canto inferior direito
        watermark = tk.Label(
            self, text="Eu Quero Eu Posso \u2022 josh2d",
            bg=BG, fg="#454e63", font=(FONT, 9, "italic"),
        )
        watermark.place(relx=1.0, rely=1.0, x=-14, y=-6, anchor="se")
        watermark.lift()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(100, self._poll_events)
        self.after(400, self.refresh_versions_async)

        missing = missing_dependencies()
        if missing and auto_setup:
            self.log(t("Faltam dependências: ") + ", ".join(missing))
            self.log(t("Vou baixar tudo o que precisa primeiro..."))
            self.after(700, lambda: self.start_setup("check"))
        elif missing:
            self.log(t("Dependências faltando: ") + ", ".join(missing))
            self.log(t("Use Ferramentas > Baixar dependências."))
        else:
            self.log(t("Tudo pronto. Escolha uma categoria e cole o link."))

    # ---------------- construcao da tela ----------------
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        bar = tk.Frame(self, bg=SIDEBAR, width=224)
        bar.grid(row=0, column=0, sticky="nsew")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(0, weight=1)

        tk.Label(bar, text="⬇", bg=SIDEBAR, fg=ACCENT,
                 font=(FONT, 30, "bold")).grid(row=0, column=0, pady=(26, 0))
        tk.Label(bar, text="Eu Quero\nEu Posso", bg=SIDEBAR, fg=TEXT,
                 font=(FONT, 19, "bold"), justify="center").grid(row=1, column=0)
        tk.Label(bar, text=t("Vídeos + Spotify"), bg=SIDEBAR, fg=MUTED,
                 font=(FONT, 10)).grid(row=2, column=0, pady=(4, 26))

        items = [
            ("youtube", t("▶   Vídeos"), YOUTUBE),
            ("spotify", "♪   Spotify", SPOTIFY),
            ("ferramentas", t("⚙   Ferramentas"), ACCENT),
        ]
        for row, (key, label, _color) in enumerate(items, start=3):
            btn = tk.Button(
                bar, text=label, anchor="w", relief="flat", bd=0, highlightthickness=0,
                bg=SIDEBAR, fg=TEXT, activebackground=SECONDARY,
                activeforeground=TEXT, font=(FONT, 12, "bold"),
                padx=22, pady=13, cursor="hand2",
                command=lambda k=key: self.show_page(k),
            )
            btn.grid(row=row, column=0, sticky="ew", padx=12, pady=3)
            self.nav_buttons[key] = btn

        tk.Label(
            bar, text=t("Tudo num aplicativo só,\norganizado por categorias."),
            bg=SIDEBAR, fg=MUTED, font=(FONT, 9), justify="center",
        ).grid(row=8, column=0, pady=(30, 4))
        tk.Label(bar, text=(f"version {APP_VERSION}" if LANG == "en" else f"versão {APP_VERSION}"), bg=SIDEBAR, fg=MUTED,
                 font=(FONT, 8)).grid(row=9, column=0, pady=(0, 16))
        lang_row = tk.Frame(bar, bg=SIDEBAR)
        lang_row.grid(row=6, column=0, pady=(18, 0))
        for code, label in (("pt", "PT"), ("en", "EN")):
            selected = LANG == code
            tk.Button(
                lang_row, text=label, relief="flat", bd=0,
                highlightthickness=0, cursor="hand2",
                bg=ACCENT if selected else SECONDARY,
                fg="white" if selected else MUTED,
                activebackground=ACCENT_HOVER, activeforeground="white",
                font=(FONT, 10, "bold"), padx=16, pady=6,
                command=lambda c=code: self.change_language(c),
            ).pack(side="left", padx=4)
        bar.grid_rowconfigure(7, weight=1)

    def _build_main(self):
        main = tk.Frame(self, bg=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=22, pady=18)
        main.grid_columnconfigure(0, weight=1)
        # A area de registro ocupa todo o espaco livre abaixo da pagina,
        # subindo ate logo depois do cartao da categoria.
        main.grid_rowconfigure(2, weight=1)

        # Barra da pasta de destino
        top = tk.Frame(main, bg=CARD, highlightbackground=CARD_BORDER,
                       highlightthickness=1)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        top.grid_columnconfigure(1, weight=1)
        tk.Label(top, text=t("Salvando em:"), bg=CARD, fg=MUTED,
                 font=(FONT, 10, "bold")).grid(row=0, column=0, padx=(14, 6), pady=10)
        tk.Label(top, textvariable=self.destino, bg=CARD, fg=TEXT,
                 font=(FONT, 10), anchor="w").grid(row=0, column=1, sticky="ew", pady=10)
        self._button(top, t("Trocar pasta"), self.change_destino,
                     SECONDARY, SECONDARY_HOVER).grid(row=0, column=2, padx=6, pady=8)
        self._button(top, t("Abrir pasta"), self.open_destino,
                     SECONDARY, SECONDARY_HOVER).grid(row=0, column=3, padx=(0, 10), pady=8)

        # Paginas
        content = tk.Frame(main, bg=BG)
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        self.pages["youtube"] = self._build_videos_page(content)
        self.pages["spotify"] = self._build_spotify_page(content)
        self.pages["ferramentas"] = self._build_tools_page(content)
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")
        self._build_downloaded_panel(content)

        # Registro / progresso
        bottom = tk.Frame(main, bg=CARD, highlightbackground=CARD_BORDER,
                          highlightthickness=1)
        bottom.grid(row=2, column=0, sticky="nsew", pady=(14, 0))
        bottom.grid_columnconfigure(1, weight=1)
        bottom.grid_rowconfigure(2, weight=1)
        tk.Label(bottom, text=t("Registro"), bg=CARD, fg=TEXT,
                 font=(FONT, 10, "bold")).grid(row=0, column=0, padx=14, pady=(10, 4), sticky="w")
        self.progress_label = tk.Label(bottom, text="", bg=CARD, fg=ACCENT,
                                       font=(FONT, 11, "bold"))
        self.progress_label.grid(row=0, column=1, pady=(10, 4), sticky="e")
        tk.Label(bottom, textvariable=self.status, bg=CARD, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=2, padx=(10, 0), pady=(10, 4), sticky="e")
        self.cancel_btn = self._button(bottom, t("Cancelar"), self.cancel_current,
                                       SECONDARY, SECONDARY_HOVER)
        self.cancel_btn.grid(row=0, column=3, padx=(10, 12), pady=(8, 4))
        self.cancel_btn.configure(state="disabled")

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Accent.Horizontal.TProgressbar",
                        troughcolor=SECONDARY, background=ACCENT,
                        bordercolor=CARD, lightcolor=ACCENT, darkcolor=ACCENT)
        self.progress = ttk.Progressbar(
            bottom, mode="indeterminate", maximum=100,
            style="Accent.Horizontal.TProgressbar")
        self.progress.grid(row=1, column=0, columnspan=4, sticky="ew", padx=14)

        log_frame = tk.Frame(bottom, bg=LOG_BG)
        log_frame.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=14, pady=(8, 14))
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(0, weight=1)
        self.log_text = tk.Text(
            log_frame, height=5, bg=LOG_BG, fg="#c9d1d9", relief="flat",
            font=("Consolas", 9), wrap="word", state="disabled",
            padx=10, pady=8,
        )
        self.log_text.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=scroll.set)

    def _build_downloaded_panel(self, parent):
        """Painel fixo "Baixados" no canto superior direito da pagina.

        Fica sempre visivel ao lado do titulo da categoria. Quando um
        download termina, mostra o que foi baixado e a pasta especifica
        dele (por exemplo Spotify/Albuns ou YouTube/Videos), com botao
        para abrir essa pasta. O pop-up de conclusao continua existindo.
        """
        panel = tk.Frame(parent, bg=CARD, highlightbackground=CARD_BORDER,
                         highlightthickness=1)
        panel.place(relx=1.0, y=0, anchor="ne", width=300, height=78)
        panel.grid_propagate(False)
        panel.grid_columnconfigure(0, weight=1)
        self.downloaded_panel = panel
        self.downloaded_panel_width = 300

        tk.Label(panel, text="⬇  " + t("Baixados"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(
                     row=0, column=0, sticky="w", padx=(12, 6), pady=(6, 0))
        self.downloaded_open_btn = self._button(
            panel, t("Abrir pasta"), self.open_downloaded_folder,
            SECONDARY, SECONDARY_HOVER, font_size=9, pady=4)
        self.downloaded_open_btn.grid(
            row=0, column=1, sticky="e", padx=(6, 10), pady=(5, 0))
        self.downloaded_open_btn.configure(state="disabled")

        self.downloaded_item = tk.Label(
            panel, text=t("Nada baixado ainda."), bg=CARD, fg=MUTED,
            font=(FONT, 9, "bold"), anchor="w")
        self.downloaded_item.grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=12, pady=(2, 0))
        self.downloaded_folder_label = tk.Label(
            panel, text=t("Quando terminar, a pasta aparece aqui."),
            bg=CARD, fg=MUTED, font=(FONT, 8), anchor="w",
            justify="left", wraplength=306)
        self.downloaded_folder_label.grid(
            row=2, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 6))
        parent.bind("<Configure>", self._resize_downloaded_panel, add="+")
        panel.lift()

    def _resize_downloaded_panel(self, event):
        """Encolhe o painel em janela estreita para nao cobrir o titulo."""
        if self.downloaded_panel is None:
            return
        width = max(240, min(330, event.width - 470))
        self.downloaded_panel_width = width
        self.downloaded_panel.place_configure(width=width)
        self.downloaded_folder_label.configure(wraplength=width - 24)
        if self.last_download_folder is not None:
            self.downloaded_folder_label.configure(
                text=self._downloaded_path_text(self.last_download_folder))

    def update_downloaded_panel(self, label, folder):
        """Mostra no painel fixo o ultimo download e sua pasta especifica."""
        folder = Path(folder) if folder else self.destino_path()
        self.last_download_folder = folder
        path_text = self._downloaded_path_text(folder)
        self.downloaded_panel.configure(highlightbackground=SPOTIFY)
        self.downloaded_item.configure(text=f"✔ {label}", fg=SPOTIFY)
        self.downloaded_folder_label.configure(text=path_text, fg=TEXT)
        self.downloaded_open_btn.configure(state="normal")
        self.downloaded_panel.lift()

    def _downloaded_path_text(self, folder):
        """Caminho da pasta cortado para caber numa linha do painel."""
        path_text = str(folder)
        max_chars = max(34, int((self.downloaded_panel_width - 24) / 5.5))
        if len(path_text) > max_chars:
            path_text = "…" + path_text[-(max_chars - 1):]
        return path_text

    def open_downloaded_folder(self):
        folder = self.last_download_folder
        try:
            if folder is not None:
                folder.mkdir(parents=True, exist_ok=True)
                open_folder(folder)
            else:
                self.open_destino()
        except Exception as exc:
            messagebox.showerror(
                "Eu Quero Eu Posso",
                f"{t('Não consegui abrir a pasta:')}\n{exc}")

    def _card(self, parent):
        card = tk.Frame(parent, bg=CARD, highlightbackground=CARD_BORDER,
                        highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=22, pady=16)
        inner.grid_columnconfigure(0, weight=1)
        return inner

    def _button(self, parent, text, command, bg, hover, fg=TEXT,
                font_size=10, bold=True, pady=8):
        btn = tk.Button(
            parent, text=text, command=command, relief="flat", bd=0, highlightthickness=0,
            bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
            font=(FONT, font_size, "bold" if bold else "normal"),
            padx=16, pady=pady, cursor="hand2",
            disabledforeground=MUTED,
        )
        btn.bind("<Enter>", lambda _e, b=btn, h=hover:
                 b.configure(bg=h) if str(b["state"]) != "disabled" else None)
        btn.bind("<Leave>", lambda _e, b=btn, c=bg:
                 b.configure(bg=c) if str(b["state"]) != "disabled" else None)
        return btn

    def _segmented(self, parent, variable, options, accent):
        frame = tk.Frame(parent, bg=CARD)
        buttons = {}

        def refresh(*_args):
            for value, btn in buttons.items():
                selected = variable.get() == value
                btn.configure(bg=accent if selected else SECONDARY,
                              fg="white" if selected else MUTED)

        for value, label in options:
            btn = tk.Button(
                frame, text=label, relief="flat", bd=0, highlightthickness=0, cursor="hand2",
                font=(FONT, 11, "bold"), padx=18, pady=8,
                activeforeground="white",
                command=lambda v=value: variable.set(v),
            )
            btn.pack(side="left", padx=(0, 8))
            buttons[value] = btn
        variable.trace_add("write", refresh)
        refresh()
        return frame

    def _link_row(self, parent, download_command):
        """Linha com campo de link + botao Colar. Devolve (linha, campo)."""
        row = tk.Frame(parent, bg=CARD)
        row.grid_columnconfigure(0, weight=1)
        entry = self._entry(row)
        entry.grid(row=0, column=0, sticky="ew", ipady=9)
        self._button(row, t("Colar"), lambda: self.paste_into(entry),
                     SECONDARY, SECONDARY_HOVER).grid(row=0, column=1, padx=(8, 0))
        entry.bind("<Return>", lambda _e: download_command())
        return row, entry

    def _entry(self, parent):
        return tk.Entry(
            parent, bg=LOG_BG, fg=TEXT, insertbackground=TEXT,
            relief="flat", font=(FONT, 11),
            highlightbackground=CARD_BORDER, highlightthickness=1,
            highlightcolor=ACCENT,
        )

    def _page_title(self, parent, title, subtitle, color):
        tk.Label(parent, text=title, bg=BG, fg=color,
                 font=(FONT, 20, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                 font=(FONT, 11)).pack(anchor="w", pady=(2, 12))

    def _build_videos_page(self, parent):
        page = tk.Frame(parent, bg=BG)
        self._page_title(
            page, t("Vídeos"),
            t("YouTube, TikTok, Instagram e X — vídeo em MP4 ou áudio em MP3."),
            ACCENT)
        card = self._card(page)

        tk.Label(card, text=t("De onde você quer baixar?"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, sticky="w")
        platforms_row = tk.Frame(card, bg=CARD)
        platforms_row.grid(row=1, column=0, sticky="w", pady=(10, 16))
        self.platform_buttons = {}
        for key, platform in PLATFORMS.items():
            btn = tk.Button(
                platforms_row, text=platform["name"], relief="flat", bd=0,
                highlightthickness=0, cursor="hand2",
                font=(FONT, 11, "bold"), padx=18, pady=8,
                activeforeground="white",
                command=lambda k=key: self.set_platform(k),
            )
            btn.pack(side="left", padx=(0, 8))
            self.platform_buttons[key] = btn

        tk.Label(card, text=t("O que você quer baixar?"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=2, column=0, sticky="w")
        self._segmented(card, self.yt_kind,
                        [("video", t("Vídeo  MP4")), ("audio", t("Áudio  MP3 320 kbps"))],
                        ACCENT).grid(row=3, column=0, sticky="w", pady=(10, 16))

        self.video_link_label = tk.Label(
            card, text="Link do YouTube", bg=CARD, fg=TEXT,
            font=(FONT, 11, "bold"))
        self.video_link_label.grid(row=4, column=0, sticky="w")
        yt_row, self.yt_link = self._link_row(card, self.download_video)
        yt_row.grid(row=5, column=0, sticky="ew", pady=(8, 16))

        self.video_download_btn = self._button(
            card, "⬇   Baixar do YouTube", self.download_video,
            ACCENT, ACCENT_HOVER, font_size=12, pady=11)
        self.video_download_btn.grid(row=6, column=0, sticky="ew")
        self.action_buttons.append(self.video_download_btn)
        self.video_hint = tk.Label(
            card, text=PLATFORMS["youtube"]["hint"],
            bg=CARD, fg=MUTED, font=(FONT, 9), wraplength=640, justify="left")
        self.video_hint.grid(row=7, column=0, sticky="w", pady=(12, 0))
        self.set_platform("youtube")
        return page

    def set_platform(self, key):
        self.platform.set(key)
        platform = PLATFORMS[key]
        for name, btn in self.platform_buttons.items():
            selected = name == key
            btn.configure(bg=PLATFORMS[name]["color"] if selected else SECONDARY,
                          fg="white" if selected else MUTED)
        if LANG == "en":
            self.video_link_label.configure(text=f"{platform['name']} link")
            self.video_download_btn.configure(
                text=f"⬇   Download from {platform['name']}")
            self.video_hint.configure(
                text=platform.get("hint_en", platform["hint"]))
        else:
            self.video_link_label.configure(text=f"Link do {platform['name']}")
            self.video_download_btn.configure(
                text=f"⬇   Baixar do {platform['name']}")
            self.video_hint.configure(text=platform["hint"])

    def _build_spotify_page(self, parent):
        page = tk.Frame(parent, bg=BG)
        self._page_title(page, "Spotify", t("Música, playlist ou álbum em MP3, organizado por categoria."), SPOTIFY)
        card = self._card(page)

        tk.Label(card, text=t("O que você quer baixar?"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, sticky="w")
        self._segmented(card, self.spot_kind,
                        [("musica", t("Uma música")), ("playlist", t("Uma playlist")),
                         ("album", t("Um álbum"))],
                        SPOTIFY).grid(row=1, column=0, sticky="w", pady=(10, 18))

        tk.Label(card, text=t("Link do Spotify"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=2, column=0, sticky="w")
        spot_row, self.spot_link = self._link_row(card, self.download_spotify)
        spot_row.grid(row=3, column=0, sticky="ew", pady=(8, 18))

        row = tk.Frame(card, bg=CARD)
        row.grid(row=4, column=0, sticky="ew")
        row.grid_columnconfigure(2, weight=1)
        tk.Label(row, text=t("Qualidade:"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, padx=(0, 8))
        combo = ttk.Combobox(row, textvariable=self.bitrate, values=BITRATES,
                             state="readonly", width=9, font=(FONT, 11))
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda _e: self.persist_config())
        tk.Label(row, text=t("Playlists e álbuns vão para subpastas com o nome deles."),
                 bg=CARD, fg=MUTED, font=(FONT, 9)).grid(row=0, column=2, sticky="w", padx=14)

        btn = self._button(card, t("⬇   Baixar do Spotify"), self.download_spotify,
                           SPOTIFY, SPOTIFY_HOVER, font_size=12, pady=12)
        btn.grid(row=5, column=0, sticky="ew", pady=(18, 10))
        self.action_buttons.append(btn)

        self.web_btn = self._button(card, t("Abrir interface web do spotDL"),
                                    self.toggle_web, SECONDARY, SECONDARY_HOVER)
        self.web_btn.grid(row=6, column=0, sticky="ew")
        return page

    def _build_tools_page(self, parent):
        page = tk.Frame(parent, bg=BG)
        self._page_title(page, t("Ferramentas"), t("Dependências, atualizações e a pasta de destino."), ACCENT)

        card = self._card(page)
        tk.Label(card, text=t("O que está instalado"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, columnspan=3, sticky="w")
        names = ["Python", "yt-dlp", "spotDL", "FFmpeg", "Deno"]
        for i, name in enumerate(names):
            r, c = divmod(i, 3)
            cell = tk.Frame(card, bg=SECONDARY)
            cell.grid(row=r + 1, column=c, sticky="ew", padx=(0, 8), pady=(10, 0))
            card.grid_columnconfigure(c, weight=1)
            tk.Label(cell, text=name, bg=SECONDARY, fg=MUTED,
                     font=(FONT, 9, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
            label = tk.Label(cell, text=t("verificando..."), bg=SECONDARY, fg=TEXT,
                             font=(FONT, 10, "bold"), wraplength=190, justify="left")
            label.pack(anchor="w", padx=12, pady=(0, 8))
            self.version_labels[name] = label

        card2 = self._card(page)
        tk.Label(card2, text=t("Manutenção"), bg=CARD, fg=TEXT,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, columnspan=3, sticky="w")
        card2.grid_columnconfigure(0, weight=1)
        card2.grid_columnconfigure(1, weight=1)
        card2.grid_columnconfigure(2, weight=1)
        actions = [
            (t("Baixar dependências"), lambda: self.start_setup("check")),
            (t("Atualizar tudo"), lambda: self.start_setup("update")),
            (t("Reparar instalação"), lambda: self.start_setup("repair")),
            (t("Ver versões"), self.refresh_versions_async),
            (t("Abrir pasta"), self.open_destino),
            (t("Trocar pasta"), self.change_destino),
            (t("Ver registro maior"), self.open_log_window),
            (t("Salvar registro (.log)"), self.save_log),
        ]
        for i, (label, command) in enumerate(actions):
            r, c = divmod(i, 3)
            btn = self._button(card2, label, command, SECONDARY, SECONDARY_HOVER)
            btn.grid(row=r + 1, column=c, sticky="ew", padx=(0, 8), pady=(10, 0))
            if any(word in label for word in
                   ("dependências", "Atualizar", "Reparar",
                    "dependencies", "Update", "Repair")):
                self.action_buttons.append(btn)
        return page

    # ---------------- navegacao e utilidades ----------------
    def show_page(self, key):
        self.current_page.set(key)
        # So a pagina aberta conta para a altura: assim o registro sobe
        # ate logo abaixo do cartao dela, sem sobrar espaco vazio.
        for name, page in self.pages.items():
            if name == key:
                page.grid()
                page.tkraise()
            else:
                page.grid_remove()
        for name, btn in self.nav_buttons.items():
            btn.configure(bg=SECONDARY if name == key else SIDEBAR)
        if self.downloaded_panel is not None:
            self.downloaded_panel.lift()

    def log(self, message):
        stamp = time.strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{stamp}] {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def open_log_window(self):
        """Abre o registro numa janela grande, para ver os erros melhor."""
        window = tk.Toplevel(self)
        window.title(t("Registro completo") + " - Eu Quero Eu Posso")
        window.geometry("920x620")
        window.minsize(640, 420)
        window.configure(bg=BG)
        window.grid_columnconfigure(0, weight=1)
        window.grid_rowconfigure(0, weight=1)

        frame = tk.Frame(window, bg=LOG_BG)
        frame.grid(row=0, column=0, sticky="nsew", padx=16, pady=(16, 10))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        text = tk.Text(frame, bg=LOG_BG, fg="#c9d1d9", relief="flat",
                       font=("Consolas", 10), wrap="word", padx=12, pady=10)
        text.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, command=text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        text.configure(yscrollcommand=scroll.set)
        text.insert("1.0", self.log_text.get("1.0", "end"))
        text.configure(state="disabled")
        text.see("end")

        row = tk.Frame(window, bg=BG)
        row.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))

        def copy_all():
            self.clipboard_clear()
            self.clipboard_append(self.log_text.get("1.0", "end"))

        self._button(row, t("Copiar tudo"), copy_all,
                     SECONDARY, SECONDARY_HOVER).pack(side="left")
        self._button(row, t("Salvar como .log"), self.save_log,
                     ACCENT, ACCENT_HOVER).pack(side="left", padx=8)
        self._button(row, t("Fechar"), window.destroy,
                     SECONDARY, SECONDARY_HOVER).pack(side="right")
        window.focus_set()

    def save_log(self):
        """Salva o registro num arquivo .log escolhido pelo usuario."""
        initial = self.destino_path()
        try:
            initial.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        path = filedialog.asksaveasfilename(
            parent=self,
            title=t("Salvar registro (.log)"),
            initialdir=str(initial),
            initialfile="EuQueroEuPosso-registro.log",
            defaultextension=".log",
            filetypes=[("Log", "*.log"), ("Texto", "*.txt"),
                       ("Todos", "*.*")],
        )
        if not path:
            return
        try:
            Path(path).write_text(self.log_text.get("1.0", "end"),
                                  encoding="utf-8")
            self.log(f"{t('Registro salvo em:')} {path}")
        except Exception as exc:
            messagebox.showerror(
                "Eu Quero Eu Posso",
                f"{t('Não consegui salvar o registro:')}\n{exc}")

    def paste_into(self, entry):
        try:
            text = self.clipboard_get().strip()
        except tk.TclError:
            text = ""
        if text:
            entry.delete(0, "end")
            entry.insert(0, text)

    def persist_config(self):
        self.config_data = {"destino": self.destino.get(),
                            "bitrate": self.bitrate.get(),
                            "idioma": LANG}
        save_config(self.config_data)

    def change_language(self, code):
        """Troca o idioma, salva a escolha e reabre o aplicativo."""
        if code == LANG or self.running:
            return
        self.config_data = {"destino": self.destino.get(),
                            "bitrate": self.bitrate.get(),
                            "idioma": code}
        save_config(self.config_data)
        try:
            subprocess.Popen(
                [sys.executable, str(APP_DIR / "app.py")],
                cwd=str(APP_DIR), env=subprocess_env(), **no_window_kwargs())
        except Exception:
            return
        self.destroy()

    def destino_path(self) -> Path:
        return Path(self.destino.get()).expanduser()

    def change_destino(self):
        chosen = filedialog.askdirectory(
            title=t("Onde deseja salvar os downloads?"),
            initialdir=str(self.destino_path()),
        )
        if not chosen:
            return
        self.destino.set(chosen)
        self.persist_config()
        ensure_categories(Path(chosen))
        self.log(f"Pasta de destino: {chosen}")
        self.log(t("Pastas das categorias criadas: Vídeos e Spotify."))

    def open_destino(self):
        try:
            ensure_categories(self.destino_path())
            open_folder(self.destino_path())
        except Exception as exc:
            messagebox.showerror("Eu Quero Eu Posso", f"Não consegui abrir a pasta:\n{exc}")

    # ---------------- execucao em segundo plano ----------------
    def _poll_events(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "log":
                    self.log(payload)
                elif kind == "status":
                    self.status.set(payload)
                elif kind == "progress":
                    percent, detail = payload
                    self.progress.stop()
                    self.progress.configure(mode="determinate", value=percent)
                    text = f"{percent:.0f}%"
                    if detail:
                        text += f"  •  {detail}"
                    self.progress_label.configure(text=text)
                elif kind == "versions":
                    for name, value in payload.items():
                        if name in self.version_labels:
                            self.version_labels[name].configure(text=value)
                elif kind == "done":
                    code, label = payload
                    was_cancelled = self.cancelled
                    notify = self.current_notify
                    self._set_running(False)
                    if was_cancelled:
                        self.status.set(t("Cancelado"))
                        self.log(f"{label}: cancelado.")
                    elif code == 0:
                        self.progress.stop()
                        self.progress.configure(mode="determinate", value=100)
                        self.progress_label.configure(text="100%")
                        self.status.set(t("Concluído"))
                        folder = self.current_folder or self.destino_path()
                        self.log(f"{label}: concluído. Arquivos em {folder}")
                        if notify:
                            self.update_downloaded_panel(label, folder)
                            self.show_completion_popup(True, label)
                    else:
                        self.status.set(t("Terminou com erro"))
                        self.log(f"{label}: terminou com erro (código {code}). "
                                 "Confira o registro acima.")
                        if notify:
                            self.show_completion_popup(False, label)
                    self.refresh_versions_async()
                elif kind == "web_done":
                    self.web_process = None
                    self.web_btn.configure(text=t("Abrir interface web do spotDL"))
                    self.log(t("Interface web do spotDL fechada."))
        except queue.Empty:
            pass
        self.after(100, self._poll_events)

    def _set_running(self, running, label="", determinate=False):
        self.running = running
        if running:
            self.cancelled = False
        for btn in self.action_buttons:
            btn.configure(state="disabled" if running else "normal")
        self.cancel_btn.configure(state="normal" if running else "disabled")
        if running:
            self.status.set(label or t("Trabalhando..."))
            if determinate:
                self.progress.stop()
                self.progress.configure(mode="determinate", value=0)
                self.progress_label.configure(text="0%")
            else:
                self.progress.configure(mode="indeterminate", value=0)
                self.progress_label.configure(text="")
                self.progress.start(12)
        else:
            self.progress.stop()

    def run_async(self, label, worker, notify=False, folder=None):
        if self.running:
            messagebox.showinfo("Eu Quero Eu Posso",
                                t("Já tem uma tarefa rodando. Aguarde ou cancele."))
            return
        self.current_notify = notify
        self.current_folder = folder
        self._set_running(True, label, determinate=notify)

        def target():
            try:
                code = worker()
            except Exception as exc:  # nunca derrubar a janela
                self.events.put(("log", f"[ERRO] {exc}"))
                code = 1
            self.events.put(("done", (code, label)))

        threading.Thread(target=target, daemon=True).start()

    def run_process(self, cmd, cwd=None, friendly="") -> int:
        if friendly:
            self.events.put(("log", friendly))
        self.process = subprocess.Popen(
            cmd, cwd=str(cwd) if cwd else None,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE, text=True, encoding="utf-8",
            errors="replace", env=subprocess_env(), **no_window_kwargs(),
        )
        try:
            # Responde "N" a perguntas de sobrescrever (FFmpeg/Deno),
            # igual ao "echo N|" dos .bat originais.
            self.process.stdin.write("N\n")
            self.process.stdin.close()
        except Exception:
            pass
        assert self.process.stdout is not None
        progress_state = {}
        self.last_output = []
        for line in iter(self.process.stdout.readline, ""):
            line = line.rstrip()
            if line:
                self.last_output.append(line)
                if len(self.last_output) > 300:
                    self.last_output.pop(0)
                self.events.put(("log", line))
                parsed = parse_progress_line(line, progress_state)
                if parsed is not None:
                    self.events.put(("progress", parsed))
        code = self.process.wait()
        self.process = None
        return code

    def cancel_current(self):
        self.cancelled = True
        if self.process and self.process.poll() is None:
            self.log(t("Cancelando..."))
            self.process.terminate()
            threading.Thread(target=self._force_kill, daemon=True).start()

    def _force_kill(self):
        time.sleep(4)
        if self.process and self.process.poll() is None:
            self.process.kill()


    # ---------------- pop-up de conclusão ----------------
    def play_notification_sound(self, success=True):
        """Somzinho padrão de notificação do Windows (o famoso plim)."""
        try:
            import winsound
            alias = "SystemNotification" if success else "SystemHand"
            winsound.PlaySound(alias, winsound.SND_ALIAS | winsound.SND_ASYNC)
        except Exception:
            try:
                self.bell()
            except Exception:
                pass

    def show_completion_popup(self, success, label):
        self.play_notification_sound(success)
        if self.popup is not None:
            try:
                self.popup.destroy()
            except Exception:
                pass
            self.popup = None

        popup = tk.Toplevel(self)
        self.popup = popup
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg=CARD, highlightbackground=SPOTIFY if success else YOUTUBE,
                        highlightthickness=2)
        width, height = 400, 148
        x = popup.winfo_screenwidth() - width - 24
        y = popup.winfo_screenheight() - height - 64
        popup.geometry(f"{width}x{height}+{x}+{y}")

        icon = "✔" if success else "✖"
        color = SPOTIFY if success else YOUTUBE
        title = t("Download concluído!") if success else t("Download não concluído")
        destino = str(self.current_folder or self.destino.get())
        if len(destino) > 46:
            destino = "…" + destino[-45:]
        detail = (f"{label}\n{t('Salvo em:')} {destino}" if success
                  else f"{label}\nConfira o registro no aplicativo.")

        tk.Label(popup, text=icon, bg=CARD, fg=color,
                 font=(FONT, 26, "bold")).place(x=20, y=24)
        tk.Label(popup, text=title, bg=CARD, fg=TEXT,
                 font=(FONT, 14, "bold")).place(x=72, y=20)
        tk.Label(popup, text=detail, bg=CARD, fg=MUTED, font=(FONT, 9),
                 justify="left", wraplength=310).place(x=72, y=52)

        def close():
            try:
                popup.destroy()
            except Exception:
                pass
            if self.popup is popup:
                self.popup = None

        def open_and_close():
            close()
            folder = self.current_folder
            try:
                if folder is not None:
                    folder.mkdir(parents=True, exist_ok=True)
                    open_folder(folder)
                else:
                    self.open_destino()
            except Exception:
                self.open_destino()
            self.lift()

        self._button(popup, t("Abrir pasta"), open_and_close,
                     ACCENT, ACCENT_HOVER).place(x=72, y=104)
        self._button(popup, t("Fechar"), close,
                     SECONDARY, SECONDARY_HOVER).place(x=196, y=104)
        popup.after(9000, close)
        popup.lift()

    # ---------------- downloads ----------------
    def download_video(self):
        url = self.yt_link.get().strip().strip('"').replace(" ", "")
        platform_key = self.platform.get()
        platform = PLATFORMS[platform_key]
        name = platform["name"]
        if not url:
            messagebox.showinfo("Eu Quero Eu Posso",
                                f"Cole o link do {name} primeiro.")
            return
        if not any(domain in url for domain in platform["domains"]):
            if not messagebox.askyesno(
                    "Eu Quero Eu Posso",
                    f"O link não parece ser do {name}. Tentar mesmo assim?"):
                return
        kind = self.yt_kind.get()
        label = f"{name} - vídeo MP4" if kind == "video" else f"{name} - áudio MP3"
        folders = ensure_categories(self.destino_path())
        folder = folders[f"{platform_key}_videos" if kind == "video"
                         else f"{platform_key}_audios"]

        def worker():
            ffmpeg = find_tool("ffmpeg")
            code = self.run_process(
                video_command(url, kind, ffmpeg),
                cwd=folder, friendly=f"Baixando do {name}: {url}")
            if code == 0 or self.cancelled:
                return code

            output = "\n".join(getattr(self, "last_output", [])).lower()
            if not any(marker in output for marker in LOGIN_ERROR_MARKERS):
                return code

            # O site pediu login (ex.: YouTube achando que e robo).
            # Tenta de novo usando o login salvo no navegador da pessoa.
            browsers = detect_browsers()
            if not browsers:
                self.events.put(("log",
                    f"[DICA] O {name} pediu login e nao achei navegador "
                    "instalado para usar. Instale o Firefox ou o Edge, "
                    f"faca login no {name} e tente de novo."))
                return code
            for browser_key, browser_name in browsers:
                if self.cancelled:
                    return code
                self.events.put(("log",
                    f"O {name} pediu login. Tentando de novo com o login "
                    f"do {browser_name} (precisa estar logado nele)..."))
                code = self.run_process(
                    video_command(url, kind, ffmpeg,
                                  cookies_browser=browser_key),
                    cwd=folder)
                if code == 0:
                    self.events.put(("log",
                        f"[OK] Funcionou usando o login do {browser_name}."))
                    return code
                attempt_output = "\n".join(
                    getattr(self, "last_output", [])).lower()
                if "decrypt" in attempt_output or "could not copy" in attempt_output:
                    self.events.put(("log",
                        f"Nao consegui ler o login do {browser_name} "
                        "(ele pode estar aberto). Tentando o proximo..."))
            self.events.put(("log",
                f"[DICA] Abra o {name} no navegador, faca login na sua "
                "conta, feche o navegador e tente baixar de novo. "
                "VPN ligada tambem pode causar esse erro."))
            return code

        self.run_async(label, worker, notify=True, folder=folder)

    # Nome antigo, mantido para compatibilidade
    def download_youtube(self):
        self.download_video()

    def download_spotify(self):
        link = self.spot_link.get().strip().strip('"').replace(" ", "")
        if not link:
            messagebox.showinfo("Eu Quero Eu Posso", t("Cole o link do Spotify primeiro."))
            return
        if "open.spotify.com" not in link:
            if not messagebox.askyesno(
                    "Eu Quero Eu Posso",
                    t("O link não parece ser do Spotify. Tentar mesmo assim?")):
                return
        kind = self.spot_kind.get()
        bitrate = self.bitrate.get()
        names = {"musica": t("música"), "playlist": "playlist", "album": t("álbum")}
        folders = ensure_categories(self.destino_path())
        folder = folders[{"musica": "spotify_musicas",
                          "playlist": "spotify_playlists",
                          "album": "spotify_albuns"}[kind]]

        def worker():
            return self.run_process(
                spotify_command(link, kind, bitrate, find_tool("ffmpeg")),
                cwd=folder,
                friendly=f"Baixando {names[kind]} do Spotify em MP3 {bitrate}: {link}")

        self.run_async(f"Spotify - {names[kind]}", worker, notify=True, folder=folder)

    def toggle_web(self):
        if self.web_process and self.web_process.poll() is None:
            self.web_process.terminate()
            return
        if not module_installed("spotdl"):
            messagebox.showinfo(
                "Eu Quero Eu Posso",
                "O spotDL ainda não está instalado. Use Ferramentas > "
                "Baixar dependências.")
            return
        folders = ensure_categories(self.destino_path())
        port = free_port(8800)
        self.web_process = subprocess.Popen(
            [sys.executable, "-m", "spotdl", "web", "--port", str(port),
             "--web-use-output-dir"],
            cwd=str(folders["spotify"]), stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True,
            encoding="utf-8", errors="replace", env=subprocess_env(),
            **no_window_kwargs(),
        )
        self.web_btn.configure(text=t("Parar interface web"))
        self.log(f"Interface web do spotDL em http://localhost:{port}")
        self.log(f"Salvando em: {folders['spotify']}")
        self.after(3500, lambda: webbrowser.open(f"http://localhost:{port}"))

        def reader():
            assert self.web_process is not None and self.web_process.stdout is not None
            for line in self.web_process.stdout:
                line = line.rstrip()
                if line:
                    self.events.put(("log", line))
            self.web_process.wait()
            self.events.put(("web_done", None))

        threading.Thread(target=reader, daemon=True).start()

    # ---------------- dependencias e versoes ----------------
    def start_setup(self, mode):
        labels = {"check": "Baixando dependências",
                  "update": "Atualizando tudo",
                  "repair": "Reparando instalação"}
        self.run_async(labels[mode], lambda: self.setup_worker(mode))

    def setup_worker(self, mode) -> int:
        log = lambda msg: self.events.put(("log", msg))  # noqa: E731
        log(f"Python: {platform.python_version()}")

        missing = missing_dependencies()
        if mode == "check" and not missing:
            log("[OK] Já está tudo instalado.")
            ensure_categories(self.destino_path())
            return 0

        pip_cmd = [sys.executable, "-m", "pip", "install", "--upgrade",
                   "--disable-pip-version-check", "spotdl", "yt-dlp",
                   "yt-dlp-ejs"]
        if mode == "repair":
            pip_cmd.insert(5, "--force-reinstall")
        log("Instalando/atualizando spotDL e yt-dlp (pode demorar na primeira vez)...")
        code = self.run_process(pip_cmd)
        if code != 0:
            log("[FALHA] Não consegui instalar pelo pip. Confira a internet "
                "e tente Reparar instalação.")
            return code
        log("[OK] spotDL e yt-dlp prontos.")

        # Config do spotDL: bitrate + subpasta por playlist/álbum
        config_code = (
            "import json; "
            "from spotdl.utils.config import DEFAULT_CONFIG, get_config_file; "
            "p=get_config_file(); p.parent.mkdir(parents=True, exist_ok=True); "
            "d=json.load(open(p, encoding='utf-8')) if p.exists() else dict(DEFAULT_CONFIG); "
            f"d['bitrate']='{self.bitrate.get()}'; "
            "d['output']='./{list-name}/{artists} - {title}.{output-ext}'; "
            "json.dump(d, open(p, 'w', encoding='utf-8'), indent=4)"
        )
        if self.run_process([sys.executable, "-c", config_code]) == 0:
            log(f"[OK] spotDL configurado: MP3 {self.bitrate.get()}, "
                "playlists/álbuns em subpastas.")
        else:
            log("[AVISO] Não consegui gravar o config do spotDL; "
                "o aplicativo ainda usa a qualidade escolhida.")

        for tool, label, flag in (("ffmpeg", "FFmpeg", "--download-ffmpeg"),
                                  ("deno", "Deno", "--download-deno")):
            if not find_tool(tool):
                log(f"Baixando o {label} (pode levar de 1 a 3 minutos)...")
                self.run_process([sys.executable, "-m", "spotdl", flag])
            found = find_tool(tool)
            if found:
                # Garante a ferramenta na pasta especifica (no portatil,
                # ela viaja junto no pendrive).
                target_dir = tools_dir()
                target = target_dir / found.name
                if found.resolve() != target.resolve():
                    try:
                        target_dir.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(found, target)
                        found = target
                    except Exception:
                        pass
                log(f"[OK] {label} pronto em: {found}")
            else:
                log(f"[AVISO] {label} não baixou; tente de novo com "
                    "internet ativa.")

        ensure_categories(self.destino_path())
        log("Tudo pronto. Escolha Vídeos ou Spotify e cole o link.")
        return 0

    def refresh_versions_async(self):
        threading.Thread(target=self._versions_worker, daemon=True).start()

    def _version_of(self, cmd) -> str:
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=20, env=subprocess_env(),
                **no_window_kwargs(),
            )
            text = (result.stdout or result.stderr or "").strip().splitlines()
            return text[0].strip() if text and result.returncode == 0 else "não instalado"
        except Exception:
            return "não instalado"

    def _versions_worker(self):
        ffmpeg = find_tool("ffmpeg")
        deno = find_tool("deno")
        versions = {
            "Python": platform.python_version(),
            "yt-dlp": self._version_of([sys.executable, "-m", "yt_dlp", "--version"]),
            "spotDL": self._version_of([sys.executable, "-m", "spotdl", "--version"]),
            "FFmpeg": (self._version_of([str(ffmpeg), "-version"]).replace("ffmpeg version ", "").split(" ")[0]
                       if ffmpeg else "não instalado"),
            "Deno": (self._version_of([str(deno), "--version"]).replace("deno ", "").split(" ")[0]
                     if deno else "não instalado"),
        }
        self.events.put(("versions", versions))

    def on_close(self):
        if self.running or (self.web_process and self.web_process.poll() is None):
            if not messagebox.askyesno(
                    "Eu Quero Eu Posso",
                    "Tem uma tarefa rodando. Fechar mesmo assim?"):
                return
            if self.process and self.process.poll() is None:
                self.process.terminate()
            if self.web_process and self.web_process.poll() is None:
                self.web_process.terminate()
        self.persist_config()
        self.destroy()


def main():
    auto_setup = "--no-auto-setup" not in sys.argv
    app = BaixadorApp(auto_setup=auto_setup)
    app.mainloop()


if __name__ == "__main__":
    main()
