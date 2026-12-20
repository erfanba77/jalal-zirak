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
from arabic_reshaper import reshape
from bidi.algorithm import get_display


def fa(text):
    # SDL2 draws glyphs in input order, so shape Arabic letters before bidi reordering.
    return get_display(reshape(str(text)), base_dir="R")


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
    padding: [dp(18), dp(14), dp(18), dp(14)]

    canvas.before:
        Color:
            rgba: (0.035, 0.055, 0.10, 1)
        Rectangle:
            pos: self.pos
            size: self.size
        Color:
            rgba: (0.10, 0.31, 0.43, 0.16)
        Ellipse:
            pos: (self.right - dp(150), self.top - dp(205))
            size: (dp(250), dp(250))
        Color:
            rgba: (0.92, 0.56, 0.16, 0.08)
        Ellipse:
            pos: (self.x - dp(125), self.y + dp(100))
            size: (dp(220), dp(220))

    ScrollView:
        do_scroll_x: False
        bar_width: dp(2)
        scroll_type: ["bars", "content"]

        GridLayout:
            cols: 1
            spacing: dp(13)
            size_hint_y: None
            height: self.minimum_height

            Label:
                text: app.fa_text("محاسبه‌گر قطر دایره")
                font_name: "Persian"
                font_size: "27sp"
                bold: True
                color: (0.96, 0.98, 1, 1)
                halign: "right"
                text_size: self.size
                size_hint_y: None
                height: dp(54)

            Label:
                text: app.fa_text("محاسبه دقیق قطر از روی وتر و عمق کمان")
                font_name: "Persian"
                font_size: "15sp"
                color: (0.60, 0.73, 0.82, 1)
                halign: "right"
                text_size: self.size
                size_hint_y: None
                height: dp(34)

            BoxLayout:
                orientation: "vertical"
                padding: [dp(18), dp(14), dp(18), dp(14)]
                spacing: dp(9)
                size_hint_y: None
                height: dp(230)

                canvas.before:
                    Color:
                        rgba: (0.075, 0.12, 0.19, 0.98)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(20)]
                    Color:
                        rgba: (0.20, 0.72, 0.76, 0.95)
                    RoundedRectangle:
                        pos: (self.right - dp(4), self.y + dp(16))
                        size: (dp(3), self.height - dp(32))
                        radius: [dp(2)]

                BoxLayout:
                    size_hint_y: None
                    height: dp(31)
                    spacing: dp(8)

                    Label:
                        text: "mm"
                        font_size: "12sp"
                        bold: True
                        color: (0.45, 0.88, 0.85, 1)
                        size_hint_x: None
                        width: dp(38)

                    Label:
                        text: app.fa_text("اندازه‌های قطعه")
                        font_name: "Persian"
                        font_size: "17sp"
                        bold: True
                        color: (0.94, 0.97, 1, 1)
                        halign: "right"
                        text_size: self.size

                Label:
                    text: app.fa_text("طول وتر")
                    font_name: "Persian"
                    font_size: "14sp"
                    color: (0.77, 0.84, 0.90, 1)
                    halign: "right"
                    text_size: self.size
                    size_hint_y: None
                    height: dp(23)

                TextInput:
                    id: chord
                    hint_text: app.fa_text("مثلاً 100")
                    input_filter: root.measurement_filter
                    multiline: False
                    halign: "center"
                    font_name: "Persian"
                    font_size: "19sp"
                    size_hint_y: None
                    height: dp(46)
                    padding: [dp(12), dp(10)]
                    background_normal: ""
                    background_active: ""
                    background_color: (0.92, 0.96, 0.98, 1)
                    foreground_color: (0.08, 0.14, 0.20, 1)
                    cursor_color: (0.05, 0.58, 0.62, 1)
                    selection_color: (0.10, 0.55, 0.60, 0.35)

                Label:
                    text: app.fa_text("عمق کمان")
                    font_name: "Persian"
                    font_size: "14sp"
                    color: (0.77, 0.84, 0.90, 1)
                    halign: "right"
                    text_size: self.size
                    size_hint_y: None
                    height: dp(23)

                TextInput:
                    id: depth
                    hint_text: app.fa_text("مثلاً 10")
                    input_filter: root.measurement_filter
                    multiline: False
                    halign: "center"
                    font_name: "Persian"
                    font_size: "19sp"
                    size_hint_y: None
                    height: dp(46)
                    padding: [dp(12), dp(10)]
                    background_normal: ""
                    background_active: ""
                    background_color: (0.92, 0.96, 0.98, 1)
                    foreground_color: (0.08, 0.14, 0.20, 1)
                    cursor_color: (0.05, 0.58, 0.62, 1)
                    selection_color: (0.10, 0.55, 0.60, 0.35)

            BoxLayout:
                size_hint_y: None
                height: dp(54)
                spacing: dp(10)

                Button:
                    text: app.fa_text("پاک‌کردن")
                    font_name: "Persian"
                    font_size: "16sp"
                    background_normal: ""
                    background_down: ""
                    background_color: (0.14, 0.22, 0.31, 1)
                    color: (0.82, 0.88, 0.94, 1)
                    on_release: root.clear_all()

                Button:
                    text: app.fa_text("محاسبه قطر")
                    font_name: "Persian"
                    font_size: "17sp"
                    bold: True
                    background_normal: ""
                    background_down: ""
                    background_color: (0.20, 0.72, 0.76, 1)
                    color: (0.035, 0.10, 0.14, 1)
                    on_release: root.calculate()

            BoxLayout:
                orientation: "vertical"
                padding: [dp(18), dp(14), dp(18), dp(14)]
                spacing: dp(4)
                size_hint_y: None
                height: dp(164)

                canvas.before:
                    Color:
                        rgba: (0.075, 0.12, 0.19, 0.98)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(20)]
                    Color:
                        rgba: (0.95, 0.66, 0.25, 0.95)
                    RoundedRectangle:
                        pos: (self.right - dp(4), self.y + dp(16))
                        size: (dp(3), self.height - dp(32))
                        radius: [dp(2)]

                Label:
                    text: app.fa_text("قطر دایره")
                    font_name: "Persian"
                    font_size: "15sp"
                    color: (0.70, 0.81, 0.88, 1)
                    halign: "right"
                    text_size: self.size
                    size_hint_y: None
                    height: dp(27)

                Label:
                    id: diameter
                    text: "—"
                    font_name: "Roboto"
                    font_size: "35sp"
                    bold: True
                    color: (1, 0.78, 0.34, 1)

                Label:
                    id: radius
                    text: app.fa_text("شعاع: —")
                    font_name: "Persian"
                    font_size: "15sp"
                    color: (0.94, 0.97, 1, 1)
                    halign: "right"
                    text_size: self.size

                Label:
                    id: status
                    text: app.fa_text("همه اندازه‌ها بر حسب میلی‌متر")
                    font_name: "Persian"
                    font_size: "12sp"
                    color: (0.60, 0.73, 0.82, 1)
                    halign: "right"
                    text_size: self.size

            BoxLayout:
                orientation: "vertical"
                padding: [dp(16), dp(10), dp(16), dp(10)]
                spacing: dp(3)
                size_hint_y: None
                height: dp(79)

                canvas.before:
                    Color:
                        rgba: (0.06, 0.10, 0.16, 0.94)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(16)]

                Label:
                    text: app.fa_text("فرمول محاسبه")
                    font_name: "Persian"
                    font_size: "12sp"
                    color: (0.55, 0.78, 0.82, 1)
                    halign: "right"
                    text_size: self.size
                    size_hint_y: None
                    height: dp(20)

                Label:
                    text: "D = (L × L) / (4 × h) + h"
                    font_name: "Roboto"
                    font_size: "13sp"
                    color: (0.81, 0.87, 0.92, 1)
                    halign: "center"
                    text_size: self.size
                    size_hint_y: None
                    height: dp(20)

                Label:
                    text: app.fa_text("وتر و عمق کمان را در فرمول قرار دهید")
                    font_name: "Persian"
                    font_size: "11sp"
                    color: (0.60, 0.73, 0.82, 1)
                    halign: "right"
                    text_size: self.size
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
