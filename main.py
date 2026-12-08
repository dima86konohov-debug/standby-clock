import json
import math
import os
import re
import ssl
import struct
import threading
import urllib.parse
import urllib.request
import wave
from datetime import datetime, timedelta

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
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
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
SYSTEM_SOUND_ID = "__system__"


THEMES = [
    # --- 1. iOS 26 / Liquid Glass ---
    {
        "name": "iOS 26 Ocean Wave",
        "c_tl": (0.14, 0.44, 0.48), "c_tr": (0.02, 0.08, 0.16),
        "c_bl": (0.02, 0.16, 0.14), "c_br": (0.04, 0.14, 0.30),
        "wave_a": (0.12, 0.56, 0.58), "wave_b": (0.04, 0.24, 0.54),
        "clock_fill": (0.86, 0.94, 0.99, 0.72), "card_bg": (1, 1, 1, 0.10),
        "card_border": (1, 1, 1, 0.28), "text": (0.96, 0.99, 1.0, 0.95),
        "subtext": (0.82, 0.92, 0.98, 0.80), "accent": (0.28, 0.80, 0.96, 0.95),
    },
    {
        "name": "Sapphire Silk",
        "c_tl": (0.06, 0.18, 0.46), "c_tr": (0.02, 0.05, 0.14),
        "c_bl": (0.03, 0.09, 0.26), "c_br": (0.10, 0.28, 0.62),
        "wave_a": (0.18, 0.46, 0.92), "wave_b": (0.08, 0.22, 0.64),
        "clock_fill": (0.88, 0.94, 1.0, 0.76), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.70, 0.86, 1.0, 0.32), "text": (0.96, 0.98, 1.0, 0.96),
        "subtext": (0.80, 0.88, 1.0, 0.80), "accent": (0.36, 0.66, 1.0, 0.95),
    },
    {
        "name": "Aqua Lagoon",
        "c_tl": (0.04, 0.38, 0.44), "c_tr": (0.01, 0.12, 0.18),
        "c_bl": (0.02, 0.22, 0.26), "c_br": (0.06, 0.48, 0.50),
        "wave_a": (0.14, 0.78, 0.82), "wave_b": (0.05, 0.42, 0.62),
        "clock_fill": (0.86, 0.99, 1.0, 0.76), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.65, 0.96, 1.0, 0.34), "text": (0.94, 1.0, 1.0, 0.96),
        "subtext": (0.76, 0.95, 0.98, 0.82), "accent": (0.20, 0.90, 0.94, 0.95),
    },
    {
        "name": "Arctic Ice",
        "c_tl": (0.16, 0.34, 0.52), "c_tr": (0.06, 0.14, 0.26),
        "c_bl": (0.08, 0.20, 0.34), "c_br": (0.20, 0.42, 0.62),
        "wave_a": (0.52, 0.80, 1.0), "wave_b": (0.24, 0.52, 0.86),
        "clock_fill": (0.95, 0.99, 1.0, 0.84), "card_bg": (1, 1, 1, 0.12),
        "card_border": (0.86, 0.95, 1.0, 0.36), "text": (0.98, 1.0, 1.0, 0.96),
        "subtext": (0.84, 0.93, 1.0, 0.82), "accent": (0.52, 0.84, 1.0, 0.95),
    },
    {
        "name": "Pacific Abyss",
        "c_tl": (0.02, 0.12, 0.22), "c_tr": (0.01, 0.03, 0.08),
        "c_bl": (0.01, 0.06, 0.14), "c_br": (0.04, 0.22, 0.36),
        "wave_a": (0.06, 0.36, 0.56), "wave_b": (0.03, 0.18, 0.40),
        "clock_fill": (0.80, 0.93, 1.0, 0.78), "card_bg": (1, 1, 1, 0.09),
        "card_border": (0.55, 0.82, 1.0, 0.28), "text": (0.94, 0.98, 1.0, 0.95),
        "subtext": (0.72, 0.86, 0.96, 0.78), "accent": (0.24, 0.70, 0.96, 0.95),
    },
    {
        "name": "Cobalt Depth",
        "c_tl": (0.08, 0.14, 0.48), "c_tr": (0.02, 0.04, 0.16),
        "c_bl": (0.04, 0.06, 0.28), "c_br": (0.14, 0.24, 0.68),
        "wave_a": (0.26, 0.44, 0.98), "wave_b": (0.12, 0.20, 0.74),
        "clock_fill": (0.90, 0.94, 1.0, 0.78), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.68, 0.80, 1.0, 0.32), "text": (0.96, 0.98, 1.0, 0.96),
        "subtext": (0.78, 0.85, 1.0, 0.80), "accent": (0.42, 0.60, 1.0, 0.95),
    },
    {
        "name": "Nordic Mist",
        "c_tl": (0.18, 0.26, 0.34), "c_tr": (0.08, 0.12, 0.16),
        "c_bl": (0.10, 0.16, 0.22), "c_br": (0.24, 0.34, 0.42),
        "wave_a": (0.44, 0.58, 0.68), "wave_b": (0.26, 0.38, 0.50),
        "clock_fill": (0.94, 0.97, 1.0, 0.82), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.85, 0.92, 0.98, 0.32), "text": (0.96, 0.98, 1.0, 0.96),
        "subtext": (0.80, 0.87, 0.94, 0.80), "accent": (0.62, 0.82, 0.96, 0.95),
    },
    {
        "name": "Glacier Mint",
        "c_tl": (0.10, 0.34, 0.34), "c_tr": (0.04, 0.12, 0.16),
        "c_bl": (0.06, 0.18, 0.20), "c_br": (0.14, 0.42, 0.40),
        "wave_a": (0.34, 0.82, 0.78), "wave_b": (0.14, 0.54, 0.62),
        "clock_fill": (0.90, 1.0, 0.99, 0.78), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.74, 1.0, 0.96, 0.34), "text": (0.95, 1.0, 0.99, 0.96),
        "subtext": (0.78, 0.95, 0.93, 0.80), "accent": (0.36, 0.94, 0.88, 0.95),
    },
    {
        "name": "Electric Indigo",
        "c_tl": (0.18, 0.10, 0.46), "c_tr": (0.05, 0.03, 0.18),
        "c_bl": (0.08, 0.04, 0.24), "c_br": (0.28, 0.14, 0.64),
        "wave_a": (0.44, 0.28, 0.98), "wave_b": (0.20, 0.44, 0.94),
        "clock_fill": (0.93, 0.91, 1.0, 0.80), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.78, 0.72, 1.0, 0.34), "text": (0.97, 0.96, 1.0, 0.96),
        "subtext": (0.82, 0.80, 0.98, 0.80), "accent": (0.58, 0.46, 1.0, 0.95),
    },
    {
        "name": "Frosted Pearl",
        "c_tl": (0.22, 0.26, 0.32), "c_tr": (0.10, 0.12, 0.16),
        "c_bl": (0.14, 0.16, 0.20), "c_br": (0.28, 0.32, 0.38),
        "wave_a": (0.56, 0.62, 0.70), "wave_b": (0.34, 0.40, 0.50),
        "clock_fill": (0.98, 0.99, 1.0, 0.86), "card_bg": (1, 1, 1, 0.12),
        "card_border": (0.92, 0.95, 1.0, 0.36), "text": (0.98, 0.99, 1.0, 0.96),
        "subtext": (0.84, 0.88, 0.94, 0.82), "accent": (0.84, 0.90, 1.0, 0.95),
    },

    # --- 2. Ночные OLED / StandBy Night ---
    {
        "name": "StandBy Night (OLED)",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.04, 0.0, 0.0), "c_br": (0.0, 0.0, 0.0),
        "wave_a": (0.14, 0.01, 0.01), "wave_b": (0.06, 0.0, 0.0),
        "clock_fill": (1.0, 0.23, 0.19, 0.92), "card_bg": (0.12, 0.02, 0.02, 0.55),
        "card_border": (1.0, 0.32, 0.26, 0.45), "text": (1.0, 0.30, 0.24, 0.95),
        "subtext": (0.88, 0.24, 0.20, 0.75), "accent": (1.0, 0.28, 0.22, 0.95),
    },
    {
        "name": "Pure Stealth OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.0, 0.0, 0.0), "c_br": (0.0, 0.0, 0.0),
        "wave_a": (0.05, 0.05, 0.07), "wave_b": (0.03, 0.03, 0.05),
        "clock_fill": (0.90, 0.92, 0.96, 0.85), "card_bg": (0.06, 0.06, 0.08, 0.65),
        "card_border": (0.65, 0.68, 0.75, 0.30), "text": (0.92, 0.94, 0.98, 0.95),
        "subtext": (0.68, 0.72, 0.78, 0.78), "accent": (0.72, 0.76, 0.84, 0.95),
    },
    {
        "name": "Matrix OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.0, 0.03, 0.01), "c_br": (0.0, 0.02, 0.0),
        "wave_a": (0.02, 0.14, 0.05), "wave_b": (0.01, 0.07, 0.02),
        "clock_fill": (0.18, 0.95, 0.42, 0.90), "card_bg": (0.02, 0.10, 0.04, 0.55),
        "card_border": (0.20, 0.92, 0.42, 0.42), "text": (0.28, 0.98, 0.48, 0.95),
        "subtext": (0.22, 0.78, 0.38, 0.76), "accent": (0.22, 0.96, 0.45, 0.95),
    },
    {
        "name": "Cyber Amber OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.03, 0.01, 0.0), "c_br": (0.02, 0.01, 0.0),
        "wave_a": (0.16, 0.08, 0.01), "wave_b": (0.08, 0.04, 0.0),
        "clock_fill": (1.0, 0.68, 0.14, 0.92), "card_bg": (0.12, 0.07, 0.01, 0.55),
        "card_border": (1.0, 0.70, 0.20, 0.44), "text": (1.0, 0.75, 0.25, 0.95),
        "subtext": (0.86, 0.62, 0.22, 0.76), "accent": (1.0, 0.72, 0.18, 0.95),
    },
    {
        "name": "Neon Cyan OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.0, 0.02, 0.03), "c_br": (0.0, 0.01, 0.02),
        "wave_a": (0.02, 0.14, 0.18), "wave_b": (0.01, 0.08, 0.12),
        "clock_fill": (0.16, 0.92, 1.0, 0.90), "card_bg": (0.02, 0.09, 0.12, 0.55),
        "card_border": (0.20, 0.90, 1.0, 0.42), "text": (0.30, 0.95, 1.0, 0.95),
        "subtext": (0.24, 0.76, 0.86, 0.76), "accent": (0.20, 0.92, 1.0, 0.95),
    },
    {
        "name": "Violet Laser OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.02, 0.0, 0.04), "c_br": (0.01, 0.0, 0.03),
        "wave_a": (0.14, 0.03, 0.22), "wave_b": (0.08, 0.01, 0.14),
        "clock_fill": (0.76, 0.44, 1.0, 0.90), "card_bg": (0.09, 0.03, 0.14, 0.55),
        "card_border": (0.76, 0.46, 1.0, 0.42), "text": (0.82, 0.58, 1.0, 0.95),
        "subtext": (0.70, 0.48, 0.88, 0.76), "accent": (0.78, 0.48, 1.0, 0.95),
    },
    {
        "name": "Rose Laser OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.04, 0.0, 0.02), "c_br": (0.02, 0.0, 0.01),
        "wave_a": (0.18, 0.02, 0.10), "wave_b": (0.10, 0.01, 0.06),
        "clock_fill": (1.0, 0.34, 0.64, 0.90), "card_bg": (0.12, 0.02, 0.07, 0.55),
        "card_border": (1.0, 0.38, 0.66, 0.42), "text": (1.0, 0.48, 0.74, 0.95),
        "subtext": (0.88, 0.40, 0.64, 0.76), "accent": (1.0, 0.38, 0.66, 0.95),
    },
    {
        "name": "Toxic Lime OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.02, 0.03, 0.0), "c_br": (0.01, 0.02, 0.0),
        "wave_a": (0.10, 0.16, 0.01), "wave_b": (0.05, 0.09, 0.0),
        "clock_fill": (0.74, 1.0, 0.18, 0.90), "card_bg": (0.07, 0.10, 0.02, 0.55),
        "card_border": (0.74, 1.0, 0.22, 0.40), "text": (0.80, 1.0, 0.30, 0.95),
        "subtext": (0.68, 0.86, 0.28, 0.76), "accent": (0.76, 1.0, 0.22, 0.95),
    },
    {
        "name": "Blood Crimson OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.03, 0.0, 0.0), "c_br": (0.02, 0.0, 0.0),
        "wave_a": (0.12, 0.0, 0.02), "wave_b": (0.06, 0.0, 0.01),
        "clock_fill": (0.88, 0.10, 0.18, 0.92), "card_bg": (0.10, 0.01, 0.02, 0.55),
        "card_border": (0.88, 0.16, 0.24, 0.44), "text": (0.94, 0.22, 0.30, 0.95),
        "subtext": (0.78, 0.18, 0.24, 0.76), "accent": (0.92, 0.14, 0.22, 0.95),
    },
    {
        "name": "Champagne OLED",
        "c_tl": (0.0, 0.0, 0.0), "c_tr": (0.0, 0.0, 0.0),
        "c_bl": (0.02, 0.02, 0.01), "c_br": (0.01, 0.01, 0.0),
        "wave_a": (0.12, 0.10, 0.06), "wave_b": (0.06, 0.05, 0.03),
        "clock_fill": (0.96, 0.88, 0.72, 0.90), "card_bg": (0.10, 0.08, 0.05, 0.55),
        "card_border": (0.96, 0.88, 0.72, 0.38), "text": (0.98, 0.92, 0.80, 0.95),
        "subtext": (0.82, 0.76, 0.64, 0.76), "accent": (0.96, 0.86, 0.66, 0.95),
    },

    # --- 3. Неон / Киберпанк / Synthwave ---
    {
        "name": "Midnight Violet",
        "c_tl": (0.16, 0.07, 0.34), "c_tr": (0.04, 0.03, 0.12),
        "c_bl": (0.06, 0.02, 0.16), "c_br": (0.24, 0.09, 0.42),
        "wave_a": (0.58, 0.28, 0.92), "wave_b": (0.22, 0.12, 0.65),
        "clock_fill": (0.94, 0.88, 1.0, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.84, 0.72, 1.0, 0.32), "text": (0.97, 0.94, 1.0, 0.96),
        "subtext": (0.82, 0.76, 0.96, 0.80), "accent": (0.74, 0.50, 1.0, 0.95),
    },
    {
        "name": "Cyber Mint",
        "c_tl": (0.03, 0.20, 0.24), "c_tr": (0.02, 0.06, 0.10),
        "c_bl": (0.02, 0.14, 0.16), "c_br": (0.05, 0.28, 0.26),
        "wave_a": (0.12, 0.85, 0.72), "wave_b": (0.08, 0.48, 0.78),
        "clock_fill": (0.82, 1.0, 0.96, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.55, 1.0, 0.88, 0.34), "text": (0.92, 1.0, 0.98, 0.96),
        "subtext": (0.72, 0.94, 0.89, 0.80), "accent": (0.22, 0.95, 0.82, 0.95),
    },
    {
        "name": "Synthwave 84",
        "c_tl": (0.24, 0.04, 0.36), "c_tr": (0.06, 0.04, 0.20),
        "c_bl": (0.12, 0.02, 0.22), "c_br": (0.38, 0.06, 0.32),
        "wave_a": (0.98, 0.20, 0.64), "wave_b": (0.14, 0.74, 0.98),
        "clock_fill": (0.86, 0.98, 1.0, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.42, 0.78, 0.40), "text": (1.0, 0.94, 0.98, 0.96),
        "subtext": (0.88, 0.78, 0.98, 0.82), "accent": (1.0, 0.28, 0.70, 0.95),
    },
    {
        "name": "Tokyo Night",
        "c_tl": (0.06, 0.08, 0.20), "c_tr": (0.02, 0.03, 0.09),
        "c_bl": (0.04, 0.05, 0.14), "c_br": (0.12, 0.10, 0.30),
        "wave_a": (0.48, 0.64, 0.98), "wave_b": (0.74, 0.36, 0.94),
        "clock_fill": (0.78, 0.88, 1.0, 0.84), "card_bg": (1, 1, 1, 0.09),
        "card_border": (0.48, 0.64, 0.98, 0.36), "text": (0.90, 0.94, 1.0, 0.96),
        "subtext": (0.70, 0.78, 0.96, 0.80), "accent": (0.48, 0.66, 1.0, 0.95),
    },
    {
        "name": "Vaporwave Dream",
        "c_tl": (0.28, 0.14, 0.44), "c_tr": (0.08, 0.22, 0.38),
        "c_bl": (0.16, 0.10, 0.30), "c_br": (0.10, 0.34, 0.42),
        "wave_a": (0.98, 0.52, 0.78), "wave_b": (0.36, 0.88, 0.86),
        "clock_fill": (1.0, 0.95, 0.99, 0.82), "card_bg": (1, 1, 1, 0.12),
        "card_border": (0.70, 0.96, 0.96, 0.36), "text": (1.0, 0.96, 1.0, 0.96),
        "subtext": (0.86, 0.92, 0.98, 0.82), "accent": (0.42, 0.92, 0.90, 0.95),
    },
    {
        "name": "Ultraviolet Pulse",
        "c_tl": (0.22, 0.04, 0.48), "c_tr": (0.05, 0.01, 0.16),
        "c_bl": (0.10, 0.02, 0.28), "c_br": (0.34, 0.06, 0.62),
        "wave_a": (0.76, 0.24, 1.0), "wave_b": (0.38, 0.10, 0.86),
        "clock_fill": (0.96, 0.88, 1.0, 0.84), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.84, 0.56, 1.0, 0.38), "text": (0.98, 0.94, 1.0, 0.96),
        "subtext": (0.86, 0.74, 1.0, 0.80), "accent": (0.78, 0.36, 1.0, 0.95),
    },
    {
        "name": "Plasma Blue",
        "c_tl": (0.04, 0.16, 0.48), "c_tr": (0.01, 0.04, 0.16),
        "c_bl": (0.02, 0.10, 0.30), "c_br": (0.06, 0.32, 0.68),
        "wave_a": (0.14, 0.72, 1.0), "wave_b": (0.28, 0.32, 1.0),
        "clock_fill": (0.88, 0.98, 1.0, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.48, 0.86, 1.0, 0.38), "text": (0.94, 0.99, 1.0, 0.96),
        "subtext": (0.76, 0.92, 1.0, 0.82), "accent": (0.22, 0.78, 1.0, 0.95),
    },
    {
        "name": "Acid Emerald",
        "c_tl": (0.04, 0.22, 0.12), "c_tr": (0.01, 0.07, 0.05),
        "c_bl": (0.02, 0.14, 0.08), "c_br": (0.08, 0.34, 0.14),
        "wave_a": (0.24, 0.94, 0.42), "wave_b": (0.10, 0.62, 0.36),
        "clock_fill": (0.88, 1.0, 0.90, 0.84), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.46, 0.98, 0.58, 0.36), "text": (0.94, 1.0, 0.95, 0.96),
        "subtext": (0.74, 0.96, 0.80, 0.80), "accent": (0.28, 0.96, 0.48, 0.95),
    },
    {
        "name": "Electric Tangerine",
        "c_tl": (0.34, 0.10, 0.04), "c_tr": (0.10, 0.03, 0.02),
        "c_bl": (0.18, 0.04, 0.02), "c_br": (0.42, 0.16, 0.04),
        "wave_a": (1.0, 0.42, 0.10), "wave_b": (0.88, 0.18, 0.24),
        "clock_fill": (1.0, 0.94, 0.86, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.62, 0.36, 0.38), "text": (1.0, 0.95, 0.90, 0.96),
        "subtext": (0.98, 0.80, 0.68, 0.80), "accent": (1.0, 0.48, 0.16, 0.95),
    },
    {
        "name": "Neon Berry",
        "c_tl": (0.30, 0.04, 0.22), "c_tr": (0.08, 0.01, 0.08),
        "c_bl": (0.16, 0.02, 0.14), "c_br": (0.40, 0.06, 0.30),
        "wave_a": (1.0, 0.20, 0.54), "wave_b": (0.64, 0.12, 0.62),
        "clock_fill": (1.0, 0.90, 0.96, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.44, 0.72, 0.38), "text": (1.0, 0.94, 0.97, 0.96),
        "subtext": (0.96, 0.76, 0.88, 0.80), "accent": (1.0, 0.26, 0.58, 0.95),
    },

    # --- 4. Люкс / Закат / Природа ---
    {
        "name": "iOS Sunset Mesh",
        "c_tl": (0.28, 0.10, 0.34), "c_tr": (0.08, 0.06, 0.20),
        "c_bl": (0.14, 0.04, 0.14), "c_br": (0.38, 0.14, 0.22),
        "wave_a": (0.82, 0.36, 0.32), "wave_b": (0.36, 0.16, 0.58),
        "clock_fill": (1.0, 0.95, 0.93, 0.74), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1, 0.86, 0.78, 0.34), "text": (1.0, 0.95, 0.93, 0.95),
        "subtext": (0.95, 0.82, 0.80, 0.80), "accent": (1.0, 0.62, 0.42, 0.95),
    },
    {
        "name": "Deep Emerald",
        "c_tl": (0.04, 0.24, 0.20), "c_tr": (0.02, 0.08, 0.10),
        "c_bl": (0.01, 0.07, 0.06), "c_br": (0.06, 0.26, 0.22),
        "wave_a": (0.16, 0.62, 0.46), "wave_b": (0.05, 0.32, 0.38),
        "clock_fill": (0.88, 0.98, 0.95, 0.72), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.72, 1, 0.90, 0.32), "text": (0.94, 1.0, 0.97, 0.95),
        "subtext": (0.76, 0.92, 0.86, 0.78), "accent": (0.28, 0.90, 0.66, 0.95),
    },
    {
        "name": "Amber Gold",
        "c_tl": (0.28, 0.16, 0.04), "c_tr": (0.08, 0.05, 0.02),
        "c_bl": (0.12, 0.06, 0.02), "c_br": (0.34, 0.20, 0.05),
        "wave_a": (0.95, 0.62, 0.16), "wave_b": (0.68, 0.34, 0.08),
        "clock_fill": (1.0, 0.92, 0.74, 0.84), "card_bg": (1, 1, 1, 0.10),
        "card_border": (1.0, 0.82, 0.48, 0.34), "text": (1.0, 0.96, 0.86, 0.96),
        "subtext": (0.95, 0.85, 0.66, 0.80), "accent": (1.0, 0.72, 0.24, 0.95),
    },
    {
        "name": "Velvet Burgundy",
        "c_tl": (0.26, 0.04, 0.09), "c_tr": (0.08, 0.01, 0.03),
        "c_bl": (0.14, 0.02, 0.05), "c_br": (0.32, 0.06, 0.12),
        "wave_a": (0.72, 0.14, 0.26), "wave_b": (0.42, 0.06, 0.16),
        "clock_fill": (1.0, 0.90, 0.92, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (1.0, 0.66, 0.74, 0.32), "text": (1.0, 0.94, 0.95, 0.96),
        "subtext": (0.94, 0.76, 0.80, 0.80), "accent": (0.96, 0.36, 0.48, 0.95),
    },
    {
        "name": "Royal Gold",
        "c_tl": (0.16, 0.14, 0.10), "c_tr": (0.05, 0.04, 0.03),
        "c_bl": (0.09, 0.07, 0.04), "c_br": (0.24, 0.20, 0.10),
        "wave_a": (0.82, 0.66, 0.28), "wave_b": (0.44, 0.34, 0.14),
        "clock_fill": (1.0, 0.94, 0.78, 0.86), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.96, 0.82, 0.46, 0.38), "text": (1.0, 0.96, 0.86, 0.96),
        "subtext": (0.90, 0.82, 0.62, 0.80), "accent": (0.96, 0.78, 0.34, 0.95),
    },
    {
        "name": "Espresso Bronze",
        "c_tl": (0.20, 0.12, 0.08), "c_tr": (0.07, 0.04, 0.03),
        "c_bl": (0.11, 0.06, 0.04), "c_br": (0.26, 0.16, 0.10),
        "wave_a": (0.62, 0.38, 0.22), "wave_b": (0.36, 0.20, 0.12),
        "clock_fill": (0.98, 0.90, 0.82, 0.84), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.90, 0.72, 0.56, 0.32), "text": (0.98, 0.94, 0.90, 0.96),
        "subtext": (0.86, 0.76, 0.68, 0.80), "accent": (0.88, 0.62, 0.40, 0.95),
    },
    {
        "name": "Peach Horizon",
        "c_tl": (0.36, 0.16, 0.18), "c_tr": (0.14, 0.08, 0.20),
        "c_bl": (0.22, 0.10, 0.14), "c_br": (0.44, 0.24, 0.18),
        "wave_a": (0.98, 0.58, 0.46), "wave_b": (0.62, 0.30, 0.52),
        "clock_fill": (1.0, 0.95, 0.92, 0.82), "card_bg": (1, 1, 1, 0.12),
        "card_border": (1.0, 0.82, 0.74, 0.36), "text": (1.0, 0.96, 0.94, 0.96),
        "subtext": (0.96, 0.84, 0.80, 0.82), "accent": (1.0, 0.68, 0.54, 0.95),
    },
    {
        "name": "Terracotta Dusk",
        "c_tl": (0.34, 0.14, 0.10), "c_tr": (0.10, 0.06, 0.08),
        "c_bl": (0.18, 0.08, 0.06), "c_br": (0.40, 0.18, 0.12),
        "wave_a": (0.86, 0.38, 0.24), "wave_b": (0.50, 0.20, 0.22),
        "clock_fill": (1.0, 0.93, 0.88, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.98, 0.72, 0.60, 0.34), "text": (1.0, 0.95, 0.92, 0.96),
        "subtext": (0.92, 0.78, 0.72, 0.80), "accent": (0.94, 0.50, 0.34, 0.95),
    },
    {
        "name": "Forest Canopy",
        "c_tl": (0.06, 0.20, 0.08), "c_tr": (0.02, 0.07, 0.04),
        "c_bl": (0.03, 0.11, 0.05), "c_br": (0.10, 0.28, 0.12),
        "wave_a": (0.24, 0.58, 0.26), "wave_b": (0.10, 0.34, 0.18),
        "clock_fill": (0.92, 0.99, 0.92, 0.80), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.68, 0.94, 0.68, 0.32), "text": (0.94, 1.0, 0.94, 0.96),
        "subtext": (0.76, 0.90, 0.76, 0.80), "accent": (0.40, 0.86, 0.44, 0.95),
    },
    {
        "name": "Matcha Velvet",
        "c_tl": (0.16, 0.24, 0.14), "c_tr": (0.06, 0.10, 0.06),
        "c_bl": (0.09, 0.14, 0.08), "c_br": (0.22, 0.32, 0.18),
        "wave_a": (0.46, 0.66, 0.36), "wave_b": (0.26, 0.42, 0.24),
        "clock_fill": (0.95, 0.99, 0.90, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.82, 0.94, 0.72, 0.32), "text": (0.96, 1.0, 0.93, 0.96),
        "subtext": (0.82, 0.90, 0.76, 0.80), "accent": (0.64, 0.86, 0.48, 0.95),
    },

    # --- 5. Пастель / Атмосфера / Северное сияние ---
    {
        "name": "Rose Quartz",
        "c_tl": (0.32, 0.10, 0.22), "c_tr": (0.09, 0.04, 0.10),
        "c_bl": (0.14, 0.04, 0.10), "c_br": (0.36, 0.12, 0.26),
        "wave_a": (0.92, 0.38, 0.62), "wave_b": (0.56, 0.18, 0.48),
        "clock_fill": (1.0, 0.90, 0.95, 0.82), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.76, 0.88, 0.34), "text": (1.0, 0.94, 0.97, 0.96),
        "subtext": (0.96, 0.80, 0.88, 0.80), "accent": (1.0, 0.48, 0.72, 0.95),
    },
    {
        "name": "Lavender Haze",
        "c_tl": (0.24, 0.18, 0.42), "c_tr": (0.09, 0.07, 0.18),
        "c_bl": (0.14, 0.10, 0.26), "c_br": (0.32, 0.24, 0.52),
        "wave_a": (0.68, 0.56, 0.96), "wave_b": (0.44, 0.32, 0.76),
        "clock_fill": (0.96, 0.94, 1.0, 0.84), "card_bg": (1, 1, 1, 0.12),
        "card_border": (0.88, 0.82, 1.0, 0.34), "text": (0.98, 0.96, 1.0, 0.96),
        "subtext": (0.86, 0.82, 0.98, 0.82), "accent": (0.76, 0.66, 1.0, 0.95),
    },
    {
        "name": "Northern Lights",
        "c_tl": (0.03, 0.16, 0.24), "c_tr": (0.04, 0.04, 0.14),
        "c_bl": (0.02, 0.10, 0.16), "c_br": (0.12, 0.06, 0.26),
        "wave_a": (0.16, 0.86, 0.62), "wave_b": (0.46, 0.24, 0.88),
        "clock_fill": (0.88, 1.0, 0.96, 0.80), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.56, 0.98, 0.82, 0.34), "text": (0.94, 1.0, 0.98, 0.96),
        "subtext": (0.76, 0.94, 0.88, 0.80), "accent": (0.24, 0.92, 0.68, 0.95),
    },
    {
        "name": "Sakura Night",
        "c_tl": (0.24, 0.10, 0.20), "c_tr": (0.07, 0.04, 0.10),
        "c_bl": (0.12, 0.05, 0.12), "c_br": (0.30, 0.14, 0.26),
        "wave_a": (0.96, 0.64, 0.78), "wave_b": (0.54, 0.24, 0.44),
        "clock_fill": (1.0, 0.94, 0.97, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.80, 0.90, 0.34), "text": (1.0, 0.96, 0.98, 0.96),
        "subtext": (0.96, 0.84, 0.90, 0.82), "accent": (0.98, 0.66, 0.82, 0.95),
    },
    {
        "name": "Midnight Plum",
        "c_tl": (0.18, 0.04, 0.18), "c_tr": (0.04, 0.01, 0.06),
        "c_bl": (0.09, 0.02, 0.10), "c_br": (0.26, 0.06, 0.24),
        "wave_a": (0.64, 0.18, 0.56), "wave_b": (0.32, 0.08, 0.36),
        "clock_fill": (0.98, 0.88, 0.98, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.92, 0.64, 0.90, 0.32), "text": (0.98, 0.94, 0.98, 0.96),
        "subtext": (0.88, 0.74, 0.88, 0.80), "accent": (0.86, 0.38, 0.78, 0.95),
    },
    {
        "name": "Stormy Slate",
        "c_tl": (0.12, 0.15, 0.20), "c_tr": (0.04, 0.06, 0.09),
        "c_bl": (0.07, 0.09, 0.13), "c_br": (0.18, 0.22, 0.28),
        "wave_a": (0.34, 0.42, 0.54), "wave_b": (0.20, 0.26, 0.36),
        "clock_fill": (0.92, 0.95, 0.98, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.76, 0.82, 0.90, 0.30), "text": (0.95, 0.97, 0.99, 0.95),
        "subtext": (0.76, 0.82, 0.88, 0.78), "accent": (0.56, 0.70, 0.86, 0.95),
    },
    {
        "name": "Moonlight Silver",
        "c_tl": (0.14, 0.16, 0.24), "c_tr": (0.04, 0.05, 0.10),
        "c_bl": (0.08, 0.10, 0.16), "c_br": (0.20, 0.24, 0.34),
        "wave_a": (0.56, 0.64, 0.80), "wave_b": (0.30, 0.36, 0.52),
        "clock_fill": (0.96, 0.97, 1.0, 0.86), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.86, 0.90, 0.98, 0.34), "text": (0.98, 0.99, 1.0, 0.96),
        "subtext": (0.82, 0.86, 0.94, 0.80), "accent": (0.74, 0.82, 0.98, 0.95),
    },
    {
        "name": "Copper Canyon",
        "c_tl": (0.28, 0.11, 0.06), "c_tr": (0.08, 0.04, 0.03),
        "c_bl": (0.16, 0.06, 0.03), "c_br": (0.36, 0.16, 0.08),
        "wave_a": (0.84, 0.44, 0.22), "wave_b": (0.48, 0.22, 0.12),
        "clock_fill": (1.0, 0.90, 0.82, 0.84), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.96, 0.72, 0.56, 0.34), "text": (1.0, 0.94, 0.90, 0.96),
        "subtext": (0.90, 0.76, 0.66, 0.80), "accent": (0.94, 0.58, 0.34, 0.95),
    },
    {
        "name": "Coral Reef",
        "c_tl": (0.34, 0.12, 0.16), "c_tr": (0.06, 0.14, 0.22),
        "c_bl": (0.14, 0.08, 0.14), "c_br": (0.10, 0.26, 0.32),
        "wave_a": (0.98, 0.44, 0.42), "wave_b": (0.16, 0.64, 0.68),
        "clock_fill": (1.0, 0.94, 0.94, 0.82), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.76, 0.76, 0.34), "text": (1.0, 0.96, 0.96, 0.96),
        "subtext": (0.92, 0.84, 0.86, 0.80), "accent": (1.0, 0.52, 0.48, 0.95),
    },
    {
        "name": "Deep Sea Velvet",
        "c_tl": (0.02, 0.16, 0.24), "c_tr": (0.01, 0.05, 0.10),
        "c_bl": (0.01, 0.09, 0.16), "c_br": (0.04, 0.24, 0.34),
        "wave_a": (0.10, 0.54, 0.68), "wave_b": (0.04, 0.28, 0.48),
        "clock_fill": (0.86, 0.96, 1.0, 0.80), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.62, 0.90, 0.98, 0.32), "text": (0.94, 0.99, 1.0, 0.96),
        "subtext": (0.74, 0.90, 0.96, 0.80), "accent": (0.24, 0.82, 0.94, 0.95),
    },
    {
        "name": "Crimson Sunset",
        "c_tl": (0.34, 0.06, 0.14), "c_tr": (0.09, 0.03, 0.14),
        "c_bl": (0.16, 0.03, 0.08), "c_br": (0.42, 0.12, 0.16),
        "wave_a": (0.94, 0.26, 0.34), "wave_b": (0.58, 0.16, 0.48),
        "clock_fill": (1.0, 0.92, 0.94, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (1.0, 0.68, 0.74, 0.34), "text": (1.0, 0.94, 0.96, 0.96),
        "subtext": (0.95, 0.78, 0.82, 0.80), "accent": (1.0, 0.38, 0.46, 0.95),
    },
    {
        "name": "Ocean Twilight",
        "c_tl": (0.08, 0.16, 0.36), "c_tr": (0.18, 0.08, 0.26),
        "c_bl": (0.04, 0.09, 0.22), "c_br": (0.24, 0.14, 0.36),
        "wave_a": (0.28, 0.54, 0.88), "wave_b": (0.68, 0.34, 0.68),
        "clock_fill": (0.94, 0.95, 1.0, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.78, 0.82, 1.0, 0.32), "text": (0.96, 0.97, 1.0, 0.96),
        "subtext": (0.82, 0.84, 0.96, 0.80), "accent": (0.54, 0.72, 1.0, 0.95),
    },
    {
        "name": "Desert Mirage",
        "c_tl": (0.30, 0.20, 0.12), "c_tr": (0.12, 0.08, 0.06),
        "c_bl": (0.18, 0.12, 0.08), "c_br": (0.36, 0.26, 0.16),
        "wave_a": (0.86, 0.64, 0.40), "wave_b": (0.54, 0.38, 0.24),
        "clock_fill": (1.0, 0.96, 0.88, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (0.96, 0.84, 0.68, 0.34), "text": (1.0, 0.97, 0.92, 0.96),
        "subtext": (0.92, 0.84, 0.74, 0.80), "accent": (0.94, 0.74, 0.48, 0.95),
    },
    {
        "name": "Obsidian Teal",
        "c_tl": (0.04, 0.10, 0.12), "c_tr": (0.01, 0.03, 0.04),
        "c_bl": (0.02, 0.06, 0.08), "c_br": (0.06, 0.16, 0.18),
        "wave_a": (0.14, 0.46, 0.48), "wave_b": (0.06, 0.24, 0.28),
        "clock_fill": (0.86, 0.98, 0.98, 0.82), "card_bg": (1, 1, 1, 0.08),
        "card_border": (0.52, 0.88, 0.88, 0.30), "text": (0.92, 0.99, 0.99, 0.95),
        "subtext": (0.70, 0.88, 0.88, 0.78), "accent": (0.26, 0.82, 0.84, 0.95),
    },
    {
        "name": "Boreal Pine",
        "c_tl": (0.04, 0.18, 0.16), "c_tr": (0.02, 0.06, 0.06),
        "c_bl": (0.02, 0.10, 0.09), "c_br": (0.08, 0.26, 0.20),
        "wave_a": (0.18, 0.56, 0.44), "wave_b": (0.08, 0.34, 0.28),
        "clock_fill": (0.90, 0.99, 0.94, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.64, 0.94, 0.80, 0.32), "text": (0.94, 1.0, 0.96, 0.96),
        "subtext": (0.76, 0.92, 0.84, 0.80), "accent": (0.32, 0.86, 0.64, 0.95),
    },
    {
        "name": "Amethyst Dusk",
        "c_tl": (0.22, 0.10, 0.32), "c_tr": (0.06, 0.04, 0.12),
        "c_bl": (0.12, 0.05, 0.18), "c_br": (0.28, 0.14, 0.38),
        "wave_a": (0.68, 0.38, 0.86), "wave_b": (0.40, 0.20, 0.58),
        "clock_fill": (0.96, 0.92, 1.0, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.86, 0.72, 0.98, 0.32), "text": (0.98, 0.95, 1.0, 0.96),
        "subtext": (0.84, 0.76, 0.94, 0.80), "accent": (0.76, 0.52, 0.94, 0.95),
    },
    {
        "name": "Golden Hour",
        "c_tl": (0.34, 0.20, 0.06), "c_tr": (0.12, 0.06, 0.06),
        "c_bl": (0.20, 0.10, 0.04), "c_br": (0.40, 0.24, 0.08),
        "wave_a": (0.98, 0.72, 0.24), "wave_b": (0.78, 0.38, 0.16),
        "clock_fill": (1.0, 0.96, 0.82, 0.84), "card_bg": (1, 1, 1, 0.11),
        "card_border": (1.0, 0.86, 0.54, 0.36), "text": (1.0, 0.97, 0.90, 0.96),
        "subtext": (0.96, 0.86, 0.70, 0.82), "accent": (1.0, 0.78, 0.32, 0.95),
    },
    {
        "name": "Graphite Titanium",
        "c_tl": (0.14, 0.14, 0.16), "c_tr": (0.05, 0.05, 0.06),
        "c_bl": (0.08, 0.08, 0.09), "c_br": (0.20, 0.20, 0.22),
        "wave_a": (0.38, 0.39, 0.44), "wave_b": (0.22, 0.23, 0.26),
        "clock_fill": (0.94, 0.95, 0.97, 0.86), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.78, 0.80, 0.84, 0.32), "text": (0.96, 0.97, 0.98, 0.96),
        "subtext": (0.78, 0.80, 0.84, 0.80), "accent": (0.78, 0.82, 0.88, 0.95),
    },
    {
        "name": "Nebula Blue",
        "c_tl": (0.10, 0.08, 0.32), "c_tr": (0.02, 0.04, 0.12),
        "c_bl": (0.05, 0.06, 0.20), "c_br": (0.18, 0.10, 0.42),
        "wave_a": (0.28, 0.56, 0.98), "wave_b": (0.62, 0.24, 0.82),
        "clock_fill": (0.92, 0.96, 1.0, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (0.70, 0.84, 1.0, 0.34), "text": (0.96, 0.98, 1.0, 0.96),
        "subtext": (0.80, 0.86, 0.98, 0.80), "accent": (0.44, 0.68, 1.0, 0.95),
    },
    {
        "name": "Ruby Silk",
        "c_tl": (0.28, 0.04, 0.12), "c_tr": (0.08, 0.01, 0.04),
        "c_bl": (0.14, 0.02, 0.06), "c_br": (0.36, 0.06, 0.16),
        "wave_a": (0.86, 0.18, 0.38), "wave_b": (0.50, 0.08, 0.24),
        "clock_fill": (1.0, 0.90, 0.94, 0.82), "card_bg": (1, 1, 1, 0.10),
        "card_border": (1.0, 0.64, 0.76, 0.34), "text": (1.0, 0.94, 0.96, 0.96),
        "subtext": (0.94, 0.76, 0.82, 0.80), "accent": (0.96, 0.32, 0.52, 0.95),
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
FONT_EXTS = (".ttf", ".otf")
SOUND_EXTS = (".mp3", ".ogg", ".wav", ".m4a", ".aac", ".flac", ".opus")

CUSTOM_SOUND_TITLES = {
    "piano": "Фортепиано",
    "twin_peaks": "Твин Пикс",
    "birds": "Щебетание птиц",
}

def _natural_sort_key(path):
    name = os.path.basename(path).lower()
    return [
        int(part) if part.isdigit() else part
        for part in re.split(r"(\d+)", name)
    ]


def clean_display_name(path):
    base = os.path.basename(path)
    stem, _ = os.path.splitext(base)
    return stem.replace("_", " ")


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
                if fname.startswith("."):
                    continue
                if fname.lower().endswith(FONT_EXTS):
                    found.append(os.path.join(root_dir, fname))
        found.sort(key=_natural_sort_key)

    if os.path.isdir(FONTS_ROOT):
        extra = []
        for root_dir, _, files in os.walk(FONTS_ROOT):
            if os.path.abspath(root_dir).startswith(os.path.abspath(CLOCK_DIGITS_DIR)):
                continue
            for fname in sorted(files):
                if fname.startswith("."):
                    continue
                low = fname.lower()
                if low.endswith(FONT_EXTS) and low not in UI_FONT_NAMES:
                    extra.append(os.path.join(root_dir, fname))
        extra.sort(key=_natural_sort_key)
        found.extend(extra)

    return found


def discover_alarm_sounds():
    found = []
    if os.path.isdir(SOUNDS_DIR):
        for root_dir, _, files in os.walk(SOUNDS_DIR):
            for fname in sorted(files):
                if fname.startswith("."):
                    continue
                if fname.lower().endswith(SOUND_EXTS):
                    found.append(os.path.join(root_dir, fname))
        found.sort(key=_natural_sort_key)
    return [SYSTEM_SOUND_ID] + found


def sound_display_name(sound_id):
    if sound_id == SYSTEM_SOUND_ID or not sound_id:
        return "Системная"
    key = os.path.splitext(os.path.basename(sound_id))[0].lower()
    return CUSTOM_SOUND_TITLES.get(key, clean_display_name(sound_id))


def get_digits_font():
    fonts = discover_clock_digit_fonts()
    if fonts:
        return fonts[0], True
    return get_font(bold=False), False


def http_get_json(url, timeout=10, max_bytes=1_048_576):
    req = urllib.request.Request(
        url, headers={"User-Agent": "GlassClockStandBy/1.0"}
    )
    if certifi:
        ctx = ssl.create_default_context(cafile=certifi.where())
    else:
        ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        raw = resp.read(max_bytes)
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Unexpected JSON response")
    return data


def get_battery_info():
    """Читает уровень заряда (%) и статус зарядки на Android без лишних разрешений."""
    if platform != "android":
        return None, False
    try:
        from jnius import autoclass

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        IntentFilter = autoclass("android.content.IntentFilter")
        Intent = autoclass("android.content.Intent")
        BatteryManager = autoclass("android.os.BatteryManager")

        ctx = PythonActivity.mActivity
        ifilter = IntentFilter(Intent.ACTION_BATTERY_CHANGED)
        b_status = ctx.registerReceiver(None, ifilter)
        if b_status is None:
            return None, False
        level = b_status.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
        scale = b_status.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
        status = b_status.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
        charging = status in (
            BatteryManager.BATTERY_STATUS_CHARGING,
            BatteryManager.BATTERY_STATUS_FULL,
        )
        if level >= 0 and scale > 0:
            pct = max(0, min(100, int(round(level * 100.0 / scale))))
            return pct, charging
    except Exception:
        pass
    return None, False


def open_android_clock_app():
    if platform != "android":
        return False
    try:
        from android.runnable import run_on_ui_thread
        from jnius import autoclass

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        Intent = autoclass("android.content.Intent")
        AlarmClock = autoclass("android.provider.AlarmClock")
        activity = PythonActivity.mActivity

        @run_on_ui_thread
        def _launch():
            try:
                activity.startActivity(Intent(AlarmClock.ACTION_SHOW_ALARMS))
            except Exception:
                pass

        _launch()
        return True
    except Exception:
        return False


class AlarmAudioController:
    """Играет системный будильник или свой файл из sounds/ по каналу будильника + вибрация."""

    def __init__(self, data_dir):
        self.data_dir = data_dir
        self._ringtone = None
        self._media_player = None
        self._kivy_sound = None
        self._loop_ev = None
        self._vibrator = None

    def _ensure_fallback_wav(self):
        wav_path = os.path.join(self.data_dir, "alarm_chime.wav")
        if os.path.exists(wav_path):
            return wav_path
        os.makedirs(self.data_dir, exist_ok=True)
        sr = 22050
        dur = 1.6
        n = int(sr * dur)
        frames = bytearray()
        for i in range(n):
            t = i / sr
            if (0.0 <= t < 0.28) or (0.38 <= t < 0.68):
                local_t = t if t < 0.28 else (t - 0.38)
                env = min(1.0, local_t / 0.02) * math.exp(-local_t * 3.5)
                val = (
                    0.55 * math.sin(2 * math.pi * 880 * t)
                    + 0.35 * math.sin(2 * math.pi * 1318.5 * t)
                ) * env
            else:
                val = 0.0
            sample = max(-32767, min(32767, int(val * 26000)))
            frames.extend(struct.pack("<h", sample))
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))
        return wav_path

    def _play_android_custom_file(self, filepath):
        mp = None
        try:
            from jnius import autoclass

            MediaPlayer = autoclass("android.media.MediaPlayer")
            AudioAttributesBuilder = autoclass(
                "android.media.AudioAttributes$Builder"
            )
            AudioAttributes = autoclass("android.media.AudioAttributes")
            AudioManager = autoclass("android.media.AudioManager")
            BuildVersion = autoclass("android.os.Build$VERSION")

            mp = MediaPlayer()
            if BuildVersion.SDK_INT >= 21:
                attrs = (
                    AudioAttributesBuilder()
                    .setUsage(AudioAttributes.USAGE_ALARM)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                    .build()
                )
                mp.setAudioAttributes(attrs)
            else:
                mp.setAudioStreamType(AudioManager.STREAM_ALARM)

            mp.setDataSource(filepath)
            mp.setLooping(True)
            mp.prepare()
            mp.start()
            self._media_player = mp
            return True
        except Exception:
            if mp is not None:
                try:
                    mp.release()
                except Exception:
                    pass
            return False

    def _play_android_system_ringtone(self):
        try:
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            RingtoneManager = autoclass("android.media.RingtoneManager")
            AudioAttributesBuilder = autoclass(
                "android.media.AudioAttributes$Builder"
            )
            AudioAttributes = autoclass("android.media.AudioAttributes")
            BuildVersion = autoclass("android.os.Build$VERSION")

            ctx = PythonActivity.mActivity
            uri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM)
            if uri is None:
                uri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE)
            if uri is not None:
                rt = RingtoneManager.getRingtone(ctx, uri)
                if rt is not None:
                    if BuildVersion.SDK_INT >= 21:
                        attrs = (
                            AudioAttributesBuilder()
                            .setUsage(AudioAttributes.USAGE_ALARM)
                            .setContentType(
                                AudioAttributes.CONTENT_TYPE_SONIFICATION
                            )
                            .build()
                        )
                        rt.setAudioAttributes(attrs)
                    if BuildVersion.SDK_INT >= 28:
                        rt.setLooping(True)
                    rt.play()
                    self._ringtone = rt
                    return True
        except Exception:
            pass
        return False

    def _start_vibrator(self):
        if platform != "android":
            return
        try:
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Context = autoclass("android.content.Context")
            vib = PythonActivity.mActivity.getSystemService(
                Context.VIBRATOR_SERVICE
            )
            if vib is not None and vib.hasVibrator():
                self._vibrator = vib
                self._vibrate_once()
        except Exception:
            self._vibrator = None

    def start(self, sound_choice=SYSTEM_SOUND_ID):
        self.stop()
        played_android = False
        has_custom = (
            sound_choice
            and sound_choice != SYSTEM_SOUND_ID
            and os.path.exists(sound_choice)
        )

        if platform == "android":
            if has_custom:
                played_android = self._play_android_custom_file(sound_choice)
            if not played_android:
                played_android = self._play_android_system_ringtone()
            self._start_vibrator()

        if not played_android:
            target_path = (
                sound_choice if has_custom else self._ensure_fallback_wav()
            )
            try:
                snd = SoundLoader.load(target_path)
                if snd is None and has_custom:
                    snd = SoundLoader.load(self._ensure_fallback_wav())
                if snd is not None:
                    snd.loop = True
                    snd.volume = 1.0
                    snd.play()
                    self._kivy_sound = snd
            except Exception:
                pass

        self._loop_ev = Clock.schedule_interval(self._tick, 1.5)

    def _vibrate_once(self):
        if self._vibrator is None:
            return
        try:
            from jnius import autoclass

            BuildVersion = autoclass("android.os.Build$VERSION")
            if BuildVersion.SDK_INT >= 26:
                VibrationEffect = autoclass("android.os.VibrationEffect")
                eff = VibrationEffect.createOneShot(
                    450, VibrationEffect.DEFAULT_AMPLITUDE
                )
                self._vibrator.vibrate(eff)
            else:
                self._vibrator.vibrate(450)
        except Exception:
            pass

    def _tick(self, dt):
        if self._ringtone is not None:
            try:
                if not self._ringtone.isPlaying():
                    self._ringtone.play()
            except Exception:
                pass
        self._vibrate_once()

    def stop(self):
        if self._loop_ev is not None:
            self._loop_ev.cancel()
            self._loop_ev = None
        if self._media_player is not None:
            try:
                if self._media_player.isPlaying():
                    self._media_player.stop()
            except Exception:
                pass
            try:
                self._media_player.release()
            except Exception:
                pass
            self._media_player = None
        if self._ringtone is not None:
            try:
                if self._ringtone.isPlaying():
                    self._ringtone.stop()
            except Exception:
                pass
            self._ringtone = None
        if self._vibrator is not None:
            try:
                self._vibrator.cancel()
            except Exception:
                pass
            self._vibrator = None
        if self._kivy_sound is not None:
            try:
                self._kivy_sound.stop()
            except Exception:
                pass
            self._kivy_sound = None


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


