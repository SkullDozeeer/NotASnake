import sys
import os
import datetime
import time
import traceback
import random
import secrets
import re
import zlib
import socket
import ipaddress
import threading
import json
from functools import lru_cache

# ─── BABYSITTER DEBUG LOG ──────────────────────────────────
def _setup_debug_log():
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base_dir, "nasassets")
    try:
        os.makedirs(log_dir, exist_ok=True)
        existing = sorted(
            f for f in os.listdir(log_dir)
            if f.startswith("babysitter_notes_") and f.endswith(".log")
        )
        while len(existing) >= 7:
            oldest = os.path.join(log_dir, existing.pop(0))
            try:
                os.remove(oldest)
            except OSError:
                pass
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = os.path.join(log_dir, f"babysitter_notes_{timestamp}.log")
        log_file = open(log_path, "w", encoding="utf-8", buffering=1)
    except OSError as exc:
        try:
            sys.__stderr__.write("NotASnake: debug logging unavailable: {}\\n".format(exc))
        except Exception:
            pass
        return
    sys.stdout = log_file
    sys.stderr = log_file
    print(f"=== Baby sitting since: {datetime.datetime.now()} ===")
    print(f"Working directory: {os.getcwd()}")
    print(f"Game directory:    {base_dir}")
    print(f"Babysitting note:  {log_path}")
    print("=" * 47)

_setup_debug_log()

def _babysitter_excepthook(exc_type, exc_value, exc_traceback):
    print("!!! CRASH !!!")
    print(f"Crash time: {datetime.datetime.now()}")
    print(f"Crash type: {exc_type.__name__}")
    print(f"Crash message: {exc_value}")
    print("Traceback:")
    traceback.print_exception(exc_type, exc_value, exc_traceback)
    print("!!! END CRASH !!!")
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass

sys.excepthook = _babysitter_excepthook

def _log_mode_launch(mode_name):
    print(f"=== Launching: {mode_name} | {datetime.datetime.now()} ===")
    if _hwl_bridge is not None:
        try:
            _hwl_bridge.set_mode(mode_name)
        except Exception:
            pass

def _log_focus_event(kind, source):
    print(f"[FOCUS] {kind} via {source} @ {datetime.datetime.now()}")

def _log_all_events_for_focus_debug(event):
    et = event.type
    if et == pygame.ACTIVEEVENT:
        _log_focus_event("ACTIVEEVENT gain=%s state=%s" % (event.gain, event.state), "ACTIVEEVENT")
    elif et == pygame.WINDOWFOCUSLOST:
        _log_focus_event("WINDOWFOCUSLOST", "WINDOWFOCUSLOST")
    elif et == pygame.WINDOWFOCUSGAINED:
        _log_focus_event("WINDOWFOCUSGAINED", "WINDOWFOCUSGAINED")
    elif et == pygame.WINDOWMINIMIZED:
        _log_focus_event("WINDOWMINIMIZED", "WINDOWMINIMIZED")


import pygame # type: ignore

# None of your business.
try:
    import nas_profiler_bridge as _hwl_bridge
except Exception:
    _hwl_bridge = None
# Nothing to see here, people.

random
import math
import shutil
import subprocess
import webbrowser


GAME_NAME     = "NotASnake"
VERSION       = "3.6"
BUILD_EDITION = ""
VERSION_STR   = f"{GAME_NAME} v{VERSION}" + (f" {BUILD_EDITION}" if BUILD_EDITION else "")
print(f"=== Running v{VERSION_STR} ===")


DIFFICULTY = 10 

DIFFICULTY_LEVELS = {
    "Story game":   6,
    "The Classic": 10,
    "Faster!":   16,
    "Whoosh!!!": 24,
}

SA_TARGETS = [15, 30, 50]

def _get_save_path():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "nasassets", "save.txt")

def _get_highscore_path():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "nasassets", "highscore.txt")

def _get_screenshots_dir():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(base_dir, "nasassets", "screenshots")
    os.makedirs(d, exist_ok=True)
    return d

_SETTINGS_BOOL_KEYS  = ["music_muted", "wrap_around", "light_mode", "show_timer", "hardcore", "double_food", "fog_of_war", "snake_pattern", "colorblind_mode", "reduced_flashing", "high_contrast", "mouse_controls", "show_fps", "tutorial_seen", "tutorial_notice_shown"]
_SETTINGS_INT_KEYS   = ["grid_opacity", "fps_limit", "start_length", "music_volume", "sfx_volume"]
_SETTINGS_STR_KEYS   = ["control_scheme", "bg_style"]
_STATS_INT_KEYS      = [
    "total_apples", "games_played", "games_cheated", "games_mp",
    "mp_p1_wins", "mp_p2_wins", "mp_ties", "longest_game_ms", "shortest_game_ms",
    "fog_deaths",
]
_ACH_FLAG_KEYS = [
    "ach_pressed_space_no_wildcard", "ach_died_instant", "ach_hardcore_start",
    "ach_fog_start", "ach_seeded_game", "ach_rewind_full_charge", "ach_rewind_no_charge",
    "ach_mp_solo_death", "ach_mp_tie_zero_food", "ach_nondefault_setting_play",
    "ach_manual_screenshot", "ach_secret_50", "ach_locan_play",
] + [f"ach_mode_start_{m}" for m in ["endless", "sa", "shrink", "deathmatch", "pacifist", "trust", "chaos", "rewind", "mp"]]

_save_cache = None

def _copy_save_data(d):
    return {k: (set(v) if isinstance(v, set) else v) for k, v in d.items()}

def _invalidate_save_cache():
    global _save_cache
    _save_cache = None

def load_save(path=None):
    global _save_cache
    use_cache = path is None
    if use_cache and _save_cache is not None:
        return _copy_save_data(_save_cache)
    if path is None:
        path = _get_save_path()
    data = {
        "score": 0, "seed": "", "double_food": True, "tutorial_seen": False, "tutorial_notice_shown": False,
        "apples": set(), "sa_best_15": 0, "sa_best_30": 0, "sa_best_50": 0,
        "shrink_best": 0, "dm_best_ms": 0,
        "pacifist_best": 0, "trust_best": 0, "chaos_best": 0, "rewind_best": 0,
        "music_muted": False, "wrap_around": False, "light_mode": False,
        "show_timer": False, "hardcore": False, "grid_opacity": 0,
        "fps_limit": 60, "music_volume": 70, "sfx_volume": 70, "control_scheme": "wasd_arrows",
        "fog_of_war": False, "start_length": 3, "snake_pattern": True,
        "bg_style": "plain", "high_contrast": False, "mouse_controls": False, "show_fps": False, "seen_tips": set(), "achievements": set(),
    }
    for k in _STATS_INT_KEYS:
        data[k] = 0
    for k in _ACH_FLAG_KEYS:
        data[k] = False
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                val = val.strip()
                if key == "score":
                    try: data["score"] = max(0, int(val))
                    except ValueError: pass
                elif key == "seed":
                    data["seed"] = val
                elif key == "apples":
                    if val:
                        data["apples"] = set(int(x) for x in val.split(",") if x.strip().isdigit())
                elif key == "seen_tips":
                    if val:
                        data["seen_tips"] = set(x for x in val.split(",") if x.strip())
                elif key == "achievements":
                    if val:
                        data["achievements"] = set(x for x in val.split(",") if x.strip())
                elif key in _ACH_FLAG_KEYS:
                    data[key] = val == "1"
                elif key.startswith("sa_best_"):
                    try:
                        t = int(key[8:])
                        data[f"sa_best_{t}"] = int(val) if val else 0
                    except ValueError:
                        pass
                elif key == "shrink_best":
                    try: data["shrink_best"] = int(val)
                    except ValueError: pass
                elif key == "dm_best_ms":
                    try: data["dm_best_ms"] = int(val)
                    except ValueError: pass
                elif key in ("pacifist_best", "trust_best", "chaos_best", "rewind_best"):
                    try: data[key] = int(val)
                    except ValueError: pass
                elif key in _SETTINGS_BOOL_KEYS:
                    data[key] = val == "1"
                elif key in _SETTINGS_INT_KEYS:
                    try: data[key] = int(val)
                    except ValueError: pass
                elif key in _SETTINGS_STR_KEYS:
                    data[key] = val
                elif key in _STATS_INT_KEYS:
                    try: data[key] = int(val)
                    except ValueError: pass
    except FileNotFoundError:
        if path != _get_save_path():
            return data
        bak = path + ".bak"
        if os.path.exists(bak):
            try:
                shutil.copyfile(bak, path)
                print("save.txt was gone, pulled it back from save.txt.bak")
                _save_cache = None
                return load_save()
            except Exception as e:
                print(f"bak restore borked: {e}")
        legacy = _get_highscore_path()
        try:
            with open(legacy, "r") as f:
                data["score"] = max(0, int(f.read().strip()))
            print(f"Migrated legacy highscore.txt (score={data['score']})")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            save_save(data)
            try:
                os.remove(legacy)
                print("Deleted highscore.txt after migration")
            except Exception:
                pass
        except Exception:
            pass
    except Exception as e:
        print(f"load_save borked: {e}")
    if use_cache:
        _save_cache = _copy_save_data(data)
    return data

def save_save(data):
    global _save_cache
    path = _get_save_path()
    tmp_path = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(f"score={max(0, int(data.get('score', 0)))}\n")
            f.write(f"seed={data.get('seed', '')}\n")
            apples_str = ",".join(str(t) for t in sorted(data.get("apples", set())))
            f.write(f"apples={apples_str}\n")
            tips_str = ",".join(sorted(data.get("seen_tips", set())))
            f.write(f"seen_tips={tips_str}\n")
            ach_str = ",".join(sorted(data.get("achievements", set())))
            f.write(f"achievements={ach_str}\n")
            for k in _ACH_FLAG_KEYS:
                f.write(f"{k}={'1' if data.get(k, False) else '0'}\n")
            for t in SA_TARGETS:
                f.write(f"sa_best_{t}={data.get(f'sa_best_{t}', 0)}\n")
            f.write(f"shrink_best={data.get('shrink_best', 0)}\n")
            f.write(f"dm_best_ms={data.get('dm_best_ms', 0)}\n")
            f.write(f"pacifist_best={data.get('pacifist_best', 0)}\n")
            f.write(f"trust_best={data.get('trust_best', 0)}\n")
            f.write(f"chaos_best={data.get('chaos_best', 0)}\n")
            f.write(f"rewind_best={data.get('rewind_best', 0)}\n")
            for k in _SETTINGS_BOOL_KEYS:
                f.write(f"{k}={'1' if data.get(k, False) else '0'}\n")
            for k in _SETTINGS_INT_KEYS:
                f.write(f"{k}={data.get(k, 0)}\n")
            for k in _SETTINGS_STR_KEYS:
                f.write(f"{k}={data.get(k, '')}\n")
            for k in _STATS_INT_KEYS:
                f.write(f"{k}={data.get(k, 0)}\n")
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                shutil.copyfile(path, path + ".bak")
            except Exception:
                pass
        os.replace(tmp_path, path)
        _save_cache = _copy_save_data(data)
        print(f"Save written. score={data.get('score')} seed={data.get('seed')} apples={data.get('apples')}")
    except Exception as e:
        _save_cache = None
        print(f"save_save borked: {e}")
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass

def _load_achievements_module():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    ach_path = os.path.join(base_dir, "nasassets", "achievements.py")
    import importlib.util
    old_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("nas_achievements", ach_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = old_dont_write
    return mod

class _AchievementsStub:
    ACHIEVEMENTS = []
    def compute_unlocked(self, data):
        return set()
    def get_achievement(self, aid):
        return None
    def ordered_ids(self, ids):
        return []
    def _has_nondefault_setting(self, data):
        return False

try:
    _ach = _load_achievements_module()
except Exception as _ach_load_err:
    print(f"achievements.py did not the load: {_ach_load_err}")
    print("No achievements this session. Game runs, though. So empty.")
    _ach = _AchievementsStub()

_achievement_toast_queue = []
_ACHIEVEMENT_TOAST_MS = 3200
_ach_space_flag_done = [False]
_ach_screenshot_flag_done = [False]

def _queue_achievement_toasts(ids):
    queued = False
    for aid in _ach.ordered_ids(ids):
        a = _ach.get_achievement(aid)
        if a:
            _achievement_toast_queue.append({"name": a["name"], "start_ms": None, "until_ms": None})
            queued = True
    if queued:
        music_manager.play_achievement_sound()

def draw_achievement_toasts():
    global _achievement_toast_queue
    now_ms = pygame.time.get_ticks()
    if not _achievement_toast_queue:
        return
    toast = _achievement_toast_queue[0]
    if toast["start_ms"] is None:
        toast["start_ms"] = now_ms
        toast["until_ms"] = now_ms + _ACHIEVEMENT_TOAST_MS
    if now_ms >= toast["until_ms"]:
        _achievement_toast_queue.pop(0)
        if not _achievement_toast_queue:
            return
        toast = _achievement_toast_queue[0]
        toast["start_ms"] = now_ms
        toast["until_ms"] = now_ms + _ACHIEVEMENT_TOAST_MS
    remaining = toast["until_ms"] - now_ms
    age = now_ms - toast["start_ms"]
    alpha = 255
    if age < 250:
        alpha = int(255 * (age / 250))
    elif remaining < 400:
        alpha = int(255 * (remaining / 400))
    title_s = get_font("ui_bold", 18, bold=True).render("Unlocked", True, COLORS["yummers"])
    name_s  = get_font("ui", 20).render(toast["name"], True, COLORS["white"])
    pad = 14
    bw = max(title_s.get_width(), name_s.get_width()) + pad * 2
    bh = title_s.get_height() + name_s.get_height() + pad * 2 + 4
    bx = SCREEN_WIDTH // 2 - bw // 2
    by = 20
    panel = pygame.Surface((bw, bh), pygame.SRCALPHA)
    panel.fill((15, 15, 30, min(220, alpha)))
    panel.blit(title_s, (pad, pad))
    panel.blit(name_s, (pad, pad + title_s.get_height() + 4))
    panel.set_alpha(alpha)
    screen.blit(panel, (bx, by))
    pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)

_screenshot_flash_until_ms = 0
_screenshot_flash_time = ""

def take_manual_screenshot(score_value=0, tag="manual"):
    save_score_screenshot(score_value, tag)
    flash_screenshot_saved()
    if _ach_screenshot_flag_done[0]:
        return
    _ach_screenshot_flag_done[0] = True
    d = load_save()
    if not d.get("ach_manual_screenshot", False):
        d["ach_manual_screenshot"] = True
        save_save(d)
        check_achievements(d)

def flash_screenshot_saved():
    global _screenshot_flash_until_ms, _screenshot_flash_time
    _screenshot_flash_until_ms = pygame.time.get_ticks() + 2000
    _screenshot_flash_time = datetime.datetime.now().strftime("%H:%M:%S")

def draw_screenshot_flash():
    if pygame.time.get_ticks() >= _screenshot_flash_until_ms:
        return
    ss_font = get_font("ui", 16)
    ss_surf = ss_font.render(f"Screenshot saved  {_screenshot_flash_time}", True, (200, 255, 200))
    screen.blit(ss_surf, ss_surf.get_rect(bottomright=(SCREEN_WIDTH - 12, SCREEN_HEIGHT - 12)))

def check_achievements(data=None):
    if data is None:
        data = load_save()
    unlocked_now = _ach.compute_unlocked(data)
    already = data.get("achievements", set())
    new_ones = unlocked_now - already
    if new_ones:
        data["achievements"] = already | unlocked_now
        save_save(data)
        _queue_achievement_toasts(new_ones)
    return new_ones, data

def record_death(elapsed_ms, fog_on=False):
    data = load_save()
    if elapsed_ms <= 5000:
        data["ach_died_instant"] = True
    if fog_on:
        data["fog_deaths"] = data.get("fog_deaths", 0) + 1
    save_save(data)
    new_ones, _ = check_achievements(data)
    return new_ones

def record_mode_start(mode_key, seeded=False, hardcore=False, fog=False):
    data = load_save()
    data[f"ach_mode_start_{mode_key}"] = True
    if seeded:
        data["ach_seeded_game"] = True
    if hardcore:
        data["ach_hardcore_start"] = True
    if fog:
        data["ach_fog_start"] = True
    if _ach._has_nondefault_setting(data):
        data["ach_nondefault_setting_play"] = True
    save_save(data)
    new_ones, _ = check_achievements(data)
    return new_ones

def load_high_score():
    return load_save()["score"]

def save_high_score(new_score):
    data = load_save()
    if new_score > data["score"]:
        data["score"] = new_score
        save_save(data)
        print(f"New high score: {new_score}")

def record_game_stats(duration_ms, apples, cheated=False, is_mp=False, winner=None):
    data = load_save()
    data["games_played"] = data.get("games_played", 0) + 1
    data["total_apples"] = data.get("total_apples", 0) + max(0, apples)
    if cheated:
        data["games_cheated"] = data.get("games_cheated", 0) + 1
    if duration_ms > 0:
        if duration_ms > data.get("longest_game_ms", 0):
            data["longest_game_ms"] = duration_ms
        shortest = data.get("shortest_game_ms", 0)
        if shortest == 0 or duration_ms < shortest:
            data["shortest_game_ms"] = duration_ms
    if is_mp:
        data["games_mp"] = data.get("games_mp", 0) + 1
        if winner == "player1":
            data["mp_p1_wins"] = data.get("mp_p1_wins", 0) + 1
        elif winner == "player2":
            data["mp_p2_wins"] = data.get("mp_p2_wins", 0) + 1
        else:
            data["mp_ties"] = data.get("mp_ties", 0) + 1
    save_save(data)
    print(f"Stats recorded: dur={duration_ms}ms apples={apples} cheated={cheated} mp={is_mp} winner={winner}")
    return data

def _fmt_time_ms(ms):
    s = ms / 1000.0
    return f"{int(s // 60):02d}:{s % 60:05.2f}"

def _better_time(va, vb):
    if va == 0: return vb
    if vb == 0: return va
    return min(va, vb)

def fuse_save_data(a, b):
    result = dict(a)
    result["score"] = max(a.get("score", 0), b.get("score", 0))
    result["apples"] = set(a.get("apples", set())) | set(b.get("apples", set()))
    result["seen_tips"] = set(a.get("seen_tips", set())) | set(b.get("seen_tips", set()))

    for k in _ACH_FLAG_KEYS:
        result[k] = bool(a.get(k, False) or b.get(k, False))
    result["achievements"] = (
        set(a.get("achievements", set())) | set(b.get("achievements", set()))
    )

    for t in SA_TARGETS:
        key = f"sa_best_{t}"
        result[key] = _better_time(a.get(key, 0), b.get(key, 0))
    result["shrink_best"] = max(a.get("shrink_best", 0), b.get("shrink_best", 0))
    result["dm_best_ms"]  = max(a.get("dm_best_ms", 0), b.get("dm_best_ms", 0))
    result["pacifist_best"] = max(a.get("pacifist_best", 0), b.get("pacifist_best", 0))
    result["trust_best"]    = max(a.get("trust_best", 0), b.get("trust_best", 0))
    result["chaos_best"]    = max(a.get("chaos_best", 0), b.get("chaos_best", 0))
    result["rewind_best"]   = max(a.get("rewind_best", 0), b.get("rewind_best", 0))
    for k in ["total_apples", "games_played", "games_cheated", "games_mp",
              "mp_p1_wins", "mp_p2_wins", "mp_ties", "longest_game_ms", "fog_deaths"]:
        result[k] = max(a.get(k, 0), b.get(k, 0))
    result["shortest_game_ms"] = _better_time(a.get("shortest_game_ms", 0), b.get("shortest_game_ms", 0))

    result["achievements"] |= _ach.compute_unlocked(result)
    return result

ACTIVE_SEED = ""     
_food_call_counter = 0  

def _seed_int():
    if not ACTIVE_SEED:
        return None
    return zlib.crc32(ACTIVE_SEED.encode('utf-8')) & 0xFFFFFFFF

def _seed_display(max_len=8):
    if not ACTIVE_SEED:
        return ""
    if len(ACTIVE_SEED) <= max_len:
        return ACTIVE_SEED
    return ACTIVE_SEED[:max_len] + ".."

SCREEN_WIDTH = 1366
SCREEN_HEIGHT = 768
CELL_SIZE = 20
GRID_WIDTH = (SCREEN_WIDTH // CELL_SIZE) * CELL_SIZE
GRID_HEIGHT = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
PIXEL_EFFECT_SPEED = 150
COLORS = {
    "black": pygame.Color(0, 0, 0),
    "white": pygame.Color(255, 255, 255),
    "red": pygame.Color(255, 0, 0),
    "green": pygame.Color(0, 255, 0),
    "blue": pygame.Color(0, 0, 255),
    "purpleguy": pygame.Color(160, 32, 240),
    "cyan": pygame.Color(0, 255, 255),
    "magenta": pygame.Color(255, 0, 255),
    "orange": pygame.Color(255, 165, 0),
    "head": pygame.Color(247, 33, 33),
    "head2": pygame.Color(33, 33, 247),
    "yummers": pygame.Color(255, 200, 0)
}

def _ui_text_color():
    if settings.get("high_contrast", False):
        return pygame.Color(0, 0, 0) if settings.get("light_mode", False) else pygame.Color(255, 255, 255)
    return pygame.Color(20, 20, 20) if settings.get("light_mode", False) else COLORS["white"]

def _ui_dim_color():
    if settings.get("high_contrast", False):
        return pygame.Color(45, 45, 45) if settings.get("light_mode", False) else pygame.Color(205, 205, 205)
    return pygame.Color(80, 80, 80) if settings.get("light_mode", False) else pygame.Color(140, 140, 140)

def _ui_focus_alpha():
    return 105 if settings.get("high_contrast", False) else 50

CHROMA_GITHUB_URL = "https://github.com/ubisoft/Chroma"

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

# The penguin
_display_flags = 0
if sys.platform.startswith("linux") and os.environ.get("NAS_WINDOWED", "").strip().lower() not in ("1", "true", "yes"):
    _display_flags = pygame.FULLSCREEN
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), _display_flags)
pygame.display.set_caption(f"{VERSION_STR} | Thanks for playing!")

try:
    icon_paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "nasassets", "NASiconNEW.ico"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "NASiconNEW.ico"),
        "nasassets/NASiconNEW.ico",
        "NASiconNEW.ico",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "nasassets", "NASicon2.ico"),
        "nasassets/NASicon2.ico",
        "NASicon2.ico",
    ]

    for icon_path in icon_paths:
        if os.path.exists(icon_path):
            icon = pygame.image.load(icon_path)
            pygame.display.set_icon(icon)
            print(f"Your beautiful icon here: {icon_path}")
            break
    else:
        print("Where my icon at?")
except Exception as e:
    print(f"The fuck did you do man? Look: {e}")

clock = pygame.time.Clock()

# Get lost.
def _hwl_tick(fps_cap=0):
    if _hwl_bridge is not None:
        try:
            return _hwl_bridge.tick(clock, fps_cap)
        except Exception:
            pass
    return clock.tick(fps_cap if fps_cap > 0 else 0)
# *fireflies*

_FONT_FILES = {
    "title":    ["PressStart2P-Regular.ttf"],
    "menu":     ["PixelifySans-Regular.ttf", "PixelifySans-VariableFont_wght.ttf"],
    "ui":       ["JetBrainsMono-Regular.ttf"],
    "ui_bold":  ["JetBrainsMono-Bold.ttf", "JetBrainsMono-Regular.ttf"],
}
_SYSFONT_FALLBACK = {
    "title": "times new roman",
    "menu": "times new roman",
    "ui": "consolas",
    "ui_bold": "consolas",
}
_FONT_KEY_ALIAS = {"consolas": "ui", "times new roman": "title", "times": "title"}

_font_paths = {}
_font_cache = {}

def _find_font_file(filenames):
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    search_paths = [
        "fonts/", "nasassets/fonts/",
        os.path.join(base_dir, "fonts"),
        os.path.join(base_dir, "nasassets", "fonts"),
    ]
    for path in search_paths:
        for filename in filenames:
            full_path = os.path.join(path, filename)
            if os.path.exists(full_path):
                return full_path
    return None

def _load_fonts():
    for key, names in _FONT_FILES.items():
        found = _find_font_file(names)
        _font_paths[key] = found
        if found:
            print(f"Font McGee is here: {key} -> {found}")
        else:
            print(f"Font missing for '{key}', we are back to '{_SYSFONT_FALLBACK[key]}')")

_load_fonts()

def get_font(key, size, bold=False):
    key = _FONT_KEY_ALIAS.get(key, key)
    cache_key = (key, size, bold)
    if cache_key in _font_cache:
        return _font_cache[cache_key]
    path = _font_paths.get(key)
    if path:
        f = pygame.font.Font(path, size)
        if bold:
            f.set_bold(True)
    else:
        f = pygame.font.SysFont(_SYSFONT_FALLBACK.get(key, "consolas"), size, bold=bold)
    _font_cache[cache_key] = f
    return f

@lru_cache(maxsize=2048)
def _render_fit_cached(key, text, color, max_width, start_size, min_size, bold):
    size = start_size
    while size > min_size:
        f = get_font(key, size, bold=bold)
        surf = f.render(text, True, color)
        if surf.get_width() <= max_width:
            return surf
        size -= 2
    f = get_font(key, min_size, bold=bold)
    surf = f.render(text, True, color)
    if surf.get_width() <= max_width:
        return surf
    trimmed = text
    while len(trimmed) > 1:
        trimmed = trimmed[:-1]
        surf = f.render(trimmed + "...", True, color)
        if surf.get_width() <= max_width:
            return surf
    return surf

def render_fit(key, text, color, max_width, start_size, min_size=10, bold=False):
    # Settings and menu screens redraw frequently; cache the expensive font-fitting work.
    color_key = tuple(color)
    return _render_fit_cached(key, text, color_key, int(max_width), int(start_size), int(min_size), bool(bold))

def render_fit_live(key, text, color, max_width, start_size, min_size=10, bold=False):
    size = int(start_size)
    min_size = int(min_size)
    max_width = int(max_width)
    while size > min_size:
        f = get_font(key, size, bold=bold)
        surf = f.render(str(text), True, color)
        if surf.get_width() <= max_width:
            return surf
        size -= 2
    f = get_font(key, min_size, bold=bold)
    surf = f.render(str(text), True, color)
    if surf.get_width() <= max_width:
        return surf
    trimmed = str(text)
    while len(trimmed) > 1:
        trimmed = trimmed[:-1]
        surf = f.render(trimmed + "...", True, color)
        if surf.get_width() <= max_width:
            return surf
    return surf

_SCHEME_LABELS = {
    "wasd_arrows": "[ WASD+Arrows ]",
    "ijkl":        "[ IJKL ]",
    "arrows_only": "[ Arrows only ]",
    "spacebar":    "[ Wildcard ]",
}

MUSIC_LOOP_HANDOFF_EVENT = pygame.USEREVENT + 1

class MusicManager:
    def __init__(self):
        self.current_music = None
        self.current_music_base_volume = 0.7
        self.music_enabled = True
        self.pending_loop_file = None
        self.music_paths = {
            'menu': self._find_music_file(['Menu.wav', 'Menu.mp3', 'Menu.wav']),
            'gameover': self._find_music_file(['GameOver.wav', 'GameOver.mp3', 'GameOver.wav']),
            'effect': self._find_music_file(['SlowDeath.wav', 'SlowDeath.mp3', 'SlowDeath.wav']),
            'ingame': self._find_music_file(['Worm-Rock.mp3', 'Worm-Rock.m4a', 'Worm-Rock.wav']),
            'heroic_intro': self._find_music_file(['Heroic_intro.wav', 'Heroic_intro.mp3', 'Heroic_intro.m4a']),
            'heroic_loop': self._find_music_file(['Heroic_loop.wav', 'Heroic_loop.mp3', 'Heroic_loop.m4a']),
            'pause_sfx': self._find_music_file(['zen.mp3', 'zen.wav', 'zen.ogg']),
        }
        self._pause_sound = None

        for key, path in self.music_paths.items():
            if path:
                print(f"Hey, {key}. We go here today: {path}")
            else:
                print(f"Where my fucking {key} at bitch????")

    def _find_music_file(self, filenames):

        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))

        search_paths = [
            "music/",
            "nasassets/music/",
            "nasassets/",
            os.path.join(os.path.dirname(__file__), "music"),
            os.path.join(os.path.dirname(__file__), "nasassets", "music")
        ]

        for path in search_paths:
            for filename in filenames:
                full_path = os.path.join(path, filename)
                if os.path.exists(full_path):
                    return full_path

        return None

    def play_music(self, music_type, loop=True, volume=0.7):
        self.pending_loop_file = None
        pygame.mixer.music.set_endevent()
        if not self.music_enabled or settings.get("music_muted", False):
            return

        try:
            self.current_music_base_volume = volume
            music_file = self.music_paths.get(music_type)
            if music_file and os.path.exists(music_file):
                if self.current_music != music_file:
                    pygame.mixer.music.stop()
                    pygame.mixer.music.load(music_file)
                    pygame.mixer.music.set_volume(max(0.0, min(1.0, volume * settings.get("music_volume", 70) / 100.0)))

                    if loop and music_type != 'effect':
                        pygame.mixer.music.play(-1)
                    else:
                        pygame.mixer.music.play(0)

                    self.current_music = music_file
                    print(f"This slaps! {music_type} music is FIRE!: {os.path.basename(music_file)}")
            elif music_type == 'effect':
                self._play_effect_sound()
        except Exception as e:
            print(f"The fuck did you do? My party said that {e}")
            print(f"  (was trying to load '{music_type}' -> {self.music_paths.get(music_type)})")

    def play_heroic(self, volume=0.5):
        if not self.music_enabled or settings.get("music_muted", False):
            return
        intro_file    = self.music_paths.get('heroic_intro')
        loop_file     = self.music_paths.get('heroic_loop')
        fallback_file = self.music_paths.get('ingame')
        has_loop      = loop_file and os.path.exists(loop_file)
        try:
            self.current_music_base_volume = volume
            if intro_file and os.path.exists(intro_file):
                pygame.mixer.music.stop()
                pygame.mixer.music.load(intro_file)
                pygame.mixer.music.set_volume(max(0.0, min(1.0, volume * settings.get("music_volume", 70) / 100.0)))
                pygame.mixer.music.set_endevent(MUSIC_LOOP_HANDOFF_EVENT)
                pygame.mixer.music.play(0)
                self.current_music = intro_file
                if has_loop:
                    self.pending_loop_file = loop_file
                elif fallback_file and os.path.exists(fallback_file):
                    self.pending_loop_file = fallback_file
                    print("heroic_loop missing, play plain old shit after intro")
                else:
                    self.pending_loop_file = None
                print(f"This slaps! heroic_intro music is FIRE!: {os.path.basename(intro_file)}")
            elif has_loop:
                pygame.mixer.music.stop()
                pygame.mixer.music.set_endevent()
                pygame.mixer.music.load(loop_file)
                pygame.mixer.music.set_volume(max(0.0, min(1.0, volume * settings.get("music_volume", 70) / 100.0)))
                pygame.mixer.music.play(-1)
                self.current_music = loop_file
                self.pending_loop_file = None
            else:
                print("No heroic intro or loop found, bruh, back to our regular programming then...")
                self.pending_loop_file = None
                self.play_music('ingame', loop=True, volume=volume)
        except Exception as e:
            print(f"The fuck did you do? My party said that {e}")
            print(f"  (was trying to load heroic_intro/heroic_loop)")

    def handle_event(self, event):
        if event.type == MUSIC_LOOP_HANDOFF_EVENT and self.pending_loop_file:
            loop_file = self.pending_loop_file
            is_fallback = loop_file == self.music_paths.get('ingame')
            self.pending_loop_file = None
            try:
                pygame.mixer.music.set_endevent()
                pygame.mixer.music.load(loop_file)
                pygame.mixer.music.play(-1)
                self.current_music = loop_file
                label = "ingame (fallback)" if is_fallback else "heroic_loop"
                print(f"This slaps! {label} music is FIRE!: {os.path.basename(loop_file)}")
            except Exception as e:
                print(f"The fuck did you do? My party said that {e}")

    def _play_effect_sound(self):
        try:
            sample_rate = 22050
            duration = 0.5
            frequency = 440

            n_samples = int(round(duration * sample_rate))
            buf = bytearray(n_samples * 2)

            for i in range(n_samples):
                sample = int(32767.0 * 0.5 * (1.0 + math.sin(2 * math.pi * frequency * i / sample_rate)))
                buf[2 * i] = sample & 0xff
                buf[2 * i + 1] = (sample >> 8) & 0xff

            sound = pygame.mixer.Sound(buffer=bytes(buf))
            sound.set_volume(0.3 * settings.get("sfx_volume", 70) / 100.0)
            sound.play()
        except:
            pass

    def play_pause_sound(self):
        if not self.music_enabled or settings.get("music_muted", False):
            return
        try:
            if self._pause_sound is None:
                pause_file = self.music_paths.get('pause_sfx')
                if pause_file and os.path.exists(pause_file):
                    self._pause_sound = pygame.mixer.Sound(pause_file)
                else:
                    sample_rate = 22050
                    duration = 0.5
                    frequency = 440
                    n_samples = int(round(duration * sample_rate))
                    buf = bytearray(n_samples * 2)
                    for i in range(n_samples):
                        sample = int(32767.0 * 0.5 * (1.0 + math.sin(2 * math.pi * frequency * i / sample_rate)))
                        buf[2 * i] = sample & 0xff
                        buf[2 * i + 1] = (sample >> 8) & 0xff
                    self._pause_sound = pygame.mixer.Sound(buffer=bytes(buf))
            self._pause_sound.set_volume(0.3 * settings.get("sfx_volume", 70) / 100.0)
            self._pause_sound.play()
        except Exception:
            self._pause_sound = None
            self._play_effect_sound()

    def play_achievement_sound(self, volume=0.45):
        if not self.music_enabled or settings.get("music_muted", False):
            return
        try:
            sample_rate = 22050
            notes = [(784.0, 0.075), (988.0, 0.075), (1319.0, 0.17)]
            samples = []
            for freq, dur in notes:
                n = max(1, int(sample_rate * dur))
                for i in range(n):
                    t = i / n
                    env = min(1.0, t / 0.06) * ((1.0 - t) ** 1.4)
                    samples.append(int(21000 * env * math.sin(2 * math.pi * freq * i / sample_rate)))
            buf = bytearray(len(samples) * 4)
            for i, s in enumerate(samples):
                lo = s & 0xff
                hi = (s >> 8) & 0xff
                buf[4 * i]     = lo
                buf[4 * i + 1] = hi
                buf[4 * i + 2] = lo
                buf[4 * i + 3] = hi
            sound = pygame.mixer.Sound(buffer=bytes(buf))
            sound.set_volume(volume * settings.get("sfx_volume", 70) / 100.0)
            sound.play()
        except Exception as e:
            print(f"Achievement jingle borked: {e}")

    def set_music_volume(self, percent):
        percent = max(0, min(100, int(percent)))
        settings["music_volume"] = percent
        try:
            pygame.mixer.music.set_volume(
                max(0.0, min(1.0, self.current_music_base_volume * percent / 100.0))
            )
        except Exception:
            pass

    def stop_music(self):
        pygame.mixer.music.set_endevent()
        self.pending_loop_file = None
        pygame.mixer.music.stop()
        self.current_music = None

    def fadeout_music(self, duration=1000):
        pygame.mixer.music.set_endevent()
        self.pending_loop_file = None
        pygame.mixer.music.fadeout(duration)
        self.current_music = None


music_manager = MusicManager()

_boot_data    = load_save()
ACTIVE_SEED   = _boot_data["seed"]
_earned_apples = _boot_data.get("apples", set())
_sa_bests     = {t: _boot_data.get(f"sa_best_{t}", 0) for t in SA_TARGETS}
_shrink_best  = _boot_data.get("shrink_best", 0)
_dm_best_ms   = _boot_data.get("dm_best_ms", 0)
_pacifist_best = _boot_data.get("pacifist_best", 0)
_trust_best    = _boot_data.get("trust_best", 0)
_chaos_best    = _boot_data.get("chaos_best", 0)
_rewind_best   = _boot_data.get("rewind_best", 0)
_seen_tips     = _boot_data.get("seen_tips", set())
if ACTIVE_SEED:
    print(f" Seeding active: '{ACTIVE_SEED}' (int={_seed_int()}) ===")
else:
    print("No seed active — random bullshit GO! ")
