# -*- coding: utf-8 -*-
import math
import os

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.boxlayout import BoxLayout

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def fa(text):
        return get_display(arabic_reshaper.reshape(str(text)), base_dir="R")
except Exception:
    def fa(text):
        return str(text)


def parse_measurement(text):
    persian_digits = "۰۱۲۳۴۵۶۷۸۹"
    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
    normalized = str(text).strip()
    normalized = normalized.translate(
        str.maketrans(persian_digits + arabic_digits, "0123456789" * 2)
    )
    normalized = normalized.replace("٬", "").replace("٫", ".").replace(",", ".")
    if not normalized:
        raise ValueError
    value = float(normalized)
    if not math.isfinite(value) or value <= 0:
        raise ValueError
    return value


def calculate_diameter(chord, depth):
    if not math.isfinite(chord) or not math.isfinite(depth):
        raise ValueError
    if chord <= 0 or depth <= 0:
        raise ValueError
    if depth > chord / 2:
        raise ValueError("depth_exceeds_chord")
    diameter = (chord ** 2) / (4 * depth) + depth
    if not math.isfinite(diameter):
        raise ValueError
    return diameter, diameter / 2

KV = r"""
<SplashScreen>:
    canvas.before:
        Color:
            rgba: (0.055, 0.09, 0.16, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    Image:
        source: app.splash_image
        fit_mode: "contain"

<MainScreen>:
    orientation: "vertical"
    padding: dp(22)
    spacing: dp(14)

    canvas.before:
        Color:
            rgba: (1, 1, 1, 1)
        Rectangle:
            source: app.background_image
            pos: self.pos
            size: self.size
        Color:
            rgba: (0.025, 0.05, 0.10, 0.64)
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: app.fa_text("محاسبه‌گر قطر دایره")
        font_name: "Persian"
        font_size: "25sp"
        bold: True
        color: (1, 1, 1, 1)
        halign: "right"
        text_size: self.size
        size_hint_y: None
        height: dp(58)

    Label:
        text: app.fa_text("محاسبه قطر از روی طول وتر و عمق کمان")
        font_name: "Persian"
        font_size: "15sp"
        color: (0.72, 0.8, 0.9, 1)
        halign: "right"
        text_size: self.size
        size_hint_y: None
        height: dp(34)

    BoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(12)
        size_hint_y: None
        height: dp(205)

        canvas.before:
            Color:
                rgba: (0.10, 0.15, 0.24, 0.86)
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(16)]

        Label:
            text: app.fa_text("طول وتر (میلی‌متر)")
            font_name: "Persian"
            font_size: "16sp"
            halign: "right"
            text_size: self.size
            size_hint_y: None
            height: dp(30)

        TextInput:
            id: chord
            hint_text: app.fa_text("مثلاً 100")
            input_filter: root.measurement_filter
            multiline: False
            halign: "center"
            font_name: "Persian"
            font_size: "20sp"
            size_hint_y: None
            height: dp(48)
            background_normal: ""
            background_active: ""
            background_color: (0.96, 0.97, 0.99, 1)
            foreground_color: (0.08, 0.1, 0.14, 1)
            cursor_color: (0.08, 0.1, 0.14, 1)

        Label:
            text: app.fa_text("عمق کمان (میلی‌متر)")
            font_name: "Persian"
            font_size: "16sp"
            halign: "right"
            text_size: self.size
            size_hint_y: None
            height: dp(30)

        TextInput:
            id: depth
            hint_text: app.fa_text("مثلاً 10")
            input_filter: root.measurement_filter
            multiline: False
            halign: "center"
            font_name: "Persian"
            font_size: "20sp"
            size_hint_y: None
            height: dp(48)
            background_normal: ""
            background_active: ""
            background_color: (0.96, 0.97, 0.99, 1)
            foreground_color: (0.08, 0.1, 0.14, 1)
            cursor_color: (0.08, 0.1, 0.14, 1)

    BoxLayout:
        size_hint_y: None
        height: dp(52)
        spacing: dp(10)

        Button:
            text: app.fa_text("محاسبه")
            font_name: "Persian"
            font_size: "18sp"
            background_normal: ""
            background_color: (0.95, 0.63, 0.12, 1)
            color: (0.08, 0.1, 0.14, 1)
            on_release: root.calculate()

        Button:
            text: app.fa_text("پاک‌کردن")
            font_name: "Persian"
            font_size: "17sp"
            background_normal: ""
            background_color: (0.25, 0.32, 0.43, 1)
            on_release: root.clear_all()

    BoxLayout:
        orientation: "vertical"
        padding: dp(18)
        spacing: dp(8)
        canvas.before:
            Color:
                rgba: (0.10, 0.15, 0.24, 0.86)
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(16)]

        Label:
            text: app.fa_text("نتیجه محاسبه")
            font_name: "Persian"
            font_size: "16sp"
            color: (0.72, 0.8, 0.9, 1)
            halign: "right"
            text_size: self.size
            size_hint_y: None
            height: dp(30)

        Label:
            id: diameter
            text: "—"
            font_size: "34sp"
            bold: True
            color: (1, 0.76, 0.25, 1)

        Label:
            id: radius
            text: app.fa_text("شعاع: —")
            font_name: "Persian"
            font_size: "17sp"
            color: (1, 1, 1, 1)
            halign: "right"
            text_size: self.size

        Label:
            id: status
            text: app.fa_text("واحد تمام مقادیر: میلی‌متر")
            font_name: "Persian"
            font_size: "13sp"
            color: (0.72, 0.8, 0.9, 1)
            halign: "right"
            text_size: self.size

    Widget:

    Label:
        text: app.fa_text("فرمول: قطر = (وتر × وتر) ÷ (۴ × عمق) + عمق")
        font_name: "Persian"
        font_size: "13sp"
        color: (0.72, 0.8, 0.9, 1)
        halign: "right"
        text_size: self.size
        size_hint_y: None
        height: dp(42)
"""

