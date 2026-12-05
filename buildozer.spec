[app]
title = GlassClock
package.name = glassclock
package.domain = org.glassclock.app

source.dir = .
source.include_exts = py,png,jpg,kv,ttf,otf,json

version = 1.0.0

requirements = python3,kivy==2.3.0,pillow,openssl,certifi,pyjnius

orientation = all
fullscreen = 1

android.permissions = INTERNET,WAKE_LOCK,com.android.alarm.permission.SET_ALARM
android.wakelock = True

android.api = 35
android.minapi = 24
android.ndk = 27c
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

# Если положите иконку icon.png (512x512) рядом с main.py, уберите # ниже:
# icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1