print(f"Apples earned: {sorted(_earned_apples)} | SA bests: {_sa_bests} ")

settings = {
    "music_muted":    _boot_data.get("music_muted",    False),
    "wrap_around":    _boot_data.get("wrap_around",    False),
    "light_mode":     _boot_data.get("light_mode",     False),
    "grid_opacity":   _boot_data.get("grid_opacity",   0),
    "control_scheme": _boot_data.get("control_scheme", "wasd_arrows"),
    "show_timer":     _boot_data.get("show_timer",     False),
    "fps_limit":      _boot_data.get("fps_limit",      60),
    "music_volume":   _boot_data.get("music_volume",   70),
    "sfx_volume":     _boot_data.get("sfx_volume",     70),
    "hardcore":       _boot_data.get("hardcore",       False),
    "double_food":    _boot_data.get("double_food",    True),
    "fog_of_war":     _boot_data.get("fog_of_war",      False),
    "start_length":   _boot_data.get("start_length",    3),
    "snake_pattern":  _boot_data.get("snake_pattern",   True),
    "bg_style":       _boot_data.get("bg_style",        "plain"),
    "colorblind_mode":  _boot_data.get("colorblind_mode",  False),
    "reduced_flashing": _boot_data.get("reduced_flashing", False),
    "high_contrast": _boot_data.get("high_contrast", False),
    "mouse_controls": _boot_data.get("mouse_controls", False),
    "show_fps":       _boot_data.get("show_fps", False),
    "tutorial_seen": _boot_data.get("tutorial_seen", False),
    "tutorial_notice_shown": _boot_data.get("tutorial_notice_shown", False),
}

def _normalize_settings():
    if settings.get("grid_opacity") not in (0, 127, 255):
        settings["grid_opacity"] = 0
    if settings.get("fps_limit") not in (0, 30, 60, 120):
        settings["fps_limit"] = 60
    if settings.get("control_scheme") not in ("wasd_arrows", "ijkl", "arrows_only", "spacebar"):
        settings["control_scheme"] = "wasd_arrows"
    if settings.get("bg_style") not in ("plain", "vignette", "diagonal"):
        settings["bg_style"] = "plain"
    try:
        settings["music_volume"] = max(0, min(100, int(settings.get("music_volume", 70))))
    except (TypeError, ValueError):
        settings["music_volume"] = 70
    try:
        settings["sfx_volume"] = max(0, min(100, int(settings.get("sfx_volume", 70))))
    except (TypeError, ValueError):
        settings["sfx_volume"] = 70
    if settings.get("start_length") not in (3, 5, 8, 12, 16):
        settings["start_length"] = 3
    if settings.get("hardcore", False):
        settings["wrap_around"] = False

_normalize_settings()

def _reload_state_from_save():
    global ACTIVE_SEED, _earned_apples, _sa_bests, _shrink_best, _dm_best_ms
    global _pacifist_best, _trust_best, _chaos_best, _rewind_best, _seen_tips
    data = load_save()
    ACTIVE_SEED    = data["seed"]
    _earned_apples = data.get("apples", set())
    _sa_bests      = {t: data.get(f"sa_best_{t}", 0) for t in SA_TARGETS}
    _shrink_best   = data.get("shrink_best", 0)
    _dm_best_ms    = data.get("dm_best_ms", 0)
    _pacifist_best = data.get("pacifist_best", 0)
    _trust_best    = data.get("trust_best", 0)
    _chaos_best    = data.get("chaos_best", 0)
    _rewind_best   = data.get("rewind_best", 0)
    _seen_tips     = data.get("seen_tips", set())
    settings["music_muted"]    = data.get("music_muted", False)
    settings["wrap_around"]    = data.get("wrap_around", False)
    settings["light_mode"]     = data.get("light_mode", False)
    settings["grid_opacity"]   = data.get("grid_opacity", 0)
    settings["control_scheme"] = data.get("control_scheme", "wasd_arrows")
    settings["show_timer"]     = data.get("show_timer", False)
    settings["fps_limit"]      = data.get("fps_limit", 60) if data.get("fps_limit", 60) in (0, 30, 60, 120) else 60
    settings["music_volume"]   = max(0, min(100, data.get("music_volume", 70)))
    settings["sfx_volume"]     = max(0, min(100, data.get("sfx_volume", 70)))
    settings["hardcore"]       = data.get("hardcore", False)
    settings["double_food"]    = data.get("double_food", True)
    settings["fog_of_war"]     = data.get("fog_of_war", False)
    settings["start_length"]   = max(1, min(100, data.get("start_length", 3)))
    settings["snake_pattern"]  = data.get("snake_pattern", True)
    settings["colorblind_mode"]  = data.get("colorblind_mode", False)
    settings["reduced_flashing"] = data.get("reduced_flashing", False)
    settings["high_contrast"] = data.get("high_contrast", False)
    settings["mouse_controls"] = data.get("mouse_controls", False)
    settings["show_fps"]       = data.get("show_fps", False)
    settings["tutorial_seen"] = data.get("tutorial_seen", False)
    settings["tutorial_notice_shown"] = data.get("tutorial_notice_shown", False)
    settings["bg_style"]       = data.get("bg_style", "plain")
    _normalize_settings()
    return data

def _pick_file(mode="open"):
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        if mode == "open":
            path = filedialog.askopenfilename(
                title="Select your save.txt",
                filetypes=[("TXT saves", "*.txt"), ("All files", "*.*")],
            )
        else:
            path = filedialog.asksaveasfilename(
                title="Export your save",
                defaultextension=".txt",
                filetypes=[("Save file", "*.txt")],
            )
    finally:
        root.destroy()
    return path or None

def import_save_file():
    try:
        path = _pick_file("open")
    except Exception as e:
        print(f"Import dialog failed: {e}")
        return None
    if not path:
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        save_path = _get_save_path()
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(content)
        _invalidate_save_cache()
        _reload_state_from_save()
        print(f"Save imported from {path}, a regular i see!")
        return True
    except Exception as e:
        print(f"Import failed: {e}")
        return False

def export_save_file():
    try:
        path = _pick_file("save")
    except Exception as e:
        print(f"Export dialog failed: {e}")
        return None
    if not path:
        return None
    try:
        import shutil
        shutil.copyfile(_get_save_path(), path)
        print(f"Save exported to {path}, see you soon!")
        return True
    except Exception as e:
        print(f"Export failed: {e}")
        return False

def fuse_save_files(path_a, path_b):
    try:
        data_a = load_save(path_a)
        data_b = load_save(path_b)
        fused  = fuse_save_data(data_a, data_b)
        _, fused = check_achievements(fused)
        save_save(fused)
        _reload_state_from_save()
        print(f"Fused '{path_a}' + '{path_b}' into current save")
        return True
    except Exception as e:
        print(f"Fuse failed: {e}")
        return False

pygame.joystick.init()

_joysticks = {}

def _refresh_joysticks():
    global _joysticks
    _joysticks = {}
    for i in range(pygame.joystick.get_count()):
        j = pygame.joystick.Joystick(i)
        j.init()
        _joysticks[i] = j
        print(f"Joystick {i}: {j.get_name()}")

_refresh_joysticks()

def _joy_direction(joy_id):
    j = _joysticks.get(joy_id)
    if j is None:
        return None
    DEAD = 0.55

    if j.get_numhats() > 0:
        hx, hy = j.get_hat(0)
        if hx == 1:  return "RIGHT"
        if hx == -1: return "LEFT"
        if hy == 1:  return "UP"
        if hy == -1: return "DOWN"

    n = j.get_numbuttons()
    for up_b, down_b, left_b, right_b in [(11, 12, 13, 14), (12, 13, 14, 15)]:
        if right_b < n and j.get_button(right_b): return "RIGHT"
        if left_b  < n and j.get_button(left_b):  return "LEFT"
        if up_b    < n and j.get_button(up_b):    return "UP"
        if down_b  < n and j.get_button(down_b):  return "DOWN"

    ax = j.get_axis(0) if j.get_numaxes() > 0 else 0.0
    ay = j.get_axis(1) if j.get_numaxes() > 1 else 0.0
    if abs(ax) > DEAD or abs(ay) > DEAD:
        if abs(ax) >= abs(ay):
            return "RIGHT" if ax > 0 else "LEFT"
        else:
            return "DOWN" if ay > 0 else "UP"

    return None

def _joy_x_pressed(event, joy_id):
    if event.type != pygame.JOYBUTTONDOWN:
        return False
    if event.joy != joy_id:
        return False
    return event.button in (0, 2)

def _joy_is_debug_btn(event):
    return event.type == pygame.JOYBUTTONDOWN and event.button == 3

def _joy_is_panel_btn(event):
    return event.type == pygame.JOYBUTTONDOWN and event.button in (4, 8)

def _joy_is_pause_btn(event):
    return event.type == pygame.JOYBUTTONDOWN and event.button in (6, 7, 9)


def _cheat_key_open(event):
    if event.type != pygame.KEYDOWN:
        return False
    return event.key == pygame.K_BACKQUOTE or event.unicode in ('`', 'ё', 'Ё')