class BatteryGlyph(Widget):
    """Векторная иконка батареи + молния при зарядке (или луна для ночного режима)."""

    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.level = None
        self.charging = False
        self.night_mode = False
        self.bind(pos=self._redraw, size=self._redraw)

    def update_state(self, level, charging, night_mode, theme):
        self.level = level
        self.charging = charging
        self.night_mode = night_mode
        self.theme = theme
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        w, h = self.width, self.height
        if w <= 4 or h <= 4:
            return
        cx, cy = self.center_x, self.center_y

        with self.canvas:
            if self.level is None:
                r = min(w, h) * 0.34
                Color(*(self.theme["accent"] if self.night_mode else self.theme["text"]))
                Line(
                    circle=(cx, cy, r, 35, 295),
                    width=max(1.4, r * 0.22),
                    cap="round",
                )
                return

            bw = min(w * 0.78, dp(22))
            bh = min(h * 0.62, dp(12))
            bx = cx - bw * 0.5 - dp(1)
            by = cy - bh * 0.5
            r = dp(2.5)

            frame_col = (
                self.theme["accent"] if self.night_mode else self.theme["text"]
            )
            Color(*frame_col)
            Line(rounded_rectangle=(bx, by, bw, bh, r), width=dp(1.1))
            RoundedRectangle(
                pos=(bx + bw + dp(1.2), cy - bh * 0.22),
                size=(dp(2.0), bh * 0.44),
                radius=[dp(1)],
            )

            if self.charging:
                fill_col = (0.24, 0.90, 0.50, 0.95)
            elif self.level <= 20:
                fill_col = (1.0, 0.28, 0.24, 0.95)
            else:
                fill_col = frame_col

            pad = dp(2.0)
            inner_max = max(1, bw - pad * 2)
            fill_w = max(dp(2), inner_max * (self.level / 100.0))
            Color(*fill_col)
            RoundedRectangle(
                pos=(bx + pad, by + pad),
                size=(fill_w, max(1, bh - pad * 2)),
                radius=[dp(1.2)],
            )

            if self.charging:
                Color(1, 1, 1, 0.96)
                zx = bx + bw * 0.50
                Line(
                    points=[
                        zx + dp(1.5), cy + bh * 0.32,
                        zx - dp(1.8), cy + dp(0.3),
                        zx + dp(1.6), cy - dp(0.3),
                        zx - dp(1.4), cy - bh * 0.32,
                    ],
                    width=dp(1.2),
                    cap="round",
                    joint="round",
                )