class MainScreen(BoxLayout):
    @staticmethod
    def measurement_filter(substring, from_undo):
        return "".join(
            character
            for character in substring
            if character.isdigit() or character in ".,٫٬"
        )

    def calculate(self):
        try:
            chord = parse_measurement(self.ids.chord.text)
            depth = parse_measurement(self.ids.depth.text)
            try:
                diameter, radius = calculate_diameter(chord, depth)
            except ValueError as error:
                if str(error) == "depth_exceeds_chord":
                    self.ids.status.text = App.get_running_app().fa_text(
                        "خطا: عمق کمان نباید از نصف وتر بیشتر باشد."
                    )
                    self.ids.diameter.text = "—"
                    self.ids.radius.text = App.get_running_app().fa_text("شعاع: —")
                    return
                raise
            self.ids.diameter.text = f"{diameter:,.3f} mm"
            self.ids.radius.text = App.get_running_app().fa_text(
                f"شعاع: {radius:,.3f} میلی‌متر"
            )
            self.ids.status.text = App.get_running_app().fa_text(
                "محاسبه با موفقیت انجام شد"
            )
        except (ValueError, OverflowError):
            self.ids.status.text = App.get_running_app().fa_text(
                "لطفاً وتر و عمق معتبر و بزرگ‌تر از صفر وارد کنید."
            )
            self.ids.diameter.text = "—"
            self.ids.radius.text = App.get_running_app().fa_text("شعاع: —")

    def clear_all(self):
        self.ids.chord.text = ""
        self.ids.depth.text = ""
        self.ids.diameter.text = "—"
        self.ids.radius.text = App.get_running_app().fa_text("شعاع: —")
        self.ids.status.text = App.get_running_app().fa_text("مقادیر پاک شدند")


class SplashScreen(Screen):
    pass


class BazelanCircleApp(App):
    def fa_text(self, value):
        return fa(value)

    @property
    def background_image(self):
        return os.path.join(os.path.dirname(__file__), "background.jpg")

    @property
    def splash_image(self):
        return os.path.join(os.path.dirname(__file__), "tamtam.png")

    def build(self):
        font_path = os.path.join(os.path.dirname(__file__), "PersianFont.ttf")
        if os.path.exists(font_path):
            LabelBase.register(name="Persian", fn_regular=font_path)
        else:
            LabelBase.register(name="Persian", fn_regular="Roboto")
        Builder.load_string(KV)
        manager = ScreenManager()
        manager.add_widget(SplashScreen(name="splash"))
        main_screen = Screen(name="main")
        main_screen.add_widget(MainScreen())
        manager.add_widget(main_screen)
        Clock.schedule_once(
            lambda _dt: setattr(manager, "current", "main"),
            3,
        )
        return manager

if __name__ == "__main__":
    BazelanCircleApp().run()
