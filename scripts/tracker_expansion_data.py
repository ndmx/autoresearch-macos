"""Frozen random legal stories; reference events never enter extractor prompts."""
import json,random,sys
from pathlib import Path
from model_tools import ROOT,World,Event
sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def build_story(seed,length,npeople,nobjects,fresh=False):
    rng=random.Random(seed)
    people=(['Bela','Belan','Cato','Caton','Dara','Daran'] if fresh else ['Tavi','Tavia','Rumi','Rumia','Soren','Sorena'])[:npeople]
    objects=(['amber bead','violet bead','white sock','black sock','round tin','square tin','oak comb','iron comb'] if fresh else ['copper coin','silver coin','green scarf','blue scarf','small box','large box','wooden spoon','metal spoon'])[:nobjects]
    rooms=['front den','rear den','pantry','terrace','studio'] if fresh else ['north alcove','south alcove','attic','cellar','porch']
    w=World(tuple(people),tuple(rooms),tuple(objects));events=[];sentences=[]
    def apply(e):
        sentences.append(w.apply(Event(**e)));events.append(e)
    for p in people:apply(dict(action='move',subject=p,target=rng.choice(rooms)))
    for o in objects[:(-1 if fresh else len(objects))]:apply(dict(action='place',subject=o,target=rng.choice(rooms)))
    while len(events)<length:
        options=[]
        for p in people:
            options.extend(dict(action='move',subject=p,target=r) for r in rooms if r!=w.location(p))
            for o in objects:
                if w.holders.get(o)==p:options.extend([dict(action='drop',subject=p,target=o)]*8)
                elif o not in w.holders and w.location(p)==w.location(o):options.extend([dict(action='pick_up',subject=p,target=o)]*8)
        apply(rng.choice(options))
    return dict(id=f'{seed}-{length}',task=dict(people=people,rooms=rooms,objects=objects,sentences=sentences),events=events,expected=w.snapshot())

def build():
    p=ROOT/'data/tracker-expansion-v1';p.mkdir(exist_ok=False)
    scale=[build_story(2200+i*2+j,n,k,o) for i,(n,k,o) in enumerate([(20,3,4),(50,4,6),(100,6,8)]) for j in range(2)]
    acceptance=[build_story(2300+i,20,3,4,True) for i in range(4)]
    for name,rows in [('scale',scale),('acceptance',acceptance)]:atomic_json(p/(name+'.json'),rows)
    atomic_json(p/'manifest.json',dict(protocol_sha256=file_digest(ROOT/'docs/TRACKER_EXPANSION_PROTOCOL.md'),files={x.name:file_digest(x) for x in p.glob('*.json')},seeds=[42,43],training_allowed=False))
if __name__=='__main__':build()