class BatteryBadge(BoxLayout):
    """Верхний левый бейдж: заряд/зарядка + переключение ночного режима в 1 тап."""

    def __init__(self, theme, on_tap=None, **kwargs):
        super().__init__(
            orientation="horizontal",
            spacing=dp(5),
            padding=[dp(10), dp(4), dp(11), dp(4)],
            size_hint=(None, None),
            size=(dp(88), dp(32)),
            **kwargs,
        )
        self.theme = theme
        self.on_tap = on_tap
        self._pressed = False
        self.night_mode = False

        self.glyph = BatteryGlyph(
            theme=theme,
            size_hint=(None, None),
            size=(dp(26), dp(20)),
            pos_hint={"center_y": 0.5},
        )
        self.pct_lbl = Label(
            text="Ночь",
            font_name=get_font(bold=True),
            font_size=sp(13),
            size_hint=(None, 1),
            width=dp(42),
            halign="left",
            valign="middle",
            color=theme["text"],
        )
        self.pct_lbl.bind(size=self.pct_lbl.setter("text_size"))

        self.add_widget(self.glyph)
        self.add_widget(self.pct_lbl)
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def update_status(self, level, charging, night_mode, theme):
        self.theme = theme
        self.night_mode = night_mode
        self.glyph.update_state(level, charging, night_mode, theme)
        if level is None:
            self.pct_lbl.text = "Ночь"
        else:
            self.pct_lbl.text = f"{level}%"
        self.pct_lbl.color = (
            theme["accent"] if night_mode else theme["text"]
        )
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
        border = (
            self.theme["accent"]
            if self.night_mode
            else self.theme["card_border"]
        )
        with self.canvas.before:
            Color(*self.theme["card_bg"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            Color(*border)
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, r),
                width=dp(1.2 if self.night_mode else 0.9),
            )


