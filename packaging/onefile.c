/* Linux and Steam Frame: the single file that people double-click. The packed game follows this program in the same file.
   A real program rather than a script, because KDE (the Steam Frame's desktop) offers to run a downloaded program,
   while it only opens a downloaded script as text. The work is done by onefile.sh, which is built in here. */
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
static const char script[] = {
#include "onefile.h"
, 0 };
int main(int n, char **args)
{
    static char self[PATH_MAX]; ssize_t got = readlink("/proc/self/exe", self, sizeof self - 1);
    char **run = calloc(n + 5, sizeof *run);
    if (got <= 0 || !run) { fputs("Streets of Rage VR: could not find its own file\n", stderr); return 1; }
    run[0] = "sh"; run[1] = "-c"; run[2] = (char *)script; run[3] = self;
    for (int i = 1; i < n; i++) run[i + 3] = args[i];
    execv("/bin/sh", run); perror("/bin/sh"); return 1;
}
