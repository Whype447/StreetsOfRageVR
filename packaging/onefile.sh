# Unpacks the game into a lasting folder the first time (and after an update), then starts it from there.
# Your saves and your game file in that folder are never touched. $0 is the downloaded file.
base=${XDG_DATA_HOME:-$HOME/.local/share}
top=$base/streets-of-rage-vr
say() {
    echo "$1" >&2
    if command -v kdialog >/dev/null 2>&1; then kdialog --title "Streets of Rage VR" --error "$1"
    elif command -v zenity >/dev/null 2>&1; then zenity --error --no-markup --title="Streets of Rage VR" --text="$1"; fi
}
mkdir -p "$top" || { say "The folder $top could not be made."; exit 1; }
exec 9>"$top/.lock"
if command -v flock >/dev/null 2>&1; then flock -n 9 || exit 0; fi      # a second double-click while it is starting
if [ "$(cat "$top/app/packed" 2>/dev/null)" != "@ID@" ]; then
    command -v kdialog >/dev/null 2>&1 && kdialog --title "Streets of Rage VR" --passivepopup "Getting ready. This is only needed once." 8 >/dev/null 2>&1 9>&- &
    rm -rf "$top/new"; mkdir -p "$top/new"
    if tail -c +@FROM@ "$0" | tar -xzf - -C "$top/new" --strip-components=1 && [ "$(cat "$top/new/app/packed" 2>/dev/null)" = "@ID@" ]; then
        rm -rf "$top/app"; mv "$top/new/app" "$top/app" && for f in "$top"/new/*; do mv -f "$f" "$top/"; done
        rm -rf "$top/new"
    else
        rm -rf "$top/new"; say "The game could not be unpacked. Is the download complete, and is there 300 MB of free space?"; exit 1
    fi
fi
SOR_ONE_FILE=$0; export SOR_ONE_FILE
exec "$top/streets-of-rage-vr.sh" "$@"
