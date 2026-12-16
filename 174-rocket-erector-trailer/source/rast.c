// tiny z-buffer rasterizer: reads tri file (float x y z per vertex screen-space + r g b per tri), writes PPM
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]);FILE*f=fopen(v[3],"rb");FILE*o=fopen(v[4],"wb");
int n;fread(&n,4,1,f);float*t=malloc(sizeof(float)*12*n);fread(t,4,12*(size_t)n,f);
float*zb=malloc(4*W*H);unsigned char*im=malloc(3*W*H);for(int i=0;i<W*H;i++){zb[i]=1e30f;im[3*i]=255;im[3*i+1]=255;im[3*i+2]=255;}
for(int k=0;k<n;k++){float*p=t+12*k;float x0=p[0],y0=p[1],z0=p[2],x1=p[3],y1=p[4],z1=p[5],x2=p[6],y2=p[7],z2=p[8];
 int mnx=(int)floorf(fminf(x0,fminf(x1,x2))),mxx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2)));
 int mny=(int)floorf(fminf(y0,fminf(y1,y2))),mxy=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
 if(mnx<0)mnx=0;if(mny<0)mny=0;if(mxx>=W)mxx=W-1;if(mxy>=H)mxy=H-1;
 float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9f)continue;
 for(int y=mny;y<=mxy;y++)for(int x=mnx;x<=mxx;x++){float px=x+.5f,py=y+.5f;
  float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))/d,w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))/d,w2=1-w0-w1;
  if(w0<0||w1<0||w2<0)continue;float z=w0*z0+w1*z1+w2*z2;int i=y*W+x;
  if(z<zb[i]){zb[i]=z;im[3*i]=(unsigned char)p[9];im[3*i+1]=(unsigned char)p[10];im[3*i+2]=(unsigned char)p[11];}}}
// simple edge darkening (depth discontinuity outline)
unsigned char*out=malloc(3*W*H);for(int i=0;i<3*W*H;i++)out[i]=im[i];
for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;float z=zb[i];float m=0;int nb[4]={i-1,i+1,i-W,i+W};
 for(int q=0;q<4;q++){float zz=zb[nb[q]];float dd=(z>1e29f&&zz>1e29f)?0:fabsf(fminf(zz,1e6f)-fminf(z,1e6f));if(dd>m)m=dd;}
 if(m>2.5f){out[3*i]=out[3*i]*0.35;out[3*i+1]=out[3*i+1]*0.35;out[3*i+2]=out[3*i+2]*0.35;}}
fprintf(o,"P6 %d %d 255\n",W,H);fwrite(out,1,3*W*H,o);fclose(o);return 0;}
