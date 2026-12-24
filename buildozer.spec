
[app]

title = Vocabulary Pro
package.name = vocabularypro
package.domain = org.dostonbek

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,atlas,ttf,db

version = 1.0.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.ndk = 27c
android.build_tools_version = 35.0.0
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
