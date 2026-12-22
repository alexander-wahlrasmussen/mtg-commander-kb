"""What does a Sauron list DO on each of its own turns? (companion to dla_ring_lab.py)

Per turn, T1-T10: working (a play or attack that does something now), mana (only a rock), waiting (only cards that
need another piece first), answer (nothing cast, but an affordable counterspell/removal in hand), nothing.
Also: turn Sauron lands, wasted turns per game, tempts and spells per turn while he is out.
Scenarios: normal, wipe on T6, first Sauron countered. Same limits as dla_ring_lab, including its
2026-12-21 corrections (colours, tapped lands, card text).

    PYTHONUTF8=1 python scripts/dla_play_lab.py the-dark-lords-army decks/considering/<list>.txt
"""
import sys,random; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import dla_ring_lab as L, deck_sim as ds, speed_lab_core as slc
OTHER={"Skullclamp","Faithless Looting","Propaganda","Nihil Spellbomb"}   # blanks in the clock lab, but real plays
FREE={"Fierce Guardianship","Deadly Rollick","Deflecting Swat"}
class P(L.Game):
    log=None
    def turn(self,T):
        self.acts=[]; self.done=False; self.t0=self.tempts; super().turn(T)
    def resolve(self,nm,rec): 
        self.acts.append(nm); super().resolve(nm,rec)
    def rocks(self):
        h=[n for n,_ in self.g.hand]; super().rocks()
        c=Counter(h); c.subtract(n for n,_ in self.g.hand)
        self.acts+=['~'+n for n in c if c[n]>0]
    def main(self):
        s=self.sauron; super().main()
        if self.sauron and not s: self.acts.append('SAURON')
    def combat(self):
        n=self.src['combat']; super().combat(); self.hit=self.src['combat']-n
    def end_step(self):
        if not self.done:             # first call each turn = my own end step
            self.done=True
            if self.decap!=0:
                for n in list(OTHER):
                    r=next((r for h,r in self.g.hand if h==n),None)
                    if r and not self.bf[n] and self.funds()>=r['cmc'] : 
                        self.g.hand.pop(self.g.in_hand(n)); self.pay(int(r['cmc'])); self.acts.append('.'+n)
            f=self.funds()
            self.hold=[n for n,r in self.g.hand if n in L.REACTIVE and n not in OTHER and ((n in FREE and self.sauron) or r['cmc']<=f)]
            self.hs=len(self.g.hand); self.mytempts=self.tempts-self.t0
        super().end_step()
PLAN=set(L.PRIO)|set(L.EVASION)|L.TEMPTS|set(L.REANIMATE)|{"Demonic Tutor","Diabolic Intent"}
# does something by itself, with no Sauron, no Army and no other piece
ALONE={"Call of the Ring","Black Market Connections","Orcish Bowmasters","Sheoldred, the Apocalypse","Nazgûl","Mauhúr, Uruk-hai Captain","Orcish Siegemaster",
 "Night's Whisper","Demonic Tutor","Diabolic Intent","Ringsight","Sauron's Ransom","Inherited Envelope","Claim the Precious","Reanimate","Animate Dead","Necromancy","Archfiend of Ifnir",
 "March from the Black Gate","Dreadhorde Invasion","Underworld Dreams","Gray Merchant of Asphodel","Sauron, Lord of the Rings","Ponder","Preordain","Deadly Dispute","Braids, Arisen Nightmare",
 "Baleful Strix","Ledger Shredder","Dauthi Voidwalker","Corsairs of Umbar","Snapcaster Mage","Faithless Looting","Propaganda","Witch-king of Angmar","Yawgmoth, Thran Physician","Mirkwood Bats","Nadier's Nightblade",
 "Uruk-hai Berserker","Birthday Escape","Mystic Remora","Rhystic Study","Grishnákh, Brash Instigator","Saruman, the White Hand","Bitter Downfall","Mindless Conscription","Dunland Crebain",
 "Hexing Squelcher","Proft's Eidetic Memory","Professional Face-Breaker","Palantír of Orthanc","Bone Miser"}