class AlarmBadge(BoxLayout):
    def __init__(
        self, theme, hour=7, minute=0, enabled=False, on_tap=None, **kwargs
    ):
        super().__init__(
            orientation="horizontal",
            spacing=dp(6),
            padding=[dp(10), dp(4), dp(11), dp(4)],
            size_hint=(None, None),
            size=(dp(96), dp(32)),
            **kwargs,
        )
        self.theme = theme
        self.enabled = enabled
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
            width=dp(52),
            halign="left",
            valign="middle",
            color=theme["text"],
        )
        self.time_lbl.bind(size=self.time_lbl.setter("text_size"))

        self.add_widget(self.icon)
        self.add_widget(self.time_lbl)
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def set_state(self, hour, minute, enabled):
        self.enabled = enabled
        self.time_lbl.text = f"{int(hour):02d}:{int(minute):02d}"
        self._apply_colors()

    def set_theme(self, theme):
        self.theme = theme
        self._apply_colors()

    def _apply_colors(self):
        c = self.theme["accent"] if self.enabled else self.theme["subtext"]
        self.icon.set_color(c)
        self.time_lbl.color = (
            self.theme["text"] if self.enabled else self.theme["subtext"]
        )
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
        border = self.theme["accent"] if self.enabled else self.theme["card_border"]
        with self.canvas.before:
            Color(*self.theme["card_bg"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            Color(*border)
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, r),
                width=dp(1.2 if self.enabled else 0.9),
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
         
class GlassClockDisplay(Widget):
    """Чистый Widget: управляет датой, цифрами, двоеточием и жестами (тап + свайп яркости)."""

    def __init__(
        self,
        font_name,
        theme,
        stretch_digits=True,
        glass_mode=True,
        on_digits_tap=None,
        on_bg_tap=None,
        on_dim_drag=None,
        get_dim=None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.font_name = font_name
        self.theme = theme
        self.stretch_digits = stretch_digits
        self.glass_mode = glass_mode
        self.on_digits_tap = on_digits_tap
        self.on_bg_tap = on_bg_tap
        self.on_dim_drag = on_dim_drag
        self.get_dim = get_dim

        self._last_hhmm = "00:00"
        self._last_date = ""
        self._built_box_size = None
        self._tex_cache = {}
        self._font_metrics_cache = {}
        self._colon_visible = True

        self.date_lbl = Label(
            text="",
            font_name=get_font(bold=True),
            font_size=sp(19),
            size_hint=(None, None),
            halign="center",
            valign="middle",
            color=theme["text"],
        )
        self.add_widget(self.date_lbl)

        self.digit_images = []
        self.digit_labels = []
        self.scales = []

        if HAS_PIL:
            for _ in range(4):
                img = ImageWidget(
                    allow_stretch=True,
                    keep_ratio=False,
                    size_hint=(None, None),
                )
                self.digit_images.append(img)
                self.add_widget(img)
        else:
            for _ in range(4):
                lbl = Label(
                    text="0",
                    font_name=font_name,
                    color=theme["clock_fill"],
                    size_hint=(None, None),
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

        with self.canvas.after:
            self._colon_color = Color(*theme["clock_fill"])
            self._dot_top = Ellipse(pos=(0, 0), size=(dp(10), dp(10)))
            self._dot_bot = Ellipse(pos=(0, 0), size=(dp(10), dp(10)))

        self.bind(pos=self._schedule_layout, size=self._schedule_layout)

    def _schedule_layout(self, *args):
        if self.width < 40 or self.height < 40:
            return
        self._apply_layout(0)
        Clock.unschedule(self._apply_layout)
        Clock.unschedule(self._settle_layout)
        Clock.schedule_once(self._apply_layout, 0.08)
        Clock.schedule_once(self._settle_layout, 0.25)

    def _settle_layout(self, dt):
        self._built_box_size = None
        self._apply_layout(0)

    def _is_digit_hit(self, pos):
        return any(w.collide_point(*pos) for w in self.digit_images) or any(
            w.collide_point(*pos) for w in self.digit_labels
        )

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        touch.ud["gc_start"] = (touch.x, touch.y)
        touch.ud["gc_moved"] = False
        touch.ud["gc_start_dim"] = self.get_dim() if callable(self.get_dim) else 0.0
        touch.grab(self)
        return True

    def on_touch_move(self, touch):
        if touch.grab_current is not self:
            return super().on_touch_move(touch)
        sx, sy = touch.ud.get("gc_start", (touch.x, touch.y))
        dy = touch.y - sy
        if abs(dy) > dp(14):
            touch.ud["gc_moved"] = True
        if touch.ud.get("gc_moved") and callable(self.on_dim_drag):
            span = max(dp(180), self.height * 0.55)
            new_dim = touch.ud["gc_start_dim"] - (dy / span) * 0.78
            self.on_dim_drag(new_dim)
        return True

    def on_touch_up(self, touch):
        if touch.grab_current is not self:
            return super().on_touch_up(touch)
        touch.ungrab(self)
        if not touch.ud.get("gc_moved"):
            if self._is_digit_hit(touch.pos):
                if callable(self.on_digits_tap):
                    self.on_digits_tap()
            elif self.collide_point(*touch.pos):
                if callable(self.on_bg_tap):
                    self.on_bg_tap()
        return True

    def set_font_file(self, font_path):
        self.font_name = font_path
        self._tex_cache.clear()
        self._font_metrics_cache.clear()
        self._built_box_size = None
        for img in self.digit_images:
            img.texture = None
        for lbl in self.digit_labels:
            lbl.font_name = font_path
        self._apply_layout(0)

    def set_stretch_mode(self, stretch_digits):
        self.stretch_digits = bool(stretch_digits)
        self._tex_cache.clear()
        self._built_box_size = None
        self._apply_layout(0)

    def set_glass_mode(self, glass_mode):
        self.glass_mode = bool(glass_mode)
        self._tex_cache.clear()
        self._built_box_size = None
        self._apply_layout(0)

    def set_theme(self, theme):
        self.theme = theme
        self._tex_cache.clear()
        self._built_box_size = None
        self.date_lbl.color = theme["text"]
        for lbl in self.digit_labels:
            lbl.color = theme["clock_fill"]
        self._update_colon_color()
        self._apply_layout(0)

    def set_date_str(self, text):
        if text != self._last_date:
            self._last_date = text
            self.date_lbl.text = text

    def set_time_str(self, hhmm):
        if hhmm == self._last_hhmm and (
            not self.digit_images or self.digit_images[0].texture is not None
        ):
            return
        self._last_hhmm = hhmm
        self._refresh_digits(hhmm)

    def set_colon_visible(self, visible):
        self._colon_visible = bool(visible)
        self._update_colon_color()
        self.canvas.ask_update()

    def _update_colon_color(self):
        base = self.theme["clock_fill"]
        self._colon_color.rgba = (
            base[0],
            base[1],
            base[2],
            base[3] if self._colon_visible else 0.0,
        )

    def _get_ref_font_info(self):
        if self.font_name in self._font_metrics_cache:
            return self._font_metrics_cache[self.font_name]

        ref_sz = 200
        try:
            pil_font = ImageFont.truetype(self.font_name, size=ref_sz)
            dummy = Image.new("L", (16, 16), 0)
            draw = ImageDraw.Draw(dummy)
            b8 = draw.textbbox((0, 0), "8", font=pil_font)
            ref_w = max(20, b8[2] - b8[0])
            ref_h = max(40, b8[3] - b8[1])
            top8 = b8[1]
            use_pil_font = True
        except Exception:
            ref_w, ref_h, top8, use_pil_font = 110, 145, 25, False

        info = (ref_sz, ref_w, ref_h, top8, use_pil_font)
        self._font_metrics_cache[self.font_name] = info
        return info

    def _compute_pil_scales(self, box_w, avail_h):
        ref_sz, ref_w, ref_h, _, _ = self._get_ref_font_info()
        if self.stretch_digits:
            target_h = min(avail_h * 0.86, box_w * 0.96)
            max_w = box_w * 0.175
            scale_y = target_h / ref_h
            scale_x = max_w / ref_w
        else:
            max_w = box_w * 0.175
            max_h = min(avail_h * 0.72, box_w * 0.56)
            scale = min(max_w / ref_w, max_h / ref_h)
            scale_x = scale
            scale_y = scale
        return ref_sz, ref_w, ref_h, scale_x, scale_y

    def _build_digit_texture(self, ch, box_w, avail_h):
        ref_sz, ref_w, ref_h, top8, use_pil_font = self._get_ref_font_info()
        _, _, _, scale_x, scale_y = self._compute_pil_scales(box_w, avail_h)

        base_rgba = self.theme["clock_fill"]
        border_rgba = self.theme["card_border"]
        key = (
            ch,
            self.font_name,
            round(scale_x, 3),
            round(scale_y, 3),
            self.glass_mode,
            base_rgba,
            border_rgba,
        )
        if key in self._tex_cache:
            return self._tex_cache[key]

        if len(self._tex_cache) > 40:
            self._tex_cache.clear()

        try:
            pil_font = (
                ImageFont.truetype(self.font_name, size=ref_sz)
                if use_pil_font
                else ImageFont.load_default()
            )
        except Exception:
            pil_font = ImageFont.load_default()

        dummy = Image.new("L", (16, 16), 0)
        d_draw = ImageDraw.Draw(dummy)
        try:
            bb = d_draw.textbbox((0, 0), ch, font=pil_font)
            if not bb:
                bb = (0, 0, max(20, ref_w // 2), max(40, ref_h))
        except Exception:
            bb = (0, 0, max(20, ref_w // 2), max(40, ref_h))
        gw = max(8, bb[2] - bb[0])

        pad_x = max(6, int(ref_w * 0.06))
        pad_y = max(8, int(ref_h * 0.09))
        strip_w = gw + pad_x * 2
        strip_h = ref_h + pad_y * 2

        strip = Image.new("L", (strip_w, strip_h), 0)
        try:
            ImageDraw.Draw(strip).text(
                (pad_x - bb[0], pad_y - top8), ch, fill=255, font=pil_font
            )
        except Exception:
            pass

        out_w = max(20, int(strip_w * scale_x))
        out_h = max(40, int(strip_h * scale_y))
        mask = strip.resize((out_w, out_h), Image.Resampling.LANCZOS)

        out = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        rc, gc, bc, ac = [int(c * 255) for c in base_rgba]

        if self.glass_mode:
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

            grad = Image.new("RGBA", (1, mask.height))
            base_a = max(32, int(ac * 0.34))
            g_pixels = []
            mh = max(1, mask.height - 1)
            for y in range(mask.height):
                k = max(0.0, 1.0 - y / mh)
                rr = min(255, int(rc + (255 - rc) * 0.35 * k))
                gg = min(255, int(gc + (255 - gc) * 0.35 * k))
                bb_p = min(255, int(bc + (255 - bc) * 0.35 * k))
                aa = min(255, int(base_a + 32 * k))
                g_pixels.append((rr, gg, bb_p, aa))
            grad.putdata(g_pixels)
            fill_layer = grad.resize(mask.size, Image.Resampling.BILINEAR)
            out = Image.composite(fill_layer, out, mask)

            br, bg, bb_c, ba = [int(c * 255) for c in border_rgba]
            edge_layer = Image.new(
                "RGBA", mask.size, (br, bg, bb_c, min(255, max(145, ba)))
            )
            out = Image.composite(edge_layer, out, edge_mask)
        else:
            solid_layer = Image.new("RGBA", mask.size, (rc, gc, bc, ac))
            out = Image.composite(solid_layer, out, mask)

        tex = Texture.create(size=out.size, colorfmt="rgba")
        tex.blit_buffer(out.tobytes(), colorfmt="rgba", bufferfmt="ubyte")
        tex.flip_vertical()
        tex.mag_filter = "linear"
        tex.min_filter = "linear"
        self._tex_cache[key] = tex
        return tex

    def _get_clock_metrics(self):
        box_w = max(dp(100), self.width)
        date_reserve = dp(48)
        avail_h = max(dp(100), self.height - date_reserve)
        return box_w, avail_h

    def _apply_layout(self, dt):
        if self.width < 40 or self.height < 40:
            return
        box_w, avail_h = self._get_clock_metrics()
        size_key = (round(box_w), round(avail_h))

        if not HAS_PIL or not self.digit_images:
            vis_d_h = (
                min(avail_h * 0.86, box_w * 0.96)
                if self.stretch_digits
                else min(avail_h * 0.68, box_w * 0.52)
            )
            vis_d_w = box_w * 0.175 if self.stretch_digits else vis_d_h * 0.56
            supersample = 1.35
            base_font = vis_d_h / 0.72
            render_font = base_font * supersample
            sy = 1.0 / supersample
            sx = (vis_d_w / (base_font * 0.56)) / supersample
            for lbl, sc in zip(self.digit_labels, self.scales):
                lbl.font_size = render_font
                lbl.size = (render_font * 0.75, render_font * 1.15)
                sc.xyz = (sx, sy, 1)

        if self._built_box_size != size_key or (
            self.digit_images and self.digit_images[0].texture is None
        ):
            self._built_box_size = size_key
            self._refresh_digits(self._last_hhmm)
        else:
            self._position_all()

    def _refresh_digits(self, hhmm):
        if len(hhmm) < 5 or self.width < 40 or self.height < 40:
            return
        digits = [hhmm[0], hhmm[1], hhmm[3], hhmm[4]]
        box_w, avail_h = self._get_clock_metrics()
        if HAS_PIL and self.digit_images:
            for img, ch in zip(self.digit_images, digits):
                img.texture = self._build_digit_texture(ch, box_w, avail_h)
                img.canvas.ask_update()
        else:
            for lbl, ch in zip(self.digit_labels, digits):
                lbl.text = ch
        self._position_all()

    def _position_all(self):
        if self.width < 40 or self.height < 40:
            return
        box_w, avail_h = self._get_clock_metrics()
        cx = self.center_x
        digits_cy = self.y + (self.height - dp(40)) * 0.48

        if HAS_PIL and self.digit_images:
            _, ref_w, ref_h, scale_x, scale_y = self._compute_pil_scales(
                box_w, avail_h
            )
            d_w = ref_w * scale_x
            vis_d_h = ref_h * scale_y
            sizes = [
                img.texture.size if img.texture else (d_w, vis_d_h)
                for img in self.digit_images
            ]
            widths = [s[0] for s in sizes]
            heights = [s[1] for s in sizes]
        else:
            vis_d_h = (
                min(avail_h * 0.86, box_w * 0.96)
                if self.stretch_digits
                else min(avail_h * 0.68, box_w * 0.52)
            )
            d_w = box_w * 0.175 if self.stretch_digits else vis_d_h * 0.56
            widths = [d_w] * 4
            heights = [vis_d_h] * 4

        colon_half = max(dp(11), d_w * 0.19)
        digit_gap = max(dp(2), d_w * 0.05)

        total_w = sum(widths) + colon_half * 2 + digit_gap * 2
        safe_w = box_w * 0.94
        if total_w > safe_w and total_w > 0:
            fit = safe_w / total_w
            widths = [w * fit for w in widths]
            heights = [h * fit for h in heights]
            colon_half *= fit
            digit_gap *= fit
            vis_d_h *= fit
            d_w *= fit

        c1 = cx - colon_half - widths[1] * 0.5
        c0 = c1 - widths[1] * 0.5 - digit_gap - widths[0] * 0.5
        c2 = cx + colon_half + widths[2] * 0.5
        c3 = c2 + widths[2] * 0.5 + digit_gap + widths[3] * 0.5
        centers = [c0, c1, c2, c3]

        widgets = self.digit_images if self.digit_images else self.digit_labels
        for w_item, x_c, w_val, h_val in zip(widgets, centers, widths, heights):
            if self.digit_images and w_item.texture:
                w_item.size = (w_val, h_val)
            w_item.center = (x_c, digits_cy)

        digits_top = digits_cy + vis_d_h * 0.5
        self.date_lbl.font_size = max(
            dp(16), min(dp(23), min(box_w, self.height) * 0.050)
        )
        self.date_lbl.size = (box_w, dp(30))
        self.date_lbl.text_size = (box_w, dp(30))
        self.date_lbl.center_x = cx
        self.date_lbl.y = min(self.top - dp(34), digits_top + dp(10))

        dot_d = max(dp(8), min(d_w * 0.17, vis_d_h * 0.052))
        gap = vis_d_h * 0.145
        colon_cy = digits_cy + vis_d_h * 0.025
        r = dot_d * 0.5
        self._dot_top.pos = (cx - r, colon_cy + gap - r)
        self._dot_top.size = (dot_d, dot_d)
        self._dot_bot.pos = (cx - r, colon_cy - gap - r)
        self._dot_bot.size = (dot_d, dot_d)
        self._update_colon_color()
        self.canvas.ask_update()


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
            Line(points=[x1, y1, x2, y2], width=max(1.2, r * 0.14), cap="round")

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
                            cx + s * dx, cy - s * 0.14,
                            cx + s * (dx - 0.06), cy - s * 0.34,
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
                        cx + s * 0.04, cy - s * 0.05,
                        cx - s * 0.08, cy - s * 0.22,
                        cx + s * 0.05, cy - s * 0.22,
                        cx - s * 0.06, cy - s * 0.40,
                    ],
                    width=max(1.5, s * 0.05),
                    cap="round",
                    joint="round",
                )


class AlarmRingingModal(ModalView):
    def __init__(self, app_ref, time_text, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.auto_dismiss = False
        self.size_hint = (0.88, 0.46)
        self.background_color = (0, 0, 0, 0.75)
        self.background = ""

        root = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(14))
        with root.canvas.before:
            Color(0.08, 0.10, 0.16, 0.96)
            self._bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[dp(26)])
            Color(1.0, 0.35, 0.30, 0.65)
            self._bd = Line(
                rounded_rectangle=(root.x, root.y, root.width, root.height, dp(26)),
                width=dp(1.5),
            )

        def _upd(inst, *args):
            self._bg.pos = inst.pos
            self._bg.size = inst.size
            self._bd.rounded_rectangle = (
                inst.x, inst.y, inst.width, inst.height, dp(26)
            )

        root.bind(pos=_upd, size=_upd)

        root.add_widget(
            Label(
                text="Будильник",
                font_name=get_font(bold=True),
                font_size=sp(18),
                size_hint_y=None,
                height=dp(26),
                color=(1, 0.85, 0.82, 0.95),
            )
        )
        root.add_widget(
            Label(
                text=time_text,
                font_name=get_font(bold=True),
                font_size=sp(52),
                color=(1, 1, 1, 1),
            )
        )

        btns = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(10))
        snooze_btn = PillButton(
            text="Отложить 5 м",
            bg_rgba=(1, 1, 1, 0.16),
            radius=18,
            font_size=sp(15),
            on_release=lambda *_: self._on_snooze(),
        )
        stop_btn = PillButton(
            text="Выключить",
            bg_rgba=(0.92, 0.24, 0.22, 0.92),
            radius=18,
            font_size=sp(15),
            on_release=lambda *_: self._on_stop(),
        )
        btns.add_widget(snooze_btn)
        btns.add_widget(stop_btn)
        root.add_widget(btns)
        self.add_widget(root)

    def _on_stop(self):
        self.app_ref.stop_alarm_ringing(snooze=False)
        self.dismiss()

    def _on_snooze(self):
        self.app_ref.stop_alarm_ringing(snooze=True)
        self.dismiss()


class FontPickerModal(ModalView):
    def __init__(self, app_ref, on_picked=None, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.on_picked = on_picked
        self.size_hint = (0.94, 0.88)
        self.background_color = (0, 0, 0, 0.70)
        self.background = ""

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        with root.canvas.before:
            Color(0.07, 0.09, 0.15, 0.99)
            self._bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[dp(24)])
            Color(1, 1, 1, 0.22)
            self._bd = Line(
                rounded_rectangle=(root.x, root.y, root.width, root.height, dp(24)),
                width=dp(1.1),
            )

        def _upd(inst, *args):
            self._bg.pos = inst.pos
            self._bg.size = inst.size
            self._bd.rounded_rectangle = (
                inst.x, inst.y, inst.width, inst.height, dp(24)
            )

        root.bind(pos=_upd, size=_upd)

        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        title_lbl = Label(
            text=f"Выбор шрифта ({len(app_ref.digit_fonts)} шт.)",
            font_name=get_font(bold=True),
            font_size=sp(16),
            halign="left",
            valign="middle",
            color=(1, 1, 1, 1),
        )
        title_lbl.bind(size=title_lbl.setter("text_size"))
        header.add_widget(title_lbl)
        header.add_widget(
            PillButton(
                text="Закрыть",
                size_hint=(None, 1),
                width=dp(86),
                bg_rgba=(0.25, 0.55, 1.0, 0.85),
                radius=14,
                font_size=sp(13),
                on_release=lambda *_: self.dismiss(),
            )
        )
        root.add_widget(header)

        self.filter_input = TextInput(
            hint_text="Фильтр по названию шрифта...",
            multiline=False,
            size_hint_y=None,
            height=dp(42),
            font_size=sp(14),
            padding=[dp(10), dp(10), dp(10), dp(8)],
            background_normal="",
            background_color=(1, 1, 1, 0.12),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.75, 0.8, 0.9, 0.6),
            cursor_color=(0.35, 0.72, 1.0, 1),
        )
        self.filter_input.bind(text=lambda inst, val: self._render_list(val))
        root.add_widget(self.filter_input)

        scroll = ScrollView()
        self.list_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(7)
        )
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)

        self.add_widget(root)
        self._render_list("")

    def _pretty_font_label(self, path):
        file_title = clean_display_name(path)
        if HAS_PIL:
            try:
                family, style = ImageFont.truetype(path, size=20).getname()
                real_name = f"{family or ''} {style or ''}".strip()
                if real_name and real_name.lower() != file_title.lower():
                    return f"{real_name}  ({file_title})"
            except Exception:
                pass
        return file_title

    def _render_list(self, query):
        self.list_box.clear_widgets()
        q = query.strip().lower()
        cur_idx = self.app_ref.digit_font_idx
        for idx, path in enumerate(self.app_ref.digit_fonts):
            name = self._pretty_font_label(path)
            if q and q not in name.lower():
                continue
            is_cur = idx == cur_idx
            btn = PillButton(
                text=f"  •  {name}" if is_cur else f"     {name}",
                size_hint_y=None,
                height=dp(44),
                bg_rgba=(0.25, 0.55, 1.0, 0.55) if is_cur else (1, 1, 1, 0.11),
                radius=13,
                font_size=sp(14),
                halign="left",
                on_release=lambda inst, i=idx: self._pick(i),
            )
            self.list_box.add_widget(btn)

    def _pick(self, idx):
        self.app_ref.select_digits_font(idx)
        if callable(self.on_picked):
            self.on_picked()
        self.dismiss()


