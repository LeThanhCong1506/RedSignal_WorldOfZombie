"""Count authored roadside decoration placements in the RS54–57 campaigns.

Uses only procedural staging manifests and source geometry. A clipped paper or a
chip counts once, irrespective of how many triangles were used to model it.
Roadside scenes and larger traffic props are separate, overlapping metrics.
Do not add these metrics together or treat them as a total Studio entity count.
"""
from collections import Counter
from math import floor
import sys

from geometry import Model
from studio_v2 import read
import side_wear,side_central,outbreak_backstage,outbreak_shelter,outbreak_shopfronts
import round56_east,round56_west,round56_curb,round56_incidents,round56_perimeter


class Counts(Model):
    def __init__(self):
        super().__init__()
        self.counts=Counter()

    def quad(self,pts,key,*args,**kw):
        # Identify the source primitive, not its material alone. The same
        # swatches are also used for facade stickers, furniture and signs.
        caller=sys._getframe(1)
        pair=caller.f_globals['__name__'],caller.f_code.co_name
        if pair in {('side_wear','scatter'),('round56_east','spill'),
                    ('outbreak_shopfronts','shattered'),('outbreak_shelter','luggage')}:
            self.counts['chip']+=1
        if pair==('side_wear','drain') and key=='slick':
            self.counts['drain_faces']+=1
        if pair==('outbreak_backstage','_spill'):
            self.counts['film_faces' if key=='slick' else 'paper']+=1
        if pair==('round56_curb','stain'):
            self.counts['stain_faces']+=1
        if pair==('round56_curb','build'):
            self.counts['chip_faces']+=1
        if pair in {('outbreak_shopfronts','floor_sheet'),('outbreak_shelter','sheet'),
                    ('outbreak_backstage','_bed')} and key in {'ticket','notice','news','letter'}:
            if max(v[1] for v in pts)<.33:
                self.counts['paper']+=1

    def report(self):
        c=self.counts
        assert c['drain_faces']%3==0 and c['film_faces']%17==0
        assert c['stain_faces']%19==0 and c['chip_faces']%3==0
        return dict(chip=c['chip']+c['chip_faces']//3,paper=c['paper'],
                    film=c['drain_faces']//3+c['film_faces']//17+c['stain_faces']//19)


def verify_bindings(scene):
    """Require each measured batch to be visible, allowing the later repacks."""
    from navigation import active_list
    active=[q for q in active_list(scene) if q.get('visible')]
    refs={q.get('mesh') for q in active}
    remap=read('RS57Compact_lib')['meshes']
    compact={(v['source'],v['part']):remap[v['key']]
             for v in read('RS57Compact_map').values()}
    packs={}
    for pack in ('RS54Outbreak','RS55Sidewalk','RS56District','RS57Finish','RS57Lane'):
        groups=read(pack+'_lib')['meshes']
        measured=0
        for name,ref in groups.items():
            # The 14 retired Jam54 vehicle groups are tracked by the fleet audit.
            if pack=='RS54Outbreak' and name.startswith('Jam54'):
                continue
            if ref not in refs and compact.get((pack,name),'') not in refs:
                raise ValueError('Missing mounted group '+pack+' '+name)
            measured+=1
        packs[pack]=measured
    return dict(packs=packs,excluded_fixed_barricades=sum(
        e['name']=='Road closed barricade' and e.get('entityType')=='PresetItem' for e in active))


def baseline():
    rows={}
    accepted=read('RS54Outbreak_details')['accepted']
    rows['RS54']=dict(chip=accepted['stone']+accepted['shard'],paper=accepted['leaf'],
                      trim=accepted['trim'],file=accepted['file'],film=accepted['film'],
                      skid_strips=accepted['track'],posts=accepted['post']+13,scenes=6)
    for name,scene,modules in [
        ('RS55','outbreak_reopen',(side_wear,side_central,outbreak_backstage,outbreak_shelter,outbreak_shopfronts)),
        ('RS56','district56_before',(round56_perimeter,round56_west,round56_east,round56_curb))]:
        m=Counts()
        data=read(scene)
        for mod in modules:mod.build(m,data)
        rows[name]=m.report()
    rows['RS55'].update(posts=1,scenes=7)
    rows['RS56'].update(posts=2,scenes=4+len(round56_curb.SITES))
    for j,(_,cars) in enumerate(round56_incidents.LAYOUT):
        rows['RS56']['paper']+=len(cars)*(7 if j%3 else 12)
        rows['RS56']['film']+=len(cars)
    wear=read('all57_wear')
    details=Counter(a[-1] for a in wear['patches'])
    n=details['prop']
    assert len(wear['props'])==n
    # RS57Lane contains two service alley spills, two quay paper trails,
    # and the telecom loading lane. Exclude sheets attached to deliveries.
    rows['RS57']=dict(chip=n*6,paper=n*5+2*16+2*3+22,film=details['rain']+3,
                      repair=details['patch'],skid_strips=details['skid']*10,scenes=n+3)
    totals=Counter()
    for c in rows.values():totals.update(c)
    totals['scraps']=sum(totals[k] for k in ('chip','paper','file','trim'))
    return dict(sources=rows,counts=dict(totals),
                nearest_add={k:floor(v*.4+.5) for k,v in totals.items()})


if __name__=='__main__':
    import json
    report=baseline()
    if len(sys.argv)>1:
        report['bindings']=verify_bindings(read(sys.argv[1]))
    print(json.dumps(report,indent=2))
