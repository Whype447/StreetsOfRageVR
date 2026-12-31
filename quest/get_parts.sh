#!/bin/sh
# Fetches what build.py needs into the folder $1: the Android toolkit, Python for Android, numpy, the headset library, and the
# emulator core (built here from source). Versions are the ones that were tested. The download site for Python limits how
# often you may ask; if it answers 429, wait a minute and run this again.
set -e; mkdir -p "$1/dl" "$1/sdk" "$1/core"; cd "$1"
SHA=7c17940875ad4ab0c5fd1d194a68c473ec6724051967b17bbaf26e789620a50a       # Android SDK 33 + NDK 27.2, as Microsoft publishes them for .NET
if [ ! -d sdk/usr ]; then curl -sSLf -o sdk.tgz https://mcr.microsoft.com/v2/dotnet-buildtools/prereqs/blobs/sha256:$SHA; echo "$SHA  sdk.tgz" | sha256sum -c; tar xzf sdk.tgz -C sdk; rm sdk.tgz; fi
B=https://repo1.maven.org/maven2/com/chaquo/python/target/3.13.16-0/target-3.13.16-0
for f in stdlib arm64-v8a x86_64; do [ -f dl/python-$f.zip ] || { curl -sSLf -o dl/part $B-$f.zip; mv dl/part dl/python-$f.zip; sleep 20; }; done
[ -f dl/loader.aar ] || curl -sSLf -o dl/loader.aar https://repo1.maven.org/maven2/org/khronos/openxr/openxr_loader_for_android/1.1.49/openxr_loader_for_android-1.1.49.aar
for a in arm64_v8a x86_64; do python3 -m pip download -q --no-deps --only-binary=:all: --platform android_24_$a --python-version 313 --abi cp313 -d dl numpy==2.6.0; done
python3 -m pip download -q --no-deps -d dl pyopenxr==1.1.6501
[ -d core/core ] || curl -sSLf https://codeload.github.com/libretro/Genesis-Plus-GX/tar.gz/5d0164bc3f6795c84bc1f0035554743d14604acc | tar xz -C core --strip-components=1
sdk/usr/local/android-sdk/ndk/27.2.12479018/ndk-build -C core/libretro/jni NDK_PROJECT_PATH="$PWD/corebuild" APP_BUILD_SCRIPT="$PWD/core/libretro/jni/Android.mk" APP_ABI="arm64-v8a x86_64" APP_PLATFORM=android-29 APP_OPTIM=release APP_SUPPORT_FLEXIBLE_PAGE_SIZES=true -j4 > corebuild.log
