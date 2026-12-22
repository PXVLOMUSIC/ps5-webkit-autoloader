/* tiny_autoload: payload delivered by the PS5 14.00 WebKit chain after elfldr
 * is up. It feeds /data/ps5_autoloader/autoload.txt entries back into elfldr on
 * 127.0.0.1:9021, so the offline autoloader needs no PC and no HTTP server.
 *
 * autoload.txt: one file name per line, relative to /data/ps5_autoloader;
 * "!<ms>" sleeps, blank lines and '#' comments are ignored. */
#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define CFG_DIR "/data/ps5_autoloader"
#define CFG CFG_DIR "/autoload.txt"

static int send_file(const char *path) {
  const int fd = open(path, O_RDONLY);
  if (fd < 0) {
    printf("tiny: cannot open %s\n", path);
    return -1;
  }
  const int s = socket(AF_INET, SOCK_STREAM, 0);
  if (s < 0) {
    close(fd);
    return -1;
  }
  struct sockaddr_in a;
  memset(&a, 0, sizeof(a));
  a.sin_family = AF_INET;
  a.sin_port = htons(9021);
  a.sin_addr.s_addr = htonl(0x7f000001);
  int tries;
  for (tries = 0; tries < 50; tries++) {
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) == 0)
      break;
    usleep(200000);
  }
  if (tries == 50) {
    printf("tiny: 9021 not reachable\n");
    close(s);
    close(fd);
    return -1;
  }
  char buf[65536];
  ssize_t n;
  long total = 0;
  while ((n = read(fd, buf, sizeof(buf))) > 0) {
    ssize_t off = 0;
    while (off < n) {
      const ssize_t w = send(s, buf + off, (size_t)(n - off), 0);
      if (w <= 0) {
        close(s);
        close(fd);
        return -1;
      }
      off += w;
    }
    total += n;
  }
  close(s);
  close(fd);
  printf("tiny: sent %s (%ld bytes)\n", path, total);
  return 0;
}

int main(void) {
  printf("tiny_autoload: start\n");
  FILE *f = fopen(CFG, "r");
  if (!f) {
    printf("tiny: no %s\n", CFG);
    return 0;
  }
  char line[512];
  while (fgets(line, sizeof(line), f)) {
    char *p = line;
    while (*p == ' ' || *p == '\t')
      p++;
    char *e = p + strlen(p);
    while (e > p && (e[-1] == '\n' || e[-1] == '\r' || e[-1] == ' '))
      *--e = 0;
    if (!*p || *p == '#')
      continue;
    if (*p == '!') {
      const int ms = atoi(p + 1);
      if (ms > 0)
        usleep((useconds_t)ms * 1000);
      continue;
    }
    char path[512];
    snprintf(path, sizeof(path), CFG_DIR "/%s", p);
    send_file(path);
  }
  fclose(f);
  printf("tiny_autoload: done\n");
  return 0;
}