class ThemeSwatch(Widget):
    def __init__(self, theme, **kwargs):
        super().__init__(**kwargs)
        self.theme = theme
        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        r = min(self.width, self.height) * 0.5
        with self.canvas:
            Color(*self.theme["c_tl"], 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            Color(*self.theme["wave_a"], 0.88)
            Ellipse(
                pos=(self.x + self.width * 0.24, self.y + self.height * 0.16),
                size=(self.width * 0.62, self.height * 0.62),
            )
            Color(*self.theme["accent"])
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, r),
                width=dp(1.3),
            )


class ThemePickerModal(ModalView):
    def __init__(self, app_ref, on_picked=None, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.on_picked = on_picked
        self.size_hint = (0.94, 0.88)
        self.background_color = (0, 0, 0, 0.70)
        self.background = ""

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        with root.canvas.before:
            Color(0.07, 0.09, 0.15, 0.99)
            self._bg = RoundedRectangle(pos=root.pos, size=root.size, radius=[dp(24)])
            Color(1, 1, 1, 0.22)
            self._bd = Line(
                rounded_rectangle=(root.x, root.y, root.width, root.height, dp(24)),
                width=dp(1.1),
            )

        def _upd(inst, *args):
            self._bg.pos = inst.pos
            self._bg.size = inst.size
            self._bd.rounded_rectangle = (
                inst.x, inst.y, inst.width, inst.height, dp(24)
            )

        root.bind(pos=_upd, size=_upd)

        header = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        title_lbl = Label(
            text=f"Выбор темы ({len(THEMES)} шт.)",
            font_name=get_font(bold=True),
            font_size=sp(16),
            halign="left",
            valign="middle",
            color=(1, 1, 1, 1),
        )
        title_lbl.bind(size=title_lbl.setter("text_size"))
        header.add_widget(title_lbl)
        header.add_widget(
            PillButton(
                text="Закрыть",
                size_hint=(None, 1),
                width=dp(86),
                bg_rgba=(0.25, 0.55, 1.0, 0.85),
                radius=14,
                font_size=sp(13),
                on_release=lambda *_: self.dismiss(),
            )
        )
        root.add_widget(header)

        self.filter_input = TextInput(
            hint_text="Фильтр (OLED, Ocean, Neon...)",
            multiline=False,
            size_hint_y=None,
            height=dp(42),
            font_size=sp(14),
            padding=[dp(10), dp(10), dp(10), dp(8)],
            background_normal="",
            background_color=(1, 1, 1, 0.12),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.75, 0.8, 0.9, 0.6),
            cursor_color=(0.35, 0.72, 1.0, 1),
        )
        self.filter_input.bind(text=lambda inst, val: self._render_list(val))
        root.add_widget(self.filter_input)

        scroll = ScrollView()
        self.list_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(7)
        )
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        scroll.add_widget(self.list_box)
        root.add_widget(scroll)

        self.add_widget(root)
        self._render_list("")

    def _render_list(self, query):
        self.list_box.clear_widgets()
        q = query.strip().lower()
        cur_idx = self.app_ref.theme_idx
        for idx, t in enumerate(THEMES):
            name = t["name"]
            if q and q not in name.lower():
                continue
            is_cur = idx == cur_idx
            row = BoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(44),
                spacing=dp(8),
            )
            swatch = ThemeSwatch(
                t,
                size_hint=(None, None),
                size=(dp(34), dp(34)),
                pos_hint={"center_y": 0.5},
            )
            btn = PillButton(
                text=f"  •  {name}" if is_cur else f"     {name}",
                bg_rgba=(0.25, 0.55, 1.0, 0.55) if is_cur else (1, 1, 1, 0.11),
                radius=13,
                font_size=sp(14),
                halign="left",
                on_release=lambda inst, i=idx: self._pick(i),
            )
            row.add_widget(swatch)
            row.add_widget(btn)
            self.list_box.add_widget(row)

    def _pick(self, idx):
        self.app_ref.select_theme(idx)
        if callable(self.on_picked):
            self.on_picked()
        self.dismiss()
        