WAIT=Counter()
def cls2(G):
    if G.mytempts or G.hit or 'SAURON' in G.acts or G.sauron: return 'working'
    a=[x.lstrip('.') for x in G.acts if not x.startswith('~')]
    if any(x in ALONE for x in a): return 'working'
    if any(x.startswith('~') for x in G.acts): return 'mana'
    if a:
        for x in a: WAIT[x]+=1
        return 'waiting'
    return 'answer' if G.hold else 'nothing'
def cls(G):
    if G.mytempts or G.hit or 'SAURON' in G.acts or any(a in PLAN for a in G.acts): return 'engine'
    if G.acts: return 'setup'
    return 'answer' if G.hold else 'nothing'
def job(a):
    label,lib,power,cfg,n=a; rng=random.Random(7); cfg=dict(cfg,recs=dict(lib))
    by={t:Counter() for t in range(1,11)}; hs=Counter(); nsp=Counter(); cnt=Counter(); sau=Counter(); post=Counter(); pt=Counter(); first=[]
    dead=0;none=0
    for _ in range(n):
        G=P(lib,rng,power,cfg); s=None; g0=0
        for T in range(1,11):
            was=G.sauron; G.turn(T)
            c=cls(G) if hasattr(G,'hold') else 'engine'
            by[T][c]+=1; by[T]['z'+(cls2(G) if hasattr(G,'hold') else 'working')]+=1; cnt[T]+=1; hs[T]+=G.hs; nsp[T]+=len(G.acts)
            if T>=2 and c=='nothing': g0+=1
            if was: post[c]+=1; pt['t']+=G.mytempts; pt['n']+=1; pt['s']+=len(G.acts); pt['hold']+=bool(G.hold)
            if s is None and G.sauron: s=T
            if G.table: break
        first.append(s or 99); none+=g0==0; dead+=g0
    WAIT_=Counter(WAIT); WAIT.clear()
    return label,WAIT_,by,cnt,hs,nsp,post,pt,sorted(first),dead/n,none/n
def libs(ds_):
    ix,al=ds.load_oracle_index(),ds.load_reskin_aliases(); out=[]
    for d in ds_:
        lib,_=slc.load_parsed(slc.resolve_deck_arg(d),ix,al); out.append((d.split('/')[-1][:44],[(al.get(n.lower(),n).split(' // ')[0],r) for n,r in lib]))
    out=L.annotate(out)
    names={n for _,l in out for n,r in l if 'Creature' in r['type_line']}; pw=slc.load_powers(names)
    return out,{n:(pw.get(n.lower()) or 0) for n in names}
if __name__=='__main__':
    ls,pw=libs(sys.argv[1:])
    scen=[('normal',{}),('wipe T6',dict(wipe=6)),('Sauron countered',dict(counter=True))]
    base=dict(block=.4,wipe=0,spells=6,draws=4,sac=3,counter=False)
    jobs=[(f'{l} | {s}',lib,pw,dict(base,**c),6000) for s,c in scen for l,lib in ls]
    with ProcessPoolExecutor(8) as ex:
        for label,cfg,by,cnt,hs,nsp,post,pt,first,dead,none in ex.map(job,jobs):
            print('\n'+label,'| Sauron median T',first[len(first)//2],'by T5 %.0f%%'%(100*sum(x<=5 for x in first)/len(first)),'| nothing-turns T2-10 %.2f, games with none %.0f%%'%(dead,100*none))
            print('   immediate view; waiting cards:',[(a,round(b/6000,2)) for a,b in cfg.most_common(9)])
            for k in('zworking','zmana','zwaiting','zanswer','znothing'): print(f'  {k:8}'+''.join(f'{100*by[t][k]/max(1,cnt[t]):5.0f}' for t in by))
            print('  spells  '+''.join(f'{nsp[t]/max(1,cnt[t]):5.1f}' for t in by)); print('  hand    '+''.join(f'{hs[t]/max(1,cnt[t]):5.1f}' for t in by))
            n=sum(post.values()) or 1; print('  with Sauron out: '+' '.join(f'{k} {100*v/n:.0f}%' for k,v in post.most_common()),'| per turn: tempts %.2f spells %.1f, holding an answer %.0f%%'%(pt['t']/n,pt['s']/n,100*pt['hold']/n))
