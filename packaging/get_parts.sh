#!/bin/sh
# Fetches what build.py needs into the folder given as $1, at the versions that were tested, and builds the emulator core.
# Needs git, make, curl, python3 with pip, gcc, mingw-w64, gcc-aarch64-linux-gnu and g++-aarch64-linux-gnu.
set -e; here=$(dirname "$(readlink -f "$0")"); mkdir -p "$1/dl" "$1/win" "$1/lin/x86_64" "$1/lin/aarch64"; cp -r "$here/licences" "$1/"; cd "$1"
if [ ! -d gpgx ]; then git init -q gpgx; git -C gpgx fetch -q --depth 1 https://github.com/libretro/Genesis-Plus-GX 5d0164bc3f6795c84bc1f0035554743d14604acc; git -C gpgx checkout -q FETCH_HEAD; fi
core() { out=$1; shift; find gpgx -name '*.o' -delete; make -s -C gpgx -f Makefile.libretro -j4 "$@" >core.log 2>&1 || { tail core.log; exit 1; }; mv gpgx/genesis_plus_gx_libretro.[ds]* "$out/"; }
core win platform=win CC=x86_64-w64-mingw32-gcc CXX=x86_64-w64-mingw32-g++
core lin/x86_64 platform=unix
core lin/aarch64 platform=unix CC=aarch64-linux-gnu-gcc CXX=aarch64-linux-gnu-g++
cd dl
curl -sSLf -o py.nupkg https://api.nuget.org/v3-flatcontainer/python/3.13.17/python.3.13.17.nupkg
T=20261215; for a in x86_64 aarch64; do curl -sSLfO "https://github.com/astral-sh/python-build-standalone/releases/download/$T/cpython-3.13.18%2B$T-$a-unknown-linux-gnu-install_only_stripped.tar.gz"; done
get() { d=$1; np=$2; shift 2; python3 -m pip download -q --no-deps --only-binary=:all: "$@" --python-version 313 --implementation cp --abi cp313 --abi abi3 --abi none -d $d pygame-ce==2.5.9 numpy==$np PyOpenGL==3.1.10 glfw==2.11.1 pyopenxr==1.1.6501; }
get win_amd64 2.1.3 --platform win_amd64
for a in x86_64 aarch64; do get manylinux2014_$a 2.6.0 --platform manylinux2014_$a --platform manylinux_2_28_$a --platform manylinux_2_27_$a --platform manylinux_2_17_$a; done
# then: python3 build.py <mod source> $1 <output folder>       (numpy 2.1.3 on Windows: the version the package was tested with)
