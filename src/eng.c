typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef short s16; typedef int s32;
typedef struct{s16 x,y,w,h;}R;
extern int LoadImage(R*,void*),ClearImage(R*,int,int,int),DrawSync(int),Find(int,int),Overlays(void);
extern s32 FRAME,BUFI; extern u8 BLOB[],PAIR[],GW[]; extern u16 GB[],KEYS[]; extern u8*SPR;
#define GH 14
#define LH (h<30?14:15)
#define NONE ((u8*)1)
static u8*mov; static u8*shown[2][2]={{NONE,NONE},{NONE,NONE}}; static u8 row[960] __attribute__((aligned(4))); static u8 txt[220]; static R rc;
int find(int list,int id){ int i,r=Find(list,id); mov=0; for(i=0;i<4;i++)shown[i>>1][i&1]=NONE;
  if(r){ u32 q=*(u32*)(r+24)&0xffffff; int k=(q^q>>10^*(u32*)(r+16)*HMUL)&0xffff; for(i=0;KEYS[i];i+=2)if(KEYS[i]==k)mov=BLOB+KEYS[i+1]; } return r; }
static int put(int n,int c){ if(c>=128){ c=(c-128)*2; n=put(n,PAIR[c]); return put(n,PAIR[c+1]); } if(n<218)txt[n++]=c; return n; }
static u8*cue(void){ u8*p; int t=FRAME; if(!mov)return 0; p=mov;
  for(;;){ int s=p[0]|p[1]<<8; if(t<s||s==0xffff)return 0; if(t<s+p[2]*2)return p; p+=3; while(*p++); } }
static void band(int y,int h,u8*c){ int i,n=0,L=1,st[2],en[2],x0[2],yy,l,top; volatile u32*z;
  rc.x=0; rc.w=480; rc.y=y; rc.h=h; ClearImage(&rc,0,0,0); DrawSync(0); if(!c)return;
  c+=3; while((i=*c++))n=put(n,i); st[0]=0; en[0]=n;
  for(i=0;i<n;i++)if(txt[i]==10){ en[0]=i; st[1]=i+1; en[1]=n; L=2; break; }
  for(l=0;l<L;l++){ int w=0; for(i=st[l];i<en[l];i++)w+=GW[txt[i]-32]; x0[l]=(320-w)>>1; if(x0[l]<0)x0[l]=0; }
  rc.h=1; top=(h-L*LH)>>1;
  for(l=0;l<L;l++)for(yy=0;yy<GH;yy++){ int x=x0[l]; z=(volatile u32*)row; for(i=0;i<240;i++)z[i]=0;
    for(i=st[l];i<en[l];i++){ int g=txt[i]-32,X=x*3; u32 b=GB[g*GH+yy]; x+=GW[g];
      for(;b&0xffff;b<<=1,X+=3)if((b&0x8000)&&X<958){ row[X]=0xf0; row[X+1]=0xf0; row[X+2]=0xf0; } }
    rc.y=y+top+l*LH+yy; LoadImage(&rc,row); DrawSync(0); } }
static void slot(int b,int k,int y,int h,u8*c){ if(shown[b][k]!=c){ shown[b][k]=c; band(y+(b?240:0),h,c); } }
/* runs just before the overlays (choice buttons, arrows) are drawn into the buffer that is about to be shown */
int overlays(void){ int b=BUFI?1:0,p=0; u8*c=cue(),*s;
  for(s=SPR;s;s=*(u8**)s)if(s[0x2d]){ int y=*(s16*)(s+0x1e),h=*(s16*)(s+0xe); if(y+h>BOTY&&y<BOTY+BOTH)p=1; }
  slot(b,0,BOTY,BOTH,p?0:c); slot(b,1,TOPY,TOPH,p?c:0);   /* buttons use the lower bar: the line moves to the upper one */
  return Overlays(); }
