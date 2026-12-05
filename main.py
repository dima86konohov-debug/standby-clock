import json
import math
import os
import re
import ssl
import threading
import urllib.parse
import urllib.request
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import (
    Color,
    Ellipse,
    Line,
    PopMatrix,
    PushMatrix,
    Rectangle,
    RoundedRectangle,
    Scale,
    Translate,
)
from kivy.graphics.texture import Texture
from kivy.metrics import dp, sp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image as ImageWidget
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import platform

try:
    import certifi
except ImportError:
    certifi = None

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_ROOT = os.path.join(BASE_DIR, "fonts")
CLOCK_DIGITS_DIR = os.path.join(FONTS_ROOT, "clock_digits")


THEMES = [
    {
        "name": "iOS 26 Ocean Wave",
        "c_tl": (0.14, 0.44, 0.48),
        "c_tr": (0.02, 0.08, 0.16),
        "c_bl": (0.02, 0.16, 0.14),
        "c_br": (0.04, 0.14, 0.30),
        "wave_a": (0.12, 0.56, 0.58),
        "wave_b": (0.04, 0.24, 0.54),
        "clock_fill": (0.86, 0.94, 0.99, 0.72),
        "card_bg": (1, 1, 1, 0.10),
        "card_border": (1, 1, 1, 0.28),
        "text": (0.96, 0.99, 1.0, 0.95),
        "subtext": (0.82, 0.92, 0.98, 0.80),
    },
    {
        "name": "StandBy Night (OLED)",
        "c_tl": (0.0, 0.0, 0.0),
        "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.04, 0.0, 0.0),
        "c_br": (0.0, 0.0, 0.0),
        "wave_a": (0.14, 0.01, 0.01),
        "wave_b": (0.06, 0.0, 0.0),
        "clock_fill": (1.0, 0.23, 0.19, 0.92),
        "card_bg": (0.12, 0.02, 0.02, 0.55),
        "card_border": (1.0, 0.32, 0.26, 0.45),
        "text": (1.0, 0.30, 0.24, 0.95),
        "subtext": (0.88, 0.24, 0.20, 0.75),
    },
    {
        "name": "iOS Sunset Mesh",
        "c_tl": (0.28, 0.10, 0.34),
        "c_tr": (0.08, 0.06, 0.20),
        "c_bl": (0.14, 0.04, 0.14),
        "c_br": (0.38, 0.14, 0.22),
        "wave_a": (0.82, 0.36, 0.32),
        "wave_b": (0.36, 0.16, 0.58),
        "clock_fill": (1.0, 0.95, 0.93, 0.74),
        "card_bg": (1, 1, 1, 0.11),
        "card_border": (1, 0.86, 0.78, 0.34),
        "text": (1.0, 0.95, 0.93, 0.95),
        "subtext": (0.95, 0.82, 0.80, 0.80),
    },
    {
        "name": "Deep Emerald",
        "c_tl": (0.04, 0.24, 0.20),
        "c_tr": (0.02, 0.08, 0.10),
        "c_bl": (0.01, 0.07, 0.06),
        "c_br": (0.06, 0.26, 0.22),
        "wave_a": (0.16, 0.62, 0.46),
        "wave_b": (0.05, 0.32, 0.38),
        "clock_fill": (0.88, 0.98, 0.95, 0.72),
        "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.72, 1, 0.90, 0.32),
        "text": (0.94, 1.0, 0.97, 0.95),
        "subtext": (0.76, 0.92, 0.86, 0.78),
    },
    {
        "name": "Midnight Violet",
        "c_tl": (0.16, 0.07, 0.34),
        "c_tr": (0.04, 0.03, 0.12),
        "c_bl": (0.06, 0.02, 0.16),
        "c_br": (0.24, 0.09, 0.42),
        "wave_a": (0.58, 0.28, 0.92),
        "wave_b": (0.22, 0.12, 0.65),
        "clock_fill": (0.94, 0.88, 1.0, 0.82),
        "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.84, 0.72, 1.0, 0.32),
        "text": (0.97, 0.94, 1.0, 0.96),
        "subtext": (0.82, 0.76, 0.96, 0.80),
    },
    {
        "name": "Cyber Mint",
        "c_tl": (0.03, 0.20, 0.24),
        "c_tr": (0.02, 0.06, 0.10),
        "c_bl": (0.02, 0.14, 0.16),
        "c_br": (0.05, 0.28, 0.26),
        "wave_a": (0.12, 0.85, 0.72),
        "wave_b": (0.08, 0.48, 0.78),
        "clock_fill": (0.82, 1.0, 0.96, 0.82),
        "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.55, 1.0, 0.88, 0.34),
        "text": (0.92, 1.0, 0.98, 0.96),
        "subtext": (0.72, 0.94, 0.89, 0.80),
    },
    {
        "name": "Amber Gold",
        "c_tl": (0.28, 0.16, 0.04),
        "c_tr": (0.08, 0.05, 0.02),
        "c_bl": (0.12, 0.06, 0.02),
        "c_br": (0.34, 0.20, 0.05),
        "wave_a": (0.95, 0.62, 0.16),
        "wave_b": (0.68, 0.34, 0.08),
        "clock_fill": (1.0, 0.92, 0.74, 0.84),
        "card_bg": (1, 1, 1, 0.10),
        "card_border": (1.0, 0.82, 0.48, 0.34),
        "text": (1.0, 0.96, 0.86, 0.96),
        "subtext": (0.95, 0.85, 0.66, 0.80),
    },
    {
        "name": "Arctic Ice",
        "c_tl": (0.16, 0.34, 0.52),
        "c_tr": (0.06, 0.14, 0.26),
        "c_bl": (0.08, 0.20, 0.34),
        "c_br": (0.20, 0.42, 0.62),
        "wave_a": (0.52, 0.80, 1.0),
        "wave_b": (0.24, 0.52, 0.86),
        "clock_fill": (0.95, 0.99, 1.0, 0.84),
        "card_bg": (1, 1, 1, 0.12),
        "card_border": (0.86, 0.95, 1.0, 0.36),
        "text": (0.98, 1.0, 1.0, 0.96),
        "subtext": (0.84, 0.93, 1.0, 0.82),
    },
    {
        "name": "Rose Quartz",
        "c_tl": (0.32, 0.10, 0.22),
        "c_tr": (0.09, 0.04, 0.10),
        "c_bl": (0.14, 0.04, 0.10),
        "c_br": (0.36, 0.12, 0.26),
        "wave_a": (0.92, 0.38, 0.62),
        "wave_b": (0.56, 0.18, 0.48),
        "clock_fill": (1.0, 0.90, 0.95, 0.82),
        "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.76, 0.88, 0.34),
        "text": (1.0, 0.94, 0.97, 0.96),
        "subtext": (0.96, 0.80, 0.88, 0.80),
    },
    {
        "name": "Pure Stealth OLED",
        "c_tl": (0.0, 0.0, 0.0),
        "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.0, 0.0, 0.0),
        "c_br": (0.0, 0.0, 0.0),
        "wave_a": (0.05, 0.05, 0.07),
        "wave_b": (0.03, 0.03, 0.05),
        "clock_fill": (0.90, 0.92, 0.96, 0.85),
        "card_bg": (0.06, 0.06, 0.08, 0.65),
        "card_border": (0.65, 0.68, 0.75, 0.30),
        "text": (0.92, 0.94, 0.98, 0.95),
        "subtext": (0.68, 0.72, 0.78, 0.78),
    },
]

DAYS_SHORT_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
MONTHS_SHORT_RU = [
    "янв.", "фев.", "мар.", "апр.", "мая", "июн.",
    "июл.", "авг.", "сен.", "окт.", "ноя.", "дек.",
]