class CitySearchModal(ModalView):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.size_hint = (0.94, 0.92)
        self.background_color = (0, 0, 0, 0.65)
        self.background = ""

        root = BoxLayout(orientation="vertical", padding=dp(15), spacing=dp(9))
        with root.canvas.before:
            Color(0.07, 0.09, 0.15, 0.97)
            self._bg_rect = RoundedRectangle(
                pos=root.pos, size=root.size, radius=[dp(24)]
            )
            Color(1, 1, 1, 0.22)
            self._bg_border = Line(
                rounded_rectangle=(
                    root.x, root.y, root.width, root.height, dp(24)
                ),
                width=dp(1.1),
            )

        def _update_modal_bg(inst, *args):
            self._bg_rect.pos = inst.pos
            self._bg_rect.size = inst.size
            self._bg_border.rounded_rectangle = (
                inst.x, inst.y, inst.width, inst.height, dp(24)
            )

        root.bind(pos=_update_modal_bg, size=_update_modal_bg)

        header = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        title_lbl = Label(
            text="Настройки, шрифты и будильник",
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
        header.add_widget(
            PillButton(
                text="Готово",
                size_hint=(None, 1),
                width=dp(78),
                bg_rgba=(0.25, 0.55, 1.0, 0.85),
                radius=14,
                font_size=sp(14),
                on_release=lambda *_: self.dismiss(),
            )
        )
        root.add_widget(header)

        outer_scroll = ScrollView()
        content_col = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(9)
        )
        content_col.bind(minimum_height=content_col.setter("height"))

        # --- Блок встроенного будильника и выбора мелодии ---
        alarm_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(128),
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

        alarm_top = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(5))
        self.alarm_hour_btn = PillButton(
            text=f"{app_ref.alarm_hour:02d}ч",
            size_hint_x=None,
            width=dp(50),
            bg_rgba=(1, 1, 1, 0.16),
            radius=12,
            font_size=sp(14),
            on_release=self._step_alarm_hour,
        )
        self.alarm_min_btn = PillButton(
            text=f"{app_ref.alarm_minute:02d}м",
            size_hint_x=None,
            width=dp(52),
            bg_rgba=(1, 1, 1, 0.16),
            radius=12,
            font_size=sp(14),
            on_release=self._step_alarm_min5,
        )
        self.alarm_min1_btn = PillButton(
            text="+1м",
            size_hint_x=None,
            width=dp(44),
            bg_rgba=(1, 1, 1, 0.14),
            radius=12,
            font_size=sp(13),
            on_release=self._step_alarm_min1,
        )
        self.alarm_toggle_btn = PillButton(
            text="ВКЛ" if app_ref.alarm_enabled else "ВЫКЛ",
            bg_rgba=(
                (0.18, 0.72, 0.45, 0.88)
                if app_ref.alarm_enabled
                else (1, 1, 1, 0.14)
            ),
            radius=12,
            font_size=sp(13),
            on_release=self._toggle_alarm,
        )
        alarm_top.add_widget(self.alarm_hour_btn)
        alarm_top.add_widget(self.alarm_min_btn)
        alarm_top.add_widget(self.alarm_min1_btn)
        alarm_top.add_widget(self.alarm_toggle_btn)

        self.sound_btn = PillButton(
            text=self._sound_btn_text(),
            size_hint_y=None,
            height=dp(32),
            bg_rgba=(1, 1, 1, 0.14),
            radius=12,
            font_size=sp(12),
            shorten=True,
            shorten_from="right",
            on_release=self._cycle_sound,
        )

        alarm_bottom = BoxLayout(size_hint_y=None, height=dp(32), spacing=dp(6))
        alarm_bottom.add_widget(
            PillButton(
                text="Тест звука и вибро",
                bg_rgba=(1, 1, 1, 0.14),
                radius=12,
                font_size=sp(12),
                on_release=lambda *_: self._test_alarm(),
            )
        )
        alarm_bottom.add_widget(
            PillButton(
                text="Часы телефона",
                size_hint_x=None,
                width=dp(116),
                bg_rgba=(1, 1, 1, 0.14),
                radius=12,
                font_size=sp(12),
                on_release=lambda *_: open_android_clock_app(),
            )
        )
        alarm_box.add_widget(alarm_top)
        alarm_box.add_widget(self.sound_btn)
        alarm_box.add_widget(alarm_bottom)
        content_col.add_widget(alarm_box)

        # --- Шрифты и вид цифр ---
        font_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(6))
        self.stretch_btn = PillButton(
            text=(
                "Вид: Вытянутый"
                if app_ref.stretch_digits
                else "Вид: Стандарт"
            ),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self._toggle_stretch,
        )
        self.glass_btn = PillButton(
            text="Стекло" if app_ref.glass_mode else "Сплошной",
            size_hint_x=None,
            width=dp(86),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self._toggle_glass,
        )
        self.font_pick_btn = PillButton(
            text=self._font_btn_text(),
            bg_rgba=(0.25, 0.55, 1.0, 0.45),
            radius=13,
            font_size=sp(12),
            shorten=True,
            shorten_from="right",
            on_release=self._open_font_picker,
        )
        font_row.add_widget(self.stretch_btn)
        font_row.add_widget(self.glass_btn)
        font_row.add_widget(self.font_pick_btn)
        content_col.add_widget(font_row)

        # --- Формат времени, мигание точек и яркость ---
        clock_opt_row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
        self.h24_btn = PillButton(
            text="Формат: 24ч" if app_ref.use_24h else "Формат: 12ч",
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self._toggle_24h,
        )
        self.blink_btn = PillButton(
            text="Точки: Мигают" if app_ref.blink_colon else "Точки: Горят",
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self._toggle_blink,
        )
        self.bright_btn = PillButton(
            text=self._bright_text(),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self._cycle_brightness,
        )
        clock_opt_row.add_widget(self.h24_btn)
        clock_opt_row.add_widget(self.blink_btn)
        clock_opt_row.add_widget(self.bright_btn)
        content_col.add_widget(clock_opt_row)

        # --- Поиск города ---
        search_row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        self.city_input = TextInput(
            hint_text="Город (Москва, Витебск...)",
            multiline=False,
            font_size=sp(14),
            padding=[dp(10), dp(10), dp(10), dp(8)],
            background_normal="",
            background_color=(1, 1, 1, 0.12),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.75, 0.8, 0.9, 0.6),
            cursor_color=(0.35, 0.72, 1.0, 1),
        )
        self.city_input.bind(on_text_validate=self.on_search)
        search_row.add_widget(self.city_input)
        search_row.add_widget(
            PillButton(
                text="Найти",
                size_hint=(None, 1),
                width=dp(74),
                bg_rgba=(1, 1, 1, 0.18),
                radius=14,
                font_size=sp(14),
                on_release=self.on_search,
            )
        )
        content_col.add_widget(search_row)

        self.status_lbl = Label(
            text=f"Город: {app_ref.city_name}",
            size_hint_y=None,
            height=dp(22),
            font_size=sp(12),
            color=(0.75, 0.85, 1, 0.8),
        )
        content_col.add_widget(self.status_lbl)

        self.results_box = BoxLayout(
            orientation="vertical", size_hint_y=None, spacing=dp(6)
        )
        self.results_box.bind(minimum_height=self.results_box.setter("height"))
        content_col.add_widget(self.results_box)

        # --- Нижние переключатели ---
        toggles = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(6))
        self.unit_btn = PillButton(
            text=f"°{app_ref.temp_unit}",
            size_hint=(None, 1),
            width=dp(48),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(13),
            on_release=self.toggle_unit,
        )
        self.theme_btn = PillButton(
            text=f"Тема ({len(THEMES)}): {app_ref.current_theme['name']}",
            bg_rgba=(0.25, 0.55, 1.0, 0.40),
            radius=13,
            font_size=sp(12),
            shorten=True,
            shorten_from="right",
            on_release=self.cycle_theme,
        )
        self.refresh_btn = PillButton(
            text="Погода",
            size_hint=(None, 1),
            width=dp(74),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self.refresh_now,
        )
        toggles.add_widget(self.unit_btn)
        toggles.add_widget(self.theme_btn)
        toggles.add_widget(self.refresh_btn)
        content_col.add_widget(toggles)

        rotate_row = BoxLayout(size_hint_y=None, height=dp(36))
        self.rotate_theme_btn = PillButton(
            text=(
                "Смена темы при повороте: ВКЛ"
                if app_ref.auto_theme_on_rotate
                else "Смена темы при повороте: ВЫКЛ"
            ),
            bg_rgba=(1, 1, 1, 0.14),
            radius=13,
            font_size=sp(12),
            on_release=self.toggle_rotate_theme,
        )
        rotate_row.add_widget(self.rotate_theme_btn)
        content_col.add_widget(rotate_row)

        hint_lbl = Label(
            text=(
                "Жесты: тап фон — тема  •  тап цифры — шрифт\n"
                "свайп вверх/вниз — яркость  •  тап батарея — ночь"
            ),
            size_hint_y=None,
            height=dp(38),
            font_size=sp(11),
            halign="center",
            valign="middle",
            color=(0.72, 0.80, 0.92, 0.65),
        )
        hint_lbl.bind(size=hint_lbl.setter("text_size"))
        content_col.add_widget(hint_lbl)

        outer_scroll.add_widget(content_col)
        root.add_widget(outer_scroll)
        self.add_widget(root)

    def _bright_text(self):
        pct = round((1.0 - self.app_ref.screen_dim) * 100)
        return f"Яркость: {pct}%"

    def _cycle_brightness(self, *args):
        cur_pct = round((1.0 - self.app_ref.screen_dim) * 100)
        if cur_pct > 80:
            new_dim = 0.35
        elif cur_pct > 55:
            new_dim = 0.60
        elif cur_pct > 30:
            new_dim = 0.75
        else:
            new_dim = 0.0
        self.app_ref.set_screen_dim(new_dim, show_toast=False)
        self.bright_btn.text = self._bright_text()

    def _toggle_24h(self, *args):
        self.app_ref.toggle_24h()
        self.h24_btn.text = (
            "Формат: 24ч" if self.app_ref.use_24h else "Формат: 12ч"
        )

    def _toggle_blink(self, *args):
        self.app_ref.toggle_blink_colon()
        self.blink_btn.text = (
            "Точки: Мигают" if self.app_ref.blink_colon else "Точки: Горят"
        )

    def _sound_btn_text(self):
        cur = self.app_ref.get_selected_sound()
        cnt = max(0, len(self.app_ref.alarm_sounds) - 1)
        return f"Мелодия ({cnt} своих): {sound_display_name(cur)}"

    def _cycle_sound(self, *args):
        self.app_ref.next_alarm_sound()
        self.sound_btn.text = self._sound_btn_text()

    def _font_btn_text(self):
        cnt = len(self.app_ref.digit_fonts)
        cur_name = clean_display_name(
            self.app_ref.digit_fonts[self.app_ref.digit_font_idx]
        )
        return f"Шрифт ({cnt}): {cur_name}"

    def _open_font_picker(self, *args):
        FontPickerModal(
            self.app_ref,
            on_picked=lambda: setattr(
                self.font_pick_btn, "text", self._font_btn_text()
            ),
        ).open()

    def _toggle_stretch(self, *args):
        self.app_ref.toggle_stretch_digits()
        self.stretch_btn.text = (
            "Вид: Вытянутый"
            if self.app_ref.stretch_digits
            else "Вид: Стандарт"
        )

    def _toggle_glass(self, *args):
        self.app_ref.toggle_glass_mode()
        self.glass_btn.text = (
            "Стекло" if self.app_ref.glass_mode else "Сплошной"
        )

    def _step_alarm_hour(self, *args):
        self.app_ref.set_alarm_time(
            (self.app_ref.alarm_hour + 1) % 24, self.app_ref.alarm_minute
        )
        self.alarm_hour_btn.text = f"{self.app_ref.alarm_hour:02d}ч"

    def _step_alarm_min5(self, *args):
        self.app_ref.set_alarm_time(
            self.app_ref.alarm_hour, (self.app_ref.alarm_minute + 5) % 60
        )
        self.alarm_min_btn.text = f"{self.app_ref.alarm_minute:02d}м"

    def _step_alarm_min1(self, *args):
        self.app_ref.set_alarm_time(
            self.app_ref.alarm_hour, (self.app_ref.alarm_minute + 1) % 60
        )
        self.alarm_min_btn.text = f"{self.app_ref.alarm_minute:02d}м"

    def _toggle_alarm(self, *args):
        self.app_ref.toggle_alarm_enabled()
        on = self.app_ref.alarm_enabled
        self.alarm_toggle_btn.text = "ВКЛ" if on else "ВЫКЛ"
        self.alarm_toggle_btn.bg_rgba = (
            (0.18, 0.72, 0.45, 0.88) if on else (1, 1, 1, 0.14)
        )
        self.alarm_toggle_btn._redraw()

    def _test_alarm(self):
        self.dismiss()
        self.app_ref.start_alarm_ringing(is_test=True)

    def refresh_now(self, *args):
        self.app_ref.fetch_weather()
        self.dismiss()

    def toggle_unit(self, *args):
        self.app_ref.toggle_unit()
        self.unit_btn.text = f"°{self.app_ref.temp_unit}"

    def cycle_theme(self, *args):
        ThemePickerModal(
            self.app_ref,
            on_picked=lambda: setattr(
                self.theme_btn,
                "text",
                f"Тема ({len(THEMES)}): {self.app_ref.current_theme['name']}",
            ),
        ).open()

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
            if not isinstance(results, list):
                results = []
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
            if not isinstance(item, dict):
                continue
            name = item.get("name", "")
            lat = item.get("latitude")
            lon = item.get("longitude")
            if not name or lat is None or lon is None:
                continue
            country = item.get("country", "")
            admin = item.get("admin1", "")
            subtitle = ", ".join([x for x in (admin, country) if x])
            btn = PillButton(
                text=f"{name}  ({subtitle})" if subtitle else name,
                size_hint_y=None,
                height=dp(44),
                bg_rgba=(1, 1, 1, 0.12),
                radius=13,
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

    def _find_oled_night_idx(self):
        for i, t in enumerate(THEMES):
            if "StandBy Night" in t["name"]:
                return i
        return 0

    def _set_default_config(self):
        self.city_name = "Москва"
        self.lat = 55.7558
        self.lon = 37.6173
        self.theme_idx = 0
        self.temp_unit = "C"
        self.auto_theme_on_rotate = False
        self._saved_font = None
        self.stretch_digits = True
        self.glass_mode = True
        self.alarm_hour = 7
        self.alarm_minute = 0
        self.alarm_enabled = False
        self._saved_sound = SYSTEM_SOUND_ID
        self.use_24h = True
        self.blink_colon = True
        self.screen_dim = 0.0
        self.night_mode = False
        self._pre_night_theme = 0
        self._pre_night_dim = 0.0

    def build(self):
        store_path = os.path.join(self.user_data_dir, "settings.json")
        self._set_default_config()
        first_launch = True

        try:
            self.store = JsonStore(store_path)
            if self.store.exists("config"):
                first_launch = False
                cfg = self.store.get("config")
                self.city_name = str(cfg.get("city_name", "Москва"))
                self.lat = float(cfg.get("lat", 55.7558))
                self.lon = float(cfg.get("lon", 37.6173))
                self.theme_idx = int(cfg.get("theme_idx", 0)) % len(THEMES)
                unit = cfg.get("temp_unit", "C")
                self.temp_unit = "F" if unit == "F" else "C"
                self.auto_theme_on_rotate = bool(
                    cfg.get("auto_theme_on_rotate", False)
                )
                self._saved_font = cfg.get("digits_font")
                self.stretch_digits = bool(cfg.get("stretch_digits", True))
                self.glass_mode = bool(cfg.get("glass_mode", True))
                self.alarm_hour = int(cfg.get("alarm_hour", 7)) % 24
                self.alarm_minute = int(cfg.get("alarm_minute", 0)) % 60
                self.alarm_enabled = bool(cfg.get("alarm_enabled", False))
                self._saved_sound = cfg.get("alarm_sound", SYSTEM_SOUND_ID)
                self.use_24h = bool(cfg.get("use_24h", True))
                self.blink_colon = bool(cfg.get("blink_colon", True))
                self.screen_dim = float(cfg.get("screen_dim", 0.0))
                self.night_mode = bool(cfg.get("night_mode", False))
                self._pre_night_theme = (
                    int(cfg.get("pre_night_theme", 0)) % len(THEMES)
                )
                self._pre_night_dim = float(cfg.get("pre_night_dim", 0.0))
        except Exception:
            # Если файл настроек повредился при отключении питания — безопасный сброс
            try:
                if os.path.exists(store_path):
                    os.remove(store_path)
            except Exception:
                pass
            self.store = JsonStore(store_path)
            self._set_default_config()

        self.screen_dim = max(0.0, min(0.78, self.screen_dim))
        self._pre_night_dim = max(0.0, min(0.78, self._pre_night_dim))
        self.current_theme = THEMES[self.theme_idx]
        self.weather_data = None
        self._weather_loading = False
        self.shift_step = 0
        self._bg_textures = {}
        self._last_landscape = None

        self.alarm_audio = AlarmAudioController(self.user_data_dir)
        self._alarm_ringing = False
        self._last_alarm_minute = ""
        self._snooze_target = None

        self.alarm_sounds = discover_alarm_sounds()
        if self._saved_sound in self.alarm_sounds:
            self.alarm_sound_idx = self.alarm_sounds.index(self._saved_sound)
        else:
            self.alarm_sound_idx = 0

        self.digit_fonts = self._get_available_digit_fonts()
        if self._saved_font in self.digit_fonts:
            self.digit_font_idx = self.digit_fonts.index(self._saved_font)
        else:
            self.digit_font_idx = 0

        self.root_float = FloatLayout()
        self.root_float.bind(pos=self._draw_bg, size=self._draw_bg)

        self.main_box = BoxLayout(
            spacing=dp(10), padding=[dp(12), dp(18), dp(12), dp(16)]
        )
        self.root_float.add_widget(self.main_box)

        initial_digit_font = self.digit_fonts[self.digit_font_idx]
        self.clock_display = GlassClockDisplay(
            font_name=initial_digit_font,
            theme=self.current_theme,
            stretch_digits=self.stretch_digits,
            glass_mode=self.glass_mode,
            on_digits_tap=self.next_digits_font,
            on_bg_tap=self.next_theme,
            on_dim_drag=lambda val: self.set_screen_dim(val, show_toast=True),
            get_dim=lambda: self.screen_dim,
            size_hint=(1, 1),
        )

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
            size_hint_x=0.35,
            halign="left",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=self.current_theme["text"],
        )
        self.city_lbl.bind(size=self.city_lbl.setter("text_size"))

        self.details_lbl = Label(
            text="--°..--°",
            font_name=get_font(bold=False),
            font_size=sp(12),
            size_hint_x=0.65,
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

        self.main_box.add_widget(self.clock_display)
        self.main_box.add_widget(self.weather_card)

        self.battery_badge = BatteryBadge(
            theme=self.current_theme,
            on_tap=self.toggle_night_mode,
            pos_hint={"x": 0.04, "top": 0.96},
        )
        self.root_float.add_widget(self.battery_badge)

        self.alarm_badge = AlarmBadge(
            theme=self.current_theme,
            hour=self.alarm_hour,
            minute=self.alarm_minute,
            enabled=self.alarm_enabled,
            on_tap=self.open_settings,
            pos_hint={"right": 0.96, "top": 0.96},
        )
        self.root_float.add_widget(self.alarm_badge)

        self.toast_lbl = Label(
            text="",
            font_name=get_font(bold=True),
            font_size=sp(12),
            size_hint=(None, None),
            size=(dp(260), dp(30)),
            pos_hint={"center_x": 0.5, "top": 0.90},
            halign="center",
            valign="middle",
            shorten=True,
            shorten_from="right",
            color=(1, 1, 1, 0.96),
            opacity=0,
        )
        with self.toast_lbl.canvas.before:
            Color(0.08, 0.10, 0.16, 0.80)
            self._toast_bg = RoundedRectangle(
                pos=self.toast_lbl.pos,
                size=self.toast_lbl.size,
                radius=[dp(15)],
            )

        def _upd_toast(inst, *args):
            self._toast_bg.pos = inst.pos
            self._toast_bg.size = inst.size
            inst.text_size = (max(1, inst.width - dp(20)), inst.height)

        self.toast_lbl.bind(pos=_upd_toast, size=_upd_toast)
        self.root_float.add_widget(self.toast_lbl)

        with self.root_float.canvas.after:
            self._dim_color = Color(0, 0, 0, self.screen_dim)
            self._dim_rect = Rectangle(
                pos=self.root_float.pos, size=self.root_float.size
            )
        self.root_float.bind(
            pos=self._update_dim_rect, size=self._update_dim_rect
        )

        Window.bind(size=self._on_resize)
        self._on_resize(Window, Window.size)

        self._colon_state = True
        self._update_clock(0)
        self._update_battery(0)
        Clock.schedule_interval(self._update_clock, 1)
        Clock.schedule_interval(self._blink_colon, 0.5)
        Clock.schedule_interval(self._update_battery, 20)
        Clock.schedule_interval(lambda dt: self.fetch_weather(), 900)
        Clock.schedule_interval(self._oled_shift, 60)
        self.fetch_weather()

        if first_launch:
            Clock.schedule_once(
                lambda dt: self.show_toast(
                    "Свайп — яркость  •  Тап цифры — шрифт", duration=4.0
                ),
                1.0,
            )

        return self.root_float

    def _update_dim_rect(self, *args):
        self._dim_rect.pos = self.root_float.pos
        self._dim_rect.size = self.root_float.size

    def show_toast(self, text, duration=1.8):
        self.toast_lbl.text = text
        max_w = max(dp(160), Window.width * 0.86)
        self.toast_lbl.width = min(
            max_w, max(dp(150), len(text) * dp(8) + dp(28))
        )
        self.toast_lbl.opacity = 1
        Clock.unschedule(self._hide_toast)
        Clock.schedule_once(self._hide_toast, duration)

    def _hide_toast(self, dt):
        self.toast_lbl.opacity = 0

    def set_screen_dim(self, dim_val, show_toast=False):
        self.screen_dim = max(0.0, min(0.78, float(dim_val)))
        self._dim_color.a = self.screen_dim
        self.root_float.canvas.ask_update()
        if show_toast:
            pct = round((1.0 - self.screen_dim) * 100)
            self.show_toast(f"Яркость: {pct}%", duration=1.2)
        Clock.unschedule(self._save_dim_debounced)
        Clock.schedule_once(self._save_dim_debounced, 0.4)

    def _save_dim_debounced(self, dt):
        self.save_config()

    def toggle_night_mode(self):
        oled_idx = self._find_oled_night_idx()
        self.night_mode = not self.night_mode
        if self.night_mode:
            if self.theme_idx != oled_idx:
                self._pre_night_theme = self.theme_idx
                self._pre_night_dim = self.screen_dim
            self.theme_idx = oled_idx
            self.current_theme = THEMES[oled_idx]
            self.screen_dim = max(self.screen_dim, 0.45)
            self._dim_color.a = self.screen_dim
            self.show_toast("Ночной режим OLED")
        else:
            self.theme_idx = (
                self._pre_night_theme
                if self._pre_night_theme != oled_idx
                else 0
            ) % len(THEMES)
            self.current_theme = THEMES[self.theme_idx]
            self.screen_dim = self._pre_night_dim
            self._dim_color.a = self.screen_dim
            self.show_toast("Дневной режим")
        self.root_float.canvas.ask_update()
        self.save_config()
        self._apply_theme()
        self._update_battery(0)

    def _update_battery(self, dt):
        pct, charging = get_battery_info()
        self.battery_badge.update_status(
            pct, charging, self.night_mode, self.current_theme
        )

    def _blink_colon(self, dt):
        if not self.blink_colon:
            if not self._colon_state:
                self._colon_state = True
                self.clock_display.set_colon_visible(True)
            return
        self._colon_state = not self._colon_state
        self.clock_display.set_colon_visible(self._colon_state)

    def toggle_24h(self):
        self.use_24h = not self.use_24h
        self._update_clock(0)
        self.save_config()

    def toggle_blink_colon(self):
        self.blink_colon = not self.blink_colon
        if not self.blink_colon:
            self._colon_state = True
            self.clock_display.set_colon_visible(True)
        self.save_config()

    def get_selected_sound(self):
        if not self.alarm_sounds:
            return SYSTEM_SOUND_ID
        return self.alarm_sounds[self.alarm_sound_idx % len(self.alarm_sounds)]

    def next_alarm_sound(self):
        self.alarm_sounds = discover_alarm_sounds()
        self.alarm_sound_idx = (self.alarm_sound_idx + 1) % len(self.alarm_sounds)
        self.save_config()

    def set_alarm_time(self, hour, minute):
        self.alarm_hour = int(hour) % 24
        self.alarm_minute = int(minute) % 60
        self._last_alarm_minute = ""
        self._snooze_target = None
        if hasattr(self, "alarm_badge"):
            self.alarm_badge.set_state(
                self.alarm_hour, self.alarm_minute, self.alarm_enabled
            )
        self.save_config()

    def toggle_alarm_enabled(self):
        self.alarm_enabled = not self.alarm_enabled
        self._last_alarm_minute = ""
        self._snooze_target = None
        self.alarm_badge.set_state(
            self.alarm_hour, self.alarm_minute, self.alarm_enabled
        )
        self.save_config()

    def start_alarm_ringing(self, is_test=False):
        if self._alarm_ringing:
            return
        self._alarm_ringing = True
        self.alarm_audio.start(self.get_selected_sound())
        t_str = (
            datetime.now().strftime("%H:%M")
            if is_test
            else f"{self.alarm_hour:02d}:{self.alarm_minute:02d}"
        )
        AlarmRingingModal(self, t_str).open()

    def stop_alarm_ringing(self, snooze=False):
        self.alarm_audio.stop()
        self._alarm_ringing = False
        if snooze:
            target = datetime.now() + timedelta(minutes=5)
            self._snooze_target = target.strftime("%Y-%m-%d %H:%M")
            self.show_toast(f"Будильник отложен до {target.strftime('%H:%M')}")
        else:
            self._snooze_target = None

    def select_digits_font(self, idx):
        if not self.digit_fonts:
            return
        self.digit_font_idx = idx % len(self.digit_fonts)
        self.clock_display.set_font_file(self.digit_fonts[self.digit_font_idx])
        self.save_config()

    def next_digits_font(self):
        self.select_digits_font(self.digit_font_idx + 1)

    def toggle_stretch_digits(self):
        self.stretch_digits = not self.stretch_digits
        self.clock_display.set_stretch_mode(self.stretch_digits)
        self.save_config()

    def toggle_glass_mode(self):
        self.glass_mode = not self.glass_mode
        self.clock_display.set_glass_mode(self.glass_mode)
        self.save_config()

    def on_start(self):
        self._apply_android_fullscreen()
        self._update_battery(0)

    def on_resume(self):
        self._apply_android_fullscreen()
        self._update_battery(0)

    def on_stop(self):
        self.alarm_audio.stop()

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
            self.clock_display.size_hint = (0.52, 1)
            self.weather_card.size_hint = (0.48, 1)
            self.battery_badge.pos_hint = {"x": 0.02, "top": 0.96}
            self.alarm_badge.pos_hint = {"right": 0.51, "top": 0.96}
        else:
            self.main_box.orientation = "vertical"
            self.clock_display.size_hint = (1, 1)
            self.weather_card.size_hint = (1, None)
            self.weather_card.height = dp(138)
            self.battery_badge.pos_hint = {"x": 0.04, "top": 0.96}
            self.alarm_badge.pos_hint = {"right": 0.96, "top": 0.96}

        self.root_float.do_layout()
        self.main_box.do_layout()
        self.clock_display._schedule_layout()

        if orientation_changed and self.auto_theme_on_rotate:
            Clock.schedule_once(lambda dt: self.next_theme(), 0.25)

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
        if self.use_24h:
            hhmm = now.strftime("%H:%M")
            ampm = ""
        else:
            hhmm = now.strftime("%I:%M")
            ampm = "  AM" if now.hour < 12 else "  PM"

        self.clock_display.set_time_str(hhmm)
        day_short = DAYS_SHORT_RU[now.weekday()]
        month_short = MONTHS_SHORT_RU[now.month - 1]
        self.clock_display.set_date_str(
            f"{day_short} {now.day} {month_short}{ampm}"
        )

        now_key = now.strftime("%Y-%m-%d %H:%M")
        if self._snooze_target == now_key:
            self._snooze_target = None
            self._last_alarm_minute = now_key
            self.start_alarm_ringing()
        elif (
            self.alarm_enabled
            and now.hour == self.alarm_hour
            and now.minute == self.alarm_minute
            and self._last_alarm_minute != now_key
        ):
            self._last_alarm_minute = now_key
            self.start_alarm_ringing()

    def save_config(self):
        cur_font = (
            self.digit_fonts[self.digit_font_idx]
            if getattr(self, "digit_fonts", None)
            else None
        )
        try:
            self.store.put(
                "config",
                city_name=self.city_name,
                lat=self.lat,
                lon=self.lon,
                theme_idx=self.theme_idx,
                temp_unit=self.temp_unit,
                auto_theme_on_rotate=self.auto_theme_on_rotate,
                digits_font=cur_font,
                stretch_digits=self.stretch_digits,
                glass_mode=self.glass_mode,
                alarm_hour=self.alarm_hour,
                alarm_minute=self.alarm_minute,
                alarm_enabled=self.alarm_enabled,
                alarm_sound=self.get_selected_sound(),
                use_24h=self.use_24h,
                blink_colon=self.blink_colon,
                screen_dim=self.screen_dim,
                night_mode=self.night_mode,
                pre_night_theme=self._pre_night_theme,
                pre_night_dim=self._pre_night_dim,
            )
        except Exception:
            pass

    def set_city(self, name, lat, lon):
        self.city_name = name
        self.lat = float(lat)
        self.lon = float(lon)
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

    def select_theme(self, idx):
        self.theme_idx = idx % len(THEMES)
        self.current_theme = THEMES[self.theme_idx]
        if self.night_mode and self.theme_idx != self._find_oled_night_idx():
            self.night_mode = False
        self.save_config()
        self._apply_theme()

    def next_theme(self):
        self.select_theme(self.theme_idx + 1)

    def _apply_theme(self):
        t = self.current_theme
        self._draw_bg()
        self.clock_display.set_theme(t)
        self.alarm_badge.set_theme(t)
        self.weather_card.set_theme(t)
        self.city_lbl.color = t["text"]
        self.temp_lbl.color = t["text"]
        self.desc_lbl.color = t["subtext"]
        self.details_lbl.color = t["subtext"]
        for h_time, h_icon, h_temp in self.hourly_items:
            h_time.color = t["subtext"]
            h_temp.color = t["text"]
        self._update_battery(0)
        self._render_weather()

    def open_settings(self):
        CitySearchModal(self).open()

    def fetch_weather(self):
        if getattr(self, "_weather_loading", False):
            return
        self._weather_loading = True
        self.desc_lbl.text = "Обновление..."
        threading.Thread(target=self._weather_worker, daemon=True).start()

    def _weather_worker(self):
        try:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={self.lat}&longitude={self.lon}"
                f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,is_day"
                f"&hourly=temperature_2m,weather_code"
                f"&daily=temperature_2m_max,temperature_2m_min"
                f"&timezone=auto&forecast_days=2"
            )
            data = http_get_json(url)
            Clock.schedule_once(lambda dt: self._on_weather_loaded(data))
        except Exception:
            Clock.schedule_once(lambda dt: self._on_weather_error())

    def _on_weather_loaded(self, data):
        self._weather_loading = False
        self.weather_data = data
        self._render_weather()

    def _on_weather_error(self):
        self._weather_loading = False
        if not self.weather_data:
            self.desc_lbl.text = "Нет сети (нажмите)"
        else:
            self._render_weather()

    def _fmt_temp(self, celsius):
        if celsius is None:
            return "--°"
        val = celsius * 9 / 5 + 32 if self.temp_unit == "F" else celsius
        return f"{round(val)}°"

    def _render_weather(self):
        if not self.weather_data or not isinstance(self.weather_data, dict):
            return
        cur = self.weather_data.get("current") or {}
        daily = self.weather_data.get("daily") or {}
        hourly = self.weather_data.get("hourly") or {}

        temp = cur.get("temperature_2m")
        hum = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")
        code = cur.get("weather_code")
        is_day = cur.get("is_day")

        if code is None:
            code = 0
        if is_day is None:
            is_day = 1

        desc, icon_type = wmo_description_and_type(code)
        self.temp_lbl.text = self._fmt_temp(temp)
        self.desc_lbl.text = desc
        self.icon_widget.set_weather(icon_type, is_day=is_day)

        max_list = daily.get("temperature_2m_max") or []
        min_list = daily.get("temperature_2m_min") or []
        tmax = max_list[0] if max_list and max_list[0] is not None else temp
        tmin = min_list[0] if min_list and min_list[0] is not None else temp
        hum_part = f"  •  {round(hum)}%" if hum is not None else ""
        wind_part = f"  •  {round(wind)} км/ч" if wind is not None else ""
        self.details_lbl.text = (
            f"{self._fmt_temp(tmin)}..{self._fmt_temp(tmax)}"
            f"{hum_part}{wind_part}"
        )

        h_times = hourly.get("time") or []
        h_temps = hourly.get("temperature_2m") or []
        h_codes = hourly.get("weather_code") or []
        now_prefix = str(cur.get("time") or "")[:13]
        start_idx = 0
        for idx, t_str in enumerate(h_times):
            if str(t_str)[:13] >= now_prefix:
                start_idx = idx + 1
                break

        for i in range(4):
            pos = start_idx + i
            h_time_lbl, h_icon_w, h_temp_lbl = self.hourly_items[i]
            if (
                pos < len(h_times)
                and pos < len(h_temps)
                and pos < len(h_codes)
                and len(str(h_times[pos])) >= 16
            ):
                t_val = str(h_times[pos])
                h_time_lbl.text = t_val[11:16]
                c_val = h_codes[pos] if h_codes[pos] is not None else 0
                _, ic = wmo_description_and_type(c_val)
                try:
                    hr = int(t_val[11:13])
                except ValueError:
                    hr = 12
                h_icon_w.set_weather(ic, is_day=1 if 6 <= hr <= 20 else 0)
                h_temp_lbl.text = self._fmt_temp(h_temps[pos])


if __name__ == "__main__":
    StandByClockApp().run()