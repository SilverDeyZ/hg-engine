"""Read the user-supplied ROM's unchanged map matrix and land permissions.

Propose a controller path between overworld tile coordinates. This is only a
static route suggestion: ledges, slopes, NPCs, scripted events and dynamic
collision must be checked in actual gameplay. No writes to ROM or RAM.
"""
import argparse
import heapq
import struct
from functools import lru_cache
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC


class World:
    def __init__(self, path, matrix_id):
        rom=NintendoDSRom.fromFile(path)
        b=NARC(rom.getFileByName("a/0/4/1")).files[matrix_id]
        self.land=NARC(rom.getFileByName("a/0/6/5")).files
        w,h,headers,altitudes,nlen=b[:5]
        self.w=w; self.h=h; self.n=w*h
        off=5+nlen+2*self.n*headers+self.n*altitudes
        assert off+2*self.n==len(b), "Unexpected matrix format"
        self.models=struct.unpack_from(f"<{self.n}H",b,off)

    @lru_cache(maxsize=128)
    def permissions(self, model):
        if model>=len(self.land): return None
        b=self.land[model]
        size=struct.unpack_from("<I",b)[0]
        magic,extra=struct.unpack_from("<HH",b,16)
        if magic!=0x1234 or size!=2048 or 20+extra+size>len(b):
            return None
        return struct.unpack_from("<1024H",b,20+extra)

    def permission(self, x, z):
        if not (0<=x<32*self.w and 0<=z<32*self.h): return 0x8000
        p=self.permissions(self.models[(z//32)*self.w + x//32])
        return p[(z%32)*32+x%32] if p is not None else 0x8000

    def find(self, start, goal, avoid):
        steps=((1,0,"RIGHT"),(-1,0,"LEFT"),(0,1,"DOWN"),(0,-1,"UP"))
        queue=[(0,0,start)]
        cost={start:0}; prev={}
        while queue:
            _,score,p=heapq.heappop(queue)
            if score!=cost[p]: continue
            if p==goal: break
            for dx,dz,d in steps:
                q=p[0]+dx,p[1]+dz
                if q in avoid: continue
                t=self.permission(*q)
                if t&0x8000: continue
                price=score+(8 if t&0xff in (2,16,17) else 1)
                if price>=cost.get(q,float("inf")): continue
                cost[q]=price;prev[q]=(p,d)
                h=abs(q[0]-goal[0])+abs(q[1]-goal[1])
                heapq.heappush(queue,(price+h,price,q))
        if goal not in cost: raise ValueError("Static path unavailable")
        path=[];p=goal
        while p!=start:
            old,d=prev[p];path.append(d);p=old
        path.reverse()
        runs=[]
        for d in path:
            if runs and runs[-1][0]==d: runs[-1][1]+=1
            else: runs.append([d,1])
        return runs


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom")
    p.add_argument("x",type=int);p.add_argument("z",type=int)
    p.add_argument("goal_x",type=int);p.add_argument("goal_z",type=int)
    p.add_argument("--matrix",type=int,default=0)
    p.add_argument("--avoid",action="append",default=[],help="Exclude x,z tile (NPC etc.)")
    a=p.parse_args();world=World(a.rom,a.matrix)
    print(world.find((a.x,a.z),(a.goal_x,a.goal_z),{tuple(map(int,s.split(","))) for s in a.avoid}))