UI_FONT_NAMES = {
    "clock_regular.ttf",
    "clock-regular.ttf",
    "clock_bold.ttf",
    "clock.ttf",
}


def _natural_font_sort_key(path):
    name = os.path.basename(path).lower()
    return [
        int(part) if part.isdigit() else part
        for part in re.split(r"(\d+)", name)
    ]


def make_wave_texture(theme, w=48, h=96):
    c_tl, c_tr = theme["c_tl"], theme["c_tr"]
    c_bl, c_br = theme["c_bl"], theme["c_br"]
    wa, wb = theme["wave_a"], theme["wave_b"]

    buf = bytearray(w * h * 4)
    idx = 0
    for y in range(h):
        ty = y / (h - 1)
        for x in range(w):
            tx = x / (w - 1)
            r = (c_bl[0] * (1 - tx) + c_br[0] * tx) * (1 - ty) + (
                c_tl[0] * (1 - tx) + c_tr[0] * tx
            ) * ty
            g = (c_bl[1] * (1 - tx) + c_br[1] * tx) * (1 - ty) + (
                c_tl[1] * (1 - tx) + c_tr[1] * tx
            ) * ty
            b = (c_bl[2] * (1 - tx) + c_br[2] * tx) * (1 - ty) + (
                c_tl[2] * (1 - tx) + c_tr[2] * tx
            ) * ty

            curve1 = 0.42 + 0.24 * math.sin(tx * 2.8 - 0.4)
            w1 = math.exp(-(((ty - curve1) ** 2) / 0.048)) * 0.65

            curve2 = 0.74 - 0.28 * math.cos(tx * 2.3 + 0.3)
            w2 = math.exp(-(((ty - curve2) ** 2) / 0.065)) * 0.55

            r = r * (1 - w1 - w2 * 0.5) + wa[0] * w1 + wb[0] * w2 * 0.6
            g = g * (1 - w1 - w2 * 0.5) + wa[1] * w1 + wb[1] * w2 * 0.6
            b = b * (1 - w1 - w2 * 0.5) + wa[2] * w1 + wb[2] * w2 * 0.6

            buf[idx] = max(0, min(255, int(r * 255)))
            buf[idx + 1] = max(0, min(255, int(g * 255)))
            buf[idx + 2] = max(0, min(255, int(b * 255)))
            buf[idx + 3] = 255
            idx += 4

    tex = Texture.create(size=(w, h), colorfmt="rgba")
    tex.blit_buffer(bytes(buf), colorfmt="rgba", bufferfmt="ubyte")
    tex.mag_filter = "linear"
    tex.min_filter = "linear"
    return tex


def wmo_description_and_type(code):
    if code == 0:
        return "Ясно", "sun"
    if code in (1, 2):
        return "Малооблачно", "partly"
    if code == 3:
        return "Облачно", "cloud"
    if code in (45, 48):
        return "Туман", "cloud"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "Дождь", "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "Снег", "snow"
    if code in (95, 96, 99):
        return "Гроза", "storm"
    return "Переменно", "partly"


