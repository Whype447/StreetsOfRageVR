/* Streets of Rage VR.exe: starts the mod with the Python that comes in the app folder. No console, nothing to install. */
#include <windows.h>
#include <wchar.h>
#ifndef EXTRA
#define EXTRA L""
#endif
static int fail(const wchar_t *t) { MessageBoxW(NULL, t, L"Streets of Rage VR", MB_OK | MB_ICONINFORMATION); return 1; }
int WINAPI wWinMain(HINSTANCE i, HINSTANCE p, PWSTR args, int show)
{
    static wchar_t top[32768], exe[32768], cmd[65536];
    DWORD n = GetModuleFileNameW(NULL, top, 32768);
    if (!n || n >= 32700) return fail(L"This folder's path is too long. Move it somewhere shorter, such as Documents.");
    *wcsrchr(top, L'\\') = 0;
    _snwprintf(exe, 32767, L"%ls\\app\\python\\pythonw.exe", top);
    if (GetFileAttributesW(exe) == INVALID_FILE_ATTRIBUTES)
        return fail(L"The rest of the mod is missing.\n\nIf you opened this from inside the .zip file: close it, right-click the .zip, choose \"Extract All...\", and start Streets of Rage VR from the extracted folder.");
    if (_snwprintf(cmd, 65535, L"\"%ls\" -I -X utf8 \"%ls\\app\\start.py\"%ls %ls", exe, top, EXTRA, args ? args : L"") < 0) return fail(L"That file's path is too long.");
    STARTUPINFOW s = { sizeof s }; PROCESS_INFORMATION r;
    if (!CreateProcessW(exe, cmd, NULL, NULL, FALSE, 0, NULL, top, &s, &r))
        return fail(L"Windows did not let the mod start. Your antivirus may have blocked a file in the app folder.");
    AllowSetForegroundWindow(r.dwProcessId);
    CloseHandle(r.hThread); CloseHandle(r.hProcess);
    return 0;
}
