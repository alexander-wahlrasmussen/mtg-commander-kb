"""Swap tuner for Sauron lists, on dla_ring_lab / dla_resilience_lab.

Each swap replaces cards IN PLACE and every game reuses the same seed, so two lists see the same shuffle
except for the swapped cards. That pairing makes small differences readable (standard error printed).
Scored in three settings: normal (normal blockers), countered (first Sauron countered), mixed (the MIXED pod
of dla_resilience_lab). Numbers are the change in mean table-kill turn; negative = faster.

    PYTHONUTF8=1 python scripts/dla_tune_lab.py decks/considering/<list>.txt --swap "Out A;Out B>In A;In B" ...
    ... --blank        what each nonland card is worth (turns lost when it becomes a blank)
"""
import argparse,random,sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import dla_ring_lab as L, deck_sim as ds, speed_lab_core as slc
from dla_resilience_lab import R
BASE=dict(block=.4,wipe=0,spells=6,draws=4,sac=3,counter=False)
SCEN=dict(normal={},countered=dict(counter=True),mixed=dict(counterp=.25,spot=.25,kill=.1,wipep=.5,hold=2))
BLANK="Arcane Denial"
def swap(lib,outs,ins,ix):
    lib=list(lib)
    for o,i in zip(outs,ins,strict=True):
        j=next((k for k,(n,_) in enumerate(lib) if n==o),None)
        if j is None: raise SystemExit(f"not in list: {o}")
        lib[j]=(i,ix[i.lower()])
    return lib
def job(a):
    label,lib,pw,n,seed,base=a; out={}
    for sc,c in SCEN.items():
        cfg=dict(base,**c); d=[]; t=[]
        for g in range(n):
            rng=random.Random(seed*1000003+g)
            if 'counterp' in cfg: cfg['counter']=rng.random()<cfg['counterp']
            G=R(lib,rng,pw,cfg)
            for T in range(1,L.TURNS+1):
                G.turn(T)
                if G.table: break
            d.append(G.decap or L.TURNS+1); t.append(G.table or L.TURNS+1)
        out[sc]=(d,t)
    return label,out
def evaluate(lists,n,seed=1):
    """lists = [(label, lib)], first = baseline. Returns {label: {scenario: (decaps, tables)}}."""
    lists=L.annotate(lists)
    names={x for _,l in lists for x,r in l if 'Creature' in r['type_line']}; pw=slc.load_powers(names)
    pw={x:(pw.get(x.lower()) or 0) for x in names}
    with ProcessPoolExecutor(12) as ex: return dict(ex.map(job,[(l,lib,pw,n,seed,BASE) for l,lib in lists]))
def report(R_,base):
    m=lambda v:sum(v)/len(v)
    def diff(x,y):
        d=[p-q for p,q in zip(x,y)]; mu=m(d); return mu,(sum((v-mu)**2 for v in d)/len(d)**2)**.5
    rows=[]
    for l,o in R_.items():
        ds_=[diff(o[s][1],R_[base][s][1]) for s in SCEN]
        rows.append((sum(x[0] for x in ds_)/len(SCEN),l,ds_,diff(o['normal'][0],R_[base]['normal'][0])))
    print(f"{'change in mean table turn':44}"+''.join(f'{s:>16}' for s in SCEN)+f"{'average':>10}{'decap (normal)':>16}")
    for av,l,x,dd in sorted(rows): print(f'{l:44.44}'+''.join(f'{a:+9.2f} ±{b:.2f}' .rjust(16) for a,b in x)+f'{av:+10.2f}{dd[0]:+16.2f}')
def load(path):
    ix,al=ds.load_oracle_index(),ds.load_reskin_aliases(); lib,_=slc.load_parsed(slc.resolve_deck_arg(path),ix,al)
    return ix,[(al.get(n.lower(),n).split(' // ')[0],r) for n,r in lib]
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck'); ap.add_argument('--swap',action='append',default=[]); ap.add_argument('--blank',action='store_true')
    ap.add_argument('--fly',type=float,default=.25,help='share of blockers that can block flyers'); ap.add_argument('--gear',action='store_true',help='equip before casting the rest of the hand'); ap.add_argument('--trials',type=int,default=4000); ap.add_argument('--seed',type=int,default=1); a=ap.parse_args(); BASE['fly']=a.fly; BASE['gear']=a.gear
    ix,lib=load(a.deck); ls=[('BASE',lib)]
    if a.blank:
        for c in dict.fromkeys(n for n,r in lib if not ds.is_land(r) and n not in L.REACTIVE): ls.append(('- '+c,swap(lib,[c],[BLANK],ix)))
    for s in a.swap:
        o,i=s.split('>'); ls.append((s,swap(lib,[x for x in o.split(';') if x],[x for x in i.split(';') if x],ix)))
    report(evaluate(ls,a.trials,a.seed),'BASE')
