#include "watchpack_decode.h"
#include <string.h>
int rb04_decode(enum rb04_codec codec,const uint8_t *in,size_t len,uint8_t *out,size_t capacity,size_t pixels){
    /* Reject overflow and insufficient buffers before touching output. */
    if(pixels>SIZE_MAX/4u || pixels*4u>capacity || (pixels && !out) || (len && !in)) return -1;
    const size_t expected=pixels*4u;
    if(codec==RB04_EMPTY) return (len==0 && pixels==0)?0:-1;
    if(codec==RB04_RAW){if(len!=expected || !pixels) return -1;memcpy(out,in,len);return 0;}
    if(codec!=RB04_ZRLE16 || !pixels) return -1;
    size_t p=0,o=0;
    /* Validate complete stream first, so malformed input cannot partially update the output. */
    for(int pass=0;pass<2;pass++){
        p=0;o=0;
        while(p<len){
            if(len-p<2u) return -1;
            const uint16_t token=(uint16_t)in[p]|((uint16_t)in[p+1]<<8);p+=2u;
            const size_t count=(size_t)(token&0x7fffu)*4u;
            if(!count || count>expected-o) return -1;
            if(token&0x8000u){if(pass)memset(out+o,0,count);}
            else {if(count>len-p)return -1;if(pass)memcpy(out+o,in+p,count);p+=count;}
            o+=count;
        }
        if(o!=expected) return -1;
    }
    return 0;
}
