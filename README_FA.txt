# Bazelan Circle Calculator

نسخه اندرویدی محاسبه قطر دایره از روی طول وتر و عمق کمان.

رابط فارسی راست‌چین است و ورودی اعداد فارسی و عربی را می‌پذیرد. هنگام شروع، تصویر `tamtam.png` به‌مدت ۳ ثانیه نمایش داده می‌شود.

## اجرا روی کامپیوتر
Python 3 را نصب کنید و سپس:
```bash
pip install -r requirements.txt
python main.py
```

## ساخت APK اندروید
ساخت APK با Buildozer معمولاً روی Linux یا WSL انجام می‌شود:
```bash
pip install buildozer
buildozer android debug
```
فایل APK در پوشه `bin` ساخته می‌شود.
عکس پس‌زمینه و آیکن برنامه از فایل‌های `background.jpg` و `icon.png` خوانده می‌شوند.

ورودی‌ها بر حسب میلی‌متر هستند. فرمول:
D = (L² / (4h)) + h

- L: طول وتر
- h: عمق کمان
- D: قطر دایره