class CheatConsole:
    def __init__(self):
        self.open    = False
        self.buf     = []
        self.message = ""
        self.msg_until_ms = 0

    def toggle(self):
        self.open = not self.open
        if self.open:
            self.buf = []
            self.message = ""

    def feed_event(self, event, dispatch):
        if not self.open:
            return None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.open = False
                return None
            elif event.key == pygame.K_RETURN:
                code = "".join(self.buf).strip()
                self.buf = []
                if code in dispatch:
                    result = dispatch[code]()
                    self.message = result if isinstance(result, str) else "Cheat activated."
                elif code:
                    self.message = f"Ok dude, that is not a cheat code"
                self.msg_until_ms = pygame.time.get_ticks() + 2500
                return code
            elif event.key == pygame.K_BACKSPACE:
                if self.buf:
                    self.buf.pop()
            elif event.key == pygame.K_BACKQUOTE or event.unicode in ('`', 'ё', 'Ё'):
                self.open = False
            else:
                ch = event.unicode
                if ch and ch.isprintable() and ch not in ('`', 'ё', 'Ё') and len(self.buf) < 40:
                    self.buf.append(ch)
        return None

    def draw(self, screen_w, screen_h):
        if not self.open:
            return
        font_hint = get_font("ui", 16)
        bw, bh = 560, 90
        bx = (screen_w - bw) // 2
        by = screen_h - 160
        overlay = pygame.Surface((bw, bh), pygame.SRCALPHA)
        overlay.fill((10, 10, 20, 230))
        screen.blit(overlay, (bx, by))
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)
        cursor = "|" if (pygame.time.get_ticks() // 400) % 2 == 0 else " "
        txt_s = render_fit("ui", "> " + "".join(self.buf) + cursor, COLORS["green"],
                            bw - 24, 26, min_size=14)
        screen.blit(txt_s, (bx + 12, by + 14))
        hint_s = font_hint.render("ENTER to submit  //  ESC or ` to close", True, (140, 140, 160))
        screen.blit(hint_s, (bx + 12, by + bh - 24))
        now_ms = pygame.time.get_ticks()
        if self.message and now_ms < self.msg_until_ms:
            msg_s = font_hint.render(self.message, True, COLORS["yummers"])
            screen.blit(msg_s, msg_s.get_rect(center=(screen_w // 2, by - 18)))


_SPACEBAR_CYCLE = ["RIGHT", "DOWN", "LEFT", "UP"]
_spacebar_idx   = 0   # current step in cycle

_MOUSE_SWIPE_THRESHOLD = 32
_mouse_motion_accum = [0, 0]

def _reset_mouse_motion():
    _mouse_motion_accum[0] = 0
    _mouse_motion_accum[1] = 0

def _mouse_motion_direction(rel):
    if not settings.get("mouse_controls", False):
        return None
    _mouse_motion_accum[0] += rel[0]
    _mouse_motion_accum[1] += rel[1]
    ax, ay = abs(_mouse_motion_accum[0]), abs(_mouse_motion_accum[1])
    if max(ax, ay) < _MOUSE_SWIPE_THRESHOLD:
        return None
    if ax >= ay:
        direction = "RIGHT" if _mouse_motion_accum[0] > 0 else "LEFT"
    else:
        direction = "DOWN" if _mouse_motion_accum[1] > 0 else "UP"
    _reset_mouse_motion()
    return direction

def get_key_directions():
    scheme = settings["control_scheme"]
    if scheme == "wasd_arrows":
        return {
            ord("w"): "UP",    ord("s"): "DOWN",
            ord("a"): "LEFT",  ord("d"): "RIGHT",
            pygame.K_UP: "UP", pygame.K_DOWN: "DOWN",
            pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT",
        }
    elif scheme == "ijkl":
        return {
            ord("i"): "UP",  ord("k"): "DOWN",
            ord("j"): "LEFT", ord("l"): "RIGHT",
        }
    elif scheme == "arrows_only":
        return {
            pygame.K_UP: "UP", pygame.K_DOWN: "DOWN",
            pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT",
        }
    else:  # spacebar — handled separately in the game loop
        return {}

# Wanna set a background? Put a picture at (e.g. "nasassets/bg.png").
# Leave as None for the default black screen theme that is perfectly replaceable by in-game themes.
BACKGROUND_IMAGE_PATH = None   # <-- put your image path here

_background_surface = None

def _load_background():
    global _background_surface
    if BACKGROUND_IMAGE_PATH is None:
        _background_surface = None
        return
    try:
        img = pygame.image.load(BACKGROUND_IMAGE_PATH).convert()
        _background_surface = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        print(f"Background is here: {BACKGROUND_IMAGE_PATH}")
    except Exception as e:
        print(f"Background load fucked: {e}")
        _background_surface = None

_load_background()

def get_bg_color():
    return pygame.Color(255, 255, 255) if settings["light_mode"] else COLORS["black"]

def _pulse(ms, divisor):
    if settings.get("reduced_flashing", False):
        return 0.5
    return 0.5 + 0.5 * math.sin(ms / divisor)

_grid_surface_cache = {"key": None, "surf": None}

def draw_fps_counter():
    if not settings.get("show_fps", False):
        return
    fps = clock.get_fps()
    font = get_font("ui", 16)
    label = f"FPS: {fps:.1f}"
    x = 8
    y = 8
    shadow = font.render(label, True, (0, 0, 0))
    text = font.render(label, True, _ui_text_color())
    screen.blit(shadow, (x + 1, y + 1))
    screen.blit(text, (x, y))


def _get_grid_surface(grid_alpha, light_mode):
    key = (grid_alpha, light_mode, settings.get("high_contrast", False))
    if _grid_surface_cache["key"] == key:
        return _grid_surface_cache["surf"]
    if settings.get("high_contrast", False):
        grid_rgb = (0, 0, 0) if light_mode else (255, 255, 255)
        grid_alpha = min(grid_alpha, 48)
    else:
        grid_rgb = (180, 180, 180) if light_mode else (60, 60, 60)
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    for x in range(0, GRID_WIDTH + 1, CELL_SIZE):
        pygame.draw.line(surf, (*grid_rgb, grid_alpha), (x, 0), (x, GRID_HEIGHT), 1)
    for y in range(0, GRID_HEIGHT + 1, CELL_SIZE):
        pygame.draw.line(surf, (*grid_rgb, grid_alpha), (0, y), (GRID_WIDTH, y), 1)
    _grid_surface_cache["key"]  = key
    _grid_surface_cache["surf"] = surf
    return surf

_bg_style_surface_cache = {"key": None, "surf": None}

def _build_vignette_surface(base_color, light_mode):
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surf.fill(base_color)
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
    max_r = math.hypot(cx, cy)
    steps = 28
    max_alpha = 90
    accent = (0, 0, 0) if light_mode else (255, 255, 255)
    for i in range(steps, -1, -1):
        r = max_r * (i / steps)
        frac = i / steps
        alpha = int(max_alpha * frac) if light_mode else int(max_alpha * (1 - frac))
        pygame.draw.circle(overlay, (*accent, alpha), (cx, cy), int(r))
    surf.blit(overlay, (0, 0))
    return surf

def _build_diagonal_surface(base_color, light_mode):
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surf.fill(base_color)
    shade = tuple((c + 16) if c < 128 else (c - 16) for c in base_color)
    band_w = 46
    period = 170
    x = -SCREEN_HEIGHT
    while x < SCREEN_WIDTH + SCREEN_HEIGHT:
        pts = [
            (x, SCREEN_HEIGHT), (x + SCREEN_HEIGHT, 0),
            (x + SCREEN_HEIGHT + band_w, 0), (x + band_w, SCREEN_HEIGHT),
        ]
        pygame.draw.polygon(surf, shade, pts)
        x += period
    return surf

def _get_bg_style_surface(style, base_color, light_mode):
    key = (style, base_color, light_mode)
    if _bg_style_surface_cache["key"] == key:
        return _bg_style_surface_cache["surf"]
    if style == "vignette":
        surf = _build_vignette_surface(base_color, light_mode)
    elif style == "diagonal":
        surf = _build_diagonal_surface(base_color, light_mode)
    else:
        surf = None
    _bg_style_surface_cache["key"]  = key
    _bg_style_surface_cache["surf"] = surf
    return surf

def draw_background():
    bg_style = settings.get("bg_style", "plain")
    if _background_surface is not None and not settings["light_mode"]:
        screen.blit(_background_surface, (0, 0))
    elif bg_style != "plain":
        styled = _get_bg_style_surface(bg_style, tuple(get_bg_color())[:3], settings["light_mode"])
        if styled is not None:
            screen.blit(styled, (0, 0))
        else:
            screen.fill(get_bg_color())
    else:
        screen.fill(get_bg_color())

    grid_alpha = settings["grid_opacity"]   # 0, 127, or 255
    if grid_alpha > 0:
        screen.blit(_get_grid_surface(grid_alpha, settings["light_mode"]), (0, 0))

debug_overlay_visible = False

_debug_font = None
def draw_debug_overlay(tick_accum=None, tick_accum1=None, tick_accum2=None,
                       is_multiplayer=False):
    global _debug_font
    if _debug_font is None:
        _debug_font = get_font("ui", 16)
    font = _debug_font
    diff_label = next((k for k, v in DIFFICULTY_LEVELS.items() if v == DIFFICULTY), "Unknown?")

    lines = [
        f"",
        f"",
        f"F5 to hide | F6 FPS",
        f"FPS:         {clock.get_fps():.1f}",
        f"FPS tracker:  {'ON' if settings.get("show_fps", False) else "OFF"} (F6)",
        f"Difficulty: {diff_label} ({DIFFICULTY})",
        f"Food pos:   {food_pos}",
        f"Wrap-around: {'ON' if settings['wrap_around'] else 'off'}",
        f"Music muted: {'YES' if settings['music_muted'] else 'no'}",
        f"Are you cool?:  sure...",
    ]

    if not is_multiplayer:
        lines += [
            f"Snake len:  {len(snake_body)}",
            f"Direction:  {direction}",
            f"Tick accum: {tick_accum:.3f}" if tick_accum is not None else "Tick accum: n/a",
            f"Burst:      {'ACTIVE' if burst1['active'] else 'off'}",
            f"Burst end:  {burst1['end_ms']}ms",
            f"Leftover:   {leftover['pos'] if leftover else None}",
            f"if you see this, write to:",
            f"skulldozer@duck.com",
        ]
    else:
        lines += [
            f"P1 len:     {len(snake1_body)}  dir: {direction1}",
            f"P1 accum:   {tick_accum1:.3f}" if tick_accum1 is not None else "P1 accum: n/a",
            f"P1 burst:   {'ACTIVE' if burst1['active'] else 'off'}",
            f"P2 len:     {len(snake2_body)}  dir: {direction2}",
            f"P2 accum:   {tick_accum2:.3f}" if tick_accum2 is not None else "P2 accum: n/a",
            f"P2 burst:   {'ACTIVE' if burst2['active'] else 'off'}",
            f"Leftover:   {leftover['pos'] if leftover else None}",
            f"if you see this, write to: ",
            f"skulldozer@duck.com",
        ]

    panel_w = 320
    line_h  = 18
    panel_h = len(lines) * line_h + 8
    panel   = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    panel.fill((0, 0, 0, 180))
    screen.blit(panel, (0, 0))

    for i, line in enumerate(lines):
        color = (0, 255, 0) if i == 0 else (200, 200, 200)
        surf  = font.render(line, True, color)
        if surf.get_width() > panel_w - 8:
            surf = font.render(line[:40] + "...", True, color)
        screen.blit(surf, (4, 4 + i * line_h))

snake_pos = [0, 0]
snake_body = []
food_pos = [0, 0]
food_spawn = True
food2_pos = [0, 0]
direction = "RIGHT"
change_to = direction
score = 0

snake1_pos = [0, 0]
snake1_body = []
snake2_pos = [0, 0]
snake2_body = []
direction1 = "RIGHT"
change_to1 = direction1
direction2 = "LEFT"
change_to2 = direction2
score1 = 0
score2 = 0

LEFTOVER_LINGER_MS  = 8000   
BURST_DURATION_MS   = 4000   
BURST_MULTIPLIER    = 2.0    

leftover = None

burst1 = {"active": False, "end_ms": 0}
burst2 = {"active": False, "end_ms": 0}

def reset_single_game():
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, _food_call_counter
    _food_call_counter = 0
    start_x = (SCREEN_WIDTH // (2 * CELL_SIZE)) * CELL_SIZE
    start_y = (SCREEN_HEIGHT // (2 * CELL_SIZE)) * CELL_SIZE
    snake_pos = [start_x, start_y]
    start_len = max(1, settings.get("start_length", 3))
    snake_body = [[start_x - i * CELL_SIZE, start_y] for i in range(start_len)]
    direction = "RIGHT"
    change_to = direction
    score = 0
    food_pos = spawn_food(snake_body)
    food2_pos = spawn_food(snake_body + [food_pos]) if settings.get("double_food", True) else food_pos
    food_spawn = True
    leftover = None
    burst1["active"] = False
    burst1["end_ms"] = 0
    df_tag = "double food ON" if settings.get("double_food", True) else "double food off"
    if ACTIVE_SEED:
        print(f"=== Game Started with seed='{ACTIVE_SEED}' | {df_tag} | counter reset ===")
    else:
        print(f"=== Game Start | no seed | {df_tag} ===")

def reset_multiplayer_game():
    global snake1_pos, snake1_body, snake2_pos, snake2_body, food_pos, food2_pos, food_spawn
    global direction1, change_to1, direction2, change_to2, score1, score2
    global leftover, burst1, burst2, _food_call_counter
    _food_call_counter = 0

    start_x1 = (SCREEN_WIDTH // (4 * CELL_SIZE)) * CELL_SIZE
    start_y = (SCREEN_HEIGHT // (2 * CELL_SIZE)) * CELL_SIZE
    snake1_pos = [start_x1, start_y]
    start_len = max(1, settings.get("start_length", 3))
    snake1_body = [[start_x1 - i * CELL_SIZE, start_y] for i in range(start_len)]
    direction1 = "RIGHT"
    change_to1 = direction1
    score1 = 0

    start_x2 = (3 * SCREEN_WIDTH // (4 * CELL_SIZE)) * CELL_SIZE
    snake2_pos = [start_x2, start_y]
    snake2_body = [[start_x2 + i * CELL_SIZE, start_y] for i in range(start_len)]
    direction2 = "LEFT"
    change_to2 = direction2
    score2 = 0

    all_snake_positions = snake1_body + snake2_body
    food_pos = spawn_food(all_snake_positions)
    food2_pos = spawn_food(all_snake_positions + [food_pos]) if settings.get("double_food", True) else food_pos
    food_spawn = True
    leftover = None
    burst1["active"] = False;  burst1["end_ms"] = 0
    burst2["active"] = False;  burst2["end_ms"] = 0
    if ACTIVE_SEED:
        print(f"MP game started | seed='{ACTIVE_SEED}' int={_seed_int()} | food counter reset ===")
    else:
        print("=== MP game started | no seed — random bullshit go! ===")

def spawn_food(snake_bodies):
    global _food_call_counter
    occupied = set(map(tuple, snake_bodies))
    cols = (GRID_WIDTH // CELL_SIZE) - 1
    rows = (GRID_HEIGHT // CELL_SIZE) - 1
    total_cells = cols * rows

    if len(occupied) >= total_cells:
        print("WARNING: Bro i`m full af! Where do I put my food???")
        return list(snake_bodies[0]) if snake_bodies else [CELL_SIZE, CELL_SIZE]

    if ACTIVE_SEED:
        rng = random.Random((_seed_int() ^ (_food_call_counter * 2654435761)) & 0xFFFFFFFF)
    else:
        rng = random

    _food_call_counter += 1

    for _attempt in range(total_cells * 2):
        new_pos = [
            rng.randrange(1, (GRID_WIDTH // CELL_SIZE)) * CELL_SIZE,
            rng.randrange(1, (GRID_HEIGHT // CELL_SIZE)) * CELL_SIZE
        ]
        if tuple(new_pos) not in occupied:
            return new_pos

    print("WARNING: Uhhhh, yeah IDK where to put KFC boxes anymore, let me look..")
    for col in range(1, GRID_WIDTH // CELL_SIZE):
        for row in range(1, GRID_HEIGHT // CELL_SIZE):
            candidate = [col * CELL_SIZE, row * CELL_SIZE]
            if tuple(candidate) not in occupied:
                return candidate

def draw_leftover(lv, now_ms):
    if lv is None:
        return
    age  = now_ms - lv["born"]
    frac = 1.0 - (age / LEFTOVER_LINGER_MS)
    speed = 50 + 250 * (1.0 - frac)
    pulse = _pulse(now_ms, speed)
    r = int((180 + 75 * pulse) * frac)
    g = int(80 * frac)
    b = int(20 * frac)
    alpha = int(frac * 210)

    size   = max(4, int(CELL_SIZE * 0.6 * (0.8 + 0.2 * pulse)))
    offset = (CELL_SIZE - size) // 2
    x, y   = lv["pos"]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    surf.fill((r, g, b, alpha))
    screen.blit(surf, (x + offset, y + offset))

def show_score(choice, color, font, size, score1=None, score2=None, game_start_ms=None):
    txt_color = (30, 30, 30) if settings["light_mode"] else color
    score_font = get_font(font, size)
    if choice == 1:
        if score2 is None:
            score_text = f"Score: {score1}"
            score_surface = score_font.render(score_text, True, txt_color)
            screen.blit(score_surface, (10, 10))
        else:
            score1_surface = score_font.render(f"P1: {score1}", True, COLORS["head"])
            screen.blit(score1_surface, (10, 10))
            score2_surface = score_font.render(f"P2: {score2}", True, COLORS["head2"])
            screen.blit(score2_surface, (10, 40))

        version_str = VERSION_STR
        if ACTIVE_SEED:
            version_str += f"  [S:{_seed_display()}]"
        info_surface = score_font.render(version_str, True, txt_color if not ACTIVE_SEED else COLORS["purpleguy"])
        info_rect = info_surface.get_rect(topright=(SCREEN_WIDTH - 10, 10))
        screen.blit(info_surface, info_rect)

        if (settings["show_timer"] or settings["hardcore"]) and game_start_ms is not None:
            elapsed_s = (pygame.time.get_ticks() - game_start_ms) / 1000.0
            mins  = int(elapsed_s) // 60
            secs  = int(elapsed_s) % 60
            ms    = int((elapsed_s - int(elapsed_s)) * 100)
            timer_str = f"[T] {mins:02d}:{secs:02d}.{ms:02d}"
            t_color = (255, 60, 60) if settings["hardcore"] else txt_color
            t_surf = score_font.render(timer_str, True, t_color)
            t_rect = t_surf.get_rect(topright=(SCREEN_WIDTH - 10, 35))
            screen.blit(t_surf, t_rect)
    else:
        if score2 is None:
            score_text = f"{VERSION_STR} | End Score: {score1}"
            score_surface = score_font.render(score_text, True, txt_color)
            screen.blit(score_surface, (SCREEN_WIDTH//2 - 250, SCREEN_HEIGHT * 4 // 5))
        else:
            score_text = f"{VERSION_STR} | How cool! Two guys playing! | P1: {score1} | P2: {score2}"
            score_surface = score_font.render(score_text, True, txt_color)
            screen.blit(score_surface, (SCREEN_WIDTH//2 - 300, SCREEN_HEIGHT * 4 // 5))

def _pixel_fill_effect_calm():
    music_manager.play_music('effect', loop=False, volume=0.5)
    font = get_font("title", 50)
    bg_col = tuple(get_bg_color())[:3]
    base = screen.copy()
    fade_ms = 500
    start = pygame.time.get_ticks()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        t = min(1.0, (pygame.time.get_ticks() - start) / fade_ms)
        screen.blit(base, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*bg_col, int(255 * t)))
        screen.blit(overlay, (0, 0))
        if t > 0.4:
            text_surface = font.render("GAME OVER", True, COLORS["red"])
            text_surface.set_alpha(min(255, int((t - 0.4) / 0.6 * 255)))
            screen.blit(text_surface, text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        pygame.display.flip()
        _hwl_tick(60)
        if t >= 1.0:
            break
    pygame.time.delay(300)
    music_manager.stop_music()

def pixel_fill_effect():
    if settings.get("reduced_flashing", False):
        _pixel_fill_effect_calm()
        return
    music_manager.play_music('effect', loop=False, volume=0.5)

    pixels = []
    pixel_size = 10

    for x in range(0, SCREEN_WIDTH, pixel_size):
        for y in range(0, SCREEN_HEIGHT, pixel_size):
            pixels.append((x, y))

    random.shuffle(pixels)

    drawn_pixels = 0
    font = get_font("title", 50)
    game_over_text = font.render("GAME OVER", True, COLORS["red"])
    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

    fill_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    fill_surf.fill(get_bg_color())

    while drawn_pixels < len(pixels):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        batch_size = min(PIXEL_EFFECT_SPEED, len(pixels) - drawn_pixels)
        for i in range(batch_size):
            x, y = pixels[drawn_pixels + i]
            color = (random.randint(100, 255), random.randint(0, 100), random.randint(0, 100))
            pygame.draw.rect(fill_surf, color, (x, y, pixel_size, pixel_size))

        drawn_pixels += batch_size

        screen.blit(fill_surf, (0, 0))

        if drawn_pixels > len(pixels) * 0.7:
            text_alpha = min(255, int((drawn_pixels / len(pixels)) * 255 * 2))
            text_surface = font.render("GAME OVER", True, COLORS["red"])
            text_surface.set_alpha(text_alpha)
            screen.blit(text_surface, game_over_rect)

        pygame.display.flip()
        _hwl_tick(60)

    pygame.time.delay(300)
    music_manager.stop_music()

def pause_menu(is_multiplayer=False, mode_label=None, cheat_state=None):
    # Hardcore is explicitly unpausable; enforce it centrally so every mode agrees.
    if settings.get("hardcore", False):
        return False
    title_font = get_font("title", 72)
    if mode_label is None:
        mode_label = "Multiplayer" if is_multiplayer else "Single Player"
    sel = 0
    nav_active = False
    _joy_axis_last = {}
    resume_rect = pygame.Rect(0, 0, 0, 0)
    quit_rect = pygame.Rect(0, 0, 0, 0)
    desktop_rect = pygame.Rect(0, 0, 0, 0)
    frozen_bg = screen.copy()
    cheat_buffer = ""
    cheat_popup_until = 0
    cheat_popup_text = ""

    # One pause click sound per pause-menu entry. It is a real SFX channel sound,
    # so the current music continues underneath it.
    music_manager.play_pause_sound()

    while True:
        lm = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 100) if lm else (0, 0, 0, 128))
        screen.blit(overlay, (0, 0))
        mouse_pos = pygame.mouse.get_pos()

        title_s = title_font.render("Paused", True, txt)
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150)))

        r_hover = resume_rect.collidepoint(mouse_pos)
        q_hover = quit_rect.collidepoint(mouse_pos)
        d_hover = desktop_rect.collidepoint(mouse_pos)
        cols = [COLORS["green"], COLORS["red"], COLORS["red"]]
        labels = ["Resume", "Quit to Menu", "Quit to Desktop"]
        rects = [resume_rect, quit_rect, desktop_rect]
        y_positions = [SCREEN_HEIGHT // 2 - 40, SCREEN_HEIGHT // 2 + 45, SCREEN_HEIGHT // 2 + 130]
        for i, (label, rect, y, col) in enumerate(zip(labels, rects, y_positions, cols)):
            hover = rect.collidepoint(mouse_pos)
            surf = render_fit("menu", label, col if (nav_active and sel == i) or hover else txt,
                              SCREEN_WIDTH - 80, 72, min_size=27)
            rects[i] = surf.get_rect(center=(SCREEN_WIDTH // 2, y))
            screen.blit(surf, rects[i])
        resume_rect, quit_rect, desktop_rect = rects

        if cheat_popup_until > pygame.time.get_ticks():
            popup_w, popup_h = 420, 120
            popup_x = (SCREEN_WIDTH - popup_w) // 2
            popup_y = SCREEN_HEIGHT // 2 + 185
            popup = pygame.Surface((popup_w, popup_h), pygame.SRCALPHA)
            popup.fill((0, 0, 0, 210))
            screen.blit(popup, (popup_x, popup_y))
            pygame.draw.rect(screen, COLORS["purpleguy"], (popup_x, popup_y, popup_w, popup_h), 2)
            popup_s = render_fit("menu", cheat_popup_text, COLORS["white"], popup_w - 30, 42, min_size=20)
            screen.blit(popup_s, popup_s.get_rect(center=(SCREEN_WIDTH // 2, popup_y + 42)))
            status = "Large apples: ON" if cheat_state and cheat_state.get("badapple", False) else "Large apples: OFF"
            status_s = get_font("ui", 18).render(status, True, dim)
            screen.blit(status_s, status_s.get_rect(center=(SCREEN_WIDTH // 2, popup_y + 83)))

        info_s = get_font("ui", 16).render(
            f"Mode: {mode_label}. Wow, hello over there!", True, dim)
        screen.blit(info_s, info_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)))

        for event in pygame.event.get():

            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if resume_rect.collidepoint(event.pos):
                    music_manager.play_pause_sound(); return False
                elif quit_rect.collidepoint(event.pos):
                    music_manager.play_pause_sound(); return True
                elif desktop_rect.collidepoint(event.pos):
                    music_manager.play_pause_sound()
                    if confirm_quit_to_desktop():
                        pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if cheat_state is not None and not is_multiplayer:
                    cheat_key = pygame.key.name(event.key).lower()
                    if len(cheat_key) == 1 and cheat_key.isalpha():
                        cheat_buffer = (cheat_buffer + cheat_key)[-8:]
                        if cheat_buffer == "badapple":
                            cheat_state["badapple"] = not cheat_state.get("badapple", False)
                            cheat_popup_text = "Bad reference."
                            cheat_popup_until = pygame.time.get_ticks() + 1400
                            cheat_buffer = ""
                            music_manager.play_pause_sound()
                if event.key == pygame.K_ESCAPE:
                    music_manager.play_pause_sound(); return False
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(0, "paused")
                elif event.key == pygame.K_RETURN:
                    if sel == 0:
                        music_manager.play_pause_sound(); return False
                    elif sel == 1:
                        music_manager.play_pause_sound(); return True
                    else:
                        music_manager.play_pause_sound()
                        if confirm_quit_to_desktop():
                            pygame.quit(); sys.exit()
                elif event.key in (pygame.K_UP, pygame.K_w):
                    sel = (sel - 1) % 3; nav_active = True
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    sel = (sel + 1) % 3; nav_active = True
                elif event.key == pygame.K_SPACE:
                    if sel == 0:
                        music_manager.play_pause_sound(); return False
                    elif sel == 1:
                        music_manager.play_pause_sound(); return True
                    else:
                        music_manager.play_pause_sound()
                        if confirm_quit_to_desktop():
                            pygame.quit(); sys.exit()
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button in (0, 2):
                    if sel == 0: return False
                    if sel == 1: return True
                    if confirm_quit_to_desktop(): pygame.quit(); sys.exit()
                if event.button == 1:
                    return False
            if event.type == pygame.JOYHATMOTION:
                if event.value[1] > 0: sel = (sel - 1) % 3; nav_active = True
                elif event.value[1] < 0: sel = (sel + 1) % 3; nav_active = True
            if event.type == pygame.JOYAXISMOTION:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur = event.value
                _joy_axis_last[event.axis] = cur
                if event.axis == 1:
                    if cur < -0.55 and prev >= -0.55: sel = (sel - 1) % 3; nav_active = True
                    elif cur > 0.55 and prev <= 0.55: sel = (sel + 1) % 3; nav_active = True

        draw_screenshot_flash()
        pygame.display.update()


def confirm_quit_to_desktop():
    sm_font = get_font("ui", 20)
    frozen_bg = screen.copy()
    while True:
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        bw, bh = 500, 220
        bx = (SCREEN_WIDTH - bw) // 2
        by = (SCREEN_HEIGHT - bh) // 2
        pygame.draw.rect(screen, (18, 18, 35), (bx, by, bw, bh))
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)
        q_s = render_fit("menu", "Are you sure though?", COLORS["white"], bw - 40, 48, min_size=20)
        screen.blit(q_s, q_s.get_rect(center=(SCREEN_WIDTH // 2, by + 60)))
        hint = sm_font.render("Click Yes or No", True, (140, 140, 160))
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, by + 110)))
        yes_s = render_fit("menu", "Yes", COLORS["red"], bw // 2 - 30, 62, min_size=24)
        no_s = render_fit("menu", "No", COLORS["green"], bw // 2 - 30, 62, min_size=24)
        yes_r = yes_s.get_rect(center=(SCREEN_WIDTH // 2 - 95, by + 170))
        no_r = no_s.get_rect(center=(SCREEN_WIDTH // 2 + 95, by + 170))
        mouse_pos = pygame.mouse.get_pos()
        if yes_r.collidepoint(mouse_pos): yes_s = render_fit("menu", "Yes", COLORS["yummers"], bw // 2 - 30, 62, min_size=24)
        if no_r.collidepoint(mouse_pos): no_s = render_fit("menu", "No", COLORS["yummers"], bw // 2 - 30, 62, min_size=24)
        screen.blit(yes_s, yes_r); screen.blit(no_s, no_r)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if yes_r.collidepoint(event.pos): return True
                if no_r.collidepoint(event.pos): return False

def confirm_quit_to_menu():
    sm_font = get_font("ui", 20)
    frozen_bg = screen.copy()
    while True:
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        bw, bh = 480, 210
        bx = (SCREEN_WIDTH  - bw) // 2
        by = (SCREEN_HEIGHT - bh) // 2
        pygame.draw.rect(screen, (18, 18, 35), (bx, by, bw, bh))
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)
        q_s = render_fit("menu", "Return to menu?", COLORS["white"], bw - 40, 62, min_size=24)
        screen.blit(q_s, q_s.get_rect(center=(SCREEN_WIDTH // 2, by + 55)))
        hint = sm_font.render("ENTER for Yes // ESC for No", True, (140, 140, 160))
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, by + 105)))
        mouse_pos = pygame.mouse.get_pos()
        yes_s  = render_fit("menu", "Yes", COLORS["red"]   if pygame.Rect(bx, by + 130, bw // 2, 60).collidepoint(mouse_pos) else COLORS["white"], bw // 2 - 30, 62, min_size=24)
        no_s   = render_fit("menu", "No",  COLORS["green"] if pygame.Rect(bx + bw // 2, by + 130, bw // 2, 60).collidepoint(mouse_pos) else COLORS["white"], bw // 2 - 30, 62, min_size=24)
        yes_r  = yes_s.get_rect(center=(SCREEN_WIDTH // 2 - 90, by + 165))
        no_r   = no_s.get_rect( center=(SCREEN_WIDTH // 2 + 90, by + 165))
        screen.blit(yes_s, yes_r); screen.blit(no_s, no_r)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if yes_r.collidepoint(event.pos): return True
                elif no_r.collidepoint(event.pos): return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: return True
                elif event.key == pygame.K_ESCAPE: return False

def save_score_screenshot(score, tag="game"):
    try:
        d = _get_screenshots_dir()
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_tag = re.sub(r"[^A-Za-z0-9_-]", "_", str(tag))[:40] or "game"
        safe_score = max(0, int(score))
        path = os.path.join(d, f"{safe_tag}_{safe_score}pts_{timestamp}.png")
        pygame.image.save(screen, path)
        print(f"Screenshot saved: {path}")
    except Exception as e:
        print(f"Screenshot failed: {e}")

def game_over_menu(is_multiplayer=False, score1=0, score2=0, high_score=0, winner=None,
                    score_display=None, best_display=None, is_new_best=None):
    music_manager.play_music('gameover', volume=0.6)
    sel = 0
    nav_active = False
    _joy_axis_last = {}
    shot_taken = False
    play_again_rect = pygame.Rect(0,0,0,0)
    exit_menu_rect  = pygame.Rect(0,0,0,0)
    exit_desk_rect  = pygame.Rect(0,0,0,0)

    while True:
        draw_background()
        mouse_pos = pygame.mouse.get_pos()
        lm  = settings["light_mode"]
        txt = _ui_text_color()

        title_surface = get_font("title", 100).render("Game Over", True, COLORS["red"])
        screen.blit(title_surface, title_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 180)))

        if is_multiplayer:
            if winner == "player1":   wt, wc = "Player 1 Wins!", COLORS["head"]
            elif winner == "player2": wt, wc = "Player 2 Wins!", COLORS["head2"]
            else:                     wt, wc = "T-T-Tie!", COLORS["purpleguy"]
            ws = get_font("title", 60).render(wt, True, wc)
            screen.blit(ws, ws.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80)))

        score_font = get_font("ui", 26)
        if is_multiplayer:
            sc_t = f"P1: {score1} | P2: {score2}"; sc_c = txt
        elif score_display is not None:
            sc_t = score_display
            sc_c = COLORS["purpleguy"] if is_new_best else txt
        else:
            sc_t = f"End Score: {score1}"
            sc_c = COLORS["purpleguy"] if score1 >= high_score and score1 > 0 else txt
        ss = score_font.render(sc_t, True, sc_c)
        score_rect = ss.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(ss, score_rect)

        cursor_y = score_rect.bottom + 30
        if not is_multiplayer:
            hs_font = get_font("ui", 22)
            if score_display is not None:
                new_best = bool(is_new_best)
                hs_t = "NEW HIGH SCORE!" if new_best else (best_display or "")
                hs_c = COLORS["purpleguy"] if new_best else txt
            elif score1 >= high_score and score1 > 0:
                hs_t, hs_c = "NEW HIGH SCORE!", COLORS["purpleguy"]
            else:
                hs_t, hs_c = f"Your highest ever score: {high_score}", txt
            hs_s = hs_font.render(hs_t, True, hs_c)
            hs_rect = hs_s.get_rect(center=(SCREEN_WIDTH // 2, cursor_y))
            screen.blit(hs_s, hs_rect)
            cursor_y = hs_rect.bottom + 34

        def btn_col(idx):
            cols = [COLORS["green"], COLORS["purpleguy"], COLORS["red"]]
            hover = [play_again_rect, exit_menu_rect, exit_desk_rect][idx].collidepoint(mouse_pos)
            return cols[idx] if (nav_active and sel == idx) or hover else txt

        pa_s  = render_fit("menu", "Play Again", btn_col(0), SCREEN_WIDTH - 80, 72, min_size=30)
        em_s  = render_fit("menu", "Main Menu",  btn_col(1), SCREEN_WIDTH - 80, 72, min_size=30)
        ed_s  = render_fit("menu", "Exit Game",  btn_col(2), SCREEN_WIDTH - 80, 72, min_size=30)
        play_again_rect = pa_s.get_rect(center=(SCREEN_WIDTH // 2, cursor_y + 40))
        exit_menu_rect  = em_s.get_rect(center=(SCREEN_WIDTH // 2, cursor_y + 120))
        exit_desk_rect  = ed_s.get_rect(center=(SCREEN_WIDTH // 2, cursor_y + 200))
        screen.blit(pa_s, play_again_rect)
        screen.blit(em_s, exit_menu_rect)
        screen.blit(ed_s, exit_desk_rect)

        if not shot_taken:
            shot_taken = True
            total_score = (score1 + score2) if is_multiplayer else score1
            save_score_screenshot(total_score, "mp" if is_multiplayer else "sp")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_again_rect.collidepoint(event.pos):
                    music_manager.stop_music(); return "play_again"
                elif exit_menu_rect.collidepoint(event.pos):
                    music_manager.stop_music(); return "main_menu"
                elif exit_desk_rect.collidepoint(event.pos):
                    pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):     sel = (sel - 1) % 3; nav_active = True
                elif event.key in (pygame.K_DOWN, pygame.K_s): sel = (sel + 1) % 3; nav_active = True
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    music_manager.stop_music()
                    if sel == 0: return "play_again"
                    elif sel == 1: return "main_menu"
                    else: pygame.quit(); sys.exit()
                elif event.key == pygame.K_1: music_manager.stop_music(); return "play_again"
                elif event.key in (pygame.K_2, pygame.K_m): music_manager.stop_music(); return "main_menu"
                elif event.key == pygame.K_3: pygame.quit(); sys.exit()
                elif event.key == pygame.K_F12: take_manual_screenshot(score1 + score2 if is_multiplayer else score1, "gameover")
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button in (0, 2):
                    music_manager.stop_music()
                    if sel == 0: return "play_again"
                    elif sel == 1: return "main_menu"
                    else: pygame.quit(); sys.exit()
                elif event.button == 1: music_manager.stop_music(); return "main_menu"
            if event.type == pygame.JOYHATMOTION:
                if event.value[1] > 0:   sel = (sel - 1) % 3; nav_active = True
                elif event.value[1] < 0: sel = (sel + 1) % 3; nav_active = True
            if event.type == pygame.JOYAXISMOTION:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur  = event.value
                _joy_axis_last[event.axis] = cur
                if event.axis == 1:
                    if cur < -0.55 and prev >= -0.55:  sel = (sel - 1) % 3; nav_active = True
                    elif cur > 0.55 and prev <= 0.55:  sel = (sel + 1) % 3; nav_active = True

        draw_achievement_toasts()
        draw_screenshot_flash()
        pygame.display.update()


def seed_input_overlay():
    global ACTIVE_SEED
    font_big  = get_font("ui", 36)
    font_med  = get_font("ui", 22)
    font_sm   = get_font("ui", 17)
    MAX_LEN   = 20
    buf       = list(ACTIVE_SEED)
    frozen_bg = screen.copy()

    while True:
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        bw, bh = 500, 220
        bx = (SCREEN_WIDTH  - bw) // 2
        by = (SCREEN_HEIGHT - bh) // 2
        pygame.draw.rect(screen, (20, 20, 40),  (bx, by, bw, bh))
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)

        title = font_big.render("Set Seed", True, COLORS["purpleguy"])
        screen.blit(title, (bx + bw//2 - title.get_width()//2, by + 18))

        hint = font_sm.render("Max 20 chars, enter to confirm, esc to cancel", True, (140,140,160))
        screen.blit(hint, (bx + bw//2 - hint.get_width()//2, by + 66))

        field_rect = pygame.Rect(bx + 30, by + 102, bw - 60, 44)
        pygame.draw.rect(screen, (10, 10, 25), field_rect)
        pygame.draw.rect(screen, COLORS["cyan"], field_rect, 1)
        text_str  = "".join(buf)
        cursor    = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else " "
        rendered  = render_fit("ui", text_str + cursor, COLORS["white"], field_rect.w - 16, 36, min_size=16)
        screen.blit(rendered, (field_rect.x + 8, field_rect.y + (field_rect.h - rendered.get_height()) // 2))

        now_ms = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()

        confirm_surf = font_med.render("[ confirm ]", True, COLORS["green"])
        clear_surf   = font_med.render("[ clear ]",   True, COLORS["red"])
        cancel_surf  = font_med.render("[ cancel ]",  True, (160,160,160))
        confirm_rect = confirm_surf.get_rect(center=(bx + bw//4,       by + bh - 30))
        clear_rect   = clear_surf.get_rect(  center=(bx + bw//2,       by + bh - 30))
        cancel_rect  = cancel_surf.get_rect( center=(bx + 3*bw//4,     by + bh - 30))

        if confirm_rect.collidepoint(mouse_pos):
            confirm_surf = font_med.render("[ confirm ]", True, COLORS["yummers"])
        if clear_rect.collidepoint(mouse_pos):
            clear_surf = font_med.render("[ clear ]", True, COLORS["yummers"])
        if cancel_rect.collidepoint(mouse_pos):
            cancel_surf = font_med.render("[ cancel ]", True, COLORS["yummers"])

        for surf, rect in [(confirm_surf, confirm_rect), (clear_surf, clear_rect), (cancel_surf, cancel_rect)]:
            screen.blit(surf, rect)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                    result = "".join(buf).strip()
                    ACTIVE_SEED = result
                    _d = load_save(); _d["seed"] = ACTIVE_SEED; save_save(_d)
                    if ACTIVE_SEED:
                        print(f"Seed set: '{ACTIVE_SEED}' (int={_seed_int()})")
                    else:
                        print("Seed cleared (ENTER with empty field)")
                    return ACTIVE_SEED
                elif event.key == pygame.K_ESCAPE:
                    print("Seed overlay cancelled — no change")
                    return ACTIVE_SEED
                elif event.key == pygame.K_BACKSPACE:
                    if buf:
                        buf.pop()
                else:
                    ch = event.unicode
                    if ch.isalnum() and len(buf) < MAX_LEN:
                        buf.append(ch)
            if event.type == pygame.MOUSEBUTTONDOWN:
                if confirm_rect.collidepoint(event.pos):
                    result = "".join(buf).strip()
                    ACTIVE_SEED = result
                    _d = load_save(); _d["seed"] = ACTIVE_SEED; save_save(_d)
                    if ACTIVE_SEED:
                        print(f"Seed set: '{ACTIVE_SEED}' (int={_seed_int()})")
                    else:
                        print("Seed confirmed as empty (cleared)")
                    return ACTIVE_SEED
                elif clear_rect.collidepoint(event.pos):
                    buf = []
                    ACTIVE_SEED = ""
                    _d = load_save(); _d["seed"] = ""; save_save(_d)
                    print("Seed cleared")
                    return ""
                elif cancel_rect.collidepoint(event.pos):
                    print("Seed overlay cancelled — no changes")
                    return ACTIVE_SEED


def draw_apple(cx, cy, size, filled):
    if filled:
        pygame.draw.circle(screen, (200, 45, 45), (cx, cy + size // 10), size // 2)
        pygame.draw.rect(screen, (110, 75, 35), (cx - 1, cy - size // 2, 3, size // 4))
        leaf_pts = [(cx + 1, cy - size // 2 + 2), (cx + size // 3, cy - size // 3), (cx + 2, cy - size // 5)]
        pygame.draw.polygon(screen, (55, 175, 55), leaf_pts)
        pygame.draw.circle(screen, (255, 155, 155), (cx - size // 5, cy - size // 10), max(2, size // 5))
    else:
        pygame.draw.circle(screen, (70, 70, 70), (cx, cy + size // 10), size // 2, 2)
        pygame.draw.rect(screen, (55, 55, 55), (cx - 1, cy - size // 2, 3, size // 4))

def draw_apple_shrink(cx, cy, size, filled):
    r = size // 2
    pts = []
    for i in range(4):
        angle = math.pi / 4 + i * math.pi / 2
        pts.append((cx + int(r * math.cos(angle)), cy + int(r * math.sin(angle))))
    if filled:
        pygame.draw.polygon(screen, (255, 140, 0), pts)
        pygame.draw.polygon(screen, (255, 200, 80), pts, 2)
        pygame.draw.circle(screen, (255, 220, 120), (cx - size // 6, cy - size // 6), max(2, size // 6))
    else:
        pygame.draw.polygon(screen, (90, 60, 10), pts, 2)

def draw_apple_dm(cx, cy, size, filled):
    r = size // 2
    pts = []
    for i in range(6):
        angle = -math.pi / 2 + i * math.pi / 3
        pts.append((cx + int(r * math.cos(angle)), cy + int(r * math.sin(angle))))
    if filled:
        pygame.draw.polygon(screen, (0, 200, 200), pts)
        pygame.draw.polygon(screen, (120, 255, 255), pts, 2)
        pygame.draw.circle(screen, (180, 255, 255), (cx - size // 6, cy - size // 6), max(2, size // 6))
    else:
        pygame.draw.polygon(screen, (20, 80, 80), pts, 2)

def draw_food_pickup(pos, shape_fn=draw_apple, size_scale=1.0):
    cx = pos[0] + CELL_SIZE // 2
    cy = pos[1] + CELL_SIZE // 2
    size = max(4, int(CELL_SIZE * size_scale))
    shape_fn(cx, cy, size, True)


def sa_success_screen(target, elapsed_ms, is_new_best, is_new_apple):
    music_manager.stop_music()
    music_manager.play_music("effect", loop=False, volume=0.7)
    font_huge = get_font("title", 110)
    font_med  = get_font("ui", 28)
    font_sm   = get_font("ui", 20)
    secs = elapsed_ms / 1000.0
    time_str = f"{int(secs // 60):02d}:{secs % 60:05.2f}"
    while True:
        draw_background()
        mouse_pos = pygame.mouse.get_pos()
        now_ms = pygame.time.get_ticks()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        pulse = _pulse(now_ms, 300.0)
        comp_col = (int(80 + 175 * pulse), int(200 + 55 * pulse), 80)
        title_s = font_huge.render("You did it!", True, comp_col)
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 210)))
        tgt_s = render_fit("title", f"Score Attack  —  Target: {target}", txt, SCREEN_WIDTH - 60, 58, min_size=24)
        screen.blit(tgt_s, tgt_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120)))
        time_col = COLORS["purpleguy"] if is_new_best else txt
        time_s = font_med.render(f"Time:  {time_str}", True, time_col)
        screen.blit(time_s, time_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60)))
        if is_new_best:
            nb_s = font_sm.render("New Best!", True, COLORS["yummers"])
            screen.blit(nb_s, nb_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
        apple_y = SCREEN_HEIGHT // 2 + 30
        if is_new_apple:
            draw_apple(SCREEN_WIDTH // 2, apple_y, 36, True)
            ap_s = font_sm.render("Apple Earned!", True, (220, 80, 80))
            screen.blit(ap_s, ap_s.get_rect(center=(SCREEN_WIDTH // 2, apple_y + 40)))
        pa_s   = render_fit("menu", "Play Again", txt, SCREEN_WIDTH - 80, 54, min_size=24)
        ch_s   = render_fit("menu", "Back to SP Mode", txt, SCREEN_WIDTH - 80, 54, min_size=24)
        mn_s   = render_fit("menu", "Main Menu", txt, SCREEN_WIDTH - 80, 54, min_size=24)
        pa_r   = pa_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 110))
        ch_r   = ch_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 175))
        mn_r   = mn_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 240))
        if pa_r.collidepoint(mouse_pos): pa_s = render_fit("menu", "Play Again", COLORS["green"], SCREEN_WIDTH - 80, 54, min_size=24)
        if ch_r.collidepoint(mouse_pos): ch_s = render_fit("menu", "Back to SP Mode", COLORS["cyan"], SCREEN_WIDTH - 80, 54, min_size=24)
        if mn_r.collidepoint(mouse_pos): mn_s = render_fit("menu", "Main Menu", COLORS["red"], SCREEN_WIDTH - 80, 54, min_size=24)
        screen.blit(pa_s, pa_r); screen.blit(ch_s, ch_r); screen.blit(mn_s, mn_r)
        draw_achievement_toasts()
        draw_screenshot_flash()
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if pa_r.collidepoint(event.pos): return "play_again"
                elif ch_r.collidepoint(event.pos): return "modes"
                elif mn_r.collidepoint(event.pos): return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE): return "play_again"
                elif event.key == pygame.K_ESCAPE: return "modes"
                elif event.key == pygame.K_F12: take_manual_screenshot(target, "scoreattack")
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button in (0, 2): return "play_again"
                elif event.button == 1:    return "modes"


def sp_mode_select():
    global _earned_apples, _sa_bests, _shrink_best, _dm_best_ms
    global _pacifist_best, _trust_best, _chaos_best
    font_title = get_font("title", 60)
    font_mode  = get_font("title", 28)
    font_desc  = get_font("ui", 16)
    font_sm    = get_font("ui", 15)
    font_back  = get_font("ui", 26)
    sel = 0
    sa_sel = 0
    nav_active = False
    _joy_axis_last = {}
    NUM_COLS = 4
    col_w = SCREEN_WIDTH // NUM_COLS
    row_h = (SCREEN_HEIGHT - 100) // 2
    PAD   = 10
    HEADER_Y = 100

    def _mode_col(color):
        if not lm:
            return color
        luma = 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]
        if luma < 170:
            return color
        return tuple(max(0, int(c * 0.55)) for c in color)

    MODES = [
        {"key": "endless",  "label": "Endless",      "color": COLORS["green"],
         "desc": ["Survive as long", "as possible."]},
        {"key": "sa",       "label": "Score Attack",  "color": COLORS["yummers"],
         "desc": ["Race to a", "target score!"]},
        {"key": "shrink",   "label": "Shrink",        "color": (255, 140, 0),
         "desc": ["Snake shrinks after 5s.", "every 0,5s periods"]},
        {"key": "deathmatch","label": "Deathmatch",   "color": COLORS["cyan"],
         "desc": ["Walls close in.", "Last as long as you can."]},
        {"key": "pacifist", "label": "Pacifist %",    "color": (255, 120, 120),
         "desc": ["+1 score every 3s.", "Touching food kills you."]},
        {"key": "trust",    "label": "Trust Issues",  "color": (120, 200, 255),
         "desc": ["Mash a direction", "to turn. 4 apples."]},
        {"key": "chaos",    "label": "Chaos Mode",    "color": (220, 100, 240),
         "desc": ["Some settings", "shuffle every 10 seconds."]},
        {"key": "rewind",   "label": "Rewind",        "color": (150, 210, 255),
         "desc": ["Time travel 10s back.", "10 charges per life."]},
    ]

    while True:
        draw_background()
        mouse_pos = pygame.mouse.get_pos()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()

        title_s = font_title.render("Single Player", True, COLORS["green"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 45)))

        back_col = COLORS["purpleguy"] if pygame.Rect(0, 0, 160, 46).collidepoint(mouse_pos) else dim
        back_s = font_back.render("< Back", True, back_col)
        back_r = back_s.get_rect(topleft=(22, 14))
        screen.blit(back_s, back_r)
        back_hit = pygame.Rect(0, 0, back_r.right + 10, 50)

        for c in range(1, NUM_COLS):
            pygame.draw.line(screen, (60, 60, 80), (c * col_w, HEADER_Y), (c * col_w, SCREEN_HEIGHT - 10), 1)
        pygame.draw.line(screen, (60, 60, 80), (0, HEADER_Y + row_h), (SCREEN_WIDTH, HEADER_Y + row_h), 1)

        cell_rects  = []
        sa_card_rects = {}
        for i, mode in enumerate(MODES):
            col = i % NUM_COLS
            row = i // NUM_COLS
            cx  = col * col_w + col_w // 2
            top = HEADER_Y + row * row_h
            cell_rect = pygame.Rect(col * col_w, top, col_w, row_h)
            cell_rects.append(cell_rect)

            disabled = mode.get("disabled", False) or (mode["key"] == "trust" and settings.get("mouse_controls", False))
            joy_sel  = (not disabled) and nav_active and sel == i
            hovering = (not disabled) and (joy_sel or cell_rect.collidepoint(mouse_pos))

            if hovering:
                hs = pygame.Surface((col_w, row_h), pygame.SRCALPHA)
                hs.fill((255, 255, 255, 10) if not lm else (0, 0, 0, 12))
                screen.blit(hs, (col * col_w, top))
            if joy_sel:
                pygame.draw.rect(screen, _mode_col(mode["color"]), (col * col_w + 3, top + 3, col_w - 6, row_h - 6), 2)

            label_s = render_fit("title", mode["label"], _mode_col(mode["color"]), col_w - 16, 28, min_size=15)
            screen.blit(label_s, label_s.get_rect(center=(cx, top + 40)))

            desc_lines = mode["desc"]
            if mode["key"] == "trust" and settings.get("mouse_controls", False):
                desc_lines = ["Unavailable due to current", "settings: Mouse Controls."]
            for di, dline in enumerate(desc_lines):
                ds = render_fit("ui", dline, txt if not disabled else dim, col_w - 16, 16, min_size=11)
                screen.blit(ds, ds.get_rect(center=(cx, top + 82 + di * 22)))

            if disabled:
                continue

            if mode["key"] == "endless":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                hi = load_high_score()
                hs_s = render_fit("ui", f"High Score: {hi}", COLORS["purpleguy"], col_w - 16, 15, min_size=11)
                screen.blit(hs_s, hs_s.get_rect(midbottom=(cx, play_r.top - 4)))

            elif mode["key"] == "sa":
                card_w, card_h = 88, 70
                gap = 8
                total_w = 3 * card_w + 2 * gap
                cx0 = cx - total_w // 2
                card_y = top + row_h - card_h - 10
                for ci, t in enumerate(SA_TARGETS):
                    ccx = cx0 + ci * (card_w + gap)
                    cr  = pygame.Rect(ccx, card_y, card_w, card_h)
                    sa_card_rects[t] = cr
                    card_hover = (joy_sel and ci == sa_sel) or cr.collidepoint(mouse_pos)
                    bg_c = (38, 38, 20) if not card_hover else (55, 50, 15)
                    if lm: bg_c = (238, 238, 238) if not card_hover else (255, 250, 215)
                    pygame.draw.rect(screen, bg_c, cr, border_radius=6)
                    pygame.draw.rect(screen, (230, 200, 0) if card_hover else (60, 60, 80), cr, 2, border_radius=6)
                    ns = get_font("ui_bold", 22, bold=True).render(str(t), True, COLORS["yummers"] if card_hover else txt)
                    screen.blit(ns, ns.get_rect(center=(ccx + card_w // 2, card_y + 18)))
                    draw_apple(ccx + card_w // 2, card_y + 42, 14, t in _earned_apples)
                    best_ms = _sa_bests.get(t, 0)
                    if best_ms > 0:
                        bs = best_ms / 1000.0
                        bstr = f"{int(bs // 60):02d}:{bs % 60:05.2f}"
                    else:
                        bstr = "—"
                    bs_s = render_fit("ui", bstr, COLORS["purpleguy"] if t in _earned_apples else dim, card_w - 6, 15, min_size=10)
                    screen.blit(bs_s, bs_s.get_rect(midbottom=(ccx + card_w // 2, card_y + card_h - 4)))

            elif mode["key"] == "shrink":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                sb_s = render_fit("ui", f"Best: {_shrink_best}" if _shrink_best > 0 else "No record yet",
                                   (255, 140, 0) if _shrink_best > 0 else dim, col_w - 16, 15, min_size=11)
                sb_r = sb_s.get_rect(midbottom=(cx, play_r.top - 4))
                screen.blit(sb_s, sb_r)
                draw_apple_shrink(cx, sb_r.top - 20, 22, _shrink_best > 0)

            elif mode["key"] == "deathmatch":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                if _dm_best_ms > 0:
                    ds2 = _dm_best_ms / 1000.0
                    dm_str = f"Best: {int(ds2 // 60):02d}:{ds2 % 60:05.2f}"
                else:
                    dm_str = "No record yet"
                db_s = render_fit("ui", dm_str, COLORS["cyan"] if _dm_best_ms > 0 else dim, col_w - 16, 15, min_size=11)
                db_r = db_s.get_rect(midbottom=(cx, play_r.top - 4))
                screen.blit(db_s, db_r)
                draw_apple_dm(cx, db_r.top - 20, 22, _dm_best_ms > 0)

            elif mode["key"] == "pacifist":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                pb_s = render_fit("ui", f"Best: {_pacifist_best}" if _pacifist_best > 0 else "No record yet",
                                   (255, 120, 120) if _pacifist_best > 0 else dim, col_w - 16, 15, min_size=11)
                screen.blit(pb_s, pb_s.get_rect(midbottom=(cx, play_r.top - 4)))

            elif mode["key"] == "trust":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                tb_s = render_fit("ui", f"Best: {_trust_best}" if _trust_best > 0 else "No record yet",
                                   (120, 200, 255) if _trust_best > 0 else dim, col_w - 16, 15, min_size=11)
                screen.blit(tb_s, tb_s.get_rect(midbottom=(cx, play_r.top - 4)))

            elif mode["key"] == "chaos":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                cb_s = render_fit("ui", f"Best: {_chaos_best}" if _chaos_best > 0 else "No record yet",
                                   (220, 100, 240) if _chaos_best > 0 else dim, col_w - 16, 15, min_size=11)
                screen.blit(cb_s, cb_s.get_rect(midbottom=(cx, play_r.top - 4)))

            elif mode["key"] == "rewind":
                play_col = _mode_col(mode["color"]) if hovering else dim
                play_s = render_fit("menu", "[ Play ]", play_col, col_w - 16, 30, min_size=14)
                play_r = play_s.get_rect(midbottom=(cx, top + row_h - PAD))
                screen.blit(play_s, play_r)
                rb_s = render_fit("ui", f"Best: {_rewind_best}" if _rewind_best > 0 else "No record yet",
                                   (150, 210, 255) if _rewind_best > 0 else dim, col_w - 16, 15, min_size=11)
                screen.blit(rb_s, rb_s.get_rect(midbottom=(cx, play_r.top - 4)))

        draw_achievement_toasts()
        draw_screenshot_flash()
        pygame.display.update()
        _hwl_tick(60)

        def _dispatch(k):
            music_manager.stop_music()
            if k == "endless":      return ("endless",)
            elif k == "sa":         return ("sa", SA_TARGETS[sa_sel])
            elif k == "shrink":     return ("shrink",)
            elif k == "deathmatch": return ("deathmatch",)
            elif k == "pacifist":   return ("pacifist",)
            elif k == "trust":      return ("trust",)
            elif k == "chaos":      return ("chaos",)
            elif k == "rewind":     return ("rewind",)
            return None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F12:
                    take_manual_screenshot(0, "modes")
                elif event.key == pygame.K_ESCAPE:
                    return "back"
                elif event.key == pygame.K_LEFT:
                    if nav_active and sel == 1: sa_sel = (sa_sel - 1) % 3
                    else: sel = (sel - 1) % len(MODES); nav_active = True
                elif event.key == pygame.K_RIGHT:
                    if nav_active and sel == 1: sa_sel = (sa_sel + 1) % 3
                    else: sel = (sel + 1) % len(MODES); nav_active = True
                elif event.key == pygame.K_UP:
                    sel = (sel - NUM_COLS) % len(MODES); nav_active = True
                elif event.key == pygame.K_DOWN:
                    sel = (sel + NUM_COLS) % len(MODES); nav_active = True
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if not (MODES[sel].get("disabled", False) or (MODES[sel]["key"] == "trust" and settings.get("mouse_controls", False))):
                        result = _dispatch(MODES[sel]["key"])
                        if result: return result
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button in (0, 2):
                    if not (MODES[sel].get("disabled", False) or (MODES[sel]["key"] == "trust" and settings.get("mouse_controls", False))):
                        result = _dispatch(MODES[sel]["key"])
                        if result: return result
                elif event.button == 1:
                    return "back"
            if event.type == pygame.JOYHATMOTION:
                if event.value[0] == -1:
                    if nav_active and sel == 1: sa_sel = (sa_sel - 1) % 3
                    else: sel = (sel - 1) % len(MODES); nav_active = True
                elif event.value[0] == 1:
                    if nav_active and sel == 1: sa_sel = (sa_sel + 1) % 3
                    else: sel = (sel + 1) % len(MODES); nav_active = True
                elif event.value[1] == 1:  sel = (sel - NUM_COLS) % len(MODES); nav_active = True
                elif event.value[1] == -1: sel = (sel + NUM_COLS) % len(MODES); nav_active = True
            if event.type == pygame.JOYAXISMOTION:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur  = event.value
                _joy_axis_last[event.axis] = cur
                if event.axis == 0:
                    if cur < -0.55 and prev >= -0.55:
                        if nav_active and sel == 1: sa_sel = (sa_sel - 1) % 3
                        else: sel = (sel - 1) % len(MODES); nav_active = True
                    elif cur > 0.55 and prev <= 0.55:
                        if nav_active and sel == 1: sa_sel = (sa_sel + 1) % 3
                        else: sel = (sel + 1) % len(MODES); nav_active = True
                elif event.axis == 1:
                    if cur < -0.55 and prev >= -0.55: sel = (sel - NUM_COLS) % len(MODES); nav_active = True
                    elif cur > 0.55 and prev <= 0.55: sel = (sel + NUM_COLS) % len(MODES); nav_active = True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_hit.collidepoint(event.pos):
                    return "back"
                for i, cr in enumerate(cell_rects):
                    if cr.collidepoint(event.pos) and not (MODES[i].get("disabled", False) or (MODES[i]["key"] == "trust" and settings.get("mouse_controls", False))):
                        k = MODES[i]["key"]
                        if k == "sa":
                            for t, tcr in sa_card_rects.items():
                                if tcr.collidepoint(event.pos):
                                    music_manager.stop_music()
                                    return ("sa", t)
                            music_manager.stop_music()
                            return ("sa", SA_TARGETS[0])
                        result = _dispatch(k)
                        if result: return result


def score_attack_game(target):
    _reset_mouse_motion()
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, debug_overlay_visible, _spacebar_idx
    global _earned_apples, _sa_bests
    _log_mode_launch(f"Score Attack ({target})")
    record_mode_start("sa", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_music("ingame", loop=True, volume=0.5)
    reset_single_game()
    _spacebar_idx = 0
    draw_countdown()
    tick_accum    = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms = pygame.time.get_ticks()
    while True:
        now_ms = pygame.time.get_ticks()
        if score >= target:
            elapsed_ms = now_ms - game_start_ms
            data       = load_save()
            old_best   = data.get(f"sa_best_{target}", 0)
            is_new_best  = (old_best == 0 or elapsed_ms < old_best)
            is_new_apple = target not in data.get("apples", set())
            if is_new_best:
                data[f"sa_best_{target}"] = elapsed_ms
                _sa_bests[target] = elapsed_ms
            data.setdefault("apples", set()).add(target)
            _earned_apples.add(target)
            save_save(data)
            record_game_stats(elapsed_ms, score)
            check_achievements()
            print(f"SA done! target was {target}, it took {elapsed_ms}ms, Now, its ={is_new_best} and ={is_new_apple}")
            result = sa_success_screen(target, elapsed_ms, is_new_best, is_new_apple)
            if result == "play_again":
                reset_single_game()
                music_manager.current_music = None
                music_manager.play_music("ingame", loop=True, volume=0.5)
                draw_countdown()
                tick_accum = 0.0; game_start_ms = pygame.time.get_ticks()
                dt_ms = 1000.0 / 60.0
                continue
            elif result == "modes":
                return "modes"
            return "menu"
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if not settings["hardcore"]:
                        if pause_menu(is_multiplayer=False, mode_label=f"SP Score Attack ({target})"): return "menu"
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    kd = get_key_directions()
                    if event.key in kd: change_to = kd[event.key]
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if not settings["hardcore"]:
                        if pause_menu(is_multiplayer=False, mode_label=f"SP Score Attack ({target})"): return "menu"
                elif event.key == pygame.K_m:
                    if not settings["hardcore"]:
                        if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = False
                    if not settings["hardcore"]:
                        quit_to_menu = pause_menu(is_multiplayer=False, mode_label=f"SP Score Attack ({target})")
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = False
                if not settings["hardcore"]:
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label=f"SP Score Attack ({target})")
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"
        if burst1["active"] and now_ms >= burst1["end_ms"]:
            burst1["active"] = False
        if leftover is not None and now_ms - leftover["born"] >= LEFTOVER_LINGER_MS:
            leftover = None
        if settings["hardcore"] and leftover is not None:
            leftover = None
        eff = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0)
        tick_accum += eff * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            pressed = pygame.key.get_pressed()
            kd = get_key_directions()
            for k, d in kd.items():
                if pressed[k] and d != opposites[direction]:
                    change_to = d
                    break
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]: direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]; snake_pos[1] += mv[direction][1]
            if settings["wrap_around"] and not settings["hardcore"]:
                gw = (SCREEN_WIDTH  // CELL_SIZE) * CELL_SIZE
                gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                if snake_pos[0] < 0:      snake_pos[0] = gw - CELL_SIZE
                elif snake_pos[0] >= gw:  snake_pos[0] = 0
                if snake_pos[1] < 0:      snake_pos[1] = gh - CELL_SIZE
                elif snake_pos[1] >= gh:  snake_pos[1] = 0
            snake_body.insert(0, list(snake_pos))
            ate = False
            if snake_pos == food_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + ([food2_pos] if settings.get("double_food", True) else [])), "born": now_ms}
                food_pos = spawn_food(snake_body + ([food2_pos] if settings['double_food'] else []))
            elif settings["double_food"] and snake_pos == food2_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + [food_pos]), "born": now_ms}
                food2_pos = spawn_food(snake_body + [food_pos])
            if not ate: snake_body.pop()
            if leftover is not None and snake_pos == leftover["pos"]:
                if not settings["hardcore"]:
                    burst1["active"] = True; burst1["end_ms"] = now_ms + BURST_DURATION_MS
                leftover = None
        wall_kill = not settings["wrap_around"]
        game_over = (
            (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                            snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
            any(seg == snake_pos for seg in snake_body[1:])
        )
        if game_over:
            print(f"SA died. target={target} score={score}/{target}")
            record_game_stats(now_ms - game_start_ms, score)
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=load_high_score())
            if result == "play_again":
                reset_single_game()
                music_manager.current_music = None
                music_manager.play_music("ingame", loop=True, volume=0.5)
                draw_countdown()
                tick_accum = 0.0; game_start_ms = pygame.time.get_ticks()
                dt_ms = 1000.0 / 60.0
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()
        draw_background()
        draw_leftover(leftover, now_ms)
        draw_snake(snake_pos, snake_body, direction, True, burst_active=burst1["active"])
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)
        draw_food_pickup(food_pos, draw_apple, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple, 0.75)
        if burst1["active"]:
            remaining = max(0, burst1["end_ms"] - now_ms)
            pulse = _pulse(now_ms, 80.0)
            bf = get_font("ui", 22)
            bs = bf.render(f"Burst active for {remaining/1000:.1f}s", True, (int(255*pulse), 200, 0))
            screen.blit(bs, (10, 60))
        if settings["hardcore"]:
            hf = get_font("ui", 18)
            screen.blit(hf.render("HARDCORE MODE", True, (255, 40, 40)), (10, 35))
        elapsed_s = (now_ms - game_start_ms) / 1000.0
        m2 = int(elapsed_s) // 60; s2 = int(elapsed_s) % 60; cs = int((elapsed_s - int(elapsed_s)) * 100)
        hud_str = f"TARGET:  {score} / {target}   |   {m2:02d}:{s2:02d}.{cs:02d}"
        hud_s = render_fit_live("ui", hud_str, COLORS["yummers"], SCREEN_WIDTH - 40, 24, min_size=14)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))
        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        version_str = VERSION_STR
        if ACTIVE_SEED: version_str += f"  [S:{_seed_display()}]"
        vs = get_font("ui", 20).render(version_str, True, COLORS["purpleguy"] if ACTIVE_SEED else (140,140,140))
        screen.blit(vs, vs.get_rect(topright=(SCREEN_WIDTH - 10, 10)))
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)

def shrink_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, debug_overlay_visible, _spacebar_idx
    global _shrink_best
    _log_mode_launch("Shrink")
    record_mode_start("shrink", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_heroic(volume=0.5)
    reset_single_game()
    _spacebar_idx = 0
    draw_countdown()

    # Hunger timing uses monotonic seconds, independent of FPS and game movement ticks.
    HUNGER_GRACE_SECONDS = 5.0
    HUNGER_SHRINK_SECONDS = 1.0
    last_food_time = time.monotonic()
    next_hunger_shrink_time = None
    tick_accum         = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms      = pygame.time.get_ticks()

    def _pause_shrink():
        nonlocal last_food_time, next_hunger_shrink_time
        pause_started = time.monotonic()
        result = pause_menu(is_multiplayer=False, mode_label="Shrink")
        paused_for = time.monotonic() - pause_started
        last_food_time += paused_for
        if next_hunger_shrink_time is not None:
            next_hunger_shrink_time += paused_for
        return result

    while True:
        now_ms = pygame.time.get_ticks()
        now_seconds = time.monotonic()

        for event in pygame.event.get():
            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if _pause_shrink(): return "menu"
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    kd = get_key_directions()
                    if event.key in kd: change_to = kd[event.key]
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if _pause_shrink(): return "menu"
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = _pause_shrink()
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = _pause_shrink()
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"

        hunger_elapsed = now_seconds - last_food_time
        if hunger_elapsed >= HUNGER_GRACE_SECONDS:
            if next_hunger_shrink_time is None:
                next_hunger_shrink_time = last_food_time + HUNGER_GRACE_SECONDS + HUNGER_SHRINK_SECONDS
            if now_seconds >= next_hunger_shrink_time:
                # Remove at most one segment per real-time second. Do not "catch up"
                # by shrinking once per frame after a long pause or a delayed frame.
                next_hunger_shrink_time = now_seconds + HUNGER_SHRINK_SECONDS
                if len(snake_body) > 1:
                    snake_body.pop()
                else:
                    data = load_save()
                    if score > data.get("shrink_best", 0):
                        data["shrink_best"] = score
                        _shrink_best = score
                        save_save(data)
                    record_game_stats(now_ms - game_start_ms, score)
                    record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
                    pixel_fill_effect()
                    result = game_over_menu(is_multiplayer=False, score1=score, high_score=_shrink_best)
                    if result == "play_again":
                        reset_single_game()
                        _spacebar_idx = 0
                        music_manager.play_heroic(volume=0.5)
                        draw_countdown()
                        tick_accum = 0.0
                        dt_ms = 1000.0 / 60.0
                        last_food_time = time.monotonic()
                        next_hunger_shrink_time = None
                        game_start_ms = pygame.time.get_ticks()
                        continue
                    elif result == "main_menu":
                        return "menu"
                    else:
                        pygame.quit(); sys.exit()

        effective_difficulty = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0)
        tick_accum += effective_difficulty * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]:
                direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]
            snake_pos[1] += mv[direction][1]
            if settings["wrap_around"] and not settings["hardcore"]:
                gw = (SCREEN_WIDTH // CELL_SIZE) * CELL_SIZE
                gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                if snake_pos[0] < 0:
                    snake_pos[0] = gw - CELL_SIZE
                elif snake_pos[0] >= gw:
                    snake_pos[0] = 0
                if snake_pos[1] < 0:
                    snake_pos[1] = gh - CELL_SIZE
                elif snake_pos[1] >= gh:
                    snake_pos[1] = 0
            snake_body.insert(0, list(snake_pos))

            ate = False
            if snake_pos == food_pos:
                score += 1; ate = True
                last_food_time = now_seconds
                next_hunger_shrink_time = None
                snake_body.append(snake_body[-1][:])
                food_pos = spawn_food(snake_body + ([food2_pos] if settings['double_food'] else []))
            elif settings["double_food"] and snake_pos == food2_pos:
                score += 1; ate = True
                last_food_time = now_seconds
                next_hunger_shrink_time = None
                snake_body.append(snake_body[-1][:])
                food2_pos = spawn_food(snake_body + [food_pos])
            if not ate:
                snake_body.pop()

        wall_kill = not settings["wrap_around"]
        game_over = (
            (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                            snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
            any(seg == snake_pos for seg in snake_body[1:])
        )
        if game_over:
            data = load_save()
            if score > data.get("shrink_best", 0):
                data["shrink_best"] = score
                _shrink_best = score
                save_save(data)
            record_game_stats(now_ms - game_start_ms, score)
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=_shrink_best)
            if result == "play_again":
                reset_single_game()
                _spacebar_idx = 0
                music_manager.play_heroic(volume=0.5)
                draw_countdown()
                tick_accum = 0.0
                dt_ms = 1000.0 / 60.0
                last_food_time = time.monotonic()
                next_hunger_shrink_time = None
                game_start_ms  = pygame.time.get_ticks()
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()

        draw_background()
        draw_snake(snake_pos, snake_body, direction, True, burst_active=False)
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)
        draw_food_pickup(food_pos, draw_apple_shrink, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple_shrink, 0.75)

        hf = get_font("ui", 22)
        time_to_shrink = max(0.0, HUNGER_GRACE_SECONDS - (now_seconds - last_food_time))
        pulse = _pulse(now_ms, 120.0)
        shrinking = (now_seconds - last_food_time) >= HUNGER_GRACE_SECONDS
        shrink_col = (int(255 * pulse), int(140 * (1 - pulse)), 0) if shrinking or time_to_shrink < 1.0 else (255, 140, 0)
        next_shrink = next_hunger_shrink_time
        if next_shrink is None:
            next_shrink = last_food_time + HUNGER_GRACE_SECONDS + HUNGER_SHRINK_SECONDS
        shrink_countdown = max(0.0, next_shrink - now_seconds)
        hunger_label = f"SHRINKING: {shrink_countdown:.1f}s" if shrinking else f"Hungry in: {time_to_shrink:.1f}s"
        hud_s = hf.render(f"{hunger_label}   |   Score: {score}   |   Length: {len(snake_body)}", True, shrink_col)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        show_score(1, COLORS["white"], "consolas", 20, score, None, game_start_ms=game_start_ms)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)


def _hwl_phase(name):
    if _hwl_bridge is not None:
        try:
            _hwl_bridge.phase(name)
        except Exception:
            pass

def deathmatch_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, debug_overlay_visible, _spacebar_idx
    global _dm_best_ms
    _log_mode_launch("Deathmatch")
    record_mode_start("deathmatch", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_heroic(volume=0.5)
    reset_single_game()
    _spacebar_idx = 0
    draw_countdown()

    SHRINK_INTERVAL_MS = 10000
    SHRINK_AMOUNT      = CELL_SIZE
    last_shrink_ms     = pygame.time.get_ticks()
    game_start_ms      = pygame.time.get_ticks()

    cols = SCREEN_WIDTH  // CELL_SIZE
    rows = SCREEN_HEIGHT // CELL_SIZE
    wall_left   = 0
    wall_top    = 0
    wall_right  = cols
    wall_bottom = rows

    tick_accum = 0.0
    dt_ms = 1000.0 / 60.0

    def _food_in_arena(occupied):
        # Try random positions first, then exhaustively search the remaining arena.
        # The old fallback could place food on the snake if all 500 random attempts failed.
        for _ in range(500):
            fx = random.randrange(wall_left + 1, max(wall_left + 2, wall_right - 1)) * CELL_SIZE
            fy = random.randrange(wall_top  + 1, max(wall_top  + 2, wall_bottom - 1)) * CELL_SIZE
            if (fx, fy) not in occupied:
                return [fx, fy]

        available = [
            (x * CELL_SIZE, y * CELL_SIZE)
            for x in range(wall_left + 1, wall_right - 1)
            for y in range(wall_top + 1, wall_bottom - 1)
            if (x * CELL_SIZE, y * CELL_SIZE) not in occupied
        ]
        if available:
            return list(random.choice(available))

        # No legal cell remains; this is an exhausted-arena condition, not a
        # failed random search. Preserve a valid return shape and log it.
        print("WARNING: Deathmatch arena has no unoccupied food cells.")
        return [wall_left * CELL_SIZE + CELL_SIZE, wall_top * CELL_SIZE + CELL_SIZE]

    while True:
        if _hwl_bridge is not None:
            try: _hwl_bridge.frame_begin()
            except Exception: pass
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if pause_menu(is_multiplayer=False, mode_label="Deathmatch"): return "menu"
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    kd = get_key_directions()
                    if event.key in kd: change_to = kd[event.key]
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if pause_menu(is_multiplayer=False, mode_label="Deathmatch"): return "menu"
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Deathmatch")
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Deathmatch")
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"

        if now_ms - last_shrink_ms >= SHRINK_INTERVAL_MS:
            last_shrink_ms = now_ms
            arena_w = wall_right  - wall_left
            arena_h = wall_bottom - wall_top
            if arena_w > 6 and arena_h > 6:
                wall_left   += 1
                wall_top    += 1
                wall_right  -= 1
                wall_bottom -= 1
                occupied = set(map(tuple, snake_body))
                food_pos  = _food_in_arena(occupied)
                if settings["double_food"]:
                    food2_pos = _food_in_arena(occupied | {tuple(food_pos)})

        effective_difficulty = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0)
        tick_accum += effective_difficulty * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]:
                direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]
            snake_pos[1] += mv[direction][1]
            snake_body.insert(0, list(snake_pos))

            ate = False
            if snake_pos == food_pos:
                score += 1; ate = True
                occ = set(map(tuple, snake_body))
                if settings["double_food"]:
                    occ.add(tuple(food2_pos))
                food_pos = _food_in_arena(occ)
            elif settings["double_food"] and snake_pos == food2_pos:
                score += 1; ate = True
                food2_pos = _food_in_arena(set(map(tuple, snake_body)) | {tuple(food_pos)})
            if not ate:
                snake_body.pop()

        px_left   = wall_left   * CELL_SIZE
        px_top    = wall_top    * CELL_SIZE
        px_right  = wall_right  * CELL_SIZE
        px_bottom = wall_bottom * CELL_SIZE

        out_of_arena = (
            snake_pos[0] < px_left or snake_pos[0] >= px_right or
            snake_pos[1] < px_top  or snake_pos[1] >= px_bottom
        )
        game_over = out_of_arena or any(seg == snake_pos for seg in snake_body[1:])

        if game_over:
            elapsed_ms = now_ms - game_start_ms
            data = load_save()
            is_new_best = data.get("dm_best_ms", 0) == 0 or elapsed_ms > data.get("dm_best_ms", 0)
            if is_new_best:
                data["dm_best_ms"] = elapsed_ms
                _dm_best_ms = elapsed_ms
                save_save(data)
            record_game_stats(elapsed_ms, score)
            record_death(elapsed_ms, fog_on=settings["fog_of_war"])
            pixel_fill_effect()
            surv_s = elapsed_ms / 1000.0
            surv_str = f"{int(surv_s // 60):02d}:{surv_s % 60:05.2f}"
            if _dm_best_ms > 0:
                best_s = _dm_best_ms / 1000.0
                best_str = f"Best Survival: {int(best_s // 60):02d}:{best_s % 60:05.2f}"
            else:
                best_str = "Best Survival: —"
            result = game_over_menu(
                is_multiplayer=False, score1=score,
                score_display=f"Apples Eaten: {score}   |   Survived: {surv_str}",
                best_display=best_str, is_new_best=is_new_best,
            )
            if result == "play_again":
                reset_single_game()
                _spacebar_idx = 0
                music_manager.play_heroic(volume=0.5)
                draw_countdown()
                tick_accum = 0.0
                dt_ms = 1000.0 / 60.0
                last_shrink_ms = pygame.time.get_ticks()
                game_start_ms  = pygame.time.get_ticks()
                wall_left = 0; wall_top = 0
                wall_right = cols; wall_bottom = rows
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()

        _hwl_phase("logic")
        draw_background()

        danger_pulse = _pulse(now_ms, 200.0)
        wall_col = (int(80 + 175 * danger_pulse), int(30 * danger_pulse), int(30 * danger_pulse))
        pygame.draw.rect(screen, wall_col, (px_left, px_top, px_right - px_left, CELL_SIZE), 0)
        pygame.draw.rect(screen, wall_col, (px_left, px_bottom - CELL_SIZE, px_right - px_left, CELL_SIZE), 0)
        pygame.draw.rect(screen, wall_col, (px_left, px_top, CELL_SIZE, px_bottom - px_top), 0)
        pygame.draw.rect(screen, wall_col, (px_right - CELL_SIZE, px_top, CELL_SIZE, px_bottom - px_top), 0)

        draw_snake(snake_pos, snake_body, direction, True, burst_active=False)
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)

        draw_food_pickup(food_pos, draw_apple_dm, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple_dm, 0.75)

        elapsed_s  = (now_ms - game_start_ms) / 1000.0
        m2 = int(elapsed_s) // 60; s2 = int(elapsed_s) % 60; cs = int((elapsed_s - int(elapsed_s)) * 100)
        time_to_shrink = max(0, SHRINK_INTERVAL_MS - (now_ms - last_shrink_ms))
        arena_w = wall_right - wall_left
        hf = get_font("ui", 22)
        shrink_col = (int(255 * danger_pulse), 60, 60) if time_to_shrink < 1500 else COLORS["cyan"]
        hud_text = f"DEATHMATCH  |  {m2:02d}:{s2:02d}.{cs:02d}  |  Score: {score}  |  Shrinks in: {time_to_shrink / 1000:.1f}s"
        hud_s = render_fit_live("ui", hud_text, shrink_col, SCREEN_WIDTH - 260, 22, min_size=14)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

        version_str = f"{VERSION_STR}  [DEATHMATCH]"
        vs = get_font("ui", 18).render(version_str, True, COLORS["cyan"])
        screen.blit(vs, vs.get_rect(topright=(SCREEN_WIDTH - 10, 10)))

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        _hwl_phase("render")
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)


def pacifist_percent_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, direction, change_to, score
    global debug_overlay_visible, _spacebar_idx, _pacifist_best
    _log_mode_launch("Pacifist%")
    record_mode_start("pacifist", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_heroic(volume=0.5)
    reset_single_game()
    score = 0
    _spacebar_idx = 0
    draw_countdown()

    PACIFIST_TICK_MS        = 3000
    HAZARD_GROW_INTERVAL_MS = 12000
    MAX_HAZARDS             = 100

    badapple_enabled = False
    pause_cheat_state = {"badapple": False}
    hazards = []
    large_hazard_positions = set()

    def _spawn_pacifist_hazard(large=False):
        if not large:
            return spawn_food(snake_body + hazards)

        occupied = set(map(tuple, snake_body))
        for hx, hy in hazards:
            occupied.add((hx, hy))
            if tuple((hx, hy)) in large_hazard_positions:
                occupied.update((x, y) for x in (hx, hx + CELL_SIZE) for y in (hy, hy + CELL_SIZE))
        cols = (GRID_WIDTH // CELL_SIZE) - 1
        rows = (GRID_HEIGHT // CELL_SIZE) - 1
        candidates = []
        for col in range(1, cols):
            for row in range(1, rows):
                cells = (
                    (col * CELL_SIZE, row * CELL_SIZE),
                    ((col + 1) * CELL_SIZE, row * CELL_SIZE),
                    (col * CELL_SIZE, (row + 1) * CELL_SIZE),
                    ((col + 1) * CELL_SIZE, (row + 1) * CELL_SIZE),
                )
                if not any(cell in occupied for cell in cells):
                    candidates.append(cells[0])
        if candidates:
            if ACTIVE_SEED:
                rng = random.Random((_seed_int() ^ (_food_call_counter * 2654435761)) & 0xFFFFFFFF)
                return list(rng.choice(candidates))
            return list(random.choice(candidates))
        return None

    hazards.append(_spawn_pacifist_hazard(False))
    last_tick_ms  = pygame.time.get_ticks()
    last_grow_ms  = pygame.time.get_ticks()
    tick_accum    = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms = pygame.time.get_ticks()

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if pause_menu(is_multiplayer=False, mode_label="Pacifist Percent", cheat_state=pause_cheat_state): return "menu"
                    badapple_enabled = pause_cheat_state["badapple"]
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    kd = get_key_directions()
                    if event.key in kd: change_to = kd[event.key]
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if pause_menu(is_multiplayer=False, mode_label="Pacifist Percent", cheat_state=pause_cheat_state): return "menu"
                    badapple_enabled = pause_cheat_state["badapple"]
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Pacifist Percent", cheat_state=pause_cheat_state)
                    badapple_enabled = pause_cheat_state["badapple"]
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Pacifist Percent", cheat_state=pause_cheat_state)
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"

        if now_ms - last_tick_ms >= PACIFIST_TICK_MS:
            last_tick_ms = now_ms
            score += 1

        if len(hazards) < MAX_HAZARDS and now_ms - last_grow_ms >= HAZARD_GROW_INTERVAL_MS:
            last_grow_ms = now_ms
            new_hazard = _spawn_pacifist_hazard(badapple_enabled)
            if new_hazard is not None:
                hazards.append(new_hazard)
                if badapple_enabled:
                    large_hazard_positions.add(tuple(new_hazard))

        tick_accum += DIFFICULTY * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]:
                direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]
            snake_pos[1] += mv[direction][1]
            if settings["wrap_around"]:
                gw = (SCREEN_WIDTH  // CELL_SIZE) * CELL_SIZE
                gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                if snake_pos[0] < 0:      snake_pos[0] = gw - CELL_SIZE
                elif snake_pos[0] >= gw:  snake_pos[0] = 0
                if snake_pos[1] < 0:      snake_pos[1] = gh - CELL_SIZE
                elif snake_pos[1] >= gh:  snake_pos[1] = 0
            snake_body.insert(0, list(snake_pos))
            snake_body.pop()

        wall_kill = not settings["wrap_around"]
        game_over = (
            (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                            snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
            any(seg == snake_pos for seg in snake_body[1:]) or
            any(
                (snake_pos[0] in (hx, hx + CELL_SIZE) and snake_pos[1] in (hy, hy + CELL_SIZE))
                if tuple((hx, hy)) in large_hazard_positions
                else (snake_pos[0] == hx and snake_pos[1] == hy)
                for hx, hy in hazards
            )
        )
        if game_over:
            data = load_save()
            if score > data.get("pacifist_best", 0):
                data["pacifist_best"] = score
                _pacifist_best = score
                save_save(data)
            record_game_stats(now_ms - game_start_ms, 0)
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=_pacifist_best)
            if result == "play_again":
                reset_single_game()
                score = 0
                _spacebar_idx = 0
                music_manager.play_heroic(volume=0.5)
                draw_countdown()
                hazards       = []
                large_hazard_positions.clear()
                new_hazard = _spawn_pacifist_hazard(badapple_enabled)
                if new_hazard is not None:
                    hazards.append(new_hazard)
                    if badapple_enabled:
                        large_hazard_positions.add(tuple(new_hazard))
                tick_accum    = 0.0
                dt_ms = 1000.0 / 60.0
                last_tick_ms  = pygame.time.get_ticks()
                last_grow_ms  = pygame.time.get_ticks()
                game_start_ms = pygame.time.get_ticks()
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()

        draw_background()
        draw_snake(snake_pos, snake_body, direction, True, burst_active=False)
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)
        for hx, hy in hazards:
            hazard_size = CELL_SIZE * 2 if tuple((hx, hy)) in large_hazard_positions else CELL_SIZE
            hazard_rect = pygame.Rect(hx, hy, hazard_size, hazard_size)
            hazard_color = (160, 32, 240) if settings.get("colorblind_mode", False) else (200, 40, 40)
            pygame.draw.rect(screen, hazard_color, hazard_rect)
            if settings.get("high_contrast", False):
                outline_color = (0, 0, 0) if settings.get("light_mode", False) else (255, 255, 255)
                pygame.draw.rect(screen, outline_color, hazard_rect, 2)
            pygame.draw.rect(screen, (255, 120, 120), hazard_rect, 1)

        time_to_tick = max(0, PACIFIST_TICK_MS - (now_ms - last_tick_ms))
        hud_str = f"PACIFIST PERCENT  |  Score: {score}  |  Next point in {time_to_tick / 1000:.1f}s  |  Hazards: {len(hazards)}"
        hud_s = render_fit_live("ui", hud_str, (255, 120, 120), SCREEN_WIDTH - 260, 22, min_size=14)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)


def trust_issues_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, direction, change_to, score
    global debug_overlay_visible, _spacebar_idx, _trust_best
    _log_mode_launch("Trust Issues")
    record_mode_start("trust", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_heroic(volume=0.5)
    reset_single_game()
    score = 0
    _spacebar_idx = 0
    draw_countdown()

    MASH_REQUIRED = 4
    MASH_DECAY_MS = 500
    FOOD_COUNT    = 4
    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

    food_list = []
    for _ in range(FOOD_COUNT):
        food_list.append(spawn_food(snake_body + food_list))

    charge_dir     = [None]
    charge_count   = [0]
    charge_last_ms = [0]
    last_joy_dir   = [None]

    def _try_charge(pressed_dir, now_ms):
        global change_to
        if pressed_dir == direction:
            return False
        if pressed_dir == opposites[direction]:
            charge_dir[0]   = None
            charge_count[0] = 0
            return False
        if pressed_dir == charge_dir[0] and now_ms - charge_last_ms[0] <= MASH_DECAY_MS:
            charge_count[0] += 1
        else:
            charge_dir[0]   = pressed_dir
            charge_count[0] = 1
        charge_last_ms[0] = now_ms
        if charge_count[0] >= MASH_REQUIRED:
            change_to       = pressed_dir
            charge_dir[0]   = None
            charge_count[0] = 0
            return True
        return False

    def _spacebar_attempt(now_ms):
        global _spacebar_idx
        guard = 0
        while _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)] == direction and guard < len(_SPACEBAR_CYCLE):
            _spacebar_idx += 1
            guard += 1
        pressed_dir = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
        if _try_charge(pressed_dir, now_ms):
            _spacebar_idx += 1

    tick_accum    = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms = pygame.time.get_ticks()

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if pause_menu(is_multiplayer=False, mode_label="Trust Issues"): return "menu"
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        _spacebar_attempt(now_ms)
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        _spacebar_attempt(now_ms)
                else:
                    kd = get_key_directions()
                    if event.key in kd:
                        _try_charge(kd[event.key], now_ms)
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if pause_menu(is_multiplayer=False, mode_label="Trust Issues"): return "menu"
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Trust Issues")
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Trust Issues")
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"

        joy_dir = _joy_direction(0)
        if joy_dir and joy_dir != last_joy_dir[0]:
            _try_charge(joy_dir, now_ms)
        last_joy_dir[0] = joy_dir

        if charge_dir[0] is not None and now_ms - charge_last_ms[0] > MASH_DECAY_MS:
            charge_dir[0]   = None
            charge_count[0] = 0

        tick_accum += DIFFICULTY * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]
            snake_pos[1] += mv[direction][1]
            if settings["wrap_around"]:
                gw = (SCREEN_WIDTH  // CELL_SIZE) * CELL_SIZE
                gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                if snake_pos[0] < 0:      snake_pos[0] = gw - CELL_SIZE
                elif snake_pos[0] >= gw:  snake_pos[0] = 0
                if snake_pos[1] < 0:      snake_pos[1] = gh - CELL_SIZE
                elif snake_pos[1] >= gh:  snake_pos[1] = 0
            snake_body.insert(0, list(snake_pos))

            ate_idx = None
            for i, f in enumerate(food_list):
                if snake_pos == f:
                    ate_idx = i
                    break
            if ate_idx is not None:
                score += 1
                food_list[ate_idx] = spawn_food(snake_body + food_list)
            else:
                snake_body.pop()

        wall_kill = not settings["wrap_around"]
        game_over = (
            (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                            snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
            any(seg == snake_pos for seg in snake_body[1:])
        )
        if game_over:
            data = load_save()
            if score > data.get("trust_best", 0):
                data["trust_best"] = score
                _trust_best = score
                save_save(data)
            record_game_stats(now_ms - game_start_ms, score)
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=_trust_best)
            if result == "play_again":
                reset_single_game()
                score = 0
                _spacebar_idx = 0
                music_manager.play_heroic(volume=0.5)
                draw_countdown()
                food_list = []
                for _ in range(FOOD_COUNT):
                    food_list.append(spawn_food(snake_body + food_list))
                charge_dir[0] = None; charge_count[0] = 0; last_joy_dir[0] = None
                tick_accum    = 0.0
                dt_ms = 1000.0 / 60.0
                game_start_ms = pygame.time.get_ticks()
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()

        draw_background()
        draw_snake(snake_pos, snake_body, direction, True, burst_active=False)
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)
        for fx, fy in food_list:
            draw_food_pickup((fx, fy), draw_apple, 0.9)

        if charge_dir[0]:
            pips = "".join("#" if i < charge_count[0] else "." for i in range(MASH_REQUIRED))
            charge_str = f"Charging {charge_dir[0]}: [{pips}]"
        else:
            charge_str = "Mash a direction to charge a turn"
        hud_str = f"TRUST ISSUES  |  Score: {score}  |  {charge_str}"
        hud_s = render_fit_live("ui", hud_str, COLORS["cyan"], SCREEN_WIDTH - 260, 22, min_size=14)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)


_CHAOS_POOL = {
    "grid_opacity":   [0, 127, 255],
    "wrap_around":    [True, False],
    "control_scheme": ["wasd_arrows", "ijkl", "arrows_only", "spacebar"],
    "fps_limit":      [30, 60, 120, 0],
}
_CHAOS_LABELS = {
    "grid_opacity":   "Grid Lines",
    "wrap_around":    "Wrap-Around",
    "control_scheme": "Controls",
    "fps_limit":      "FPS Cap",
}

def _chaos_value_str(key, val):
    if key == "grid_opacity":
        return {0: "OFF", 127: "50%", 255: "100%"}[val]
    if key == "wrap_around":
        return "ON" if val else "OFF"
    if key == "control_scheme":
        return {"wasd_arrows": "WASD+Arrows", "ijkl": "IJKL",
                "arrows_only": "Arrows only", "spacebar": "Wildcard"}[val]
    if key == "fps_limit":
        return "Unlim." if val == 0 else f"{val} FPS"
    return str(val)

def chaos_mode_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, debug_overlay_visible, _spacebar_idx, _chaos_best
    _log_mode_launch("Chaos Mode")
    record_mode_start("chaos", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    snapshot = dict(settings)
    try:
        music_manager.play_heroic(volume=0.5)
        reset_single_game()
        score = 0
        _spacebar_idx = 0
        draw_countdown()

        CHAOS_INTERVAL_MS = 10000
        last_chaos_ms   = pygame.time.get_ticks()
        game_start_ms   = pygame.time.get_ticks()
        tick_accum      = 0.0
        dt_ms = 1000.0 / 60.0
        banner_text     = ""
        banner_until_ms = 0

        def _reroll():
            nonlocal banner_text, banner_until_ms
            nonlocal_spacebar_target = None
            keys = random.sample(list(_CHAOS_POOL.keys()), 2)
            changes = []
            for k in keys:
                cur = settings[k]
                choices = [v for v in _CHAOS_POOL[k] if v != cur]
                new_val = random.choice(choices) if choices else cur
                settings[k] = new_val
                if k == "control_scheme" and new_val == "spacebar":
                    nonlocal_spacebar_target = direction
                changes.append(f"{_CHAOS_LABELS[k]} -> {_chaos_value_str(k, new_val)}")
            banner_text = "CHAOS: " + "  |  ".join(changes)
            banner_until_ms = pygame.time.get_ticks() + 2500
            if nonlocal_spacebar_target is not None:
                global _spacebar_idx
                _spacebar_idx = _SPACEBAR_CYCLE.index(nonlocal_spacebar_target)

        while True:
            now_ms = pygame.time.get_ticks()

            for event in pygame.event.get():
                music_manager.handle_event(event)
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                    _refresh_joysticks()
                elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                    mouse_dir = _mouse_motion_direction(event.rel)
                    if mouse_dir is not None:
                        opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                        if mouse_dir != opposites[direction]:
                            change_to = mouse_dir
                elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                    if _joy_is_debug_btn(event):
                        debug_overlay_visible = not debug_overlay_visible
                    elif _joy_is_pause_btn(event):
                        if pause_menu(is_multiplayer=False, mode_label="Chaos Mode"):
                            return "menu"
                    elif settings["control_scheme"] == "spacebar" or not _joysticks:
                        if _joy_x_pressed(event, 0):
                            change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                            _spacebar_idx += 1
                elif event.type == pygame.KEYDOWN:
                    if settings["control_scheme"] == "spacebar":
                        if event.key == pygame.K_SPACE:
                            change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                            _spacebar_idx += 1
                    else:
                        kd = get_key_directions()
                        if event.key in kd: change_to = kd[event.key]
                    if event.key == pygame.K_F5:
                        debug_overlay_visible = not debug_overlay_visible
                    elif event.key == pygame.K_F6:
                            settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                    elif event.key == pygame.K_F12:
                        take_manual_screenshot(score)
                    elif event.key == pygame.K_ESCAPE:
                        if pause_menu(is_multiplayer=False, mode_label="Chaos Mode"):
                            return "menu"
                    elif event.key == pygame.K_m:
                        if confirm_quit_to_menu():
                            return "menu"
                elif event.type == pygame.ACTIVEEVENT:
                    if event.state == pygame.APPINPUTFOCUS and not event.gain:
                        _log_all_events_for_focus_debug(event)
                        pygame.mixer.music.pause()
                        quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Chaos Mode")
                        pygame.mixer.music.unpause()
                        if quit_to_menu:
                            return "menu"
                elif event.type == pygame.WINDOWFOCUSLOST:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Chaos Mode")
                    pygame.mixer.music.unpause()
                    if quit_to_menu:
                        return "menu"

            if now_ms - last_chaos_ms >= CHAOS_INTERVAL_MS:
                last_chaos_ms = now_ms
                _reroll()

            effective_difficulty = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0)
            tick_accum += effective_difficulty * (dt_ms / 1000.0)
            if tick_accum >= 1.0:
                tick_accum -= 1.0
                opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                joy_dir = _joy_direction(0)
                if joy_dir and joy_dir != opposites[direction]:
                    change_to = joy_dir
                if change_to != opposites[direction]:
                    direction = change_to
                mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
                snake_pos[0] += mv[direction][0]
                snake_pos[1] += mv[direction][1]
                if settings["wrap_around"]:
                    gw = (SCREEN_WIDTH  // CELL_SIZE) * CELL_SIZE
                    gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                    if snake_pos[0] < 0:      snake_pos[0] = gw - CELL_SIZE
                    elif snake_pos[0] >= gw:  snake_pos[0] = 0
                    if snake_pos[1] < 0:      snake_pos[1] = gh - CELL_SIZE
                    elif snake_pos[1] >= gh:  snake_pos[1] = 0
                snake_body.insert(0, list(snake_pos))

                ate = False
                if snake_pos == food_pos:
                    score += 1; ate = True
                    food_pos = spawn_food(snake_body + ([food2_pos] if settings['double_food'] else []))
                elif settings["double_food"] and snake_pos == food2_pos:
                    score += 1; ate = True
                    food2_pos = spawn_food(snake_body + [food_pos])
                if not ate:
                    snake_body.pop()

            wall_kill = not settings["wrap_around"]
            game_over = (
                (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                                snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
                any(seg == snake_pos for seg in snake_body[1:])
            )
            if game_over:
                data = load_save()
                if score > data.get("chaos_best", 0):
                    data["chaos_best"] = score
                    _chaos_best = score
                    save_save(data)
                record_game_stats(now_ms - game_start_ms, score)
                record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
                pixel_fill_effect()
                result = game_over_menu(is_multiplayer=False, score1=score, high_score=_chaos_best)
                if result == "play_again":
                    settings.update(snapshot)
                    reset_single_game()
                    score = 0
                    _spacebar_idx = 0
                    music_manager.play_heroic(volume=0.5)
                    draw_countdown()
                    tick_accum    = 0.0
                    dt_ms = 1000.0 / 60.0
                    last_chaos_ms = pygame.time.get_ticks()
                    game_start_ms = pygame.time.get_ticks()
                    banner_text   = ""
                    continue
                elif result == "main_menu":
                    return "menu"
                else:
                    pygame.quit(); sys.exit()

            draw_background()
            draw_leftover(leftover, now_ms)
            draw_snake(snake_pos, snake_body, direction, True, burst_active=burst1["active"])
            if settings["fog_of_war"]:
                draw_fog_of_war(snake_pos, direction)
            draw_food_pickup(food_pos, draw_apple, 0.95)
            if settings["double_food"]:
                draw_food_pickup(food2_pos, draw_apple, 0.75)

            pulse = _pulse(now_ms, 150.0)
            title_col = (int(180 + 75 * pulse), int(60 * pulse), int(200 + 55 * pulse))
            time_to_chaos = max(0, CHAOS_INTERVAL_MS - (now_ms - last_chaos_ms))
            hud_str = f"CHAOS MODE  |  Score: {score}  |  Next shuffle in {time_to_chaos / 1000:.1f}s"
            hud_s = render_fit_live("ui", hud_str, title_col, SCREEN_WIDTH - 260, 22, min_size=14)
            screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

            if banner_text and now_ms < banner_until_ms:
                bs = render_fit_live("ui_bold", banner_text, COLORS["yummers"], SCREEN_WIDTH - 40, 26, min_size=14, bold=True)
                screen.blit(bs, bs.get_rect(center=(SCREEN_WIDTH // 2, 54)))

            if debug_overlay_visible:
                draw_debug_overlay(tick_accum)
            draw_screenshot_flash()
            draw_fps_counter()
            pygame.display.update()
            fps_cap = settings["fps_limit"]
            dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)
    finally:
        settings.update(snapshot)


def rewind_game():
    _reset_mouse_motion()
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1, debug_overlay_visible, _spacebar_idx, _rewind_best
    _log_mode_launch("Rewind")
    record_mode_start("rewind", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_heroic(volume=0.5)
    reset_single_game()
    score = 0
    _spacebar_idx = 0
    draw_countdown()
    _tip_popup("Rewind Mode", [
        "Press R (or controller button 4) to rewind ~10 seconds back.",
        "You get 10 charges per life. Short cooldown between uses.",
        "Rewind only works once the run has been going for a bit.",
    ], tip_key="rewind_mode")
    if settings["control_scheme"] == "spacebar":
        _tip_popup("Wildcard Controls", [
            "One button turns you: Right -> Down -> Left -> Up, in that order.",
            "Each press advances the cycle by one step.",
            "Plan your turns ahead, you can't skip or reverse the cycle.",
        ], tip_key="wildcard_controls")

    REWIND_WINDOW_MS  = 10000
    SNAPSHOT_EVERY_MS = 100
    MAX_CHARGES       = 10
    REWIND_COOLDOWN_MS = 2500

    history        = []
    charges        = MAX_CHARGES
    flash_until_ms  = 0
    last_rewind_ms  = -REWIND_COOLDOWN_MS
    last_snap_ms   = pygame.time.get_ticks()
    tick_accum     = 0.0
    dt_ms          = 1000.0 / 60.0
    game_start_ms  = pygame.time.get_ticks()

    def _do_rewind(now_ms):
        nonlocal history, charges, flash_until_ms, last_rewind_ms
        global snake_pos, snake_body, direction, change_to, score, burst1, _spacebar_idx
        if charges <= 0 or not history:
            return
        if now_ms - game_start_ms < REWIND_WINDOW_MS:
            return
        if now_ms - last_rewind_ms < REWIND_COOLDOWN_MS:
            return
        target = history[0]
        snake_pos  = list(target["pos"])
        snake_body = [list(seg) for seg in target["body"]]
        direction  = target["dir"]
        change_to  = direction
        score      = target["score"]
        burst1["active"] = target["burst_active"]
        burst1["end_ms"] = target["burst_end_ms"]
        if settings["control_scheme"] == "spacebar":
            _spacebar_idx = target.get("spacebar_idx", _spacebar_idx)
        charges -= 1
        history = []
        last_rewind_ms = now_ms
        flash_until_ms = now_ms + 350

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            music_manager.handle_event(event)
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                elif _joy_is_pause_btn(event):
                    if pause_menu(is_multiplayer=False, mode_label="Rewind"): return "menu"
                elif event.button == 4:
                    _do_rewind(now_ms)
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    kd = get_key_directions()
                    if event.key in kd: change_to = kd[event.key]
                if event.key == pygame.K_r:
                    _do_rewind(now_ms)
                elif event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if pause_menu(is_multiplayer=False, mode_label="Rewind"): return "menu"
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu(): return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Rewind")
                    pygame.mixer.music.unpause()
                    if quit_to_menu: return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = pause_menu(is_multiplayer=False, mode_label="Rewind")
                pygame.mixer.music.unpause()
                if quit_to_menu: return "menu"

        if burst1["active"] and now_ms >= burst1["end_ms"]:
            burst1["active"] = False
        if leftover is not None and now_ms - leftover["born"] >= LEFTOVER_LINGER_MS:
            leftover = None

        if now_ms - last_snap_ms >= SNAPSHOT_EVERY_MS:
            last_snap_ms = now_ms
            history.append({
                "t":    now_ms,
                "pos":  list(snake_pos),
                "body": [list(seg) for seg in snake_body],
                "dir":  direction,
                "spacebar_idx": _spacebar_idx,
                "score": score,
                "burst_active": burst1["active"],
                "burst_end_ms": burst1["end_ms"],
            })
            cutoff = now_ms - REWIND_WINDOW_MS
            while len(history) > 1 and history[0]["t"] < cutoff:
                history.pop(0)

        effective_difficulty = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0)
        tick_accum += effective_difficulty * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]:
                direction = change_to
            mv = {"UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE), "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)}
            snake_pos[0] += mv[direction][0]
            snake_pos[1] += mv[direction][1]
            if settings["wrap_around"]:
                gw = (SCREEN_WIDTH  // CELL_SIZE) * CELL_SIZE
                gh = (SCREEN_HEIGHT // CELL_SIZE) * CELL_SIZE
                if snake_pos[0] < 0:      snake_pos[0] = gw - CELL_SIZE
                elif snake_pos[0] >= gw:  snake_pos[0] = 0
                if snake_pos[1] < 0:      snake_pos[1] = gh - CELL_SIZE
                elif snake_pos[1] >= gh:  snake_pos[1] = 0
            snake_body.insert(0, list(snake_pos))

            ate = False
            if snake_pos == food_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + ([food2_pos] if settings.get("double_food", True) else [])), "born": now_ms}
                food_pos = spawn_food(snake_body + ([food2_pos] if settings['double_food'] else []))
            elif settings["double_food"] and snake_pos == food2_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + [food_pos]), "born": now_ms}
                food2_pos = spawn_food(snake_body + [food_pos])
            if not ate:
                snake_body.pop()

            if leftover is not None and snake_pos == leftover["pos"]:
                if not settings["hardcore"]:
                    burst1["active"] = True
                    burst1["end_ms"] = now_ms + BURST_DURATION_MS
                leftover = None

        wall_kill = not settings["wrap_around"]
        game_over = (
            (wall_kill and (snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                            snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT)) or
            any(seg == snake_pos for seg in snake_body[1:])
        )
        if game_over:
            data = load_save()
            if score > data.get("rewind_best", 0):
                data["rewind_best"] = score
                _rewind_best = score
                save_save(data)
            record_game_stats(now_ms - game_start_ms, score)
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            _d = load_save()
            if charges == MAX_CHARGES:
                _d["ach_rewind_full_charge"] = True
            if charges == 0:
                _d["ach_rewind_no_charge"] = True
            save_save(_d)
            check_achievements(_d)
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=_rewind_best)
            if result == "play_again":
                reset_single_game()
                score = 0
                _spacebar_idx = 0
                music_manager.play_heroic(volume=0.5)
                draw_countdown()
                history       = []
                charges       = MAX_CHARGES
                last_rewind_ms = -REWIND_COOLDOWN_MS
                tick_accum    = 0.0
                dt_ms         = 1000.0 / 60.0
                last_snap_ms  = pygame.time.get_ticks()
                game_start_ms = pygame.time.get_ticks()
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit(); sys.exit()

        draw_background()
        draw_leftover(leftover, now_ms)
        draw_snake(snake_pos, snake_body, direction, True, burst_active=burst1["active"])
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)
        draw_food_pickup(food_pos, draw_apple, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple, 0.75)

        if burst1["active"]:
            remaining = max(0, burst1["end_ms"] - now_ms)
            pulse = _pulse(now_ms, 80.0)
            bf = get_font("ui", 22)
            bs = bf.render(f"Burst active for {remaining/1000:.1f}s", True, (int(255*pulse), 200, 0))
            screen.blit(bs, (10, 60))

        if now_ms < flash_until_ms and not settings.get("reduced_flashing", False):
            flash_frac = (flash_until_ms - now_ms) / 350.0
            fs = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fs.fill((120, 200, 255, int(90 * flash_frac)))
            screen.blit(fs, (0, 0))

        pips = "".join("<" if i < charges else "." for i in range(MAX_CHARGES))
        if now_ms - game_start_ms < REWIND_WINDOW_MS:
            ready_str = f"ready in {(REWIND_WINDOW_MS - (now_ms - game_start_ms)) / 1000:.1f}s"
        elif now_ms - last_rewind_ms < REWIND_COOLDOWN_MS:
            ready_str = f"cooldown {(REWIND_COOLDOWN_MS - (now_ms - last_rewind_ms)) / 1000:.1f}s"
        else:
            ready_str = "R to rewind"
        hud_str = f"REWIND  |  Score: {score}  |  Charges [{pips}]  |  {ready_str} {REWIND_WINDOW_MS//1000}s"
        hud_s = render_fit_live("ui", hud_str, (150, 210, 255), SCREEN_WIDTH - 260, 22, min_size=14)
        screen.blit(hud_s, hud_s.get_rect(center=(SCREEN_WIDTH // 2, 18)))

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        dt_ms = min(_hwl_tick(settings["fps_limit"] if settings["fps_limit"] > 0 else 0), 100)


def _save_settings():
    d = load_save()
    for k in _SETTINGS_BOOL_KEYS + _SETTINGS_INT_KEYS + _SETTINGS_STR_KEYS:
        d[k] = settings.get(k)
    save_save(d)

_PANEL_ROW_KEYS = [
    "accessibility", "music", "music_volume", "sfx_volume", "wrap", "grid", "controls",
    "timer", "fps_counter", "fps", "hardcore", "double_food", "start_length", "fog", "snake_pattern", "bg_style", "seed"
]

def _toggle_setting(key):
    if key == "music_volume":
        settings["music_volume"] = min(100, settings.get("music_volume", 70) + 5)
        music_manager.set_music_volume(settings["music_volume"])
        _save_settings()
    elif key == "sfx_volume":
        settings["sfx_volume"] = min(100, settings.get("sfx_volume", 70) + 5)
        _save_settings()
    elif key == "music":
        settings["music_muted"] = not settings["music_muted"]
        if settings["music_muted"]:
            pygame.mixer.music.stop(); music_manager.current_music = None
        else:
            music_manager.play_music('menu', volume=0.5)
        _save_settings()
    elif key == "wrap":
        settings["wrap_around"] = not settings["wrap_around"]; _save_settings()
    elif key == "grid":
        settings["grid_opacity"] = {0: 127, 127: 255, 255: 0}.get(settings.get("grid_opacity"), 127); _save_settings()
    elif key == "controls":
        schemes = ["wasd_arrows", "arrows_only"]
        cur = schemes.index(settings["control_scheme"]) if settings["control_scheme"] in schemes else -1
        settings["control_scheme"] = schemes[(cur + 1) % len(schemes)]
        _save_settings()
    elif key == "accessibility":
        accessibility_screen()
    elif key == "timer":
        settings["show_timer"] = not settings["show_timer"]; _save_settings()
    elif key == "fps":
        settings["fps_limit"] = {30: 60, 60: 120, 120: 0, 0: 30}.get(settings.get("fps_limit"), 60); _save_settings()
    elif key == "hardcore":
        settings["hardcore"] = not settings["hardcore"]
        if settings["hardcore"]: settings["wrap_around"] = False
        _save_settings()
    elif key == "double_food":
        settings["double_food"] = not settings["double_food"]; _save_settings()
    elif key == "start_length":
        cyc = {3: 5, 5: 8, 8: 12, 12: 16, 16: 3}
        settings["start_length"] = cyc.get(settings["start_length"], 3)
        _save_settings()
    elif key == "fog":
        settings["fog_of_war"] = not settings["fog_of_war"]; _save_settings()
    elif key == "snake_pattern":
        settings["snake_pattern"] = not settings["snake_pattern"]; _save_settings()
    elif key == "bg_style":
        cyc = {"plain": "vignette", "vignette": "diagonal", "diagonal": "plain"}
        settings["bg_style"] = cyc.get(settings["bg_style"], "plain")
        _save_settings()
    elif key == "seed":
        seed_input_overlay()

def accessibility_screen():
    title_font = get_font("title", 56)
    row_font   = get_font("ui", 24)
    sub_font   = get_font("ui", 18)
    back_font  = get_font("ui", 26)

    sel = 0
    nav_active = False
    _joy_axis_last = {}
    rows = [
        {"key": "reduced_flashing", "label": "No Flashing / Reduced Motion",
         "desc": "Disables gameplay flashing and pulsing effects."},
        {"key": "colorblind_mode",  "label": "Colorblind Mode",
         "desc": "Uses alternate colors for P1 and color-coded hazards."},
        {"key": "high_contrast",   "label": "High Contrast",
         "desc": "Strengthens background, text, grid, and selection contrast."},
        {"key": "light_mode",      "label": "Light Theme",
         "desc": "Uses the white theme for players who prefer a brighter interface."},
        {"key": "wildcard",         "label": "One-Button (Wildcard) Controls",
         "desc": "Single key cycles Right -> Down -> Left -> Up."},
        {"key": "ijkl",             "label": "IJKL Controls",
         "desc": "Alternate movement keys for left-hand or alt setups."},
        {"key": "mouse_controls",  "label": "Mouse Controls",
         "desc": "Move/swipe the mouse; the dominant direction turns the snake."},
    ]

    def _row_value(key):
        if key in ("reduced_flashing", "colorblind_mode", "high_contrast", "light_mode", "mouse_controls"):
            on = settings.get(key, False)
            if key == "light_mode":
                val_col = (255, 230, 80) if on else (160, 160, 220)
            else:
                val_col = COLORS["green"] if on else (160, 160, 160)
            return ("[ ON ]" if on else "[ OFF ]"), val_col
        if key == "wildcard":
            on = settings["control_scheme"] == "spacebar"
            return ("[ ON ]" if on else "[ OFF ]"), (COLORS["cyan"] if on else (160, 160, 160))
        if key == "ijkl":
            on = settings["control_scheme"] == "ijkl"
            return ("[ ON ]" if on else "[ OFF ]"), (COLORS["cyan"] if on else (160, 160, 160))
        return "", (160, 160, 160)

    def _toggle_row(key):
        if key in ("reduced_flashing", "colorblind_mode", "high_contrast", "light_mode", "mouse_controls"):
            settings[key] = not settings.get(key, False)
        elif key == "wildcard":
            settings["control_scheme"] = "wasd_arrows" if settings["control_scheme"] == "spacebar" else "spacebar"
        elif key == "ijkl":
            settings["control_scheme"] = "wasd_arrows" if settings["control_scheme"] == "ijkl" else "ijkl"
        _save_settings()

    row_rects = []

    while True:
        draw_background()
        mouse_pos = pygame.mouse.get_pos()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()

        title_s = title_font.render("Accessibility", True, COLORS["purpleguy"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        back_col = COLORS["purpleguy"] if pygame.Rect(0, 0, 160, 46).collidepoint(mouse_pos) else dim
        back_s = back_font.render("< Back", True, back_col)
        back_r = back_s.get_rect(topleft=(22, 14))
        screen.blit(back_s, back_r)
        back_hit = pygame.Rect(0, 0, back_r.right + 10, 50)

        col_left  = SCREEN_WIDTH // 2 - 320
        col_right = SCREEN_WIDTH // 2 + 320
        row_y  = 160
        row_h  = 70
        row_rects = []
        for i, row in enumerate(rows):
            is_sel = nav_active and i == sel
            row_rect = pygame.Rect(col_left - 16, row_y - 16, (col_right - col_left) + 32, row_h - 10)
            row_rects.append(row_rect)
            hover = is_sel or row_rect.collidepoint(mouse_pos)
            if hover:
                hi = pygame.Surface((row_rect.w, row_rect.h), pygame.SRCALPHA)
                hi.fill((80, 80, 180, _ui_focus_alpha()))
                screen.blit(hi, row_rect.topleft)
                pygame.draw.rect(screen, COLORS["purpleguy"], row_rect, 2 if settings.get("high_contrast", False) else 1)
            ls = row_font.render(row["label"], True, txt)
            screen.blit(ls, ls.get_rect(midleft=(col_left, row_y)))
            val_str, val_col = _row_value(row["key"])
            vs = row_font.render(val_str, True, val_col if not hover else COLORS["purpleguy"])
            screen.blit(vs, vs.get_rect(midright=(col_right, row_y)))
            ds = render_fit("ui", row["desc"], dim, col_right - col_left, 18, min_size=11)
            screen.blit(ds, (col_left, row_y + 22))
            row_y += row_h

        if settings["control_scheme"] in ("spacebar", "ijkl"):
            note = render_fit("ui", "Wildcard and IJKL share one control slot; enabling one turns the other off.",
                               dim, col_right - col_left, 16, min_size=11)
            screen.blit(note, (col_left, row_y + 6))

        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        _hwl_tick(settings["fps_limit"] if settings["fps_limit"] > 0 else 0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_hit.collidepoint(event.pos):
                    return
                for i, r in enumerate(row_rects):
                    if r.collidepoint(event.pos):
                        _toggle_row(rows[i]["key"])
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(0, "accessibility")
                elif event.key in (pygame.K_UP, pygame.K_w):
                    sel = (sel - 1) % len(rows); nav_active = True
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    sel = (sel + 1) % len(rows); nav_active = True
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    _toggle_row(rows[sel]["key"]); nav_active = True
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 1:
                    return
                elif event.button in (0, 2):
                    _toggle_row(rows[sel]["key"]); nav_active = True
            if event.type == pygame.JOYHATMOTION:
                if event.value[1] > 0:   sel = (sel - 1) % len(rows); nav_active = True
                elif event.value[1] < 0: sel = (sel + 1) % len(rows); nav_active = True
            if event.type == pygame.JOYAXISMOTION:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur  = event.value
                _joy_axis_last[event.axis] = cur
                if event.axis == 1:
                    if cur < -0.55 and prev >= -0.55:  sel = (sel - 1) % len(rows); nav_active = True
                    elif cur > 0.55 and prev <= 0.55:  sel = (sel + 1) % len(rows); nav_active = True


def achievements_screen():
    title_font = get_font("title", 56)
    row_title_font = get_font("ui_bold", 20, bold=True)
    row_desc_font  = get_font("ui", 17)
    back_font  = get_font("ui", 26)
    btn_font   = get_font("menu", 28)
    small_font = get_font("ui", 15)

    scroll = 0
    max_scroll = 0

    while True:
        data = load_save()
        unlocked = _ach.compute_unlocked(data)
        draw_background()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()
        mouse_pos = pygame.mouse.get_pos()

        title_s = title_font.render("Achievements", True, COLORS["purpleguy"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        back_col = COLORS["purpleguy"] if pygame.Rect(0, 0, 160, 46).collidepoint(mouse_pos) else dim
        back_s = back_font.render("< Back", True, back_col)
        back_r = back_s.get_rect(topleft=(22, 14))
        screen.blit(back_s, back_r)
        back_hit = pygame.Rect(0, 0, back_r.right + 10, 50)

        count_s = row_desc_font.render(f"{len(unlocked)} / {len(_ach.ACHIEVEMENTS)} unlocked", True, COLORS["green"])
        count_r = count_s.get_rect(topright=(SCREEN_WIDTH - 22, 20))
        screen.blit(count_s, count_r)

        content_top = 110
        content_bottom = SCREEN_HEIGHT - 24
        clip_rect = pygame.Rect(0, content_top, SCREEN_WIDTH, content_bottom - content_top)
        screen.set_clip(clip_rect)

        col_x = SCREEN_WIDTH // 2 - 380
        col_w = 760
        y = content_top - scroll

        for a in _ach.ACHIEVEMENTS:
            is_unlocked = a["id"] in unlocked
            is_secret = a.get("secret", False)
            row_h = 58

            if is_unlocked:
                dot_col = COLORS["green"]
                name_col = COLORS["yummers"]
                desc_txt = a.get("desc_unlocked", a["desc"])
                desc_col = txt
            elif is_secret:
                dot_col = dim
                name_col = dim
                desc_txt = "???"
                desc_col = dim
            else:
                dot_col = dim
                name_col = txt
                desc_txt = a["desc"]
                desc_col = dim

            pygame.draw.circle(screen, dot_col, (col_x + 8, y + 12), 6)

            name_s = render_fit("ui_bold", a["name"] if (is_unlocked or not is_secret) else "???",
                                 name_col, col_w - 30, 20, min_size=13, bold=True)
            screen.blit(name_s, (col_x + 26, y))

            desc_s = render_fit("ui", desc_txt, desc_col, col_w - 30, 17, min_size=12)
            screen.blit(desc_s, (col_x + 26, y + 24))

            pygame.draw.line(screen, (60, 60, 80), (col_x, y + row_h - 8), (col_x + col_w, y + row_h - 8), 1)
            y += row_h

        max_scroll = max(0, y + scroll - content_bottom)
        screen.set_clip(None)

        if max_scroll > 0:
            hint_s = small_font.render("Scroll wheel / arrows to see more", True, dim)
            screen.blit(hint_s, hint_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 10)))

        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        _hwl_tick(settings["fps_limit"] if settings["fps_limit"] > 0 else 0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            if event.type == pygame.MOUSEWHEEL:
                scroll = max(0, min(max_scroll, scroll - event.y * 40))
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_hit.collidepoint(event.pos):
                    return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(0, "screen")
                elif event.key == pygame.K_DOWN:
                    scroll = min(max_scroll, scroll + 40)
                elif event.key == pygame.K_UP:
                    scroll = max(0, scroll - 40)
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 1:
                    return
            if event.type == pygame.JOYHATMOTION:
                if event.value[1] < 0:
                    scroll = min(max_scroll, scroll + 40)
                elif event.value[1] > 0:
                    scroll = max(0, scroll - 40)

def stats_screen():
    title_font = get_font("title", 60)
    row_font   = get_font("ui", 24)
    sub_font   = get_font("ui", 20)
    back_font  = get_font("ui", 26)
    btn_font   = get_font("menu", 30)

    status_msg = ""
    status_until_ms = 0
    fuse_a = [None]
    fuse_b = [None]
    DELETE_HOLD_MS = 5000
    delete_hold_start = None
    delete_awaiting_release = False

    while True:
        data = load_save()
        draw_background()
        mouse_pos = pygame.mouse.get_pos()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()

        now_ms = pygame.time.get_ticks()
        pressed = pygame.key.get_pressed()
        if pressed[pygame.K_DELETE] and not delete_awaiting_release:
            if delete_hold_start is None:
                delete_hold_start = now_ms
            held_ms = now_ms - delete_hold_start
            if held_ms >= DELETE_HOLD_MS:
                data = load_save()
                for k in _STATS_INT_KEYS:
                    data[k] = 0
                data["score"] = 0
                data["apples"] = set()
                for t in SA_TARGETS:
                    data[f"sa_best_{t}"] = 0
                data["shrink_best"] = 0
                data["dm_best_ms"] = 0
                data["pacifist_best"] = 0
                data["trust_best"] = 0
                data["chaos_best"] = 0
                data["rewind_best"] = 0
                save_save(data)
                _reload_state_from_save()
                status_msg = "All stats wiped."
                status_until_ms = now_ms + 2500
                delete_hold_start = None
                held_ms = 0
                delete_awaiting_release = True
        else:
            if not pressed[pygame.K_DELETE]:
                delete_awaiting_release = False
            delete_hold_start = None
            held_ms = 0

        title_s = title_font.render("Statistics", True, COLORS["purpleguy"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        back_col = COLORS["purpleguy"] if pygame.Rect(0, 0, 160, 46).collidepoint(mouse_pos) else dim
        back_s = back_font.render("< Back", True, back_col)
        back_r = back_s.get_rect(topleft=(22, 14))
        screen.blit(back_s, back_r)
        back_hit = pygame.Rect(0, 0, back_r.right + 10, 50)

        longest_str  = _fmt_time_ms(data.get("longest_game_ms", 0))  if data.get("longest_game_ms", 0)  > 0 else "—"
        shortest_str = _fmt_time_ms(data.get("shortest_game_ms", 0)) if data.get("shortest_game_ms", 0) > 0 else "—"

        rows = [
            ("Apples Eaten (All Time)", str(data.get("total_apples", 0))),
            ("Games Played",            str(data.get("games_played", 0))),
            ("Longest Game",            longest_str),
            ("Shortest Game",           shortest_str),
            ("Games With Cheats",       str(data.get("games_cheated", 0))),
            ("Local Multiplayer Games", str(data.get("games_mp", 0))),
        ]

        col_left  = SCREEN_WIDTH // 2 - 260
        col_right = SCREEN_WIDTH // 2 + 260
        row_y     = 150
        row_h     = 42
        for label, value in rows:
            ls = row_font.render(label, True, txt)
            vs = row_font.render(value, True, COLORS["purpleguy"])
            screen.blit(ls, ls.get_rect(midleft=(col_left, row_y)))
            screen.blit(vs, vs.get_rect(midright=(col_right, row_y)))
            row_y += row_h

        row_y += 8
        pygame.draw.line(screen, (60, 60, 80), (col_left, row_y), (col_right, row_y), 1)
        row_y += 24

        mp_games = data.get("games_mp", 0)
        mp_sub = [
            ("P1 Wins",  data.get("mp_p1_wins", 0)),
            ("P2 Wins",  data.get("mp_p2_wins", 0)),
            ("No One (Tie)", data.get("mp_ties", 0)),
        ]
        for label, value in mp_sub:
            ls = sub_font.render(f"— {label}", True, dim if mp_games == 0 else txt)
            vs = sub_font.render(str(value), True, dim if mp_games == 0 else COLORS["cyan"])
            screen.blit(ls, ls.get_rect(midleft=(col_left + 20, row_y)))
            screen.blit(vs, vs.get_rect(midright=(col_right, row_y)))
            row_y += 36

        row_y += 30
        import_s = btn_font.render("[ Import Save ]", True, txt)
        export_s = btn_font.render("[ Export Save ]", True, txt)
        import_r = import_s.get_rect(center=(SCREEN_WIDTH // 2 - 140, row_y))
        export_r = export_s.get_rect(center=(SCREEN_WIDTH // 2 + 140, row_y))
        if import_r.collidepoint(mouse_pos): import_s = btn_font.render("[ Import Save ]", True, COLORS["green"])
        if export_r.collidepoint(mouse_pos): export_s = btn_font.render("[ Export Save ]", True, COLORS["cyan"])
        screen.blit(import_s, import_r)
        screen.blit(export_s, export_r)

        hint_s = sub_font.render("Import overwrites your current save. Export copies it elsewhere.", True, dim)
        screen.blit(hint_s, hint_s.get_rect(center=(SCREEN_WIDTH // 2, row_y + 40)))

        row_y += 74
        pick_a_label = f"[ A: {os.path.basename(fuse_a[0])} ]" if fuse_a[0] else "[ Pick File A ]"
        pick_b_label = f"[ B: {os.path.basename(fuse_b[0])} ]" if fuse_b[0] else "[ Pick File B ]"
        pick_a_s = btn_font.render(pick_a_label, True, COLORS["green"] if fuse_a[0] else txt)
        pick_b_s = btn_font.render(pick_b_label, True, COLORS["green"] if fuse_b[0] else txt)
        pick_a_r = pick_a_s.get_rect(center=(SCREEN_WIDTH // 2 - 140, row_y))
        pick_b_r = pick_b_s.get_rect(center=(SCREEN_WIDTH // 2 + 140, row_y))
        if pick_a_r.collidepoint(mouse_pos) and not fuse_a[0]:
            pick_a_s = btn_font.render(pick_a_label, True, COLORS["yummers"])
        if pick_b_r.collidepoint(mouse_pos) and not fuse_b[0]:
            pick_b_s = btn_font.render(pick_b_label, True, COLORS["yummers"])
        screen.blit(pick_a_s, pick_a_r)
        screen.blit(pick_b_s, pick_b_r)

        fuse_hint_s = sub_font.render("Fuse Saves: pick two save files, the best of each stat carries over.", True, dim)
        fuse_hint_y = row_y + 34
        screen.blit(fuse_hint_s, fuse_hint_s.get_rect(center=(SCREEN_WIDTH // 2, fuse_hint_y)))

        # Reserved zone for delete-status messaging, starts clear of the fuse hint
        # and never overlaps it no matter what state (idle/holding/just-wiped) is active.
        zone_top = fuse_hint_y + 38
        bar_y    = max(SCREEN_HEIGHT - 68, zone_top + 26)
        msg_y    = bar_y - 26
        hint_y   = bar_y

        if held_ms > 0:
            frac = min(1.0, held_ms / DELETE_HOLD_MS)
            bar_w, bar_h = 260, 14
            bar_x = SCREEN_WIDTH // 2 - bar_w // 2
            pygame.draw.rect(screen, (60, 20, 20), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            pygame.draw.rect(screen, (255, 60, 60), (bar_x, bar_y, int(bar_w * frac), bar_h), border_radius=4)
            pygame.draw.rect(screen, (255, 120, 120), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)
            wipe_s = sub_font.render("Wiping all stats...", True, (255, 100, 100))
            screen.blit(wipe_s, wipe_s.get_rect(center=(SCREEN_WIDTH // 2, msg_y)))
        elif status_msg and pygame.time.get_ticks() < status_until_ms:
            st_s = sub_font.render(status_msg, True, COLORS["yummers"])
            screen.blit(st_s, st_s.get_rect(center=(SCREEN_WIDTH // 2, hint_y)))
        else:
            del_hint_s = sub_font.render("Hold DELETE for 5 seconds to wipe all stats.", True, dim)
            screen.blit(del_hint_s, del_hint_s.get_rect(center=(SCREEN_WIDTH // 2, hint_y)))

        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        _hwl_tick(settings["fps_limit"] if settings["fps_limit"] > 0 else 0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_F12:
                take_manual_screenshot(0, "stats")
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_hit.collidepoint(event.pos):
                    return
                elif import_r.collidepoint(event.pos):
                    result = import_save_file()
                    if result is True:
                        status_msg = "Save imported."
                    elif result is False:
                        status_msg = "Import failed — check the log."
                    else:
                        status_msg = ""
                    status_until_ms = pygame.time.get_ticks() + 2500
                elif export_r.collidepoint(event.pos):
                    result = export_save_file()
                    if result is True:
                        status_msg = "Save exported."
                    elif result is False:
                        status_msg = "Export failed — check the log."
                    else:
                        status_msg = ""
                    status_until_ms = pygame.time.get_ticks() + 2500
                elif pick_a_r.collidepoint(event.pos):
                    path = _pick_file("open")
                    if path:
                        fuse_a[0] = path
                        status_msg = "File A selected."
                        status_until_ms = pygame.time.get_ticks() + 2500
                elif pick_b_r.collidepoint(event.pos):
                    path = _pick_file("open")
                    if path:
                        fuse_b[0] = path
                        status_msg = "File B selected."
                        status_until_ms = pygame.time.get_ticks() + 2500
                if fuse_a[0] and fuse_b[0]:
                    ok = fuse_save_files(fuse_a[0], fuse_b[0])
                    status_msg = "Fused! Best of both saves is now active." if ok else "Fuse failed — check the log."
                    status_until_ms = pygame.time.get_ticks() + 3000
                    fuse_a[0] = None
                    fuse_b[0] = None

def _mark_tip_seen(key):
    global _seen_tips
    if key in _seen_tips:
        return
    _seen_tips = set(_seen_tips)
    _seen_tips.add(key)
    d = load_save()
    d["seen_tips"] = _seen_tips
    save_save(d)

def _tip_popup(title, lines, tip_key=None):
    """Blocking one-shot popup. Shows once per tip_key ever (persisted), unless tip_key is None."""
    if tip_key is not None:
        if tip_key in _seen_tips:
            return
        _mark_tip_seen(tip_key)

    font_title = get_font("title", 44)
    font_line  = get_font("ui", 22)
    font_hint  = get_font("ui", 16)
    bw, bh = 620, 130 + len(lines) * 30
    bx = (SCREEN_WIDTH - bw) // 2
    by = (SCREEN_HEIGHT - bh) // 2
    opened_at = pygame.time.get_ticks()
    frozen_bg = screen.copy()

    while True:
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))
        pygame.draw.rect(screen, (18, 18, 35) if not lm else (245, 245, 250), (bx, by, bw, bh), border_radius=10)
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2, border_radius=10)

        ts = render_fit("title", title, COLORS["purpleguy"], bw - 40, 44, min_size=24)
        screen.blit(ts, ts.get_rect(center=(SCREEN_WIDTH // 2, by + 40)))
        for i, line in enumerate(lines):
            ls = render_fit("ui", line, txt, bw - 60, 22, min_size=14)
            screen.blit(ls, ls.get_rect(center=(SCREEN_WIDTH // 2, by + 90 + i * 30)))

        ready = pygame.time.get_ticks() - opened_at > 300
        hint_s = font_hint.render("Press any key / click to continue" if ready else "...", True, (140, 140, 160))
        screen.blit(hint_s, hint_s.get_rect(center=(SCREEN_WIDTH // 2, by + bh - 22)))
        pygame.display.update()
        _hwl_tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if not ready:
                continue
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.JOYBUTTONDOWN):
                return

def confirm_external_link(title, url):
    """Confirm before leaving the game window's focus for an external browser."""
    sm_font = get_font("ui", 20)
    frozen_bg = screen.copy()
    yes_rect = pygame.Rect(0, 0, 0, 0)
    no_rect = pygame.Rect(0, 0, 0, 0)
    sel = 0
    while True:
        screen.blit(frozen_bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        bw, bh = 560, 230
        bx = (SCREEN_WIDTH - bw) // 2
        by = (SCREEN_HEIGHT - bh) // 2
        pygame.draw.rect(screen, (18, 18, 35), (bx, by, bw, bh))
        pygame.draw.rect(screen, COLORS["purpleguy"], (bx, by, bw, bh), 2)
        title_s = render_fit("menu", title, COLORS["white"], bw - 40, 52, min_size=24)
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, by + 52)))
        line_s = render_fit("ui", "This will open your default web browser.", (140, 140, 160), bw - 40, 20, min_size=14)
        screen.blit(line_s, line_s.get_rect(center=(SCREEN_WIDTH // 2, by + 105)))
        hint = sm_font.render("ENTER / A = Open   ESC / B = Cancel", True, (140, 140, 160))
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, by + 140)))
        yes_col = COLORS["green"] if sel == 0 else COLORS["white"]
        no_col = COLORS["red"] if sel == 1 else COLORS["white"]
        yes_s = render_fit("menu", "Open", yes_col, bw // 2 - 30, 54, min_size=24)
        no_s = render_fit("menu", "Cancel", no_col, bw // 2 - 30, 54, min_size=24)
        yes_rect = yes_s.get_rect(center=(SCREEN_WIDTH // 2 - 110, by + 190))
        no_rect = no_s.get_rect(center=(SCREEN_WIDTH // 2 + 110, by + 190))
        screen.blit(yes_s, yes_rect)
        screen.blit(no_s, no_rect)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if yes_rect.collidepoint(event.pos):
                    try:
                        webbrowser.open(url)
                    except Exception as e:
                        print(f"Could not open external link: {e}")
                    return
                if no_rect.collidepoint(event.pos):
                    return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    sel = 1 - sel
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if sel == 0:
                        try:
                            webbrowser.open(url)
                        except Exception as e:
                            print(f"Could not open external link: {e}")
                    return
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 1:
                    return
                if event.button in (0, 2):
                    if sel == 0:
                        try:
                            webbrowser.open(url)
                        except Exception as e:
                            print(f"Could not open external link: {e}")
                    return
            if event.type == pygame.JOYHATMOTION:
                if event.value[0] < 0:
                    sel = 0
                elif event.value[0] > 0:
                    sel = 1
            if event.type == pygame.JOYAXISMOTION and event.axis == 0:
                if event.value < -0.55:
                    sel = 0
                elif event.value > 0.55:
                    sel = 1


def interactive_tutorial():
    _reset_mouse_motion()
    """A small, replayable hands-on introduction using the normal NotASnake board language."""
    global debug_overlay_visible
    music_manager.play_music('menu', volume=0.5)

    font_title = get_font("title", 52)
    font_h2 = get_font("title", 27)
    font_body = get_font("ui", 19)
    font_small = get_font("ui", 15)

    # The tutorial is intentionally a course, not a guided overlay. The player is
    # given a simple objective and left to discover the movement/collision rules.
    stages = [
        ("Step 1 / Move", "Move toward the red apple. Use the controls shown below."),
        ("Step 2 / Turn", "Press a direction before reaching the edge. You cannot reverse directly."),
        ("Step 3 / Grow", "Eat the next apples. Each one adds a segment to your tail."),
        ("Step 4 / Survive", "Avoid the walls and your own body. ESC / B exits at any time."),
    ]

    def key_hint():
        scheme = settings.get("control_scheme", "wasd_arrows")
        if scheme == "spacebar":
            return "SPACE: turn  |  ESC: leave"
        if scheme == "ijkl":
            return "I J K L: move  |  ESC: leave"
        if scheme == "arrows_only":
            return "ARROW KEYS: move  |  ESC: leave"
        return "WASD / ARROWS: move  |  ESC: leave"

    def make_food(occupied, preferred=None):
        if preferred is not None and tuple(preferred) not in {tuple(x) for x in occupied}:
            return list(preferred)
        # Tutorial food is deterministic and deliberately visible enough to make
        # the exercise playable without explaining where it is.
        # Keep every tutorial apple inside a compact central teaching area.
        occupied_set = {tuple(x) for x in occupied}
        candidates = [[x, y] for y in range(260, 521, CELL_SIZE)
                      for x in range(440, 881, CELL_SIZE)]
        random.shuffle(candidates)
        for pos in candidates:
            if tuple(pos) not in occupied_set:
                return list(pos)
        # This should only be reachable if the snake fills the teaching area.
        return [760, 380]

    def reset_course():
        x = 400
        y = 380
        body = [[x - i * CELL_SIZE, y] for i in range(3)]
        return [x, y], body, "RIGHT", "RIGHT", [760, 380], 0, 0

    settings["tutorial_seen"] = True
    d = load_save()
    d["tutorial_seen"] = True
    save_save(d)

    snake, body, direction_t, change_t, food, stage, eaten = reset_course()
    tick_accum = 0.0
    dt_ms = 1000.0 / 60.0
    notice = ""
    notice_until = 0
    finished = False
    finished_at_ms = None
    tutorial_started_ms = pygame.time.get_ticks()
    joy_axis_last = {}

    def reset_after_collision():
        nonlocal snake, body, direction_t, change_t, food, stage, eaten, tick_accum, notice, notice_until
        snake, body, direction_t, change_t, food, stage, eaten = reset_course()
        tick_accum = 0.0
        notice = "That was the wall. Try again."
        notice_until = pygame.time.get_ticks() + 1500

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
                continue

            if event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction_t]:
                        change_t = mouse_dir

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    music_manager.play_music('menu', volume=0.5)
                    return
                if event.key == pygame.K_F12:
                    take_manual_screenshot(0, "tutorial")
                    continue

                if settings.get("control_scheme") == "spacebar":
                    if event.key == pygame.K_SPACE:
                        candidate = _SPACEBAR_CYCLE[(eaten + stage) % len(_SPACEBAR_CYCLE)]
                        if candidate != {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}[direction_t]:
                            change_t = candidate
                else:
                    dirs = get_key_directions()
                    if event.key in dirs:
                        candidate = dirs[event.key]
                        if candidate != {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}[direction_t]:
                            change_t = candidate

            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if event.button == 1:  # B
                    music_manager.play_music('menu', volume=0.5)
                    return
                if event.button in (0, 2):  # face buttons
                    if settings.get("control_scheme") == "spacebar":
                        candidate = _SPACEBAR_CYCLE[(eaten + stage) % len(_SPACEBAR_CYCLE)]
                        if candidate != {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}[direction_t]:
                            change_t = candidate
                if event.button == 3:
                    debug_overlay_visible = not debug_overlay_visible

            elif event.type == pygame.JOYHATMOTION:
                if event.value[0] == 1:
                    change_t = "RIGHT"
                elif event.value[0] == -1:
                    change_t = "LEFT"
                elif event.value[1] == 1:
                    change_t = "UP"
                elif event.value[1] == -1:
                    change_t = "DOWN"

            elif event.type == pygame.JOYAXISMOTION and event.axis in (0, 1):
                prev = joy_axis_last.get(event.axis, 0.0)
                cur = event.value
                joy_axis_last[event.axis] = cur
                if cur > 0.55 and prev <= 0.55:
                    change_t = "RIGHT" if event.axis == 0 else "DOWN"
                elif cur < -0.55 and prev >= -0.55:
                    change_t = "LEFT" if event.axis == 0 else "UP"

        # Buffer the latest legal turn and apply it only when the snake actually
        # moves. This prevents rapid R-U-L style input bursts from turning the
        # snake multiple times before a movement tick has occurred.
        opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

        tick_accum += 10.0 * (dt_ms / 1000.0)
        if tick_accum >= 1.0:
            tick_accum -= 1.0
            if change_t != opposites[direction_t]:
                direction_t = change_t
            movement = {
                "UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE),
                "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)
            }
            snake[0] += movement[direction_t][0]
            snake[1] += movement[direction_t][1]
            body.insert(0, list(snake))

            ate = snake == food
            if ate:
                eaten += 1
                if stage == 0:
                    stage = 1
                    food = [760, 300]
                elif stage == 1:
                    stage = 2
                    food = [660, 300]
                elif stage == 2:
                    if eaten >= 4:
                        stage = 3
                    food = make_food(body)
                else:
                    food = make_food(body)
            else:
                body.pop()

            collision = (
                snake[0] < 0 or snake[0] >= GRID_WIDTH or
                snake[1] < 0 or snake[1] >= GRID_HEIGHT or
                any(segment == snake for segment in body[1:])
            )
            if collision:
                reset_after_collision()

            if stage >= 3 and eaten >= 7 and not finished:
                finished = True
                finished_at_ms = now_ms

        # Prevent a stalled tutorial from trapping the player indefinitely.
        if not finished and now_ms - tutorial_started_ms >= 120000:
            finished = True
            finished_at_ms = now_ms
            notice = "Tutorial timed out. You can replay it from How to Play."
            notice_until = now_ms + 3000
        if finished and finished_at_ms is not None and now_ms - finished_at_ms >= 8000:
            music_manager.play_music('menu', volume=0.5)
            return

        draw_background()
        draw_snake(snake, body, direction_t, True)
        draw_food_pickup(food, draw_apple, 0.95)

        # A translucent header keeps instructions readable without covering the
        # central apple course or the snake's main movement area.
        tutorial_panel = pygame.Surface((SCREEN_WIDTH - 80, 142), pygame.SRCALPHA)
        tutorial_panel.fill((10, 10, 20, 190))
        tutorial_panel_rect = tutorial_panel.get_rect(midtop=(SCREEN_WIDTH // 2, 12))
        screen.blit(tutorial_panel, tutorial_panel_rect)
        pygame.draw.rect(screen, (70, 70, 95), tutorial_panel_rect, 1)
        title_s = font_title.render("Interactive Tutorial", True, COLORS["green"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        stage_name, stage_text = stages[min(stage, len(stages) - 1)]
        heading = font_h2.render(stage_name, True, COLORS["yummers"])
        screen.blit(heading, heading.get_rect(center=(SCREEN_WIDTH // 2, 95)))
        body_s = render_fit("ui", stage_text, _ui_text_color(), SCREEN_WIDTH - 120, 22, min_size=15)
        screen.blit(body_s, body_s.get_rect(center=(SCREEN_WIDTH // 2, 125)))

        hint = font_small.render(key_hint(), True, _ui_dim_color())
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 16)))

        if now_ms < notice_until:
            notice_s = font_body.render(notice, True, COLORS["red"])
            screen.blit(notice_s, notice_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 52)))

        if finished:
            # Completion is deliberately understated: no score, achievement, or
            # artificial reward. The tutorial simply teaches the loop and ends.
            done_s = font_h2.render("Tutorial complete.", True, COLORS["green"])
            sub_s = font_body.render("Returning to the menu in a few seconds  |  ESC / B to leave now", True, _ui_text_color())
            screen.blit(done_s, done_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 18)))
            screen.blit(sub_s, sub_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 22)))

        if debug_overlay_visible:
            draw_debug_overlay()

        draw_screenshot_flash()
        pygame.display.update()
        dt_ms = min(_hwl_tick(60), 100)

def how_to_play_screen():
    font_title = get_font("title", 56)
    font_h2    = get_font("title", 30)
    font_small = get_font("ui", 15)
    font_back  = get_font("ui", 26)

    SECTIONS = [
        ("Controls", [
            "Default: WASD or Arrow Keys. Change scheme in Settings.",
            "IJKL is available for lefty/alt setups.",
            "Wildcard: one button (Space) cycles Right -> Down -> Left -> Up",
            "  each press. Good with one hand, or just to mess around.",
            "Controllers: D-pad / left stick to steer, most face buttons confirm.",
            "Main menu: A opens Achievements, T opens Stats, C opens Accessibility.",
            "F12 grabs a screenshot anywhere: in a run, paused, or in any menu.",
        ]),
        ("Modes", [
            "Endless: survive as long as you can, high score tracked.",
            "Score Attack: race to a target score, best time tracked.",
            "Shrink: your snake shrinks every few seconds. Eat or vanish.",
            "Deathmatch: the walls close in over time.",
            "Pacifist %: score ticks up on its own. Eating food kills you.",
            "Trust Issues: mash a direction to actually turn that way.",
            "Chaos Mode: random settings reshuffle every 10 seconds.",
            "Rewind: banked charges let you undo the last few seconds.",
        ]),
        ("Settings Highlights", [
            "Fog of War: only see a cone ahead of your head.",
            "Hardcore: no pause, no bursts, no wrap. Full commitment.",
            "Seed: lock food spawns to a fixed sequence for practice runs.",
            "Background style: plain, vignette, or diagonal.",
        ]),
        ("Accessibility", [
            "Colorblindness tests were performed using Ubisoft Chroma.",
            "CHROMA_LINK",
            "High Contrast, Reduced Flashing / Motion, and alternate controls are available in Settings.",
        ]),
        ("Cheat Console", [
            "Press ` (backtick) or ё to open it from the main menu.",
            "Type a code and hit ENTER. Wrong codes just get roasted.",
            "We're not telling you what the codes are. Find out yourself.",
        ]),
        ("Credits", [
            "Built by SkullDozer.",
            "Music and visual assets by PIXXEL.",
            "Thanks for playing NotASnake.",
        ]),
    ]

    scroll = 0
    max_scroll = 0
    chroma_link_rect = pygame.Rect(0, 0, 0, 0)
    tutorial_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, 72, 440, 42)
    controller_link_focus = False
    tutorial_focus = False
    _joy_axis_last = {}

    while True:
        draw_background()
        txt = _ui_text_color()
        dim = _ui_dim_color()
        mouse_pos = pygame.mouse.get_pos()

        title_s = font_title.render("How to Play", True, COLORS["green"])
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 42)))

        tutorial_col = COLORS["purpleguy"] if tutorial_focus or tutorial_rect.collidepoint(mouse_pos) else COLORS["cyan"]
        tutorial_s = font_back.render("[ Interactive Tutorial ]", True, tutorial_col)
        screen.blit(tutorial_s, tutorial_s.get_rect(center=tutorial_rect.center))

        back_col = COLORS["purpleguy"] if pygame.Rect(0, 0, 160, 46).collidepoint(mouse_pos) else dim
        back_s = font_back.render("< Back", True, back_col)
        back_r = back_s.get_rect(topleft=(22, 14))
        screen.blit(back_s, back_r)

        content_top = 132
        content_bottom = SCREEN_HEIGHT - 20
        clip_rect = pygame.Rect(0, content_top, SCREEN_WIDTH, content_bottom - content_top)
        screen.set_clip(clip_rect)

        y = content_top - scroll
        col_x = SCREEN_WIDTH // 2 - 380
        col_w = 760
        for heading, lines in SECTIONS:
            hs = font_h2.render(heading, True, COLORS["yummers"])
            screen.blit(hs, (col_x, y))
            y += 42
            for line in lines:
                if line == "CHROMA_LINK":
                    link_col = COLORS["purpleguy"] if controller_link_focus or chroma_link_rect.collidepoint(mouse_pos) else COLORS["cyan"]
                    link_s = render_fit("ui", "  [ github.com/ubisoft/Chroma ]", link_col, col_w, 19, min_size=13)
                    chroma_link_rect = link_s.get_rect(topleft=(col_x + 10, y))
                    screen.blit(link_s, chroma_link_rect.topleft)
                else:
                    ls = render_fit("ui", line, txt, col_w, 19, min_size=13)
                    screen.blit(ls, (col_x + 10, y))
                y += 27
            y += 20

        max_scroll = max(0, y + scroll - content_bottom)
        screen.set_clip(None)
        hint_text = "Scroll wheel / arrows / controller to read more"
        if tutorial_focus:
            hint_text = "Enter / A: Start tutorial   |   Esc / B: Back"
        elif controller_link_focus:
            hint_text = "A / Enter: Open Ubisoft Chroma   |   B / Esc: Back"
        hint_s = font_small.render(hint_text, True, dim)
        screen.blit(hint_s, hint_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 14)))

        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        _hwl_tick(settings["fps_limit"] if settings["fps_limit"] > 0 else 0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEWHEEL:
                controller_link_focus = False
                tutorial_focus = False
                scroll = max(0, min(max_scroll, scroll - event.y * 40))
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if tutorial_rect.collidepoint(event.pos):
                    interactive_tutorial()
                    scroll = 0
                    controller_link_focus = False
                    tutorial_focus = False
                elif chroma_link_rect.collidepoint(event.pos):
                    confirm_external_link("Open Ubisoft Chroma?", CHROMA_GITHUB_URL)
                elif back_r.collidepoint(event.pos) or pygame.Rect(0, 0, 160, 46).collidepoint(event.pos):
                    return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(0, "screen")
                elif event.key == pygame.K_t:
                    interactive_tutorial()
                    scroll = 0
                    controller_link_focus = False
                    tutorial_focus = False
                elif event.key == pygame.K_DOWN:
                    controller_link_focus = False
                    tutorial_focus = False
                    scroll = min(max_scroll, scroll + 40)
                elif event.key == pygame.K_UP:
                    controller_link_focus = False
                    tutorial_focus = False
                    scroll = max(0, scroll - 40)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and tutorial_focus:
                    interactive_tutorial()
                    scroll = 0
                    controller_link_focus = False
                    tutorial_focus = False
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and controller_link_focus:
                    confirm_external_link("Open Ubisoft Chroma?", CHROMA_GITHUB_URL)
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 1:
                    return
                elif event.button in (0, 2):
                    if tutorial_focus:
                        interactive_tutorial()
                        scroll = 0
                        tutorial_focus = False
                        controller_link_focus = False
                    elif controller_link_focus:
                        confirm_external_link("Open Ubisoft Chroma?", CHROMA_GITHUB_URL)
                    else:
                        tutorial_focus = True
            if event.type == pygame.JOYHATMOTION:
                if event.value[1] < 0:
                    scroll = min(max_scroll, scroll + 40)
                    tutorial_focus = False
                    controller_link_focus = False
                elif event.value[1] > 0:
                    scroll = max(0, scroll - 40)
                    tutorial_focus = False
                    controller_link_focus = False
            if event.type == pygame.JOYAXISMOTION and event.axis == 1:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur = event.value
                _joy_axis_last[event.axis] = cur
                if cur > 0.55 and prev <= 0.55:
                    scroll = min(max_scroll, scroll + 40)
                    tutorial_focus = False
                    controller_link_focus = False
                elif cur < -0.55 and prev >= -0.55:
                    scroll = max(0, scroll - 40)
                    tutorial_focus = False
                    controller_link_focus = False

def main_menu():
    global DIFFICULTY, debug_overlay_visible
    music_manager.play_music('menu', volume=0.5)

    diff_font     = get_font("ui", 28)
    controls_font = get_font("ui", 18)
    panel_font    = get_font("ui", 24)

    diff_names = list(DIFFICULTY_LEVELS.keys())
    current_diff_idx = 1
    for i, name in enumerate(diff_names):
        if DIFFICULTY_LEVELS[name] == DIFFICULTY:
            current_diff_idx = i
            break

    menu_sel = 0
    nav_active = False
    _joy_axis_last = {}

    PANEL_W       = 360
    panel_open    = False
    panel_x       = SCREEN_WIDTH
    panel_target  = SCREEN_WIDTH
    PANEL_SPEED   = 40
    MENU_SHIFT    = PANEL_W // 2
    panel_sel     = 0
    PANEL_ROWS    = len(_PANEL_ROW_KEYS)
    PANEL_ROW_H   = 56
    PANEL_TOP     = 70
    PANEL_BOTTOM  = SCREEN_HEIGHT - 34
    panel_scroll  = 0
    dragging_volume = None

    single_rect  = pygame.Rect(0, 0, 0, 0)
    multi_rect   = pygame.Rect(0, 0, 0, 0)
    how_to_rect  = pygame.Rect(0, 0, 0, 0)
    exit_rect    = pygame.Rect(0, 0, 0, 0)

    cheats = CheatConsole()
    claude_easter_egg = [False]
    # The recurring tutorial reminder was removed. The tutorial remains available
    # manually through How to Play > Interactive Tutorial.
    tutorial_notice_until = 0
    tutorial_popup_text = None
    tutorial_popup_surface = None

    def toggle_panel():
        nonlocal panel_open, panel_target, panel_scroll
        panel_open   = not panel_open
        panel_target = SCREEN_WIDTH - PANEL_W if panel_open else SCREEN_WIDTH
        if not panel_open:
            panel_scroll = 0

    def _scroll_to_sel():
        nonlocal panel_scroll
        row_top = 80 + panel_sel * PANEL_ROW_H
        row_bot = row_top + 50
        if row_top - panel_scroll < PANEL_TOP:
            panel_scroll = max(0, row_top - PANEL_TOP)
        elif row_bot - panel_scroll > PANEL_BOTTOM:
            panel_scroll = row_bot - PANEL_BOTTOM

    def _cheat_mouseless():
        toggle_panel()
        return "Settings opened." if panel_open else "Settings closed."

    def _cheat_cheats():
        return "Cheating is a no-no!"

    def _cheat_claudeareyouhere():
        claude_easter_egg[0] = not claude_easter_egg[0]
        return "..." if claude_easter_egg[0] else "Cheat disabled."

    def _cheat_untildawn():
        settings["light_mode"] = not settings["light_mode"]
        _save_settings()
        return f"Theme: {'Light' if settings['light_mode'] else 'Dark'}."

    def _cheat_hello():
        return "Hello!"

    cheat_dispatch = {
        "mouseless":        _cheat_mouseless,
        "cheats":           _cheat_cheats,
        "claudeareyouhere": _cheat_claudeareyouhere,
        "untildawn":        _cheat_untildawn,
        "helloskd":         _cheat_hello,
        "helloskulldozer":  _cheat_hello,
    }

    while True:
        if panel_x < panel_target:
            panel_x = min(panel_x + PANEL_SPEED, panel_target)
        elif panel_x > panel_target:
            panel_x = max(panel_x - PANEL_SPEED, panel_target)

        slide_ratio  = 1.0 - (panel_x - (SCREEN_WIDTH - PANEL_W)) / PANEL_W
        slide_ratio  = max(0.0, min(1.0, slide_ratio))
        btn_cx       = SCREEN_WIDTH // 2 - int(MENU_SHIFT * slide_ratio)

        draw_background()
        mouse_pos = pygame.mouse.get_pos() if not cheats.open else (-1, -1)

        lm = settings["light_mode"]
        txt   = (20, 20, 20)      if lm else COLORS["white"]
        dim   = (80, 80, 80)      if lm else (140, 140, 140)

        high_score = load_high_score()

        title_max_w = 2 * min(btn_cx, panel_x - btn_cx) - 40
        title_surface = render_fit("title", VERSION_STR, COLORS["green"], title_max_w, 100, min_size=40)
        title_rect = title_surface.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 - 210))
        screen.blit(title_surface, title_rect)

        if claude_easter_egg[0]:
            ce_font = get_font("ui_bold", 18, bold=True)
            ce_s = ce_font.render("claude was here", True, (217, 119, 87))
            screen.blit(ce_s, ce_s.get_rect(midbottom=(btn_cx, title_rect.top - 10)))

        hs_surface = diff_font.render(f"High Score: {high_score}", True, COLORS["purpleguy"])
        hs_rect = hs_surface.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 - 140))
        screen.blit(hs_surface, hs_rect)
        apple_size = 18
        apple_gap  = 44
        apple_y    = SCREEN_HEIGHT // 2 - 96
        for _ai, _at in enumerate(SA_TARGETS):
            draw_apple(btn_cx + (_ai - 1) * apple_gap, apple_y, apple_size, _at in _earned_apples)

        diff_label = diff_font.render("Difficulty:", True, txt)
        screen.blit(diff_label, diff_label.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 - 45)))

        arrow_left  = diff_font.render("<", True, txt)
        arrow_right = diff_font.render(">", True, txt)
        diff_name_str = diff_names[current_diff_idx]
        diff_colors = {"Story game": txt, "The Classic": COLORS["green"],
                       "Faster!": COLORS["purpleguy"], "Whoosh!!!": COLORS["red"]}
        diff_cache_key = (diff_name_str, tuple(diff_colors[diff_name_str]), 28, settings.get("light_mode", False), settings.get("high_contrast", False))
        if not hasattr(main_menu, "_difficulty_surface_cache"):
            main_menu._difficulty_surface_cache = {}
        if diff_cache_key not in main_menu._difficulty_surface_cache:
            main_menu._difficulty_surface_cache[diff_cache_key] = diff_font.render(diff_name_str, True, diff_colors[diff_name_str])
        diff_val_surface = main_menu._difficulty_surface_cache[diff_cache_key]

        arrow_left_rect  = arrow_left.get_rect(center=(btn_cx - 100, SCREEN_HEIGHT // 2))
        diff_val_rect    = diff_val_surface.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2))
        arrow_right_rect = arrow_right.get_rect(center=(btn_cx + 100, SCREEN_HEIGHT // 2))

        if arrow_left_rect.collidepoint(mouse_pos):
            arrow_left = diff_font.render("<", True, COLORS["purpleguy"])
        if arrow_right_rect.collidepoint(mouse_pos):
            arrow_right = diff_font.render(">", True, COLORS["purpleguy"])

        screen.blit(arrow_left,      arrow_left_rect)
        screen.blit(diff_val_surface, diff_val_rect)
        screen.blit(arrow_right,     arrow_right_rect)

        btn_max_w = 2 * min(btn_cx, panel_x - btn_cx) - 40
        single_text = render_fit("menu", "Single Player", COLORS["green"] if (nav_active and menu_sel == 0) or single_rect.collidepoint(mouse_pos) else txt, btn_max_w, 72, min_size=30)
        single_rect = single_text.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 + 50))
        multi_text  = render_fit("menu", "Local Multiplayer", COLORS["cyan"] if (nav_active and menu_sel == 1) or multi_rect.collidepoint(mouse_pos) else txt, btn_max_w, 72, min_size=30)
        multi_rect  = multi_text.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 + 128))
        how_to_text = render_fit("menu", "How to Play", COLORS["purpleguy"] if (nav_active and menu_sel == 2) or how_to_rect.collidepoint(mouse_pos) else txt, btn_max_w, 60, min_size=26)
        how_to_rect = how_to_text.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 + 200))
        exit_text   = render_fit("menu", "Exit", COLORS["red"] if (nav_active and menu_sel == 3) or exit_rect.collidepoint(mouse_pos) else txt, btn_max_w, 60, min_size=26)
        exit_rect   = exit_text.get_rect(center=(btn_cx, SCREEN_HEIGHT // 2 + 264))

        screen.blit(single_text, single_rect)
        screen.blit(multi_text,  multi_rect)
        screen.blit(how_to_text, how_to_rect)
        screen.blit(exit_text,   exit_rect)

        gear_font = get_font("ui", 28)
        joy_count = pygame.joystick.get_count()
        if panel_open:
            gear_label = "[ Close ]"
        elif joy_count > 0:
            gear_label = "[ Settings  Share/Select ]"
        else:
            gear_label = "[ Settings ]"
        gear_color = COLORS["purpleguy"] if panel_open else txt
        gear_surf  = gear_font.render(gear_label, True, gear_color)
        gear_rect  = gear_surf.get_rect(topright=(SCREEN_WIDTH - 16, 16))
        if gear_rect.collidepoint(mouse_pos):
            gear_surf = gear_font.render(gear_label, True, COLORS["purpleguy"])
        screen.blit(gear_surf, gear_rect)

        stats_surf = gear_font.render("[ Stats ]", True, txt)
        stats_rect = stats_surf.get_rect(topleft=(16, 16))
        if stats_rect.collidepoint(mouse_pos):
            stats_surf = gear_font.render("[ Stats ]", True, COLORS["purpleguy"])
        screen.blit(stats_surf, stats_rect)

        ach_surf = gear_font.render("[ Achievements ]", True, txt)
        ach_rect = ach_surf.get_rect(topleft=(16, 16 + stats_rect.height + 6))
        if ach_rect.collidepoint(mouse_pos):
            ach_surf = gear_font.render("[ Achievements ]", True, COLORS["purpleguy"])
        screen.blit(ach_surf, ach_rect)

        setting_rects = {}   # reset each frame; filled during panel draw
        volume_bar_rects = {}
        max_scroll = max(0, PANEL_ROWS * PANEL_ROW_H - (PANEL_BOTTOM - PANEL_TOP))
        panel_scroll = max(0, min(panel_scroll, max_scroll))

        if panel_x < SCREEN_WIDTH:
            panel_surf = pygame.Surface((PANEL_W, SCREEN_HEIGHT), pygame.SRCALPHA)
            panel_surf.fill((15, 15, 30, 220))
            screen.blit(panel_surf, (panel_x, 0))

            px = panel_x + 24  # left edge of text inside panel

            pt = panel_font.render("Settings", True, COLORS["green"])
            screen.blit(pt, (panel_x + PANEL_W // 2 - pt.get_width() // 2, 24))

            pygame.draw.line(screen, (60, 60, 80), (panel_x + 16, 60), (panel_x + PANEL_W - 16, 60), 1)

            row_idx = [0]
            clip_rect = pygame.Rect(panel_x, PANEL_TOP, PANEL_W, PANEL_BOTTOM - PANEL_TOP)
            screen.set_clip(clip_rect)

            def draw_setting(y, label, val_str, val_col, desc_lines):
                idx = row_idx[0]
                row_idx[0] += 1
                draw_y = y - panel_scroll
                is_sel = panel_open and idx == panel_sel
                if is_sel:
                    hi = pygame.Surface((PANEL_W - 8, 48), pygame.SRCALPHA)
                    hi.fill((80, 80, 180, 60))
                    screen.blit(hi, (panel_x + 4, draw_y - 2))
                    pygame.draw.rect(screen, COLORS["purpleguy"], (panel_x + 4, draw_y - 2, PANEL_W - 8, 48), 1)
                row_w   = PANEL_W - 40
                lbl     = render_fit("ui", label, COLORS["white"], row_w * 0.5, 24, min_size=14)
                screen.blit(lbl, (px, draw_y))
                val_highlight = is_sel or vs_hover(draw_y, val_str)
                val_col_final = COLORS["purpleguy"] if val_highlight else val_col
                val_max_w = (panel_x + PANEL_W - 16) - (px + lbl.get_width()) - 10
                vs   = render_fit("ui", val_str, val_col_final, val_max_w, 24, min_size=12)
                vr   = vs.get_rect(topright=(panel_x + PANEL_W - 16, draw_y))
                screen.blit(vs, vr)
                if desc_lines:
                    desc_max_w = PANEL_W - (px - panel_x) - 24
                    ds = render_fit("ui", desc_lines[0], (140, 140, 160), desc_max_w, 18, min_size=11)
                    screen.blit(ds, (px, draw_y + 26))
                row_h = 50
                div_y = draw_y + row_h
                pygame.draw.line(screen, (40, 40, 60),
                                 (panel_x + 16, div_y), (panel_x + PANEL_W - 16, div_y), 1)
                if draw_y + row_h < PANEL_TOP or draw_y > PANEL_BOTTOM:
                    vr = pygame.Rect(-1000, -1000, 0, 0)
                return vr, y + row_h + 6

            def draw_volume_setting(y, label, value):
                idx = row_idx[0]
                row_idx[0] += 1
                draw_y = y - panel_scroll
                is_sel = panel_open and idx == panel_sel
                row_rect = pygame.Rect(panel_x + 4, draw_y - 2, PANEL_W - 8, 48)
                if is_sel:
                    hi = pygame.Surface((row_rect.w, row_rect.h), pygame.SRCALPHA)
                    hi.fill((80, 80, 180, 60))
                    screen.blit(hi, row_rect.topleft)
                    pygame.draw.rect(screen, COLORS["purpleguy"], row_rect, 1)
                lbl = render_fit("ui", label, COLORS["white"], 130, 24, min_size=14)
                screen.blit(lbl, (px, draw_y))
                bar_x, bar_y, bar_w, bar_h = panel_x + 145, draw_y + 12, 120, 8
                bar_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
                pygame.draw.rect(screen, (55, 55, 75), bar_rect)
                fill_w = int(bar_w * max(0, min(100, value)) / 100.0)
                if fill_w > 0:
                    pygame.draw.rect(screen, COLORS["cyan"], (bar_x, bar_y, fill_w, bar_h))
                knob_x = bar_x + fill_w
                pygame.draw.circle(screen, COLORS["purpleguy"] if is_sel else COLORS["white"], (knob_x, bar_y + bar_h // 2), 5)
                val_s = render_fit("ui", f"{value}%", COLORS["purpleguy"] if is_sel else COLORS["cyan"], 58, 22, min_size=12)
                screen.blit(val_s, val_s.get_rect(topright=(panel_x + PANEL_W - 16, draw_y)))
                pygame.draw.line(screen, (40, 40, 60), (panel_x + 16, draw_y + 50), (panel_x + PANEL_W - 16, draw_y + 50), 1)
                if draw_y + 50 < PANEL_TOP or draw_y > PANEL_BOTTOM:
                    row_rect = pygame.Rect(-1000, -1000, 0, 0)
                    bar_rect = pygame.Rect(-1000, -1000, 0, 0)
                return row_rect, bar_rect, y + 56

            def vs_hover(y, val_str):
                """Check if the value button for a row at y is hovered."""
                vs_tmp = panel_font.render(val_str, True, COLORS["white"])
                vr_tmp = vs_tmp.get_rect(topright=(panel_x + PANEL_W - 16, y))
                return vr_tmp.collidepoint(mouse_pos)

            cur_y = 80

            acc_rect, cur_y = draw_setting(cur_y, "Accessibility", "[ open ]", COLORS["purpleguy"],
                                           ["Flashing, colorblind mode, contrast, and control options"])
            setting_rects["accessibility"] = acc_rect

            mute_val = "[ MUTED ]" if settings["music_muted"] else "[ ON ]"
            mute_col = COLORS["red"] if settings["music_muted"] else COLORS["green"]
            mute_rect, cur_y = draw_setting(cur_y, "Music", mute_val, mute_col,
                                            ["Toggle music on/off"])
            setting_rects["music"] = mute_rect

            music_vol_rect, music_vol_bar, cur_y = draw_volume_setting(cur_y, "Music Volume", settings["music_volume"])
            setting_rects["music_volume"] = music_vol_rect
            volume_bar_rects["music_volume"] = music_vol_bar
            sfx_vol_rect, sfx_vol_bar, cur_y = draw_volume_setting(cur_y, "SFX Volume", settings["sfx_volume"])
            setting_rects["sfx_volume"] = sfx_vol_rect
            volume_bar_rects["sfx_volume"] = sfx_vol_bar

            wrap_val = "[ ON ]" if settings["wrap_around"] else "[ OFF ]"
            wrap_col = COLORS["green"] if settings["wrap_around"] else (160, 160, 160)
            wrap_rect, cur_y = draw_setting(cur_y, "Wrap-Around", wrap_val, wrap_col,
                                            ["Walls wrap to opposite side"])
            setting_rects["wrap"] = wrap_rect

            go = settings["grid_opacity"]
            grid_labels = {0: "[ OFF ]", 127: "[ 50% ]", 255: "[ 100% ]"}
            grid_val = grid_labels[go]
            grid_col = (160, 160, 160) if go == 0 else ((180, 255, 180) if go == 127 else COLORS["green"])
            grid_rect, cur_y = draw_setting(cur_y, "Grid Lines", grid_val, grid_col,
                                            ["Show grid: Off / 50% / 100%"])
            setting_rects["grid"] = grid_rect

            scheme_labels = _SCHEME_LABELS
            ctrl_val = scheme_labels[settings["control_scheme"]]
            ctrl_col = COLORS["cyan"]
            ctrl_rect, cur_y = draw_setting(cur_y, "SP Controls", ctrl_val, ctrl_col,
                                            ["Cycle: WASD+Arrows / Arrows only; IJKL and Wildcard are in Accessibility"])
            setting_rects["controls"] = ctrl_rect

            tmr_val = "[ ON ]" if settings["show_timer"] else "[ OFF ]"
            tmr_col = COLORS["green"] if settings["show_timer"] else (160, 160, 160)
            tmr_rect, cur_y = draw_setting(cur_y, "Timer", tmr_val, tmr_col,
                                           ["Show elapsed time on HUD"])
            setting_rects["timer"] = tmr_rect

            fps_show_val = "[ ON ]" if settings.get("show_fps", False) else "[ OFF ]"
            fps_show_col = COLORS["green"] if settings.get("show_fps", False) else (160, 160, 160)
            fps_show_rect, cur_y = draw_setting(cur_y, "FPS Counter", fps_show_val, fps_show_col,
                                                ["Show the measured in-game FPS in the top-left"] )
            setting_rects["fps_counter"] = fps_show_rect

            fps_labels = {30: "[ 30 FPS ]", 60: "[ 60 FPS ]", 120: "[ 120 FPS ]", 0: "[ Unlim. ]"}
            fps_val = fps_labels.get(settings["fps_limit"], "[ 60 FPS ]")
            fps_col = (180, 255, 180)
            fps_rect, cur_y = draw_setting(cur_y, "FPS Cap", fps_val, fps_col,
                                           ["30 / 60 / 120 / Unlim."])
            setting_rects["fps"] = fps_rect

            hc_val = "[ ON ]" if settings["hardcore"] else "[ OFF ]"
            hc_col = (255, 60, 60) if settings["hardcore"] else (160, 160, 160)
            hc_rect, cur_y = draw_setting(cur_y, "!! Hardcore", hc_val, hc_col,
                                          ["No pause, no burst, no wrap."])
            setting_rects["hardcore"] = hc_rect

            df_val = "[ ON ]" if settings["double_food"] else "[ OFF ]"
            df_col = COLORS["cyan"] if settings["double_food"] else (160, 160, 160)
            df_rect, cur_y = draw_setting(cur_y, "Double Food", df_val, df_col,
                                          ["Two food items always active"])
            setting_rects["double_food"] = df_rect

            sl_val = f"[ {settings['start_length']} ]"
            sl_rect, cur_y = draw_setting(cur_y, "Start Length", sl_val, COLORS["cyan"],
                                          ["Snake's starting body length"])
            setting_rects["start_length"] = sl_rect

            fog_val = "[ ON ]" if settings["fog_of_war"] else "[ OFF ]"
            fog_col = (150, 140, 220) if settings["fog_of_war"] else (160, 160, 160)
            fog_rect, cur_y = draw_setting(cur_y, "Fog of War", fog_val, fog_col,
                                           ["Limited vision around your head"])
            setting_rects["fog"] = fog_rect

            pat_val = "[ ON ]" if settings["snake_pattern"] else "[ OFF ]"
            pat_col = (120, 220, 160) if settings["snake_pattern"] else (160, 160, 160)
            pat_rect, cur_y = draw_setting(cur_y, "Body Pattern", pat_val, pat_col,
                                           ["Scale pattern on snake body"])
            setting_rects["snake_pattern"] = pat_rect

            bg_labels = {"plain": "[ Plain ]", "vignette": "[ Vignette ]", "diagonal": "[ Diagonal ]"}
            bg_val = bg_labels.get(settings["bg_style"], "[ Plain ]")
            bg_rect, cur_y = draw_setting(cur_y, "Background", bg_val, (180, 180, 255),
                                          ["Cycle: Plain / Vignette / Diagonal"])
            setting_rects["bg_style"] = bg_rect

            seed_display = f"[ {ACTIVE_SEED[:12]}.. ]" if len(ACTIVE_SEED) > 12 else (f"[ {ACTIVE_SEED} ]" if ACTIVE_SEED else "[ none ]")
            seed_col = COLORS["purpleguy"] if ACTIVE_SEED else (160, 160, 160)
            seed_rect, cur_y = draw_setting(cur_y, "Seed", seed_display, seed_col,
                                            ["Set for reproducible food RNG"])
            setting_rects["seed"] = seed_rect

            screen.set_clip(None)
            if max_scroll > 0:
                hint_txt = "Scroll for more \u2193" if panel_scroll < max_scroll else "\u2191 Scroll up for more"
                hint = controls_font.render(hint_txt, True, (130, 130, 160))
                screen.blit(hint, hint.get_rect(midbottom=(panel_x + PANEL_W // 2, SCREEN_HEIGHT - 4)))

        joy_count = pygame.joystick.get_count()
        joy_hint = f"Controllers: {joy_count} connected" if joy_count > 0 else "No controllers detected"
        joy_col  = COLORS["green"] if joy_count > 0 else dim
        controls_text = [
            "Single Player: WASD / Arrows / Controller",
            "Multiplayer: P1 WASD or Ctrl1  |  P2 Arrows or Ctrl2",
            f"Pause: ESC  |  Menu: M  |  {joy_hint}",
        ]
        for i, text in enumerate(controls_text):
            c = joy_col if i == 2 and joy_count > 0 else dim
            cs = controls_font.render(text, True, c)
            cr = cs.get_rect(center=(btn_cx, SCREEN_HEIGHT - 68 + i * 22))
            screen.blit(cs, cr)

        cheats.draw(SCREEN_WIDTH, SCREEN_HEIGHT)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            if cheats.open:
                cheats.feed_event(event, cheat_dispatch)
                continue
            if _cheat_key_open(event):
                cheats.toggle()
                continue
            if event.type == pygame.MOUSEWHEEL:
                if panel_open and panel_x < SCREEN_WIDTH:
                    panel_scroll -= event.y * 30
                    panel_scroll = max(0, min(panel_scroll, max_scroll))
            if event.type == pygame.MOUSEBUTTONDOWN:
                if stats_rect.collidepoint(event.pos):
                    stats_screen()
                elif ach_rect.collidepoint(event.pos):
                    achievements_screen()
                elif gear_rect.collidepoint(event.pos):
                    toggle_panel()
                elif panel_x < SCREEN_WIDTH:
                    if event.button == 1 and setting_rects.get("music_volume") and setting_rects["music_volume"].collidepoint(event.pos):
                        dragging_volume = "music_volume"
                    elif event.button == 1 and setting_rects.get("sfx_volume") and setting_rects["sfx_volume"].collidepoint(event.pos):
                        dragging_volume = "sfx_volume"
                    if dragging_volume:
                        bar = volume_bar_rects.get(dragging_volume)
                        if bar and bar.w:
                            val = int(max(0, min(100, (event.pos[0] - bar.left) * 100 / bar.width)))
                            settings[dragging_volume] = val
                            if dragging_volume == "music_volume": music_manager.set_music_volume(val)
                            _save_settings()
                    elif setting_rects.get("music") and setting_rects["music"].collidepoint(event.pos):
                        settings["music_muted"] = not settings["music_muted"]
                        if settings["music_muted"]:
                            pygame.mixer.music.stop()
                            music_manager.current_music = None
                        else:
                            music_manager.play_music('menu', volume=0.5)
                        _save_settings()
                    elif setting_rects.get("wrap") and setting_rects["wrap"].collidepoint(event.pos):
                        settings["wrap_around"] = not settings["wrap_around"]
                        _save_settings()
                    elif setting_rects.get("grid") and setting_rects["grid"].collidepoint(event.pos):
                        cycle = {0: 127, 127: 255, 255: 0}
                        settings["grid_opacity"] = cycle[settings["grid_opacity"]]
                        _save_settings()
                    elif setting_rects.get("controls") and setting_rects["controls"].collidepoint(event.pos):
                        schemes = ["wasd_arrows", "arrows_only"]
                        idx = schemes.index(settings["control_scheme"]) if settings["control_scheme"] in schemes else -1
                        settings["control_scheme"] = schemes[(idx + 1) % len(schemes)]
                        _save_settings()
                    elif setting_rects.get("accessibility") and setting_rects["accessibility"].collidepoint(event.pos):
                        accessibility_screen()
                    elif setting_rects.get("timer") and setting_rects["timer"].collidepoint(event.pos):
                        settings["show_timer"] = not settings["show_timer"]
                        _save_settings()
                    elif setting_rects.get("fps_counter") and setting_rects["fps_counter"].collidepoint(event.pos):
                        settings["show_fps"] = not settings.get("show_fps", False)
                        _save_settings()
                    elif setting_rects.get("fps") and setting_rects["fps"].collidepoint(event.pos):
                        fps_cycle = {30: 60, 60: 120, 120: 0, 0: 30}
                        settings["fps_limit"] = fps_cycle[settings["fps_limit"]]
                        _save_settings()
                    elif setting_rects.get("hardcore") and setting_rects["hardcore"].collidepoint(event.pos):
                        settings["hardcore"] = not settings["hardcore"]
                        if settings["hardcore"]:
                            settings["wrap_around"] = False
                        _save_settings()
                    elif setting_rects.get("double_food") and setting_rects["double_food"].collidepoint(event.pos):
                        settings["double_food"] = not settings["double_food"]
                        _save_settings()
                    elif setting_rects.get("start_length") and setting_rects["start_length"].collidepoint(event.pos):
                        cyc = {3: 5, 5: 8, 8: 12, 12: 16, 16: 3}
                        settings["start_length"] = cyc.get(settings["start_length"], 3)
                        _save_settings()
                    elif setting_rects.get("fog") and setting_rects["fog"].collidepoint(event.pos):
                        settings["fog_of_war"] = not settings["fog_of_war"]
                        _save_settings()
                    elif setting_rects.get("snake_pattern") and setting_rects["snake_pattern"].collidepoint(event.pos):
                        settings["snake_pattern"] = not settings["snake_pattern"]
                        _save_settings()
                    elif setting_rects.get("bg_style") and setting_rects["bg_style"].collidepoint(event.pos):
                        cyc = {"plain": "vignette", "vignette": "diagonal", "diagonal": "plain"}
                        settings["bg_style"] = cyc.get(settings["bg_style"], "plain")
                        _save_settings()
                    elif setting_rects.get("seed") and setting_rects["seed"].collidepoint(event.pos):
                        seed_input_overlay()
                    elif arrow_left_rect.collidepoint(event.pos):
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif arrow_right_rect.collidepoint(event.pos):
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif single_rect.collidepoint(event.pos):
                        return "single"
                    elif multi_rect.collidepoint(event.pos):
                        music_manager.stop_music()
                        return "multi"
                    elif how_to_rect.collidepoint(event.pos):
                        return "how_to"
                    elif exit_rect.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()
                else:
                    if arrow_left_rect.collidepoint(event.pos):
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif arrow_right_rect.collidepoint(event.pos):
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif single_rect.collidepoint(event.pos):
                        return "single"
                    elif multi_rect.collidepoint(event.pos):
                        music_manager.stop_music()
                        return "multi"
                    elif how_to_rect.collidepoint(event.pos):
                        return "how_to"
                    elif exit_rect.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging_volume = None
            if event.type == pygame.MOUSEMOTION and dragging_volume:
                bar = volume_bar_rects.get(dragging_volume)
                if bar and bar.w:
                    val = int(max(0, min(100, (event.pos[0] - bar.left) * 100 / bar.width)))
                    settings[dragging_volume] = val
                    if dragging_volume == "music_volume": music_manager.set_music_volume(val)
                    _save_settings()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    if panel_open and panel_sel in (2, 3):
                        key = "music_volume" if panel_sel == 2 else "sfx_volume"
                        settings[key] = max(0, settings[key] - 5)
                        if key == "music_volume": music_manager.set_music_volume(settings[key])
                        _save_settings()
                    else:
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                    DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                elif event.key == pygame.K_RIGHT:
                    if panel_open and panel_sel in (2, 3):
                        key = "music_volume" if panel_sel == 2 else "sfx_volume"
                        settings[key] = min(100, settings[key] + 5)
                        if key == "music_volume": music_manager.set_music_volume(settings[key])
                        _save_settings()
                    else:
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                    DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                elif event.key == pygame.K_UP:
                    menu_sel = (menu_sel - 1) % 4
                    nav_active = True
                elif event.key == pygame.K_DOWN:
                    menu_sel = (menu_sel + 1) % 4
                    nav_active = True
                elif event.key == pygame.K_RETURN:
                    if menu_sel == 0: return "single"
                    elif menu_sel == 1:
                        music_manager.stop_music(); return "multi"
                    elif menu_sel == 2: return "how_to"
                    else: pygame.quit(); sys.exit()
                elif event.key == pygame.K_1:
                    return "single"
                elif event.key == pygame.K_2:
                    music_manager.stop_music()
                    return "multi"
                elif event.key == pygame.K_3:
                    return "how_to"
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(load_high_score(), "menu")
                elif event.key == pygame.K_t:
                    stats_screen()
                elif event.key == pygame.K_a:
                    achievements_screen()
                elif event.key == pygame.K_c:
                    accessibility_screen()
                elif event.key == pygame.K_4 or event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            if event.type == pygame.JOYBUTTONDOWN:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                    print("FPS tracker status: {}".format("ON" if settings.get("show_fps", False) else "OFF"))
                elif _joy_is_panel_btn(event):
                    toggle_panel()
                elif _joy_is_pause_btn(event) and not panel_open:
                    achievements_screen()
                elif panel_open:
                    if event.button in (0, 2):
                        _toggle_setting(_PANEL_ROW_KEYS[panel_sel])
                    elif event.button == 1:
                        toggle_panel()
                else:
                    if event.button in (0, 2):
                        if menu_sel == 0: return "single"
                        elif menu_sel == 1:
                            music_manager.stop_music()
                            return "multi"
                        elif menu_sel == 2: return "how_to"
                        else: pygame.quit(); sys.exit()
                    elif event.button == 4:
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif event.button == 5:
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
            if event.type == pygame.JOYHATMOTION:
                if panel_open:
                    if event.value[1] > 0:   panel_sel = (panel_sel - 1) % PANEL_ROWS
                    elif event.value[1] < 0: panel_sel = (panel_sel + 1) % PANEL_ROWS
                    if event.value[0] and panel_sel in (2, 3):
                        key = "music_volume" if panel_sel == 2 else "sfx_volume"
                        settings[key] = max(0, min(100, settings[key] + (5 if event.value[0] > 0 else -5)))
                        if key == "music_volume": music_manager.set_music_volume(settings[key])
                        _save_settings()
                    _scroll_to_sel()
                else:
                    if event.value[1] > 0:    menu_sel = (menu_sel - 1) % 4; nav_active = True
                    elif event.value[1] < 0:  menu_sel = (menu_sel + 1) % 4; nav_active = True
                    elif event.value[0] == -1:
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif event.value[0] == 1:
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
            if event.type == pygame.JOYAXISMOTION:
                prev = _joy_axis_last.get(event.axis, 0.0)
                cur  = event.value
                _joy_axis_last[event.axis] = cur
                if event.axis == 1:
                    if cur < -0.55 and prev >= -0.55:
                        if panel_open: panel_sel = (panel_sel - 1) % PANEL_ROWS
                        else:          menu_sel   = (menu_sel - 1) % 4; nav_active = True
                    elif cur > 0.55 and prev <= 0.55:
                        if panel_open: panel_sel = (panel_sel + 1) % PANEL_ROWS
                        else:          menu_sel   = (menu_sel + 1) % 4; nav_active = True
                    if panel_open:
                        _scroll_to_sel()
                elif event.axis == 0 and panel_open:
                    if panel_sel in (2, 3) and ((cur < -0.55 and prev >= -0.55) or (cur > 0.55 and prev <= 0.55)):
                        key = "music_volume" if panel_sel == 2 else "sfx_volume"
                        settings[key] = max(0, min(100, settings[key] + (5 if cur > 0 else -5)))
                        if key == "music_volume": music_manager.set_music_volume(settings[key])
                        _save_settings()
                elif event.axis == 0 and not panel_open:
                    if cur < -0.55 and prev >= -0.55:
                        current_diff_idx = (current_diff_idx - 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]
                    elif cur > 0.55 and prev <= 0.55:
                        current_diff_idx = (current_diff_idx + 1) % len(diff_names)
                        DIFFICULTY = DIFFICULTY_LEVELS[diff_names[current_diff_idx]]


        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        _hwl_tick(fps_cap if fps_cap > 0 else 0)

def draw_countdown(status_callback=None):
    """Show the start countdown; an optional callback can abort it (used by LAN host)."""
    font_big  = get_font("title", 180)
    font_hint = get_font("ui", 24)
    hint_col  = _ui_text_color()
    for count in (3, 2, 1):
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 1000:
            elapsed_before_events = pygame.time.get_ticks() - start
            if status_callback is not None:
                # Callback returns False when the LAN peer disconnects.
                if status_callback(max(0, 3000 - ((3 - count) * 1000 + elapsed_before_events))) is False:
                    return False
            lost_focus = False
            for event in pygame.event.get():
                music_manager.handle_event(event)
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.ACTIVEEVENT:
                    if event.state == pygame.APPINPUTFOCUS and not event.gain:
                        lost_focus = True
                elif event.type == pygame.WINDOWFOCUSLOST:
                    lost_focus = True
            if lost_focus:
                pygame.mixer.music.pause()
                lost_at = pygame.time.get_ticks()
                regained = False
                while not regained:
                    for ev in pygame.event.get():
                        if ev.type == pygame.QUIT:
                            pygame.quit(); sys.exit()
                        elif ev.type == pygame.WINDOWFOCUSGAINED:
                            regained = True
                        elif ev.type == pygame.ACTIVEEVENT and ev.state == pygame.APPINPUTFOCUS and ev.gain:
                            regained = True
                    pygame.time.wait(50)
                pygame.mixer.music.unpause()
                start += pygame.time.get_ticks() - lost_at
                continue
            elapsed = pygame.time.get_ticks() - start
            alpha   = 255 if settings.get("reduced_flashing", False) else max(0, 255 - int(elapsed / 1000 * 255))
            draw_background()
            num_surf = font_big.render(str(count), True, COLORS["green"])
            num_surf.set_alpha(alpha)
            num_rect = num_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            screen.blit(num_surf, num_rect)
            hint_surf = font_hint.render("Get ready...", True, hint_col)
            hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 110))
            screen.blit(hint_surf, hint_rect)
            pygame.display.flip()
            _hwl_tick(60)
    return True

_FOG_OVERLAY = None
_FOG_HOLES   = {}

def _build_fog_hole_right():
    size = 460
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cy = size // 2
    blobs = [
        (size * 0.30, cy, 95,  255),
        (size * 0.46, cy, 130, 255),
        (size * 0.64, cy, 150, 255),
        (size * 0.82, cy, 130, 255),
        (size * 0.94, cy - 20, 90, 255),
        (size * 0.94, cy + 20, 90, 255),
    ]
    for bx, by, r, a in blobs:
        pygame.draw.circle(surf, (255, 255, 255, a), (int(bx), int(by)), r)
    return surf

def _get_fog_hole(direction):
    if direction not in ("RIGHT", "UP", "LEFT", "DOWN"):
        direction = "RIGHT"
    if direction in _FOG_HOLES:
        return _FOG_HOLES[direction]
    base = _build_fog_hole_right()
    rot = {"RIGHT": 0, "UP": 90, "LEFT": 180, "DOWN": -90}[direction]
    surf = pygame.transform.rotate(base, rot) if rot else base
    _FOG_HOLES[direction] = surf
    return surf

def draw_fog_of_war(head_pos, direction):
    global _FOG_OVERLAY
    if _FOG_OVERLAY is None:
        _FOG_OVERLAY = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    _FOG_OVERLAY.fill((5, 5, 10, 255))
    hole = _get_fog_hole(direction)
    hw, hh = hole.get_size()
    hx = head_pos[0] + CELL_SIZE // 2 - hw // 2
    hy = head_pos[1] + CELL_SIZE // 2 - hh // 2
    _FOG_OVERLAY.blit(hole, (hx, hy), special_flags=pygame.BLEND_RGBA_SUB)
    screen.blit(_FOG_OVERLAY, (0, 0))

def draw_snake(pos, body, direction, is_head1=True, burst_active=False):
    if burst_active:
        pulse = _pulse(pygame.time.get_ticks(), 60.0)
        head_color = (255, int(140 * pulse), 0)  
    else:
        if is_head1 and settings.get("colorblind_mode", False):
            head_color = COLORS["orange"]
        else:
            head_color = COLORS["head"] if is_head1 else COLORS["head2"]

    for idx, pos in enumerate(body):
        if idx == 0:  
            pygame.draw.rect(screen, head_color, pygame.Rect(
                pos[0], pos[1], CELL_SIZE, CELL_SIZE
            ))
            eye_size = CELL_SIZE // 5
            eye_color = (30, 30, 30) if settings["light_mode"] else COLORS["white"]

            if direction == "RIGHT":
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + CELL_SIZE - eye_size*2, pos[1] + eye_size,
                    eye_size, eye_size
                ))
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + CELL_SIZE - eye_size*2, pos[1] + CELL_SIZE - eye_size*2,
                    eye_size, eye_size
                ))
            elif direction == "LEFT":
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + eye_size, pos[1] + eye_size,
                    eye_size, eye_size
                ))
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + eye_size, pos[1] + CELL_SIZE - eye_size*2,
                    eye_size, eye_size
                ))
            elif direction == "UP":
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + eye_size, pos[1] + eye_size,
                    eye_size, eye_size
                ))
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + CELL_SIZE - eye_size*2, pos[1] + eye_size,
                    eye_size, eye_size
                ))
            elif direction == "DOWN":
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + eye_size, pos[1] + CELL_SIZE - eye_size*2,
                    eye_size, eye_size
                ))
                pygame.draw.rect(screen, eye_color, pygame.Rect(
                    pos[0] + CELL_SIZE - eye_size*2, pos[1] + CELL_SIZE - eye_size*2,
                    eye_size, eye_size
                ))
        else:  
            snake_len = max(len(body) - 1, 1)
            t = idx / snake_len  
            color_intensity = int(255 - t * 155)  
            if is_head1:
                body_color = (color_intensity, int(color_intensity * 0.45), 0) if settings.get("colorblind_mode", False) else (0, color_intensity, 0)
            else:
                body_color = (0, 0, color_intensity)  

            pygame.draw.rect(screen, body_color, pygame.Rect(
                pos[0], pos[1], CELL_SIZE, CELL_SIZE
            ))
            if settings.get("snake_pattern", True):
                _draw_scale(pos, idx, body_color)
            if settings.get("high_contrast", False):
                border_color = (0, 0, 0) if settings.get("light_mode", False) else (255, 255, 255)
            elif settings.get("colorblind_mode", False) and is_head1:
                border_color = COLORS["orange"]
            else:
                border_color = (0, 200, 0) if is_head1 else (0, 0, 200)
            pygame.draw.rect(screen, border_color, pygame.Rect(
                pos[0], pos[1], CELL_SIZE, CELL_SIZE
            ), 1)

def _draw_scale(pos, idx, body_color):
    shade = tuple(max(0, c - 45) for c in body_color)
    cx = pos[0] + CELL_SIZE // 2
    cy = pos[1] + CELL_SIZE // 2
    row_offset = -CELL_SIZE * 0.16 if idx % 2 == 0 else CELL_SIZE * 0.16
    sw = CELL_SIZE * 0.55
    sh = CELL_SIZE * 0.4
    pts = [
        (cx, cy + row_offset - sh / 2),
        (cx + sw / 2, cy + row_offset),
        (cx, cy + row_offset + sh / 2),
        (cx - sw / 2, cy + row_offset),
    ]
    pygame.draw.polygon(screen, shade, pts)

def single_player_game():
    _reset_mouse_motion()
    _log_mode_launch("Endless")
    record_mode_start("endless", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_music('ingame', loop=True, volume=0.5)
    global snake_pos, snake_body, food_pos, food_spawn, food2_pos, direction, change_to, score
    global leftover, burst1
    global debug_overlay_visible
    global _spacebar_idx

    reset_single_game()
    _spacebar_idx = 0  # reset spacebar cycle
    draw_countdown()
    if settings["control_scheme"] == "spacebar":
        _tip_popup("Wildcard Controls", [
            "One button turns you: Right -> Down -> Left -> Up, in that order.",
            "Each press advances the cycle by one step.",
            "Plan your turns ahead, you can't skip or reverse the cycle.",
        ], tip_key="wildcard_controls")

    tick_accum  = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms = pygame.time.get_ticks()
    moment_shown    = False
    moment_until_ms = 0
    MOMENT_SCORE  = 50
    MOMENT_TEXT   = "..huh. okay. you're actually good at this. good luck."

    cheats     = CheatConsole()
    haste_mult = [1.0]
    force_die  = [False]
    cheated_this_game = [False]

    def _cheat_hardcore():
        settings["hardcore"] = not settings["hardcore"]
        if settings["hardcore"]:
            settings["wrap_around"] = False
        return f"Hardcore {'ON' if settings['hardcore'] else 'OFF'}."

    def _cheat_hasted():
        haste_mult[0] += 0.5
        return f"Haste x{haste_mult[0]:.1f}"

    def _cheat_wasted():
        force_die[0] = True
        return "wasted."

    def _cheat_oldspice():
        global leftover
        occupied = list(snake_body)
        if settings.get("double_food", True):
            occupied.extend([food_pos, food2_pos])
        else:
            occupied.append(food_pos)
        leftover = {"pos": spawn_food(occupied), "born": pygame.time.get_ticks()}
        return "Leftover spawned."

    def _cheat_portalled():
        settings["wrap_around"] = not settings["wrap_around"]
        return f"Wrap-around {'ON' if settings['wrap_around'] else 'OFF'}."

    def _cheat_untildawn():
        settings["light_mode"] = not settings["light_mode"]
        _save_settings()
        return f"Theme: {'Light' if settings['light_mode'] else 'Dark'}."

    def _cheat_claude():
        music_manager._play_effect_sound()
        return "..."

    def _cheat_hello():
        return "Hello!"

    def _cheat_denied():
        return "Access was denied"

    def _cheat_svcheats():
        return "Can't change replicated ConVar sv_cheats from console of client, only server operator can change its value."

    def _cheat_thousandyards():
        settings["fog_of_war"] = not settings["fog_of_war"]
        return f"Fog of War {'ON' if settings['fog_of_war'] else 'OFF'}."

    def _cheat_securitybreach():
        nonlocal moment_shown, moment_until_ms
        moment_shown = True
        moment_until_ms = pygame.time.get_ticks() + 2800
        return "Five nights, huh?"

    cheat_dispatch = {
        "nowthisishard":    _cheat_hardcore,
        "hasted":           _cheat_hasted,
        "wasted":           _cheat_wasted,
        "oldspice":         _cheat_oldspice,
        "portalled":        _cheat_portalled,
        "noclip":           _cheat_portalled,
        "untildawn":        _cheat_untildawn,
        "claudeareyouhere": _cheat_claude,
        "helloskd":         _cheat_hello,
        "helloskulldozer":  _cheat_hello,
        "sv_cheats 1":      _cheat_svcheats,
        "impulse 101":      _cheat_denied,
        "thousandyards":    _cheat_thousandyards,
        "securitybreach":   _cheat_securitybreach,
    }

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            elif event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir is not None:
                    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
                    if mouse_dir != opposites[direction]:
                        change_to = mouse_dir
            elif cheats.open:
                code = cheats.feed_event(event, cheat_dispatch)
                if code in cheat_dispatch:
                    cheated_this_game[0] = True
                continue
            elif _cheat_key_open(event):
                cheats.toggle()
                continue
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == 0:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                    print("FPS tracker status: {}".format("ON" if settings.get("show_fps", False) else "OFF"))
                elif _joy_is_pause_btn(event):
                    if not settings["hardcore"]:
                        if pause_menu(is_multiplayer=False, mode_label="SP Endless"):
                            return "menu"
                elif settings["control_scheme"] == "spacebar" or not _joysticks:
                    if _joy_x_pressed(event, 0):
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
            elif event.type == pygame.KEYDOWN:
                if settings["control_scheme"] == "spacebar":
                    if event.key == pygame.K_SPACE:
                        change_to = _SPACEBAR_CYCLE[_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        _spacebar_idx += 1
                else:
                    key_directions = get_key_directions()
                    if event.key in key_directions:
                        change_to = key_directions[event.key]
                    if (event.key == pygame.K_SPACE
                            and settings["control_scheme"] != "spacebar"
                            and not _ach_space_flag_done[0]):
                        _ach_space_flag_done[0] = True
                        _d = load_save()
                        if not _d.get("ach_pressed_space_no_wildcard", False):
                            _d["ach_pressed_space_no_wildcard"] = True
                            save_save(_d)
                            check_achievements(_d)
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                    print("FPS tracker status: {}".format("ON" if settings.get("show_fps", False) else "OFF"))
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score)
                elif event.key == pygame.K_ESCAPE:
                    if not settings["hardcore"]:
                        if pause_menu(is_multiplayer=False, mode_label="SP Endless"):
                            return "menu"
                elif event.key == pygame.K_m:
                    if not settings["hardcore"]:
                        if confirm_quit_to_menu():
                            return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = False
                    if not settings["hardcore"]:
                        quit_to_menu = pause_menu(is_multiplayer=False, mode_label="SP Endless")
                    pygame.mixer.music.unpause()
                    if quit_to_menu:
                        return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = False
                if not settings["hardcore"]:
                    quit_to_menu = pause_menu(is_multiplayer=False, mode_label="SP Endless")
                pygame.mixer.music.unpause()
                if quit_to_menu:
                    return "menu"

        if burst1["active"] and now_ms >= burst1["end_ms"]:
            burst1["active"] = False
            print("Speedy end..")

        if leftover is not None and now_ms - leftover["born"] >= LEFTOVER_LINGER_MS:
            leftover = None
            print("Too slow! Burst pickup faded")

        if settings["hardcore"] and leftover is not None:
            leftover = None

        effective_difficulty = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0) * haste_mult[0]

        tick_accum += effective_difficulty * (dt_ms / 1000.0)
        do_step = tick_accum >= 1.0
        if do_step:
            tick_accum -= 1.0

            opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
            joy_dir = _joy_direction(0)
            if joy_dir and joy_dir != opposites[direction]:
                change_to = joy_dir
            if change_to != opposites[direction]:
                direction = change_to

            movement = {
                "UP": (0, -CELL_SIZE),
                "DOWN": (0, CELL_SIZE),
                "LEFT": (-CELL_SIZE, 0),
                "RIGHT": (CELL_SIZE, 0)
            }
            snake_pos[0] += movement[direction][0]
            snake_pos[1] += movement[direction][1]

            if settings["wrap_around"] and not settings["hardcore"]:
                grid_w = GRID_WIDTH
                grid_h = GRID_HEIGHT
                if snake_pos[0] < 0:           snake_pos[0] = grid_w - CELL_SIZE
                elif snake_pos[0] >= grid_w:   snake_pos[0] = 0
                if snake_pos[1] < 0:           snake_pos[1] = grid_h - CELL_SIZE
                elif snake_pos[1] >= grid_h:   snake_pos[1] = 0

            snake_body.insert(0, list(snake_pos))

            ate = False
            if snake_pos == food_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + ([food2_pos] if settings.get("double_food", True) else [])), "born": now_ms}
                food_pos = spawn_food(snake_body + ([food2_pos] if settings['double_food'] else []))
                print(f"Yummies food1! Score: {score}")
            elif settings["double_food"] and snake_pos == food2_pos:
                score += 1; ate = True
                if leftover is None and not settings["hardcore"]:
                    leftover = {"pos": spawn_food(snake_body + [food_pos]), "born": now_ms}
                food2_pos = spawn_food(snake_body + [food_pos])
                print(f"Yummies food2! Score: {score}")
            if not ate:
                snake_body.pop()

            if not moment_shown and score >= MOMENT_SCORE:
                moment_shown = True
                moment_until_ms = now_ms + 2800
                _d = load_save(); _d["ach_secret_50"] = True; save_save(_d)
                check_achievements(_d)

            if leftover is not None and snake_pos == leftover["pos"]:
                if not settings["hardcore"]:  # no burst in hardcore
                    burst1["active"] = True
                    burst1["end_ms"] = now_ms + BURST_DURATION_MS
                leftover = None
                print(f"Burst is a goner!")

        draw_background()
        draw_leftover(leftover, now_ms)
        draw_snake(snake_pos, snake_body, direction, True, burst_active=burst1["active"])
        if settings["fog_of_war"]:
            draw_fog_of_war(snake_pos, direction)

        draw_food_pickup(food_pos, draw_apple, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple, 0.75)

        if burst1["active"]:
            remaining = max(0, burst1["end_ms"] - now_ms)
            pulse = _pulse(now_ms, 80.0)
            r = int(255 * pulse)
            burst_font = get_font("ui", 22)
            burst_surf = burst_font.render(f"Burst active for {remaining/1000:.1f}s", True, (r, 200, 0))
            screen.blit(burst_surf, (10, 35))

        if settings["hardcore"]:
            hc_font = get_font("ui", 18)
            hc_surf = hc_font.render("HARDCORE MODE", True, (255, 40, 40))
            screen.blit(hc_surf, (10, 35))

        if now_ms < moment_until_ms:
            age = 2800 - (moment_until_ms - now_ms)
            alpha = 255
            if age < 400:      alpha = int(255 * (age / 400))
            elif age > 2300:   alpha = int(255 * max(0, (2800 - age) / 500))
            mf = get_font("title", 32)
            ms = mf.render(MOMENT_TEXT, True, (255, 220, 120))
            ms.set_alpha(alpha)
            screen.blit(ms, ms.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 90)))

        game_over = (
            (not (settings["wrap_around"] and not settings["hardcore"]) and (
                snake_pos[0] < 0 or snake_pos[0] >= GRID_WIDTH or
                snake_pos[1] < 0 or snake_pos[1] >= GRID_HEIGHT
            )) or
            any(segment == snake_pos for segment in snake_body[1:]) or
            force_die[0]
        )

        if game_over:
            force_die[0] = False
            hs = load_high_score()
            if score > hs:
                save_high_score(score)
            record_game_stats(now_ms - game_start_ms, score, cheated=cheated_this_game[0])
            record_death(now_ms - game_start_ms, fog_on=settings['fog_of_war'])
            pixel_fill_effect()
            result = game_over_menu(is_multiplayer=False, score1=score, high_score=load_high_score())
            if result == "play_again":
                reset_single_game()
                _spacebar_idx = 0
                haste_mult[0] = 1.0
                cheated_this_game[0] = False
                cheats.open = False
                cheats.buf  = []
                music_manager.current_music = None
                music_manager.play_music('ingame', loop=True, volume=0.5)
                draw_countdown()
                tick_accum = 0.0
                dt_ms = 1000.0 / 60.0
                game_start_ms = pygame.time.get_ticks()
                moment_shown    = False
                moment_until_ms = 0
                continue
            elif result == "main_menu":
                return "menu"
            else:
                pygame.quit()
                sys.exit()

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum=tick_accum, is_multiplayer=False)

        show_score(1, COLORS["white"], "consolas", 20, score, None, game_start_ms=game_start_ms)
        cheats.draw(SCREEN_WIDTH, SCREEN_HEIGHT)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        pygame.display.update()

        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)

def _mp_controller_warning():
    font_med = get_font("ui", 24)
    font_sm  = get_font("ui", 19)
    pygame.event.clear()
    open_time = pygame.time.get_ticks()
    while True:
        draw_background()
        lm  = settings["light_mode"]
        txt = _ui_text_color()
        dim = _ui_dim_color()
        now_ms = pygame.time.get_ticks()
        ready  = now_ms - open_time > 400

        title_s = render_fit("title", "Only 1 controller connected", COLORS["yummers"], SCREEN_WIDTH - 60, 58, min_size=24)
        screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120)))
        lines = [
            "P1 uses Controller 1",
            "P2 uses Arrow Keys on keyboard",
            "",
            "Press any button or key to continue." if ready else "...",
            "Connect a second controller and press R to refresh.",
        ]
        for i, line in enumerate(lines):
            c = dim if not line else txt
            s = render_fit("ui", line, c, SCREEN_WIDTH - 60, 24, min_size=14) if line else font_med.render("", True, c)
            screen.blit(s, s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30 + i * 36)))
        hint_s = font_sm.render("ESC = back to menu", True, dim)
        screen.blit(hint_s, hint_s.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200)))
        pygame.display.update()
        _hwl_tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
            if not ready:
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key in (ord("r"), ord("R")):
                    _refresh_joysticks()
                    if len(_joysticks) >= 2:
                        return True
                else:
                    return True
            if event.type == pygame.JOYBUTTONDOWN:
                return True

# ─── Local Area Network multiplayer (TCP, host-authoritative) ───────────────
LAN_PORT = 47653
LAN_DISCOVERY_PORT = 47654
LAN_PROTOCOL_VERSION = 1
LAN_CODE_LENGTH = 6


def _lan_record_locan_achievement():
    """Unlock the LocaLAN achievement locally; no achievement data is sent over the network."""
    data = load_save()
    if not data.get("ach_locan_play", False):
        data["ach_locan_play"] = True
        save_save(data)
        check_achievements(data)


def _lan_connect_socket(host, room_code):
    """Connect to a host and prove knowledge of the current LocaLAN room code."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(5.0)
        sock.connect((host, LAN_PORT))
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.sendall((json.dumps({"type": "hello", "protocol": LAN_PROTOCOL_VERSION, "code": str(room_code)}) + "\n").encode("utf-8"))
        response = b""
        while b"\n" not in response and len(response) < 4096:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        welcome = json.loads(response.split(b"\n", 1)[0].decode("utf-8")) if response else {}
        if welcome.get("type") != "welcome" or welcome.get("protocol") != LAN_PROTOCOL_VERSION:
            raise ValueError("Incompatible host or protocol version")
        sock.settimeout(1.0)
        return sock
    except Exception:
        sock.close()
        raise

class _LANPeer:
    """Small newline-delimited JSON channel. A receiver thread keeps pygame responsive."""
    def __init__(self, sock, role):
        self.sock = sock
        self.role = role
        self.sock.settimeout(1.0)
        self.connected = True
        self.error = None
        self.latest_input = "LEFT"
        self.latest_state = None
        self._send_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._thread = threading.Thread(target=self._receive_loop, daemon=True)
        self._thread.start()

    def send(self, payload):
        if not self.connected:
            return False
        try:
            raw = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
            with self._send_lock:
                self.sock.sendall(raw)
            return True
        except (OSError, ValueError) as exc:
            self.error = str(exc)
            self.connected = False
            return False

    def _receive_loop(self):
        buffer = b""
        try:
            while self.connected:
                try:
                    chunk = self.sock.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    break
                buffer += chunk
                if len(buffer) > 2_000_000:
                    raise ValueError("LAN message exceeded size limit")
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    if not line:
                        continue
                    msg = json.loads(line.decode("utf-8"))
                    if not isinstance(msg, dict):
                        continue
                    if self.role == "host" and msg.get("type") == "input":
                        direction = msg.get("direction")
                        if direction in ("UP", "DOWN", "LEFT", "RIGHT"):
                            self.latest_input = direction
                    elif self.role == "client" and msg.get("type") == "state":
                        state = msg.get("state")
                        if isinstance(state, dict):
                            with self._state_lock:
                                self.latest_state = state
        except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
            self.error = str(exc)
        finally:
            self.connected = False
            try:
                self.sock.close()
            except OSError:
                pass

    def get_state(self):
        with self._state_lock:
            return self.latest_state

    def close(self):
        self.connected = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass


def _lan_local_addresses():
    found = []
    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM):
            ip = item[4][0]
            if not ip.startswith("127.") and ip not in found:
                found.append(ip)
    except OSError:
        pass
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("192.0.2.1", 80))
        ip = probe.getsockname()[0]
        probe.close()
        if not ip.startswith("127.") and ip not in found:
            found.insert(0, ip)
    except OSError:
        pass
    return found or ["Check your network adapter's IPv4 address"]


def _lan_text_screen(title, lines, buttons=None, input_text=None, status=None):
    draw_background()
    title_s = get_font("title", 54).render(title, True, _ui_text_color())
    screen.blit(title_s, title_s.get_rect(center=(SCREEN_WIDTH // 2, 115)))
    font = get_font("ui", 24)
    y = 205
    for line in lines:
        surf = font.render(str(line), True, _ui_text_color())
        screen.blit(surf, surf.get_rect(center=(SCREEN_WIDTH // 2, y)))
        y += 38
    if input_text is not None:
        box = pygame.Rect(SCREEN_WIDTH // 2 - 250, y + 2, 500, 48)
        pygame.draw.rect(screen, _ui_text_color(), box, 1, border_radius=4)
        value = get_font("ui", 25).render(input_text or "Enter room code or host IPv4 address...", True,
                                            _ui_text_color() if input_text else (130, 130, 130))
        screen.blit(value, (box.x + 12, box.y + 8))
        y += 70
    if status:
        st = get_font("ui", 19).render(status, True, COLORS["red"] if "fail" in status.lower() or "error" in status.lower() else COLORS["cyan"])
        screen.blit(st, st.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 95)))
    if buttons:
        for i, label in enumerate(buttons):
            color = COLORS["green"] if i == 0 else (COLORS["purpleguy"] if i == 1 else COLORS["red"])
            surf = render_fit("menu", label, color, 440, 55, min_size=22)
            screen.blit(surf, surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 180 + i * 58)))
    pygame.display.update()


def lan_multiplayer_menu():
    """Returns 'local', ('host', socket), ('join', socket), or None for back."""
    selection = 0
    options = ["Classic Local Multiplayer", "Host LAN Game", "Join LAN Game", "Back"]
    while True:
        draw_background()
        title = get_font("title", 62).render("Multiplayer", True, _ui_text_color())
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 135)))
        font = get_font("ui", 29)
        rects = []
        mouse_pos = pygame.mouse.get_pos()
        hover_colors = [COLORS["cyan"], COLORS["green"], COLORS["purpleguy"], COLORS["red"]]
        for i, label in enumerate(options):
            normal = render_fit("menu", label, _ui_text_color(), SCREEN_WIDTH - 180, 60, min_size=24)
            rect = normal.get_rect(center=(SCREEN_WIDTH // 2, 265 + i * 78))
            hovered = rect.collidepoint(mouse_pos)
            if hovered:
                selection = i
            color = hover_colors[i] if i == selection or hovered else _ui_text_color()
            surf = render_fit("menu", label, color, SCREEN_WIDTH - 180, 60, min_size=24)
            rect = surf.get_rect(center=(SCREEN_WIDTH // 2, 265 + i * 78))
            screen.blit(surf, rect)
            rects.append(rect)
        hint = font.render("LAN play uses local network, so no internet is required to play. Thanks for playing by the way.", True, _ui_text_color())
        screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70)))
        pygame.display.update()
        pygame.mouse.set_visible(True)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w): selection = (selection - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s): selection = (selection + 1) % len(options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if selection == 0: return "local"
                    if selection == 1: return _lan_host_wait_screen()
                    if selection == 2: return _lan_join_screen()
                    return None
                elif event.key == pygame.K_ESCAPE: return None
                elif event.key == pygame.K_1: return "local"
                elif event.key == pygame.K_2: return _lan_host_wait_screen()
                elif event.key == pygame.K_3: return _lan_join_screen()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(rects):
                    if rect.collidepoint(event.pos):
                        if i == 0: return "local"
                        if i == 1: return _lan_host_wait_screen()
                        if i == 2: return _lan_join_screen()
                        return None


def _lan_host_wait_screen():
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    discovery = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    room_code = f"{secrets.randbelow(1_000_000):06d}"
    try:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("0.0.0.0", LAN_PORT))
        listener.listen(1)
        listener.settimeout(0.12)
        discovery.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        discovery.bind(("0.0.0.0", LAN_DISCOVERY_PORT))
        discovery.setblocking(False)
    except OSError as exc:
        listener.close()
        discovery.close()
        _lan_notice("Could not host LAN game", [f"Port {LAN_PORT} (TCP) or {LAN_DISCOVERY_PORT} (UDP) could not opened.", str(exc)[:80]], "Press Enter or Escape to go back.")
        return None

    addresses = _lan_local_addresses()
    status = "Waiting for the guy to connect..."
    discovery_reply_last_by_ip = {}
    host_screen_clock = pygame.time.Clock()
    try:
        while True:
            _lan_text_screen(
                "Host LocaLAN Game",
                ["Give the other player this 6-digit room code:", room_code,
                 "The code finds your host on the same local network.",
                 "If discovery is blocked, use one of these IPv4 addresses:", *addresses,
                 f"TCP port: {LAN_PORT} | UDP discovery: {LAN_DISCOVERY_PORT}",
                 "Allow NotASnake through your firewall on Private networks."],
                status=status
            )

            for _ in range(32):
                try:
                    packet, addr = discovery.recvfrom(2048)
                except BlockingIOError:
                    break
                except OSError:
                    break
                try:
                    query = json.loads(packet.decode("utf-8"))
                    if (isinstance(query, dict)
                            and query.get("type") == "nas_discover"
                            and query.get("protocol") == LAN_PROTOCOL_VERSION
                            and query.get("code") == room_code):
                        now = time.monotonic()
                        source_ip = addr[0]
                        # Limit replies to one per source IP every 0.5 seconds.
                        if now - discovery_reply_last_by_ip.get(source_ip, 0.0) >= 0.5:
                            reply = {"type": "nas_server", "protocol": LAN_PROTOCOL_VERSION, "code": room_code}
                            discovery.sendto(json.dumps(reply, separators=(",", ":")).encode("utf-8"), addr)
                            discovery_reply_last_by_ip[source_ip] = now
                except (UnicodeError, ValueError, json.JSONDecodeError, OSError):
                    pass

            try:
                conn, addr = listener.accept()
                conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                conn.settimeout(0.5)
                data = b""
                handshake_deadline = time.monotonic() + 0.5
                while b"\n" not in data and len(data) < 4096:
                    remaining = handshake_deadline - time.monotonic()
                    if remaining <= 0:
                        raise socket.timeout("LAN handshake timed out")
                    conn.settimeout(remaining)
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                hello = json.loads(data.split(b"\n", 1)[0].decode("utf-8")) if data else {}
                if (not isinstance(hello, dict)
                        or hello.get("type") != "hello"
                        or hello.get("protocol") != LAN_PROTOCOL_VERSION):
                    conn.close()
                    status = "Rejected connection: incompatible protocol."
                    continue
                if not secrets.compare_digest(str(hello.get("code", "")), room_code):
                    conn.close()
                    status = "Rejected connection: incorrect room code."
                    continue
                conn.sendall((json.dumps({"type": "welcome", "protocol": LAN_PROTOCOL_VERSION}) + "\n").encode("utf-8"))
                conn.settimeout(1.0)
                return ("host", conn)
            except socket.timeout:
                pass
            except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
                status = f"Connection failed: {str(exc)[:70]}"

            host_screen_clock.tick(30)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return None
    finally:
        listener.close()
        discovery.close()


def _lan_join_screen():
    entry = ""
    manual_ip_mode = False
    manual_host_pending = None
    status = "Enter the host's 6-digit room code. Searching automatically."
    discovery = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        discovery.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        discovery.bind(("", 0))
        discovery.settimeout(0.05)
    except OSError as exc:
        discovery.close()
        _lan_notice("LAN discovery unavailable", [str(exc)[:90]], "Press Enter or Escape to return.")
        return None

    last_query_ms = -1000
    try:
        while True:
            mode_label = ("Manual IPv4 mode: enter host address" if manual_ip_mode else
                          ("Manual connection: enter room code" if manual_host_pending else
                           "Room-code mode (Tab switches to manual IPv4)"))
            lines = [
                mode_label,
                f"TCP port {LAN_PORT} is used automatically.",
                "Both computers must be on the same local network.",
                "Room code is checked when joining; it is not encryption."
            ]
            _lan_text_screen("Join LocaLAN Game", lines, input_text=entry, status=status)

            now = pygame.time.get_ticks()
            if not manual_ip_mode and manual_host_pending is None and len(entry) == LAN_CODE_LENGTH and now - last_query_ms >= 400:
                query = {"type": "nas_discover", "protocol": LAN_PROTOCOL_VERSION, "code": entry}
                try:
                    discovery.sendto(json.dumps(query, separators=(",", ":")).encode("utf-8"),
                                     ("255.255.255.255", LAN_DISCOVERY_PORT))
                    last_query_ms = now
                except OSError as exc:
                    status = f"Discovery send failed: {str(exc)[:70]}"

            try:
                packet, addr = discovery.recvfrom(2048)
                reply = json.loads(packet.decode("utf-8"))
                if (not manual_ip_mode and manual_host_pending is None and isinstance(reply, dict)
                        and reply.get("type") == "nas_server"
                        and reply.get("protocol") == LAN_PROTOCOL_VERSION
                        and reply.get("code") == entry):
                    status = f"Found host at {addr[0]}. Connecting..."
                    try:
                        sock = _lan_connect_socket(addr[0], entry)
                        return ("join", sock)
                    except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as exc:
                        status = f"Host found, but connection failed: {str(exc)[:65]}"
            except socket.timeout:
                pass
            except (OSError, UnicodeError, ValueError, json.JSONDecodeError):
                pass

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    if event.key == pygame.K_TAB:
                        manual_ip_mode = not manual_ip_mode
                        manual_host_pending = None
                        entry = ""
                        status = ("Enter host IPv4 address, then press Enter." if manual_ip_mode
                                  else "Enter the host's 6-digit room code. Searching automatically.")
                        last_query_ms = -1000
                    elif event.key == pygame.K_BACKSPACE:
                        entry = entry[:-1]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if manual_ip_mode:
                            try:
                                # Accept literal IPv4 addresses only; no DNS names or arbitrary hostnames.
                                ipaddress.IPv4Address(entry.strip())
                                manual_host_pending = entry.strip()
                                manual_ip_mode = False
                                entry = ""
                                status = "Enter the host's 6-digit room code, then press Enter."
                            except ipaddress.AddressValueError:
                                status = "Enter a valid IPv4 address."
                        elif len(entry) != LAN_CODE_LENGTH or not entry.isdigit():
                            status = "Room codes are exactly 6 digits."
                        elif manual_host_pending is not None:
                            try:
                                sock = _lan_connect_socket(manual_host_pending, entry)
                                return ("join", sock)
                            except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as exc:
                                status = f"Connection failed: {str(exc)[:80]}"
                        else:
                            status = "Searching for that room code on your local network..."
                            last_query_ms = -1000
                    elif event.unicode:
                        allowed = "0123456789." if manual_ip_mode else "0123456789"
                        max_len = 45 if manual_ip_mode else LAN_CODE_LENGTH
                        if event.unicode in allowed and len(entry) < max_len:
                            entry += event.unicode
                            last_query_ms = -1000
    finally:
        discovery.close()


def _lan_notice(title, lines, hint):
    while True:
        _lan_text_screen(title, lines, status=hint)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE):
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                return


def _lan_host_snapshot(peer, phase="playing", winner=None, countdown_remaining=0):
    if not peer or not peer.connected:
        return
    now = pygame.time.get_ticks()
    state = {
        "phase": phase, "winner": winner,
        "countdown_remaining": max(0, int(countdown_remaining)),
        "snake1_pos": snake1_pos, "snake1_body": snake1_body,
        "snake2_pos": snake2_pos, "snake2_body": snake2_body,
        "direction1": direction1, "direction2": direction2,
        "score1": score1, "score2": score2,
        "food_pos": food_pos, "food2_pos": food2_pos,
        "double_food": bool(settings.get("double_food", True)),
        "leftover": ({"pos": leftover["pos"], "remaining": max(0, LEFTOVER_LINGER_MS - (now - leftover["born"]))} if leftover else None),
        "burst1": bool(burst1["active"]), "burst2": bool(burst2["active"]),
        "burst1_remaining": max(0, burst1["end_ms"] - now),
        "burst2_remaining": max(0, burst2["end_ms"] - now),
        "hardcore": bool(settings.get("hardcore", False)),
        "wrap_around": bool(settings.get("wrap_around", False)),
        "difficulty": DIFFICULTY,
    }
    peer.send({"type": "state", "state": state})


def _lan_client_game(peer):
    music_manager.play_music('ingame', loop=True, volume=0.5)
    _refresh_joysticks()
    _reset_mouse_motion()
    lan_spacebar_idx = 0
    direction = "LEFT"
    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
    last_sent = direction
    previous_phase = None
    client_game_start_ms = None
    while True:
        if not peer.connected:
            music_manager.stop_music()
            _lan_notice("LAN connection lost", ["The host disconnected or the network connection failed."], "Press Enter or Escape to return to the menu.")
            return "menu"
        state = peer.get_state()
        if state and state.get("phase") == "menu":
            music_manager.stop_music()
            _lan_notice("Host left the LAN game", ["The host returned to the main menu."], "Press Enter or Escape to return to the menu.")
            return "menu"
        if state and state.get("phase") == "playing":
            music_manager.play_music('ingame', loop=True, volume=0.5)
            if previous_phase != "playing":
                _lan_record_locan_achievement()
                direction = state.get("direction2", "LEFT")
                if direction not in ("UP", "DOWN", "LEFT", "RIGHT"):
                    direction = "LEFT"
                last_sent = direction
                client_game_start_ms = pygame.time.get_ticks()
            previous_phase = "playing"
        elif state:
            previous_phase = state.get("phase")
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                peer.close(); pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEMOTION and settings.get("mouse_controls", False) and state and state.get("phase") == "playing":
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir in ("UP", "DOWN", "LEFT", "RIGHT") and mouse_dir != opposites[direction]:
                    direction = mouse_dir
                    if direction != last_sent:
                        peer.send({"type": "input", "direction": direction})
                        last_sent = direction
            elif event.type == pygame.KEYDOWN:
                key_dir = None
                if settings.get("control_scheme") == "spacebar":
                    if event.key == pygame.K_SPACE:
                        key_dir = _SPACEBAR_CYCLE[lan_spacebar_idx % len(_SPACEBAR_CYCLE)]
                        lan_spacebar_idx += 1
                else:
                    key_dir = get_key_directions().get(event.key)
                if key_dir in ("UP", "DOWN", "LEFT", "RIGHT") and key_dir != opposites[direction]:
                    direction = key_dir
                    if direction != last_sent:
                        peer.send({"type": "input", "direction": direction})
                        last_sent = direction
                elif event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                    peer.close()
                    return "menu"
                elif event.key == pygame.K_F12:
                    take_manual_screenshot((state or {}).get("score1", 0) + (state or {}).get("score2", 0), "lan")
                elif event.key == pygame.K_F5:
                    global debug_overlay_visible
                    debug_overlay_visible = not debug_overlay_visible
        if state and state.get("phase") == "playing" and _joysticks:
            joy_dir = _joy_direction(0)
            if joy_dir in ("UP", "DOWN", "LEFT", "RIGHT") and joy_dir != opposites[direction] and joy_dir != last_sent:
                direction = joy_dir
                last_sent = direction
                peer.send({"type": "input", "direction": direction})
        if not state:
            _lan_text_screen("LAN Game", ["Connected to host.", "Waiting for the host to start the game..."], status="Connection established")
            continue
        if state.get("phase") == "countdown":
            remaining = max(0, int(state.get("countdown_remaining", 0)))
            count = max(1, min(3, (remaining + 999) // 1000))
            draw_background()
            num_surf = get_font("title", 180).render(str(count), True, COLORS["green"])
            screen.blit(num_surf, num_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 25)))
            hint = get_font("ui", 24).render("Host is starting / restarting the game...", True, _ui_text_color())
            screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 110)))
            pygame.display.update()
            clock.tick(30)
            continue
        if state.get("phase") == "over":
            draw_background()
            title = get_font("title", 86).render("Game Over", True, COLORS["red"])
            screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 110)))
            winner = state.get("winner")
            text = "Player 1 Wins!" if winner == "player1" else ("Player 2 Wins!" if winner == "player2" else "T-T-Tie!")
            label = get_font("title", 50).render(text, True, COLORS["head2"] if winner == "player2" else COLORS["head"])
            screen.blit(label, label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)))
            scores = get_font("ui", 28).render(f"P1: {state.get('score1', 0)} | P2: {state.get('score2', 0)}", True, _ui_text_color())
            screen.blit(scores, scores.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 25)))
            wait = get_font("ui", 22).render("Waiting for the host to choose Play Again or Main Menu...", True, _ui_text_color())
            screen.blit(wait, wait.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100)))
            pygame.display.update()
            continue
        # Render the host's authoritative state; this computer never simulates gameplay.
        try:
            draw_background()
            lv = state.get("leftover")
            local_leftover = {"pos": lv["pos"], "born": pygame.time.get_ticks() - (LEFTOVER_LINGER_MS - int(lv.get("remaining", 0)))} if lv else None
            draw_leftover(local_leftover, pygame.time.get_ticks())
            draw_snake(state["snake1_pos"], state["snake1_body"], state["direction1"], True, burst_active=state["burst1"])
            draw_snake(state["snake2_pos"], state["snake2_body"], state["direction2"], False, burst_active=state["burst2"])
            draw_food_pickup(state["food_pos"], draw_apple, 0.95)
            if state.get("double_food", True): draw_food_pickup(state["food2_pos"], draw_apple, 0.75)
            hud_font = get_font("ui", 20)
            if state.get("burst1"):
                surf = hud_font.render(f"P1 BURST active for {state.get('burst1_remaining', 0)/1000:.1f}s", True, (255, 180, 0)); screen.blit(surf, (10, 60))
            if state.get("burst2"):
                surf = hud_font.render(f"P2 BURST active for {state.get('burst2_remaining', 0)/1000:.1f}s", True, (0, 180, 255)); screen.blit(surf, (10, 85))
            show_score(1, COLORS["white"], "consolas", 20, state["score1"], state["score2"], game_start_ms=client_game_start_ms)
            control_hint = {
                "wasd_arrows": "WASD / Arrows",
                "ijkl": "IJKL",
                "arrows_only": "Arrow keys",
                "spacebar": "Spacebar (cycle)",
            }.get(settings.get("control_scheme"), "WASD / Arrows")
            if settings.get("mouse_controls", False):
                control_hint += " / Mouse"
            hint = get_font("ui", 16).render(f"LAN Player 2 | {control_hint} | Esc: leave", True, _ui_text_color())
            screen.blit(hint, (10, SCREEN_HEIGHT - 28))
            draw_achievement_toasts()
            draw_screenshot_flash()
            draw_fps_counter()
            pygame.display.update()
        except (KeyError, TypeError, ValueError) as exc:
            print(f"LAN state render error: {exc}")
        clock.tick(settings.get("fps_limit", 0) or 120)


def multiplayer_game(lan_peer=None):
    _log_mode_launch("LAN Multiplayer (Host)" if lan_peer else "Local Multiplayer")
    record_mode_start("mp", seeded=bool(ACTIVE_SEED), hardcore=settings["hardcore"], fog=settings["fog_of_war"])
    music_manager.play_music('ingame', loop=True, volume=0.5)
    global snake1_pos, snake1_body, snake2_pos, snake2_body, food_pos, food2_pos, food_spawn
    global direction1, change_to1, direction2, change_to2, score1, score2
    global leftover, burst1, burst2
    global debug_overlay_visible

    _refresh_joysticks()
    p1_on_joy   = len(_joysticks) >= 1
    p2_on_joy   = (len(_joysticks) >= 2) if lan_peer is None else False
    joy_warning = (p1_on_joy and not p2_on_joy) if lan_peer is None else False

    if joy_warning:
        if not _mp_controller_warning():
            return "menu"
        p2_on_joy = len(_joysticks) >= 2

    reset_multiplayer_game()
    if lan_peer is not None:
        _reset_mouse_motion()
    lan_p1_spacebar_idx = 0

    # Define the LAN countdown callback before the first countdown uses it.
    # The same callback is reused for restart countdowns later in this function.
    lan_countdown_last_snapshot_ms = -1000

    def _lan_countdown_status(remaining_ms):
        nonlocal lan_countdown_last_snapshot_ms
        if lan_peer is None:
            return True
        if not lan_peer.connected:
            return False
        now = pygame.time.get_ticks()
        # Keep the client visibly informed without flooding the socket with full snapshots.
        if now - lan_countdown_last_snapshot_ms >= 100:
            if not lan_peer.send({"type": "state", "state": {
                "phase": "countdown",
                "countdown_remaining": max(0, int(remaining_ms)),
                "score1": score1, "score2": score2,
            }}):
                return False
            lan_countdown_last_snapshot_ms = now
        return lan_peer.connected

    if not draw_countdown(status_callback=_lan_countdown_status if lan_peer is not None else None):
        _lan_notice("LAN player disconnected", ["The other player left during the countdown."],
                    "The game was cancelled before starting. Press Enter or Escape to return.")
        if lan_peer is not None:
            lan_peer.close()
        return "menu"

    if lan_peer is not None:
        _lan_record_locan_achievement()

    tick_accum1 = 0.0
    tick_accum2 = 0.0
    dt_ms = 1000.0 / 60.0
    game_start_ms = pygame.time.get_ticks()

    cheats          = CheatConsole()
    mp_boost_end_ms = [0]
    cheated_this_game = [False]
    lan_last_snapshot_ms = 0

    def _cheat_godofwar():
        mp_boost_end_ms[0] = pygame.time.get_ticks() + 60000
        return "Both snakes hasted for 60s."

    def _cheat_yummers():
        global food_pos, leftover
        all_pos = snake1_body + snake2_body
        food_pos = spawn_food(all_pos + ([food2_pos] if settings.get("double_food", True) else []))
        leftover_occupied = all_pos + [food_pos]
        if settings.get("double_food", True):
            leftover_occupied.append(food2_pos)
        leftover = {"pos": spawn_food(leftover_occupied), "born": pygame.time.get_ticks()}
        return "Food and leftover respawned."

    def _cheat_claude():
        music_manager._play_effect_sound()
        return "..."

    def _cheat_untildawn():
        settings["light_mode"] = not settings["light_mode"]
        _save_settings()
        return f"Theme: {'Light' if settings['light_mode'] else 'Dark'}."

    def _cheat_hello():
        return "Hello!"

    def _cheat_denied():
        return "Access was denied"

    def _cheat_svcheats():
        return "Can't change replicated ConVar sv_cheats from console of client, only server operator can change its value."

    cheat_dispatch = {
        "godofwar":         _cheat_godofwar,
        "yummers":          _cheat_yummers,
        "untildawn":        _cheat_untildawn,
        "claudeareyouhere": _cheat_claude,
        "helloskd":         _cheat_hello,
        "helloskulldozer":  _cheat_hello,
        "sv_cheats 1":      _cheat_svcheats,
        "impulse 101":      _cheat_denied,
    }

    while True:
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                _refresh_joysticks()
                p1_on_joy = len(_joysticks) >= 1
                p2_on_joy = (len(_joysticks) >= 2) if lan_peer is None else False
            elif cheats.open:
                code = cheats.feed_event(event, cheat_dispatch)
                if code in cheat_dispatch:
                    cheated_this_game[0] = True
                continue
            elif _cheat_key_open(event):
                cheats.toggle()
                continue
            elif event.type == pygame.JOYBUTTONDOWN:
                if _joy_is_debug_btn(event):
                    debug_overlay_visible = not debug_overlay_visible
                    print("FPS tracker status: {}".format("ON" if settings.get("show_fps", False) else "OFF"))
                elif _joy_is_pause_btn(event):
                    if pause_menu(is_multiplayer=True, mode_label="Multiplayer"):
                        return "menu"
                elif event.joy == 0 and _joy_x_pressed(event, 0) and settings["control_scheme"] == "spacebar":
                    change_to1 = _SPACEBAR_CYCLE[0]
            elif event.type == pygame.MOUSEMOTION and lan_peer is not None and settings.get("mouse_controls", False):
                mouse_dir = _mouse_motion_direction(event.rel)
                if mouse_dir in ("UP", "DOWN", "LEFT", "RIGHT") and mouse_dir != {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}[direction1]:
                    change_to1 = mouse_dir
            elif event.type == pygame.KEYDOWN:
                if lan_peer is not None:
                    p1_key_directions = get_key_directions() if settings.get("control_scheme") != "spacebar" else {}
                else:
                    p1_key_directions = {ord("w"): "UP", ord("s"): "DOWN", ord("a"): "LEFT", ord("d"): "RIGHT"}
                p2_key_directions = {
                    pygame.K_UP: "UP", pygame.K_DOWN: "DOWN",
                    pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT"
                }
                if not p1_on_joy:
                    if lan_peer is not None and settings.get("control_scheme") == "spacebar":
                        if event.key == pygame.K_SPACE:
                            change_to1 = _SPACEBAR_CYCLE[lan_p1_spacebar_idx % len(_SPACEBAR_CYCLE)]
                            lan_p1_spacebar_idx += 1
                    elif event.key in p1_key_directions:
                        change_to1 = p1_key_directions[event.key]
                if lan_peer is None and (not p2_on_joy) and event.key in p2_key_directions:
                    change_to2 = p2_key_directions[event.key]
                if event.key == pygame.K_F5:
                    debug_overlay_visible = not debug_overlay_visible
                elif event.key == pygame.K_F6:
                    settings["show_fps"] = not settings.get("show_fps", False); _save_settings()
                    print("FPS tracker status: {}".format("ON" if settings.get("show_fps", False) else "OFF"))
                elif event.key == pygame.K_F12:
                    take_manual_screenshot(score1 + score2)
                elif event.key == pygame.K_ESCAPE:
                    if pause_menu(is_multiplayer=True, mode_label="Multiplayer"):
                        return "menu"
                elif event.key == pygame.K_m:
                    if confirm_quit_to_menu():
                        return "menu"
            elif event.type == pygame.ACTIVEEVENT:
                if event.state == pygame.APPINPUTFOCUS and not event.gain:
                    _log_all_events_for_focus_debug(event)
                    pygame.mixer.music.pause()
                    quit_to_menu = pause_menu(is_multiplayer=True, mode_label="Multiplayer")
                    pygame.mixer.music.unpause()
                    if quit_to_menu:
                        return "menu"
            elif event.type == pygame.WINDOWFOCUSLOST:
                _log_all_events_for_focus_debug(event)
                pygame.mixer.music.pause()
                quit_to_menu = pause_menu(is_multiplayer=True, mode_label="Multiplayer")
                pygame.mixer.music.unpause()
                if quit_to_menu:
                    return "menu"

        if lan_peer is not None:
            if not lan_peer.connected:
                print("LAN player disconnected; ending host session.")
                _lan_notice("LAN player disconnected", ["The other computer left or lost its connection."], "Press Enter or Escape to return to the menu.")
                lan_peer.close()
                return "menu"
            remote_direction = lan_peer.latest_input
            if remote_direction in ("UP", "DOWN", "LEFT", "RIGHT"):
                change_to2 = remote_direction

        if burst1["active"] and now_ms >= burst1["end_ms"]:
            burst1["active"] = False
        if burst2["active"] and now_ms >= burst2["end_ms"]:
            burst2["active"] = False

        if leftover is not None and now_ms - leftover["born"] >= LEFTOVER_LINGER_MS:
            leftover = None

        opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
        movement = {
            "UP": (0, -CELL_SIZE), "DOWN": (0, CELL_SIZE),
            "LEFT": (-CELL_SIZE, 0), "RIGHT": (CELL_SIZE, 0)
        }

        boost = 1.5 if now_ms < mp_boost_end_ms[0] else 1.0
        eff1 = DIFFICULTY * (BURST_MULTIPLIER if burst1["active"] else 1.0) * boost
        tick_accum1 += eff1 * (dt_ms / 1000.0)
        if tick_accum1 >= 1.0:
            tick_accum1 -= 1.0
            if p1_on_joy:
                joy_dir1 = _joy_direction(0)
                if joy_dir1 and joy_dir1 != opposites[direction1]:
                    change_to1 = joy_dir1
            if change_to1 != opposites[direction1]:
                direction1 = change_to1
            snake1_pos[0] += movement[direction1][0]
            snake1_pos[1] += movement[direction1][1]
            if settings["wrap_around"]:
                grid_w = GRID_WIDTH
                grid_h = GRID_HEIGHT
                if snake1_pos[0] < 0:          snake1_pos[0] = grid_w - CELL_SIZE
                elif snake1_pos[0] >= grid_w:  snake1_pos[0] = 0
                if snake1_pos[1] < 0:          snake1_pos[1] = grid_h - CELL_SIZE
                elif snake1_pos[1] >= grid_h:  snake1_pos[1] = 0
            snake1_body.insert(0, list(snake1_pos))

            if snake1_pos == food_pos:
                score1 += 1
                food_spawn = False
                if not settings["hardcore"]:
                    pickup_pos = spawn_food(snake1_body + snake2_body + ([food2_pos] if settings.get("double_food", True) else []))
                    leftover = {"pos": pickup_pos, "born": now_ms}
            elif settings["double_food"] and snake1_pos == food2_pos:
                score1 += 1
                food2_pos = spawn_food(snake1_body + snake2_body + [food_pos])
            else:
                snake1_body.pop()

            if leftover is not None and snake1_pos == leftover["pos"]:
                if not settings["hardcore"]:
                    burst1["active"] = True
                    burst1["end_ms"] = now_ms + BURST_DURATION_MS
                leftover = None

        eff2 = DIFFICULTY * (BURST_MULTIPLIER if burst2["active"] else 1.0) * boost
        tick_accum2 += eff2 * (dt_ms / 1000.0)
        if tick_accum2 >= 1.0:
            tick_accum2 -= 1.0
            if p2_on_joy:
                joy_dir2 = _joy_direction(1)
                if joy_dir2 and joy_dir2 != opposites[direction2]:
                    change_to2 = joy_dir2
            if change_to2 != opposites[direction2]:
                direction2 = change_to2
            snake2_pos[0] += movement[direction2][0]
            snake2_pos[1] += movement[direction2][1]
            if settings["wrap_around"]:
                grid_w = GRID_WIDTH
                grid_h = GRID_HEIGHT
                if snake2_pos[0] < 0:          snake2_pos[0] = grid_w - CELL_SIZE
                elif snake2_pos[0] >= grid_w:  snake2_pos[0] = 0
                if snake2_pos[1] < 0:          snake2_pos[1] = grid_h - CELL_SIZE
                elif snake2_pos[1] >= grid_h:  snake2_pos[1] = 0
            snake2_body.insert(0, list(snake2_pos))

            if snake2_pos == food_pos:
                score2 += 1
                food_spawn = False
                if not settings["hardcore"]:
                    pickup_pos = spawn_food(snake1_body + snake2_body + [food_pos])
                    leftover = {"pos": pickup_pos, "born": now_ms}
            elif settings["double_food"] and snake2_pos == food2_pos:
                score2 += 1
                food2_pos = spawn_food(snake1_body + snake2_body + [food_pos])
            else:
                snake2_body.pop()

            if leftover is not None and snake2_pos == leftover["pos"]:
                if not settings["hardcore"]:
                    burst2["active"] = True
                    burst2["end_ms"] = now_ms + BURST_DURATION_MS
                leftover = None

        if not food_spawn:
            all_snake_positions = snake1_body + snake2_body
            occ = all_snake_positions + ([food2_pos] if settings["double_food"] else [])
            food_pos = spawn_food(occ)
            food_spawn = True

        draw_background()

        draw_leftover(leftover, now_ms)
        draw_snake(snake1_pos, snake1_body, direction1, True,  burst_active=burst1["active"])
        draw_snake(snake2_pos, snake2_body, direction2, False, burst_active=burst2["active"])

        draw_food_pickup(food_pos, draw_apple, 0.95)
        if settings["double_food"]:
            draw_food_pickup(food2_pos, draw_apple, 0.75)

        hud_font = get_font("ui", 20)
        if burst1["active"]:
            remaining = max(0, burst1["end_ms"] - now_ms)
            pulse = _pulse(now_ms, 80.0)
            surf = hud_font.render(f"P1 BURST active for {remaining/1000:.1f}s", True, (255, int(200*pulse), 0))
            screen.blit(surf, (10, 60))
        if burst2["active"]:
            remaining = max(0, burst2["end_ms"] - now_ms)
            pulse = _pulse(now_ms, 80.0)
            surf = hud_font.render(f"P2 BURST active for {remaining/1000:.1f}s", True, (0, int(200*pulse), 255))
            screen.blit(surf, (10, 85))

        wall_kill = not settings["wrap_around"]
        head_collision = (snake1_pos == snake2_pos)

        p1_game_over = (
            (wall_kill and (
                snake1_pos[0] < 0 or snake1_pos[0] >= GRID_WIDTH or
                snake1_pos[1] < 0 or snake1_pos[1] >= GRID_HEIGHT
            )) or
            any(segment == snake1_pos for segment in snake1_body[1:]) or
            any(segment == snake1_pos for segment in snake2_body[1:]) or
            head_collision
        )
        p2_game_over = (
            (wall_kill and (
                snake2_pos[0] < 0 or snake2_pos[0] >= GRID_WIDTH or
                snake2_pos[1] < 0 or snake2_pos[1] >= GRID_HEIGHT
            )) or
            any(segment == snake2_pos for segment in snake2_body[1:]) or
            any(segment == snake2_pos for segment in snake1_body[1:]) or
            head_collision
        )

        if p1_game_over or p2_game_over:
            if p1_game_over and p2_game_over:
                if score1 > score2:
                    winner = "player1"
                elif score2 > score1:
                    winner = "player2"
                else:
                    winner = "tie"
            elif p1_game_over and not p2_game_over:
                winner = "player2"
            elif p2_game_over and not p1_game_over:
                winner = "player1"
            else:
                winner = "tie" 

            print(f"Game over! Our winner={winner}, score1={score1}, score2={score2}")
            record_death(now_ms - game_start_ms, fog_on=settings["fog_of_war"])
            record_game_stats(now_ms - game_start_ms, score1 + score2,
                               cheated=cheated_this_game[0], is_mp=True, winner=winner)
            _d = load_save()
            if p1_game_over != p2_game_over:
                _d["ach_mp_solo_death"] = True
            if winner == "tie" and score1 == 0 and score2 == 0:
                _d["ach_mp_tie_zero_food"] = True
            save_save(_d)
            check_achievements(_d)
            pixel_fill_effect()
            if lan_peer is not None:
                _lan_host_snapshot(lan_peer, phase="over", winner=winner)
            result = game_over_menu(is_multiplayer=True, score1=score1, score2=score2, winner=winner)
            if result == "play_again":
                reset_multiplayer_game()
                if lan_peer is not None:
                    lan_peer.latest_input = "LEFT"
                mp_boost_end_ms[0] = 0
                cheated_this_game[0] = False
                cheats.open = False
                cheats.buf  = []
                music_manager.current_music = None
                music_manager.play_music('ingame', loop=True, volume=0.5)
                if not draw_countdown(status_callback=_lan_countdown_status if lan_peer is not None else None):
                    _lan_notice("LAN player disconnected", ["The other player left during the restart countdown."],
                                "The next round was cancelled. Press Enter or Escape to return.")
                    if lan_peer is not None:
                        lan_peer.close()
                    return "menu"
                tick_accum1 = tick_accum2 = 0.0
                dt_ms = 1000.0 / 60.0
                game_start_ms = pygame.time.get_ticks()
                continue
            elif result == "main_menu":
                if lan_peer is not None: _lan_host_snapshot(lan_peer, phase="menu", winner=winner)
                return "menu"
            else:
                pygame.quit()
                sys.exit()

        if debug_overlay_visible:
            draw_debug_overlay(tick_accum1=tick_accum1, tick_accum2=tick_accum2, is_multiplayer=True)

        show_score(1, COLORS["white"], "consolas", 20, score1, score2, game_start_ms=game_start_ms)
        cheats.draw(SCREEN_WIDTH, SCREEN_HEIGHT)
        draw_achievement_toasts()
        draw_screenshot_flash()
        draw_fps_counter()
        if lan_peer is not None and now_ms - lan_last_snapshot_ms >= 33:
            _lan_host_snapshot(lan_peer, phase="playing")
            lan_last_snapshot_ms = now_ms
        pygame.display.update()
        fps_cap = settings["fps_limit"]
        dt_ms = min(_hwl_tick(fps_cap if fps_cap > 0 else 0), 100)

if __name__ == "__main__":
    _startup_data = load_save()
    if not _startup_data.get("tutorial_seen", False):
        interactive_tutorial()
    while True:
        game_mode = main_menu()

        if game_mode == "single":
            while True:
                choice = sp_mode_select()
                if choice == "back":
                    break
                elif isinstance(choice, tuple) and choice[0] == "endless":
                    result = single_player_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "sa":
                    result = score_attack_game(choice[1])
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "shrink":
                    result = shrink_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "deathmatch":
                    result = deathmatch_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "pacifist":
                    result = pacifist_percent_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "trust":
                    result = trust_issues_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "chaos":
                    result = chaos_mode_game()
                    if result == "menu":
                        break
                elif isinstance(choice, tuple) and choice[0] == "rewind":
                    result = rewind_game()
                    if result == "menu":
                        break
        elif game_mode == "multi":
            mp_choice = lan_multiplayer_menu()
            if mp_choice == "local":
                result = multiplayer_game()
            elif isinstance(mp_choice, tuple) and mp_choice[0] == "host":
                peer = _LANPeer(mp_choice[1], "host")
                result = multiplayer_game(lan_peer=peer)
                peer.close()
            elif isinstance(mp_choice, tuple) and mp_choice[0] == "join":
                peer = _LANPeer(mp_choice[1], "client")
                result = _lan_client_game(peer)
                peer.close()
            else:
                result = "menu"
            if result == "menu":
                continue
        elif game_mode == "how_to":
            how_to_play_screen()
        else:
            pygame.quit()
            sys.exit()
