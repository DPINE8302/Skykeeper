"""Draw the proposed S2 calibration section with a measured ray solution."""
from pathlib import Path
import math
import matplotlib as mpl;mpl.use('Agg')
import matplotlib.pyplot as p
import numpy as n
D=Path(__file__).resolve().parents[1]
def pt(a):return n.array([math.cos(math.radians(a)),math.sin(math.radians(a))])
P=n.array([0.,3.42]);N=pt(26);U=pt(116);C=P+.99*N
T=C+7*pt(10);H=C+4.8*pt(42)
L='#164455';B='#205f78';G='#c87921';PPR='#fbf8ef'
f,ax=p.subplots(figsize=(12,6.5));f.patch.set_facecolor(PPR);ax.set_facecolor(PPR);ax.set_aspect('equal')
ax.set_xlim(-2.5,9.4);ax.set_ylim(-.25,7.65)
def seg(a,b,c,lab='',w=2,ls='-'):
 ax.plot([a[0],b[0]],[a[1],b[1]],color=c,lw=w,ls=ls,label=lab)
def arrow(a,b,col):ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color=col,linewidth=1.7,mutation_scale=16))
def text(q,t,h='left',s=10,c=L):ax.text(q[0],q[1],t,ha=h,va='center',color=c,fontsize=s)
seg((-1,0),(8.9,0),L,w=.8)
seg((0,0),P,L,w=4);seg(P,C,L,w=5)
for a in (5,26,42):
 r=n.linspace(-2.44,2.44,80);curv=P+(.99+.445*(r[:,None]/2.34)**2)*pt(a)+r[:,None]*pt(a+90)
 ax.plot(*curv.T,color=B if a==26 else '#9fb5bd',lw=4 if a==26 else 1,ls='-' if a==26 else '--')
seg(C,C+3*N,L,ls='--',w=1);arrow(H,C,G);arrow(C,T,B)
seg(T,T-[0,1.40],G,w=6)
ax.scatter(*P,color=L,s=45);ax.scatter(*C,color=B,s=42);ax.scatter(*T,color=G,s=70)
text((-.3,3.32),'X trunnion\n3.42 m','right');text(C+[-.10,.51],'C',s=12)
text((1.97,6.42),'IN  /  −42°',c=G);text((4.90,4.30),'REFLECTED  /  +10°',c=B)
text((3.63,5.41),'26° normal');text((7.75,5.59),'RECEIVER','center',10,G)
text((4.44,2.28),'P → C  0.990 m    /    C → receiver  7.000 m','center')
text((4.44,1.74),'Tilt study: +5° to +42° • dashed limits • proposed','center',9)
text((4.44,1.22),'Section in metres • +Y up • +Z right • +X into section','center',9)
text((4.44,.71),'Local puzzle fixture only. Not a world sightline test.','center',9)
ax.axis('off');f.suptitle('SUNSPIRE    /    S2      •      LOWER MIRROR   +   PRISM     /     CALIBRATION',fontsize=13,color=L,y=.945)
f.subplots_adjust(left=.02,right=.98,bottom=.03,top=.93)
f.savefig(D/'qa'/'rays.png',dpi=132)
