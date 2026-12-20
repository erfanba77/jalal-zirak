[app]
title = Bazelan Circle Calculator
package.name = bazelancircle
package.domain = com.bazelan
source.dir = .
source.include_exts = py,kv,ttf,png,jpg
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/tamtam.png
version = 1.0.2
requirements = python3,kivy,arabic-reshaper==3.0.0,python-bidi==0.4.2
p4a.branch = release-2024.01.21
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 0
