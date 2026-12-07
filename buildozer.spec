[app]
title = GlassClock
package.name = glassclock
package.domain = org.glassclock.app

source.dir = .
source.include_exts = py,png,jpg,kv,ttf,otf,json,mp3,ogg,wav
source.exclude_dirs = tests, bin, venv, .git, .github, .buildozer, keystore

version = 1.0.0

requirements = python3,kivy==2.3.1,pillow,openssl,certifi,pyjnius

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

# icon.filename = %(source.dir)s/icon.png

[buildozer]
log_level = 2
warn_on_root = 1
