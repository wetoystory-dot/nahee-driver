/* Runs Resources/install.sh: a signed app needs a real executable, not a script. See mac_installer.py. */
#include <libgen.h>
#include <limits.h>
#include <mach-o/dyld.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
  char exe[PATH_MAX], script[PATH_MAX + 32];
  uint32_t size = sizeof exe;
  if (_NSGetExecutablePath(exe, &size)) return 1;
  snprintf(script, sizeof script, "%s/../Resources/install.sh", dirname(exe));
  execl("/bin/sh", "sh", script, (char *)NULL);
  return 1;
}
