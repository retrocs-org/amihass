#ifndef AH_DASHBOARD_SOURCE_H
#define AH_DASHBOARD_SOURCE_H
#include <string.h>
#include <stdio.h>
/* SHA-256, truncated to 192 bits: portable source identity, never a URL/token.
 * ULONG arithmetic is explicitly limited to 32 bits on both host and m68k. */
#define AH_SOURCE_MASK 0xffffffffUL
static unsigned long ah_source_rotr(unsigned long x,unsigned int n){return ((x>>n)|(x<<(32-n)))&AH_SOURCE_MASK;}
static void ah_source_block(unsigned long h[8],const unsigned char b[64])
{static const unsigned long k[64]={0x428a2f98UL,0x71374491UL,0xb5c0fbcfUL,0xe9b5dba5UL,0x3956c25bUL,0x59f111f1UL,0x923f82a4UL,0xab1c5ed5UL,0xd807aa98UL,0x12835b01UL,0x243185beUL,0x550c7dc3UL,0x72be5d74UL,0x80deb1feUL,0x9bdc06a7UL,0xc19bf174UL,0xe49b69c1UL,0xefbe4786UL,0x0fc19dc6UL,0x240ca1ccUL,0x2de92c6fUL,0x4a7484aaUL,0x5cb0a9dcUL,0x76f988daUL,0x983e5152UL,0xa831c66dUL,0xb00327c8UL,0xbf597fc7UL,0xc6e00bf3UL,0xd5a79147UL,0x06ca6351UL,0x14292967UL,0x27b70a85UL,0x2e1b2138UL,0x4d2c6dfcUL,0x53380d13UL,0x650a7354UL,0x766a0abbUL,0x81c2c92eUL,0x92722c85UL,0xa2bfe8a1UL,0xa81a664bUL,0xc24b8b70UL,0xc76c51a3UL,0xd192e819UL,0xd6990624UL,0xf40e3585UL,0x106aa070UL,0x19a4c116UL,0x1e376c08UL,0x2748774cUL,0x34b0bcb5UL,0x391c0cb3UL,0x4ed8aa4aUL,0x5b9cca4fUL,0x682e6ff3UL,0x748f82eeUL,0x78a5636fUL,0x84c87814UL,0x8cc70208UL,0x90befffaUL,0xa4506cebUL,0xbef9a3f7UL,0xc67178f2UL};unsigned long w[64],a,c,d,e,f,g,j,z,t1,t2;unsigned int i;
 for(i=0;i<16;++i)w[i]=((unsigned long)b[i*4]<<24)|((unsigned long)b[i*4+1]<<16)|((unsigned long)b[i*4+2]<<8)|b[i*4+3];
 for(i=16;i<64;++i)w[i]=(w[i-16]+(ah_source_rotr(w[i-15],7)^ah_source_rotr(w[i-15],18)^(w[i-15]>>3))+w[i-7]+(ah_source_rotr(w[i-2],17)^ah_source_rotr(w[i-2],19)^(w[i-2]>>10)))&AH_SOURCE_MASK;
 a=h[0];c=h[1];d=h[2];e=h[3];f=h[4];g=h[5];j=h[6];z=h[7];
 for(i=0;i<64;++i){t1=(z+(ah_source_rotr(f,6)^ah_source_rotr(f,11)^ah_source_rotr(f,25))+((f&g)^((~f)&j))+k[i]+w[i])&AH_SOURCE_MASK;t2=((ah_source_rotr(a,2)^ah_source_rotr(a,13)^ah_source_rotr(a,22))+((a&c)^(a&d)^(c&d)))&AH_SOURCE_MASK;z=j;j=g;g=f;f=(e+t1)&AH_SOURCE_MASK;e=d;d=c;c=a;a=(t1+t2)&AH_SOURCE_MASK;}
 h[0]=(h[0]+a)&AH_SOURCE_MASK;h[1]=(h[1]+c)&AH_SOURCE_MASK;h[2]=(h[2]+d)&AH_SOURCE_MASK;h[3]=(h[3]+e)&AH_SOURCE_MASK;h[4]=(h[4]+f)&AH_SOURCE_MASK;h[5]=(h[5]+g)&AH_SOURCE_MASK;h[6]=(h[6]+j)&AH_SOURCE_MASK;h[7]=(h[7]+z)&AH_SOURCE_MASK;}
static int ah_source_key_valid(const char *key)
{unsigned int i;if(!key[0]||!strcmp(key,"sample"))return 1;if(strlen(key)!=50||strncmp(key,"h:",2))return 0;for(i=2;i<50;++i)if(!strchr("0123456789abcdef",key[i]))return 0;return 1;}
static void ah_source_key(const char *source,char out[64])
{unsigned long h[8]={0x6a09e667UL,0xbb67ae85UL,0x3c6ef372UL,0xa54ff53aUL,0x510e527fUL,0x9b05688cUL,0x1f83d9abUL,0x5be0cd19UL};unsigned char block[64];unsigned int used=0,i;unsigned long bits=0;size_t n;if(!source||!*source){out[0]=0;return;}if(!strcmp(source,"sample://amihass")||!strcmp(source,"sample")){strcpy(out,"sample");return;}if(!strncmp(source,"h:",2)&&ah_source_key_valid(source)){strcpy(out,source);return;}
 n=strlen(source);while(n&&source[n-1]=='/')--n;for(i=0;i<n;++i){block[used++]=(unsigned char)source[i];bits+=8;if(used==64){ah_source_block(h,block);used=0;}}block[used++]=128;if(used>56){while(used<64)block[used++]=0;ah_source_block(h,block);used=0;}while(used<60)block[used++]=0;block[60]=(unsigned char)(bits>>24);block[61]=(unsigned char)(bits>>16);block[62]=(unsigned char)(bits>>8);block[63]=(unsigned char)bits;ah_source_block(h,block);strcpy(out,"h:");for(i=0;i<6;++i)sprintf(out+2+i*8,"%08lx",h[i]);}
static int ah_source_matches(const char *binding,const char *source)
{char key[64];ah_source_key(source,key);return binding[0]&&key[0]&&!strcmp(binding,key);}
#endif
