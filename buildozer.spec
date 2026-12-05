[app]

title = StandBy Clock
package.name = standbyclock
package.domain = org.example.standbyclock

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json
source.include_dirs = fonts

version = 1.0.0

requirements = python3,kivy,pillow,certifi,android,pyjnius

orientation = all
fullscreen = 1

android.permissions = INTERNET,SET_ALARM,WAKE_LOCK

# Целевая версия SDK и NDK/API
android.api = 34
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

# Сборка для современных Android-устройств (arm64-v8a) и части старых (armeabi-v7a)
android.archs = arm64-v8a,armeabi-v7a

# Позволяем отображать контент в зоне выреза камеры (notch/cutout)
android.manifest.intent_filters =

[buildozer]

log_level = 2
warn_on_root = 1
