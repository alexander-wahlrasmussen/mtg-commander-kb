"""Resilience of Sauron lists: mana held up, attackers kept home, Army removed, attacks shut off,
Sauron countered or killed, wipes, and MIXED (a bit of everything, the closest thing here to a real pod:
25% first Sauron countered, 25% Army removed and 10% Sauron killed per round, 50% one wipe on T5-9, 2 mana held).
Subclasses dla_ring_lab.Game (same limits). Args: deck names or paths.
    PYTHONUTF8=1 python scripts/dla_resilience_lab.py the-dark-lords-army decks/considering/<list>.txt
"""
import sys,random; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import dla_ring_lab as L
from dla_play_lab import libs
class R(L.Game):
    def combat(self):
        if self.cfg.get('fog') and self.T>=self.cfg['fog']: return
        super().combat()
    def opp_cycle(self):
        c=self.cfg
        if self.T==1 and 'wipep' in c: c['wipe']=self.rng.randint(5,9) if self.rng.random()<c['wipep'] else 0
        super().opp_cycle()
        if self.table: return
        if self.army and self.rng.random()<c.get('spot',0) and 'Whispersilk Cloak' not in self.attached:   # shroud: counted as full protection
            self.army_dies(sacrificed=bool(self.outlet()))        # sacrifice in response if possible
        if self.sauron and self.rng.random()<c.get('kill',0) and 'Whispersilk Cloak' not in self.on_sauron: self.sauron=False; self.tax+=2
        if self.T==c.get('wipe2'):
            self.wipe()
def job(a):
    sc,label,lib,pw,cfg,n=a; rng=random.Random(11); cfg=dict(cfg,recs=dict(lib)); d8=t9=t12=0; dmg=0; asm={6:0,8:0,10:0}; pay=out=0
    for _ in range(n):
        if 'counterp' in cfg: cfg['counter']=rng.random()<cfg['counterp']
        G=R(lib,rng,pw,cfg); got=99
        for T in range(1,13):
            G.turn(T)
            p=G.bf["Mirkwood Bats"]+G.bf["Nadier's Nightblade"]+sum(G.bf[x] for x in L.EACH if x!="Nadier's Nightblade")+G.art()
            if G.outlet() and p and got==99: got=T
            if G.table: break
        for k in asm: asm[k]+=got<=k
        d8+=(G.decap or 99)<=8; t9+=(G.table or 99)<=10; t12+=(G.table or 99)<=12; dmg+=sum(40-max(0,x) for x in G.life)
    return sc,label,100*d8/n,100*t9/n,100*t12/n,{k:round(100*v/n) for k,v in asm.items()}
if __name__=='__main__':
    ls,pw=libs(sys.argv[1:]); b=dict(block=.4,wipe=0,spells=6,draws=4,sac=3,counter=False)
    sc=[('baseline',{}),('2 mana held up once Sauron is out',dict(hold=2)),('only Army+Siegemaster attack',dict(home=True)),('first Sauron countered',dict(counter=True)),('Army removed 50%/round',dict(spot=.5)),('Army removed every round',dict(spot=1)),('no attacks from T6',dict(fog=6)),('Sauron killed 50%/round',dict(kill=.5)),('wipes T6+T9',dict(wipe=6,wipe2=9)),('MIXED pod',dict(counterp=.25,spot=.25,kill=.1,wipep=.5,hold=2))]
    jobs=[(s,l,lib,pw,dict(b,**c),5000) for s,c in sc for l,lib in ls]; cur=''
    with ProcessPoolExecutor(8) as ex:
        for s,l,d,t,u,asm in ex.map(job,jobs):
            if s!=cur: print('==',s,' [first kill T8 | table T10 | table T12 | outlet+drain on board by T6/8/10]'); cur=s
            print(f'  {l[-34:]:36}{d:5.0f}{t:5.0f}{u:5.0f}  {asm}')