def get_font(bold=False):
    candidates = (
        [
            os.path.join(FONTS_ROOT, "clock_bold.ttf"),
            os.path.join(FONTS_ROOT, "clock.ttf"),
        ]
        if bold
        else [
            os.path.join(FONTS_ROOT, "clock_regular.ttf"),
            os.path.join(FONTS_ROOT, "clock-regular.ttf"),
            os.path.join(FONTS_ROOT, "clock.ttf"),
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return path
    return "Roboto"


def discover_clock_digit_fonts():
    found = []
    if os.path.isdir(CLOCK_DIGITS_DIR):
        for root_dir, _, files in os.walk(CLOCK_DIGITS_DIR):
            for fname in sorted(files):
                if fname.lower().endswith(".ttf"):
                    found.append(os.path.join(root_dir, fname))
        found.sort(key=_natural_font_sort_key)
        if found:
            return found

    if os.path.isdir(FONTS_ROOT):
        for root_dir, _, files in os.walk(FONTS_ROOT):
            if os.path.abspath(root_dir) == os.path.abspath(CLOCK_DIGITS_DIR):
                continue
            for fname in sorted(files):
                low = fname.lower()
                if low.endswith(".ttf") and low not in UI_FONT_NAMES:
                    found.append(os.path.join(root_dir, fname))
        found.sort(key=_natural_font_sort_key)

    return found

def get_digits_font():
    fonts = discover_clock_digit_fonts()
    if fonts:
        return fonts[0], True
    return get_font(bold=False), False


def http_get_json(url, timeout=10):
    req = urllib.request.Request(
        url, headers={"User-Agent": "GlassClockStandBy/1.0"}
    )
    if certifi:
        ctx = ssl.create_default_context(cafile=certifi.where())
    else:
        ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

def open_android_alarm(hour, minute, label="StandBy Clock", open_list_only=False):
    if platform != "android":
        return False, "Встроенный будильник доступен на устройстве Android"
    try:
        from android.runnable import run_on_ui_thread
        from jnius import autoclass

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        AlarmClock = autoclass("android.provider.AlarmClock")

        if open_list_only:
            intent = Intent(AlarmClock.ACTION_SHOW_ALARMS)
        else:
            intent = Intent(AlarmClock.ACTION_SET_ALARM)
            intent.putExtra(AlarmClock.EXTRA_HOUR, int(hour))
            intent.putExtra(AlarmClock.EXTRA_MINUTES, int(minute))
            intent.putExtra(AlarmClock.EXTRA_MESSAGE, str(label))
            intent.putExtra(AlarmClock.EXTRA_SKIP_UI, False)

        activity = PythonActivity.mActivity

        @run_on_ui_thread
        def _start_alarm_activity():
            try:
                if intent.resolveActivity(activity.getPackageManager()) is not None:
                    activity.startActivity(intent)
                else:
                    fallback = Intent(AlarmClock.ACTION_SHOW_ALARMS)
                    if fallback.resolveActivity(activity.getPackageManager()) is not None:
                        activity.startActivity(fallback)
            except Exception:
                pass

        _start_alarm_activity()
        return True, f"Будильник {int(hour):02d}:{int(minute):02d} передан в систему"
    except Exception as e:
        return False, f"Не удалось открыть будильник: {e}"

class PillButton(Button):
    def __init__(self, bg_rgba=(1, 1, 1, 0.14), radius=16, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.bg_rgba = bg_rgba
        self.radius = radius
        self.halign = kwargs.get("halign", "center")
        self.valign = kwargs.get("valign", "middle")
        self.bind(pos=self._redraw, size=self._redraw, state=self._redraw)
        self._redraw()

    def _redraw(self, *args):
        self.text_size = (max(1, self.width - dp(12)), None)
        self.canvas.before.clear()
        r = min(dp(self.radius), self.height * 0.5)
        alpha = min(
            1.0, self.bg_rgba[3] + (0.14 if self.state == "down" else 0.0)
        )
        with self.canvas.before:
            Color(self.bg_rgba[0], self.bg_rgba[1], self.bg_rgba[2], alpha)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])


class AlarmIcon(Widget):
    def __init__(self, color=(1, 1, 1, 0.95), **kwargs):
        super().__init__(**kwargs)
        self.icon_color = color
        self.bind(pos=self._redraw, size=self._redraw)

    def set_color(self, color):
        self.icon_color = color
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        s = min(self.width, self.height)
        if s <= 4:
            return
        cx, cy = self.center_x, self.center_y - s * 0.03
        r = s * 0.34
        lw = max(1.3, s * 0.085)

        with self.canvas:
            Color(*self.icon_color)
            Line(circle=(cx, cy, r), width=lw)
            Line(
                points=[
                    cx - r * 1.15,
                    cy + r * 0.65,
                    cx - r * 0.62,
                    cy + r * 1.18,
                ],
                width=lw * 1.15,
                cap="round",
            )
            Line(
                points=[
                    cx + r * 0.62,
                    cy + r * 1.18,
                    cx + r * 1.15,
                    cy + r * 0.65,
                ],
                width=lw * 1.15,
                cap="round",
            )
            Line(
                points=[
                    cx - r * 0.55,
                    cy - r * 0.85,
                    cx - r * 0.82,
                    cy - r * 1.18,
                ],
                width=lw,
                cap="round",
            )
            Line(
                points=[
                    cx + r * 0.55,
                    cy - r * 0.85,
                    cx + r * 0.82,
                    cy - r * 1.18,
                ],
                width=lw,
                cap="round",
            )
            Line(
                points=[
                    cx,
                    cy + r * 0.52,
                    cx,
                    cy,
                    cx + r * 0.42,
                    cy - r * 0.16,
                ],
                width=lw,
                cap="round",
                joint="round",
            )


class AlarmBadge(BoxLayout):
    def __init__(self, theme, hour=7, minute=0, on_tap=None, **kwargs):
        super().__init__(
            orientation="horizontal",
            spacing=dp(6),
            padding=[dp(10), dp(4), dp(11), dp(4)],
            size_hint=(None, None),
            size=(dp(92), dp(32)),
            **kwargs,
        )
        self.theme = theme
        self.on_tap = on_tap
        self._pressed = False

        self.icon = AlarmIcon(
            color=theme["text"],
            size_hint=(None, None),
            size=(dp(17), dp(17)),
            pos_hint={"center_y": 0.5},
        )
        self.time_lbl = Label(
            text=f"{int(hour):02d}:{int(minute):02d}",
            font_name=get_font(bold=True),
            font_size=sp(14),
            size_hint=(None, 1),
            width=dp(48),
            halign="left",
            valign="middle",
            color=theme["text"],
        )
        self.time_lbl.bind(size=self.time_lbl.setter("text_size"))

        self.add_widget(self.icon)
        self.add_widget(self.time_lbl)
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def set_time(self, hour, minute):
        self.time_lbl.text = f"{int(hour):02d}:{int(minute):02d}"

    def set_theme(self, theme):
        self.theme = theme
        self.icon.set_color(theme["text"])
        self.time_lbl.color = theme["text"]
        self._redraw()

    def on_touch_down(self, touch):
        if self.disabled or not self.parent or not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        self._pressed = True
        touch.grab(self)
        return True

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            was_pressed = self._pressed
            self._pressed = False
            if was_pressed and self.collide_point(*touch.pos) and callable(self.on_tap):
                self.on_tap()
            return True
        return super().on_touch_up(touch)

    def _redraw(self, *args):
        self.canvas.before.clear()
        r = self.height * 0.5
        with self.canvas.before:
            Color(*self.theme["card_bg"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            Color(*self.theme["card_border"])
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, r),
                width=dp(0.9),
            )

class GlassCard(BoxLayout):
    def __init__(self, theme, radius=26, on_tap=None, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.radius = radius
        self.on_tap = on_tap
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def set_theme(self, theme):
        self.theme = theme
        self._redraw()

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and self.on_tap:
            self.on_tap()
            return True
        return super().on_touch_down(touch)

    def _redraw(self, *args):
        self.canvas.before.clear()
        r = dp(self.radius)
        with self.canvas.before:
            Color(*self.theme["card_bg"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            Color(1, 1, 1, 0.05)
            RoundedRectangle(
                pos=(self.x + dp(2), self.top - self.height * 0.45),
                size=(max(1, self.width - dp(4)), max(1, self.height * 0.43)),
                radius=[r, r, dp(8), dp(8)],
            )
            Color(*self.theme["card_border"])
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, r),
                width=dp(1.0),
            )


class ColonDots(Widget):
    def __init__(self, color=(1, 1, 1, 0.8), **kwargs):
        super().__init__(**kwargs)
        self.dot_color = color
        self.dot_d = dp(10)
        self.dot_gap = dp(24)
        self.bind(pos=self._redraw, size=self._redraw)

    def set_style(self, color=None, dot_d=None, gap=None):
        if color is not None:
            self.dot_color = color
        if dot_d is not None:
            self.dot_d = dot_d
        if gap is not None:
            self.dot_gap = gap
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        cx, cy = self.center_x, self.center_y
        d = self.dot_d
        r = d * 0.5
        with self.canvas:
            Color(*self.dot_color)
            Ellipse(pos=(cx - r, cy + self.dot_gap - r), size=(d, d))
            Ellipse(pos=(cx - r, cy - self.dot_gap - r), size=(d, d))


class GlassClockDisplay(FloatLayout):
    def __init__(
        self,
        font_name,
        has_tall_font,
        theme,
        glass_mode=True,
        on_digits_tap=None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.font_name = font_name
        self.has_tall_font = has_tall_font
        self.theme = theme
        self.glass_mode = glass_mode
        self.on_digits_tap = on_digits_tap
        self._last_hhmm = ""
        self._last_metrics = None
        self._tex_cache = {}
        self.digit_labels = []
        self.scales = []
        self.glass_images = []

        x_slots = [0.155, 0.355, 0.645, 0.845]
        use_glass = bool(
            HAS_PIL and self.glass_mode and os.path.exists(self.font_name)
        )

        if use_glass:
            for x_pos in x_slots:
                img = ImageWidget(
                    allow_stretch=True,
                    keep_ratio=False,
                    size_hint=(None, None),
                    pos_hint={"center_x": x_pos, "center_y": 0.50},
                )
                self.glass_images.append(img)
                self.add_widget(img)
        else:
            for x_pos in x_slots:
                lbl = Label(
                    text="0",
                    font_name=font_name,
                    color=theme["clock_fill"],
                    size_hint=(None, None),
                    pos_hint={"center_x": x_pos, "center_y": 0.50},
                )
                with lbl.canvas.before:
                    PushMatrix()
                    t1 = Translate(0, 0, 0)
                    sc = Scale(1, 1, 1)
                    t2 = Translate(0, 0, 0)
                with lbl.canvas.after:
                    PopMatrix()

                def _bind_pivot(inst, val, t1=t1, t2=t2):
                    cx, cy = inst.center
                    t1.xyz = (cx, cy, 0)
                    t2.xyz = (-cx, -cy, 0)

                lbl.bind(pos=_bind_pivot, size=_bind_pivot)
                self.digit_labels.append(lbl)
                self.scales.append(sc)
                self.add_widget(lbl)

        self.colon = ColonDots(
            color=theme["clock_fill"],
            size_hint=(None, None),
            size=(dp(24), dp(72)),
            pos_hint={"center_x": 0.50, "center_y": 0.50},
        )
        self.add_widget(self.colon)

    def _is_digit_hit(self, pos):
        return any(w.collide_point(*pos) for w in self.glass_images) or any(
            w.collide_point(*pos) for w in self.digit_labels
        )

    def on_touch_down(self, touch):
        if self._is_digit_hit(touch.pos) and callable(self.on_digits_tap):
            self.on_digits_tap()
            return True
        return super().on_touch_down(touch)

    def set_font_file(self, font_path, has_tall_font=True):
        self.font_name = font_path
        self.has_tall_font = has_tall_font
        self._tex_cache.clear()

        for img in self.glass_images:
            img.texture = None
        for lbl in self.digit_labels:
            lbl.font_name = font_path

        if self._last_metrics:
            box_w, vis_h, _ = self._last_metrics
            self.update_layout_metrics(box_w, vis_h)
        elif self._last_hhmm:
            self._refresh_digits(self._last_hhmm)

    def _build_glass_digit_texture(self, ch, px_w, px_h, base_rgba, border_rgba):
        w = max(32, int(px_w))
        h = max(64, int(px_h))
        key = (ch, w, h, base_rgba, border_rgba, self.font_name)
        if key in self._tex_cache:
            return self._tex_cache[key]

        pad = max(6, int(min(w, h) * 0.08))
        mask = Image.new("L", (w + pad * 2, h + pad * 2), 0)
        draw_m = ImageDraw.Draw(mask)
        pil_font = ImageFont.truetype(self.font_name, size=int(h * 1.15))

        bbox = draw_m.textbbox((0, 0), ch, font=pil_font)
        gw = max(1, bbox[2] - bbox[0])
        gh = max(1, bbox[3] - bbox[1])

        glyph_img = Image.new("L", (gw + 16, gh + 16), 0)
        ImageDraw.Draw(glyph_img).text(
            (8 - bbox[0], 8 - bbox[1]), ch, fill=255, font=pil_font
        )
        stretched = glyph_img.resize((w, h), Image.Resampling.LANCZOS)
        mask.paste(stretched, (pad, pad))

        dilated = mask.filter(ImageFilter.MaxFilter(5))
        edge_mask = Image.new("L", mask.size, 0)
        m_px = mask.load()
        d_px = dilated.load()
        e_px = edge_mask.load()
        for y in range(mask.height):
            for x in range(mask.width):
                diff = d_px[x, y] - m_px[x, y]
                if diff > 0:
                    e_px[x, y] = min(255, diff)

        out = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        r_c, g_c, b_c, a_c = [int(c * 255) for c in base_rgba]
        fill_layer = Image.new(
            "RGBA", mask.size, (r_c, g_c, b_c, max(25, int(a_c * 0.28)))
        )
        out = Image.composite(fill_layer, out, mask)

        hl_layer = Image.new("RGBA", mask.size, (255, 255, 255, 70))
        hl_mask = mask.copy()
        hl_draw = ImageDraw.Draw(hl_mask)
        hl_draw.rectangle(
            [0, int(mask.height * 0.45), mask.width, mask.height], fill=0
        )
        out = Image.composite(hl_layer, out, hl_mask)

        br, bg, bb, ba = [int(c * 255) for c in border_rgba]
        edge_layer = Image.new(
            "RGBA", mask.size, (br, bg, bb, min(255, max(140, ba)))
        )
        out = Image.composite(edge_layer, out, edge_mask)

        tex = Texture.create(size=out.size, colorfmt="rgba")
        tex.blit_buffer(out.tobytes(), colorfmt="rgba", bufferfmt="ubyte")
        tex.flip_vertical()
        tex.mag_filter = "linear"
        tex.min_filter = "linear"
        self._tex_cache[key] = tex
        return tex

    def update_layout_metrics(self, box_w, vis_h):
        vis_w = box_w * 0.205
        self._last_metrics = (box_w, vis_h, vis_w)

        if self.glass_images:
            for img in self.glass_images:
                img.size = (vis_w * 1.12, vis_h * 1.12)
        else:
            supersample = 1.35
            cap_ratio = 0.72
            nat_w_ratio = 0.42 if self.has_tall_font else 0.56
            base_font = vis_h / cap_ratio
            render_font = base_font * supersample
            sy = 1.0 / supersample
            sx = (vis_w / (base_font * nat_w_ratio)) / supersample

            for lbl, sc in zip(self.digit_labels, self.scales):
                lbl.font_size = render_font
                lbl.size = (render_font * 0.75, render_font * 1.15)
                sc.xyz = (sx, sy, 1)

        dot_d = max(dp(8), min(vis_w * 0.16, vis_h * 0.036))
        gap = vis_h * 0.11
        self.colon.size = (dot_d * 2.5, gap * 2 + dot_d * 2)
        self.colon.set_style(dot_d=dot_d, gap=gap)

        if self._last_hhmm:
            self._refresh_digits(self._last_hhmm)

    def set_time_str(self, hhmm):
        self._last_hhmm = hhmm
        self._refresh_digits(hhmm)

    def _refresh_digits(self, hhmm):
        digits = [hhmm[0], hhmm[1], hhmm[3], hhmm[4]]
        if self.glass_images and self._last_metrics:
            _, vis_h, vis_w = self._last_metrics
            for img, ch in zip(self.glass_images, digits):
                img.texture = self._build_glass_digit_texture(
                    ch,
                    px_w=vis_w * 1.15,
                    px_h=vis_h,
                    base_rgba=self.theme["clock_fill"],
                    border_rgba=self.theme["card_border"],
                )
                img.canvas.ask_update()
        else:
            for lbl, ch in zip(self.digit_labels, digits):
                lbl.text = ch

    def set_theme(self, theme):
        self.theme = theme
        self._tex_cache.clear()
        for lbl in self.digit_labels:
            lbl.color = theme["clock_fill"]
        self.colon.set_style(color=theme["clock_fill"])
        if self._last_hhmm:
            self._refresh_digits(self._last_hhmm)


class WeatherIcon(Widget):
    def __init__(self, icon_type="partly", is_day=1, **kwargs):
        super().__init__(**kwargs)
        self.icon_type = icon_type
        self.is_day = is_day
        self.bind(pos=self._redraw, size=self._redraw)

    def set_weather(self, icon_type, is_day=1):
        self.icon_type = icon_type
        self.is_day = is_day
        self._redraw()

    def _draw_sun(self, cx, cy, r):
        Color(1.0, 0.82, 0.22, 1)
        Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
        for i in range(8):
            ang = math.radians(i * 45)
            x1 = cx + math.cos(ang) * (r * 1.32)
            y1 = cy + math.sin(ang) * (r * 1.32)
            x2 = cx + math.cos(ang) * (r * 1.65)
            y2 = cy + math.sin(ang) * (r * 1.65)
            Line(
                points=[x1, y1, x2, y2],
                width=max(1.2, r * 0.14),
                cap="round",
            )

    def _draw_moon(self, cx, cy, r):
        Color(0.95, 0.90, 0.65, 1)
        Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
        Color(1.0, 0.96, 0.78, 0.25)
        Ellipse(pos=(cx - r * 1.25, cy - r * 1.25), size=(r * 2.5, r * 2.5))

    def _draw_cloud(self, cx, cy, s, alpha=0.95):
        Color(0.94, 0.97, 1.0, alpha)
        RoundedRectangle(
            pos=(cx - s * 0.55, cy - s * 0.25),
            size=(s * 1.1, s * 0.44),
            radius=[s * 0.22],
        )
        Ellipse(pos=(cx - s * 0.42, cy - s * 0.08), size=(s * 0.56, s * 0.56))
        Ellipse(pos=(cx - s * 0.05, cy - s * 0.02), size=(s * 0.48, s * 0.48))

    def _redraw(self, *args):
        self.canvas.clear()
        s = min(self.width, self.height)
        if s <= 4:
            return
        cx, cy = self.center_x, self.center_y

        with self.canvas:
            if self.icon_type == "sun":
                if self.is_day:
                    self._draw_sun(cx, cy, s * 0.24)
                else:
                    self._draw_moon(cx, cy, s * 0.23)
            elif self.icon_type == "partly":
                if self.is_day:
                    self._draw_sun(cx + s * 0.16, cy + s * 0.16, s * 0.15)
                else:
                    self._draw_moon(cx + s * 0.16, cy + s * 0.16, s * 0.14)
                self._draw_cloud(cx - s * 0.04, cy - s * 0.05, s * 0.72)
            elif self.icon_type == "cloud":
                self._draw_cloud(cx, cy, s * 0.82)
            elif self.icon_type == "rain":
                self._draw_cloud(cx, cy + s * 0.12, s * 0.74)
                Color(0.38, 0.78, 1.0, 0.95)
                for dx in (-0.22, 0.0, 0.22):
                    Line(
                        points=[
                            cx + s * dx,
                            cy - s * 0.14,
                            cx + s * (dx - 0.06),
                            cy - s * 0.34,
                        ],
                        width=max(1.4, s * 0.045),
                        cap="round",
                    )
            elif self.icon_type == "snow":
                self._draw_cloud(cx, cy + s * 0.12, s * 0.74)
                Color(0.88, 0.95, 1.0, 0.95)
                r = s * 0.045
                for dx, dy in [(-0.22, -0.20), (0.0, -0.28), (0.22, -0.20)]:
                    Ellipse(
                        pos=(cx + s * dx - r, cy + s * dy - r),
                        size=(r * 2, r * 2),
                    )
            elif self.icon_type == "storm":
                self._draw_cloud(cx, cy + s * 0.14, s * 0.74, alpha=0.85)
                Color(1.0, 0.82, 0.18, 1)
                Line(
                    points=[
                        cx + s * 0.04,
                        cy - s * 0.05,
                        cx - s * 0.08,
                        cy - s * 0.22,
                        cx + s * 0.05,
                        cy - s * 0.22,
                        cx - s * 0.06,
                        cy - s * 0.40,
                    ],
                    width=max(1.5, s * 0.05),
                    cap="round",
                    joint="round",
                )


class CitySearchModal(ModalView):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.size_hint = (0.94, 0.90)
        self.background_color = (0, 0, 0, 0.65)
        self.background = ""

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        with root.canvas.before:
            Color(0.07, 0.09, 0.15, 0.96)
            self._bg_rect = RoundedRectangle(
                pos=root.pos, size=root.size, radius=[dp(24)]
            )
            Color(1, 1, 1, 0.22)
            self._bg_border = Line(
                rounded_rectangle=(
                    root.x,
                    root.y,
                    root.width,
                    root.height,
                    dp(24),
                ),
                width=dp(1.1),
            )

        def _update_modal_bg(inst, *args):
            self._bg_rect.pos = inst.pos
            self._bg_rect.size = inst.size
            self._bg_border.rounded_rectangle = (
                inst.x,
                inst.y,
                inst.width,
                inst.height,
                dp(24),
            )

        root.bind(pos=_update_modal_bg, size=_update_modal_bg)

        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        title_lbl = Label(
            text="Настройки, город и будильник",
            font_name=get_font(bold=True),
            font_size=sp(15),
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=(1, 1, 1, 1),
        )
        title_lbl.bind(size=title_lbl.setter("text_size"))
        header.add_widget(title_lbl)

        close_btn = PillButton(
            text="Готово",
            size_hint=(None, 1),
            width=dp(80),
            bg_rgba=(0.25, 0.55, 1.0, 0.85),
            radius=14,
            font_size=sp(14),
            on_release=lambda *_: self.dismiss(),
        )
        header.add_widget(close_btn)
        root.add_widget(header)

        alarm_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(106),
            padding=[dp(10), dp(8)],
            spacing=dp(6),
        )
        with alarm_box.canvas.before:
            Color(1, 1, 1, 0.08)
            self._alarm_bg = RoundedRectangle(
                pos=alarm_box.pos, size=alarm_box.size, radius=[dp(16)]
            )
        alarm_box.bind(
            pos=lambda inst, *_: setattr(self._alarm_bg, "pos", inst.pos),
            size=lambda inst, *_: setattr(self._alarm_bg, "size", inst.size),
        )

        alarm_top = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(6))
        alarm_title = Label(
            text="Будильник:",
            font_name=get_font(bold=True),
            size_hint_x=None,
            width=dp(76),
            font_size=sp(12),
            halign="left",
            valign="middle",
            color=(0.9, 0.95, 1, 0.95),
        )
        alarm_title.bind(size=alarm_title.setter("text_size"))

        self.alarm_hour_btn = PillButton(
            text=f"{app_ref.alarm_hour:02d}",
            size_hint_x=None,
            width=dp(48),
            bg_rgba=(1, 1, 1, 0.16),
            radius=12,
            font_size=sp(14),
            on_release=self._step_alarm_hour,
        )
        colon_lbl = Label(
            text=":",
            size_hint_x=None,
            width=dp(10),
            font_size=sp(15),
            color=(1, 1, 1, 0.9),
        )
        self.alarm_min_btn = PillButton(
            text=f"{app_ref.alarm_minute:02d}",
            size_hint_x=None,
            width=dp(48),
            bg_rgba=(1, 1, 1, 0.16),
            radius=12,
            font_size=sp(14),
            on_release=self._step_alarm_minute,
        )
        set_alarm_btn = PillButton(
            text="Задать",
            bg_rgba=(0.20, 0.68, 0.45, 0.85),
            radius=12,
            font_size=sp(12),
            shorten=True,
            shorten_from="right",
            on_release=self._trigger_set_alarm,
        )
        alarm_top.add_widget(alarm_title)
        alarm_top.add_widget(self.alarm_hour_btn)
        alarm_top.add_widget(colon_lbl)
        alarm_top.add_widget(self.alarm_min_btn)
        alarm_top.add_widget(set_alarm_btn)

        alarm_bottom = BoxLayout(size_hint_y=None, height=dp(32), spacing=dp(8))
        open_alarms_btn = PillButton(
            text="Список",
            size_hint_x=None,
            width=dp(74),
            bg_rgba=(1, 1, 1, 0.16),
            radius=12,
            font_size=sp(12),
            on_release=self._trigger_open_alarms,
        )
        self.alarm_status_lbl = Label(
            text=(
                f"Сохранено: {app_ref.alarm_hour:02d}:{app_ref.alarm_minute:02d}  •  "
                f"Шрифтов: {len(app_ref.digit_fonts)}"
            ),
            font_size=sp(11),
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=(0.75, 0.88, 1, 0.8),
        )
        self.alarm_status_lbl.bind(size=self.alarm_status_lbl.setter("text_size"))
        alarm_bottom.add_widget(open_alarms_btn)
        alarm_bottom.add_widget(self.alarm_status_lbl)

        alarm_box.add_widget(alarm_top)
        alarm_box.add_widget(alarm_bottom)
        root.add_widget(alarm_box)

        search_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.city_input = TextInput(
            hint_text="Город (Москва, Витебск...)",
            multiline=False,
            font_size=sp(14),
            padding=[dp(10), dp(11), dp(10), dp(10)],
            background_normal="",
            background_color=(1, 1, 1, 0.12),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.75, 0.8, 0.9, 0.6),
            cursor_color=(0.35, 0.72, 1.0, 1),
        )
        self.city_input.bind(on_text_validate=self.on_search)
        search_btn = PillButton(
            text="Найти",
            size_hint=(None, 1),
            width=dp(78),
            bg_rgba=(1, 1, 1, 0.18),
            radius=14,
            font_size=sp(14),
            on_release=self.on_search,
        )
        search_row.add_widget(self.city_input)
        search_row.add_widget(search_btn)
        root.add_widget(search_row)

        self.status_lbl = Label(
            text=f"Город: {app_ref.city_name}",
            size_hint_y=None,
            height=dp(24),
            font_size=sp(12),
            color=(0.75, 0.85, 1, 0.8),
        )
        root.add_widget(self.status_lbl)

        scroll = ScrollView()
        self.results_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(8)
        )
        self.results_box.bind(minimum_height=self.results_box.setter("height"))
        scroll.add_widget(self.results_box)
        root.add_widget(scroll)

        toggles = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(6))
        self.unit_btn = PillButton(
            text=f"°{app_ref.temp_unit}",
            size_hint=(None, 1),
            width=dp(50),
            bg_rgba=(1, 1, 1, 0.14),
            radius=14,
            font_size=sp(13),
            on_release=self.toggle_unit,
        )
        self.theme_btn = PillButton(
            text=f"Стиль: {app_ref.current_theme['name']}",
            bg_rgba=(1, 1, 1, 0.14),
            radius=14,
            font_size=sp(12),
            shorten=True,
            shorten_from="right",
            on_release=self.cycle_theme,
        )
        self.refresh_btn = PillButton(
            text="Обновить",
            size_hint=(None, 1),
            width=dp(82),
            bg_rgba=(1, 1, 1, 0.14),
            radius=14,
            font_size=sp(12),
            on_release=self.refresh_now,
        )
        toggles.add_widget(self.unit_btn)
        toggles.add_widget(self.theme_btn)
        toggles.add_widget(self.refresh_btn)
        root.add_widget(toggles)

        rotate_row = BoxLayout(size_hint_y=None, height=dp(40))
        self.rotate_theme_btn = PillButton(
            text=(
                "Смена темы при повороте: ВКЛ"
                if app_ref.auto_theme_on_rotate
                else "Смена темы при повороте: ВЫКЛ"
            ),
            bg_rgba=(1, 1, 1, 0.14),
            radius=14,
            font_size=sp(12),
            on_release=self.toggle_rotate_theme,
        )
        rotate_row.add_widget(self.rotate_theme_btn)
        root.add_widget(rotate_row)

        self.add_widget(root)

    def _step_alarm_hour(self, *args):
        self.app_ref.set_alarm_time(
            (self.app_ref.alarm_hour + 1) % 24, self.app_ref.alarm_minute
        )
        self.alarm_hour_btn.text = f"{self.app_ref.alarm_hour:02d}"
        self.alarm_status_lbl.text = (
            f"Выбрано время: {self.app_ref.alarm_hour:02d}:{self.app_ref.alarm_minute:02d}"
        )

    def _step_alarm_minute(self, *args):
        self.app_ref.set_alarm_time(
            self.app_ref.alarm_hour, (self.app_ref.alarm_minute + 5) % 60
        )
        self.alarm_min_btn.text = f"{self.app_ref.alarm_minute:02d}"
        self.alarm_status_lbl.text = (
            f"Выбрано время: {self.app_ref.alarm_hour:02d}:{self.app_ref.alarm_minute:02d}"
        )

    def _trigger_set_alarm(self, *args):
        self.app_ref.save_config()
        _, msg = open_android_alarm(
            self.app_ref.alarm_hour,
            self.app_ref.alarm_minute,
            label="StandBy Clock",
            open_list_only=False,
        )
        self.alarm_status_lbl.text = msg

    def _trigger_open_alarms(self, *args):
        _, msg = open_android_alarm(
            self.app_ref.alarm_hour,
            self.app_ref.alarm_minute,
            open_list_only=True,
        )
        self.alarm_status_lbl.text = msg

    def refresh_now(self, *args):
        self.app_ref.fetch_weather()
        self.dismiss()

    def toggle_unit(self, *args):
        self.app_ref.toggle_unit()
        self.unit_btn.text = f"°{self.app_ref.temp_unit}"

    def cycle_theme(self, *args):
        self.app_ref.next_theme()
        self.theme_btn.text = f"Стиль: {self.app_ref.current_theme['name']}"

    def toggle_rotate_theme(self, *args):
        self.app_ref.toggle_auto_theme_on_rotate()
        state_txt = "ВКЛ" if self.app_ref.auto_theme_on_rotate else "ВЫКЛ"
        self.rotate_theme_btn.text = f"Смена темы при повороте: {state_txt}"

    def on_search(self, *args):
        query = self.city_input.text.strip()
        if len(query) < 2:
            self.status_lbl.text = "Введите минимум 2 буквы"
            return
        self.status_lbl.text = "Поиск..."
        self.results_box.clear_widgets()
        threading.Thread(
            target=self._search_worker, args=(query,), daemon=True
        ).start()

    def _search_worker(self, query):
        try:
            q = urllib.parse.quote(query)
            url = (
                f"https://geocoding-api.open-meteo.com/v1/search"
                f"?name={q}&count=6&language=ru&format=json"
            )
            data = http_get_json(url)
            results = data.get("results", [])
            Clock.schedule_once(lambda dt: self._show_results(results))
        except Exception as e:
            Clock.schedule_once(
                lambda dt: setattr(
                    self.status_lbl, "text", f"Ошибка сети: {e}"
                )
            )

    def _show_results(self, results):
        self.results_box.clear_widgets()
        if not results:
            self.status_lbl.text = "Города не найдены"
            return
        self.status_lbl.text = "Выберите город:"
        for item in results:
            name = item.get("name", "")
            country = item.get("country", "")
            admin = item.get("admin1", "")
            subtitle = ", ".join([x for x in (admin, country) if x])
            btn = PillButton(
                text=f"{name}  ({subtitle})" if subtitle else name,
                size_hint_y=None,
                height=dp(46),
                bg_rgba=(1, 1, 1, 0.12),
                radius=14,
                font_size=sp(14),
                on_release=lambda inst, c=item: self.select_city(c),
            )
            self.results_box.add_widget(btn)

    def select_city(self, city_data):
        self.app_ref.set_city(
            name=city_data["name"],
            lat=city_data["latitude"],
            lon=city_data["longitude"],
        )
        self.dismiss()


