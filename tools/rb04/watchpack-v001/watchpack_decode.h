#ifndef RB04_WATCHPACK_DECODE_H
#define RB04_WATCHPACK_DECODE_H
#include <stddef.h>
#include <stdint.h>
/* Independent cropped RGBA frame decoder. Input/output must not overlap.
 * Caller verifies pack SHA, per-frame CRC, index and seek bounds before calling.
 * Output capacity must cover exactly pixels*4 bytes; return 0 on success.
 * No dynamic allocation, no rendering, no gameplay side effects. */
enum rb04_codec { RB04_EMPTY=0, RB04_RAW=1, RB04_ZRLE16=2 };
int rb04_decode(enum rb04_codec codec,const uint8_t *in,size_t len,uint8_t *out,size_t capacity,size_t pixels);
#endif
