"""Check the free-space construction on a finite index window, independently of disk code."""
from check import bases
from math import atan2,gcd,hypot,degrees
import csv
def split(A,B):
 d=gcd(A,B)
 if d>1:return A//d,B//d
 j=pow(A,-1,B)
 return (A*j-1)//B,j
def value(A,B,i,j,h,q):
 y=i*h+j*q;v=(A-i)*h+(B-j)*q
 return degrees(abs(atan2(y,j)-atan2(v,B-j))),hypot(j,y)+hypot(B-j,v)
if __name__=='__main__':
 with open('free.csv','w') as f:
  w=csv.writer(f);w.writerow('grid A B i j paper_angle min_angle min_length'.split())
  for key,(h,q) in bases.items():
   examples=improve=0
   for B in range(2,33):
    for A in range(-32,33):
     i,j=split(A,B)
     angle,length=value(A,B,i,j,h,q)
     old=value(A,B,(A>0)-(A<0),1,h,q)[0]
     # At fixed j the only contenders bracket Aj/B.
     for u in range(1,B):
      for t in {A*u//B,-(-A*u//B)}:
       ang,l=value(A,B,t,u,h,q)
       assert ang>=angle-1e-9 and l>=length-1e-9
     assert angle<=degrees(atan2(h,1+q*(h+q)))+1e-9
     w.writerow([key,A,B,i,j,old,angle,length]);examples+=1;improve+=old>angle+1e-8
   print(key,examples,improve)