class StandByClockApp(App):
    def _get_available_digit_fonts(self):
        found = discover_clock_digit_fonts()
        if not found:
            fallback, _ = get_digits_font()
            found.append(fallback)
        return found

    def build(self):
        store_path = os.path.join(self.user_data_dir, "settings.json")
        self.store = JsonStore(store_path)

        if self.store.exists("config"):
            cfg = self.store.get("config")
            self.city_name = cfg.get("city_name", "Москва")
            self.lat = cfg.get("lat", 55.7558)
            self.lon = cfg.get("lon", 37.6173)
            self.theme_idx = cfg.get("theme_idx", 0) % len(THEMES)
            self.temp_unit = cfg.get("temp_unit", "C")
            self.auto_theme_on_rotate = cfg.get("auto_theme_on_rotate", False)
            saved_font = cfg.get("digits_font")
            self.alarm_hour = int(cfg.get("alarm_hour", 7)) % 24
            self.alarm_minute = int(cfg.get("alarm_minute", 0)) % 60
        else:
            self.city_name = "Москва"
            self.lat = 55.7558
            self.lon = 37.6173
            self.theme_idx = 0
            self.temp_unit = "C"
            self.auto_theme_on_rotate = False
            saved_font = None
            self.alarm_hour = 7
            self.alarm_minute = 0

        self.current_theme = THEMES[self.theme_idx]
        self.weather_data = None
        self.shift_step = 0
        self._bg_textures = {}
        self._last_landscape = None

        self.digit_fonts = self._get_available_digit_fonts()
        if saved_font in self.digit_fonts:
            self.digit_font_idx = self.digit_fonts.index(saved_font)
        else:
            self.digit_font_idx = 0

        self.root_float = FloatLayout()
        self.root_float.bind(pos=self._draw_bg, size=self._draw_bg)

        self.main_box = BoxLayout(
            spacing=dp(10), padding=[dp(12), dp(18), dp(12), dp(16)]
        )
        self.root_float.add_widget(self.main_box)

        # --- Верх / левая зона: Дата над часами ---
        self.clock_box = BoxLayout(orientation="vertical", spacing=dp(4))
        self.top_spacer = Widget(size_hint_y=None, height=dp(24))

        self.date_lbl = Label(
            text="",
            font_name=get_font(bold=True),
            font_size=sp(19),
            size_hint_y=None,
            height=dp(30),
            color=self.current_theme["text"],
        )

        digits_font, has_tall_font = get_digits_font()
        initial_digit_font = (
            self.digit_fonts[self.digit_font_idx]
            if self.digit_fonts
            else digits_font
        )
        self.clock_display = GlassClockDisplay(
            font_name=initial_digit_font,
            has_tall_font=has_tall_font,
            theme=self.current_theme,
            glass_mode=True,
            on_digits_tap=self.next_digits_font,
            size_hint_y=None,
            height=dp(300),
        )
        self.bottom_spacer = Widget()

        self.clock_box.add_widget(self.top_spacer)
        self.clock_box.add_widget(self.date_lbl)
        self.clock_box.add_widget(self.clock_display)
        self.clock_box.add_widget(self.bottom_spacer)

        # --- Виджет погоды ---
        self.weather_card = GlassCard(
            theme=self.current_theme,
            orientation="vertical",
            padding=[dp(14), dp(10), dp(14), dp(10)],
            spacing=dp(6),
            radius=26,
            on_tap=self.open_settings,
        )

        w_top = BoxLayout(size_hint_y=None, height=dp(24), spacing=dp(6))
        self.city_lbl = Label(
            text=f"{self.city_name}",
            font_name=get_font(bold=True),
            font_size=sp(14),
            size_hint_x=0.38,
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=self.current_theme["text"],
        )
        self.city_lbl.bind(size=self.city_lbl.setter("text_size"))

        self.details_lbl = Label(
            text="--° / --°",
            font_name=get_font(bold=False),
            font_size=sp(12),
            size_hint_x=0.62,
            halign="right",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=self.current_theme["subtext"],
        )
        self.details_lbl.bind(size=self.details_lbl.setter("text_size"))
        w_top.add_widget(self.city_lbl)
        w_top.add_widget(self.details_lbl)
        self.weather_card.add_widget(w_top)

        w_body = BoxLayout(spacing=dp(8))
        cur_box = BoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_x=0.48,
            size_hint_y=None,
            height=dp(64),
            pos_hint={"center_y": 0.5},
        )
        self.icon_widget = WeatherIcon(
            size_hint=(None, None),
            size=(dp(44), dp(44)),
            pos_hint={"center_y": 0.5},
        )
        temp_col = BoxLayout(
            orientation="vertical",
            spacing=dp(2),
            size_hint_y=None,
            height=dp(58),
            pos_hint={"center_y": 0.5},
        )
        self.temp_lbl = Label(
            text="--°",
            font_name=get_font(bold=True),
            font_size=sp(30),
            size_hint_y=None,
            height=dp(34),
            halign="left",
            valign="middle",
            color=self.current_theme["text"],
        )
        self.temp_lbl.bind(size=self.temp_lbl.setter("text_size"))

        self.desc_lbl = Label(
            text="Загрузка...",
            font_name=get_font(bold=False),
            font_size=sp(12),
            size_hint_y=None,
            height=dp(20),
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=self.current_theme["subtext"],
        )
        self.desc_lbl.bind(size=self.desc_lbl.setter("text_size"))
        temp_col.add_widget(self.temp_lbl)
        temp_col.add_widget(self.desc_lbl)
        cur_box.add_widget(self.icon_widget)
        cur_box.add_widget(temp_col)

        self.hourly_box = BoxLayout(
            spacing=dp(2),
            size_hint_x=0.52,
            size_hint_y=None,
            height=dp(72),
            pos_hint={"center_y": 0.5},
        )
        self.hourly_items = []
        for _ in range(4):
            col = BoxLayout(orientation="vertical", padding=[0, dp(2)])
            h_time = Label(
                text="--", font_size=sp(11), color=self.current_theme["subtext"]
            )
            h_icon = WeatherIcon(size_hint_y=1.2)
            h_temp = Label(
                text="--°",
                font_name=get_font(bold=True),
                font_size=sp(12),
                color=self.current_theme["text"],
            )
            col.add_widget(h_time)
            col.add_widget(h_icon)
            col.add_widget(h_temp)
            self.hourly_box.add_widget(col)
            self.hourly_items.append((h_time, h_icon, h_temp))

        w_body.add_widget(cur_box)
        w_body.add_widget(self.hourly_box)
        self.weather_card.add_widget(w_body)

        self.main_box.add_widget(self.clock_box)
        self.main_box.add_widget(self.weather_card)

        self.alarm_badge = AlarmBadge(
            theme=self.current_theme,
            hour=self.alarm_hour,
            minute=self.alarm_minute,
            on_tap=self.open_system_alarm_screen,
            pos_hint={"right": 0.96, "top": 0.96},
        )
        self.root_float.add_widget(self.alarm_badge)

        self.clock_box.bind(on_touch_down=self._on_clock_tap)

        Window.bind(size=self._on_resize)
        self._on_resize(Window, Window.size)

        self._update_clock(0)
        Clock.schedule_interval(self._update_clock, 1)
        Clock.schedule_interval(lambda dt: self.fetch_weather(), 900)
        Clock.schedule_interval(self._oled_shift, 60)
        self.fetch_weather()

        return self.root_float

    def open_system_alarm_screen(self):
        try:
            ok, _ = open_android_alarm(
                self.alarm_hour,
                self.alarm_minute,
                label="StandBy Clock",
                open_list_only=True,
            )
            if not ok:
                self.open_settings()
        except Exception:
            self.open_settings()

    def set_alarm_time(self, hour, minute):
        self.alarm_hour = int(hour) % 24
        self.alarm_minute = int(minute) % 60
        if hasattr(self, "alarm_badge"):
            self.alarm_badge.set_time(self.alarm_hour, self.alarm_minute)
        self.save_config()

    def next_digits_font(self):
        if not self.digit_fonts:
            return
        self.digit_font_idx = (self.digit_font_idx + 1) % len(self.digit_fonts)
        new_font = self.digit_fonts[self.digit_font_idx]
        self.clock_display.set_font_file(new_font, has_tall_font=True)
        self.save_config()

    def _on_clock_tap(self, inst, touch):
        if self.alarm_badge.collide_point(*touch.pos):
            return False
        if self.clock_display._is_digit_hit(touch.pos):
            return False
        if inst.collide_point(*touch.pos):
            self.next_theme()
            return True
        return False

    def on_start(self):
        self._apply_android_fullscreen()

    def on_resume(self):
        self._apply_android_fullscreen()

    def _apply_android_fullscreen(self):
        if platform != "android":
            return
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass

            @run_on_ui_thread
            def enable_standby_mode():
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Params = autoclass("android.view.WindowManager$LayoutParams")
                View = autoclass("android.view.View")
                BuildVersion = autoclass("android.os.Build$VERSION")

                window = PythonActivity.mActivity.getWindow()
                window.addFlags(Params.FLAG_KEEP_SCREEN_ON)
                window.addFlags(Params.FLAG_FULLSCREEN)
                window.clearFlags(Params.FLAG_FORCE_NOT_FULLSCREEN)

                if BuildVersion.SDK_INT >= 28:
                    lp = window.getAttributes()
                    lp.layoutInDisplayCutoutMode = (
                        Params.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
                    )
                    window.setAttributes(lp)

                flags = (
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    | View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                )
                window.getDecorView().setSystemUiVisibility(flags)

            enable_standby_mode()
        except Exception:
            pass

    def _draw_bg(self, *args):
        if self.theme_idx not in self._bg_textures:
            self._bg_textures[self.theme_idx] = make_wave_texture(
                self.current_theme
            )
        tex = self._bg_textures[self.theme_idx]
        self.root_float.canvas.before.clear()
        with self.root_float.canvas.before:
            Color(1, 1, 1, 1)
            Rectangle(
                pos=self.root_float.pos, size=self.root_float.size, texture=tex
            )

    def _on_resize(self, win, size):
        width, height = size
        if width == height:
            return
        landscape = width > height
        orientation_changed = (
            self._last_landscape is not None and self._last_landscape != landscape
        )
        self._last_landscape = landscape

        if landscape:
            self.main_box.orientation = "horizontal"
            self.clock_box.size_hint = (0.52, 1)
            self.weather_card.size_hint = (0.48, 1)
            self.top_spacer.size_hint_y = 1
            self.bottom_spacer.size_hint_y = 1
            self.alarm_badge.pos_hint = {"right": 0.51, "top": 0.96}

            box_w = (width - dp(34)) * 0.50
            vis_h = min(height * 0.56, box_w * 1.15)
            self.clock_display.height = vis_h * 1.08
            self.clock_display.update_layout_metrics(box_w, vis_h)
            self.date_lbl.font_size = max(dp(16), height * 0.036)
        else:
            self.main_box.orientation = "vertical"
            self.clock_box.size_hint = (1, 1)
            self.weather_card.size_hint = (1, None)
            self.weather_card.height = dp(138)
            self.alarm_badge.pos_hint = {"right": 0.96, "top": 0.96}

            self.top_spacer.size_hint_y = None
            self.top_spacer.height = max(dp(36), height * 0.055)
            self.bottom_spacer.size_hint_y = 1

            box_w = width - dp(24)
            avail_h = height - self.weather_card.height - dp(110)
            vis_h = min(avail_h * 0.62, box_w * 0.98)
            self.clock_display.height = vis_h * 1.06
            self.clock_display.update_layout_metrics(box_w, vis_h)
            self.date_lbl.font_size = max(dp(17), width * 0.048)

        self.root_float.do_layout()
        self.clock_display.do_layout()
        Clock.schedule_once(self._force_redraw_colon, 0)
        Clock.schedule_once(self._force_redraw_colon, 0.12)

        if orientation_changed and self.auto_theme_on_rotate:
            Clock.schedule_once(lambda dt: self.next_theme(), 0.15)

    def _force_redraw_colon(self, dt):
        self.clock_display.colon.pos = (
            self.clock_display.center_x - self.clock_display.colon.width * 0.5,
            self.clock_display.center_y - self.clock_display.colon.height * 0.5,
        )
        self.clock_display.colon._redraw()

    def _oled_shift(self, dt):
        offsets = [(0, 0), (3, 2), (3, -2), (-3, -2), (-3, 2)]
        self.shift_step = (self.shift_step + 1) % len(offsets)
        ox, oy = offsets[self.shift_step]
        self.main_box.padding = [
            dp(12 + ox),
            dp(18 + oy),
            dp(12 - ox),
            dp(16 - oy),
        ]

    def _update_clock(self, dt):
        now = datetime.now()
        self.clock_display.set_time_str(now.strftime("%H:%M"))
        day_short = DAYS_SHORT_RU[now.weekday()]
        month_short = MONTHS_SHORT_RU[now.month - 1]
        self.date_lbl.text = f"{day_short} {now.day} {month_short}"

    def save_config(self):
        cur_font = (
            self.digit_fonts[self.digit_font_idx]
            if getattr(self, "digit_fonts", None)
            else None
        )
        self.store.put(
            "config",
            city_name=self.city_name,
            lat=self.lat,
            lon=self.lon,
            theme_idx=self.theme_idx,
            temp_unit=self.temp_unit,
            auto_theme_on_rotate=self.auto_theme_on_rotate,
            digits_font=cur_font,
            alarm_hour=self.alarm_hour,
            alarm_minute=self.alarm_minute,
        )

    def set_city(self, name, lat, lon):
        self.city_name = name
        self.lat = lat
        self.lon = lon
        self.city_lbl.text = name
        self.save_config()
        self.fetch_weather()

    def toggle_unit(self):
        self.temp_unit = "F" if self.temp_unit == "C" else "C"
        self.save_config()
        self._render_weather()

    def toggle_auto_theme_on_rotate(self):
        self.auto_theme_on_rotate = not self.auto_theme_on_rotate
        self.save_config()

    def next_theme(self):
        self.theme_idx = (self.theme_idx + 1) % len(THEMES)
        self.current_theme = THEMES[self.theme_idx]
        self.save_config()
        self._apply_theme()

    def _apply_theme(self):
        t = self.current_theme
        self._draw_bg()
        self.clock_display.set_theme(t)
        self.alarm_badge.set_theme(t)
        self.weather_card.set_theme(t)
        self.date_lbl.color = t["text"]
        self.city_lbl.color = t["text"]
        self.temp_lbl.color = t["text"]
        self.desc_lbl.color = t["subtext"]
        self.details_lbl.color = t["subtext"]
        for h_time, h_icon, h_temp in self.hourly_items:
            h_time.color = t["subtext"]
            h_temp.color = t["text"]
        self._render_weather()

    def open_settings(self):
        CitySearchModal(self).open()

    def fetch_weather(self):
        self.desc_lbl.text = "Обновление..."
        threading.Thread(target=self._weather_worker, daemon=True).start()

    def _weather_worker(self):
        try:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={self.lat}&longitude={self.lon}"
                f"&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,is_day"
                f"&hourly=temperature_2m,weather_code"
                f"&daily=temperature_2m_max,temperature_2m_min"
                f"&timezone=auto&forecast_days=2"
            )
            data = http_get_json(url)
            Clock.schedule_once(lambda dt: self._on_weather_loaded(data))
        except Exception:
            Clock.schedule_once(lambda dt: self._on_weather_error())

    def _on_weather_loaded(self, data):
        self.weather_data = data
        self._render_weather()

    def _on_weather_error(self):
        if not self.weather_data:
            self.desc_lbl.text = "Нет сети (нажмите)"

    def _fmt_temp(self, celsius):
        val = celsius * 9 / 5 + 32 if self.temp_unit == "F" else celsius
        return f"{round(val)}°"

    def _render_weather(self):
        if not self.weather_data:
            return
        cur = self.weather_data.get("current", {})
        daily = self.weather_data.get("daily", {})
        hourly = self.weather_data.get("hourly", {})

        temp = cur.get("temperature_2m", 0)
        wind = cur.get("wind_speed_10m", 0)
        code = cur.get("weather_code", 0)
        is_day = cur.get("is_day", 1)

        desc, icon_type = wmo_description_and_type(code)
        self.temp_lbl.text = self._fmt_temp(temp)
        self.desc_lbl.text = desc
        self.icon_widget.set_weather(icon_type, is_day=is_day)

        tmax = daily.get("temperature_2m_max", [temp])[0]
        tmin = daily.get("temperature_2m_min", [temp])[0]
        self.details_lbl.text = (
            f"макс {self._fmt_temp(tmax)} / мин {self._fmt_temp(tmin)}  •  {round(wind)} км/ч"
        )

        h_times = hourly.get("time", [])
        h_temps = hourly.get("temperature_2m", [])
        h_codes = hourly.get("weather_code", [])
        now_prefix = cur.get("time", "")[:13]
        start_idx = 0
        for idx, t_str in enumerate(h_times):
            if t_str[:13] >= now_prefix:
                start_idx = idx + 1
                break

        for i in range(4):
            pos = start_idx + i
            h_time_lbl, h_icon_w, h_temp_lbl = self.hourly_items[i]
            if pos < len(h_times):
                h_time_lbl.text = h_times[pos][11:16]
                _, ic = wmo_description_and_type(h_codes[pos])
                hr = int(h_times[pos][11:13])
                h_icon_w.set_weather(ic, is_day=1 if 6 <= hr <= 20 else 0)
                h_temp_lbl.text = self._fmt_temp(h_temps[pos])


if __name__ == "__main__":
    StandByClockApp().run()
