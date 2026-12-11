[app]
title = GlassClock
package.name = glassclock
package.domain = org.glassclock.app

source.dir = .
source.include_exts = py,png,jpg,kv,ttf,otf,TTF,OTF,json,mp3,ogg,wav,m4a,aac,flac,opus,MP3,OGG,WAV,M4A
source.exclude_dirs = tests, bin, venv, .git, .github, .buildozer, keystore, fonts2

version = 1.0.0

requirements = python3,kivy==2.3.1,pillow,openssl,certifi,pyjnius

icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #000000
icon.adaptive_foreground.filename = %(source.dir)s/icon_fg.png
icon.adaptive_background.filename = %(source.dir)s/icon_bg.png

orientation = all
fullscreen = 1

android.permissions = INTERNET,WAKE_LOCK,VIBRATE,com.android.alarm.permission.SET_ALARM
android.wakelock = True

p4a.branch = develop
android.api = 35
android.minapi = 24
android.ndk = 28c
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1