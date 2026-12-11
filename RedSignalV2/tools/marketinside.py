"""Westside Market. Preserve the shared evacuation aisle and both portals."""
from geometry import xyz


def build(m, scene):
    lookup = {e['name']:e for e in scene if e.get('ActiveSelf',True)}
    for label,position in [('Shop terrazzo floor',(-21,.09,-94.483)),
                           ('Cold drinks cabinet doors',(-17.34,1.18,-93.441)),
                           ('Cash counter',(-18.15,.2,-99))]:
        assert max(abs(a-b) for a,b in zip(xyz(lookup[label]),position)) < .01
    m.group('MarketFit',(-21,2.2,-94.5))
    b=m.box
    def floor(x,y,z,w,d,key):
        m.quad([(x+s*w*.5,y,z+t*d*.5) for s,t in [(-1,-1),(-1,1),(1,1),(1,-1)]],key,(0,1,0))
    def sticker(x,y,z,length,height,key,side=1):
        m.quad([(x,y+t*height*.5,z+s*length*.5) for s,t in [(-1,-1),(-1,1),(1,1),(1,-1)]],
               key,(side,0,0))
    # Match the green trim above the fridge, return it at each jamb.
    b((-25.782,3.65,-94.48),(.103,.48,14.55),'green')
    for x in (-25.704,-16.475):
        for h in (3.382,3.921):
            b((x,h,-94.475),(.105,.067,14.555),'chrome')
        b((x,4.157,-94.475),(.206,.153,14.573),'metal')
    for z in (-101.646,-87.301):
        for x,w in [(-24.215,3.21),(-17.404,2.193)]:
            b((x,3.715,z),(w,.262,.094),'green')
            b((x,3.545,z),(w,.041,.088),'chrome')
        for x in (-22.593,-18.605):
            b((x,1.665,z),(.105,2.927,.158),'metal')
            b((x,.495,z),(.144,.58,.173),'dark')
            b((x,1.17,z),(.135,.234,.175),'warning')
        b((-20.6,3.093,z),(4.106,.068,.19),'dark')
        b((-20.6,3.049,z),(3.27,.025,.086),'lamp')
    # Facade-facing reverse exit. Abandoned checkout number is readable from both directions.
    b((-20.61,3.483,-101.586),(3.62,.56,.174),'dark')
    m.sign((-20.61,3.483,-101.482),3.516,.504,'WESTSIDE   /   STREET EXIT',style='green')
    m.sign((-17.62,2.816,-98.552),2.195,.497,'REGISTER   01   /   CLOSED',style='red')
    # Upper grille, ceiling coffers, conduits and extractor under the existing roof equipment.
    for z in (-100.91,-97.88,-94.32,-90.82,-87.85):
        b((-21.063,4.145,z),(9.294,.139,.115),'metal')
        b((-21.063,4.068,z),(9.295,.041,.157),'chrome')
    for z in (-90.016,-88.687):
        b((-24.801,4.18,z),(1.173,.122,.884),'dark')
        b((-24.801,4.114,z),(1.023,.036,.745),'vents')
    for x in (-22.112,-19.765):
        b((x,4.178,-94.496),(.063,.072,14.47),'chrome')
    # Give the uninterrupted checkout approach and receiving area distinct floor treatments.
    for x in (-23.901,-19.34):
        floor(x,.204,-94.54,.057,13.83,'trim')
    for i in range(15):
        z=-100.36+.865*i
        floor(-21.616,.2028,z,4.482,.013,'metal')
    for i in range(1,5):
        floor(-23.895+i*.91,.203,-94.49,.011,13.069,'metal')
    for x in (-23.603,-17.934):
        floor(x,.207,-87.485,1.536,.208,'warning')
    # Four wall gondolas. Vary the shelf labels, leave empty price tags at sold-out positions.
    classes=['01   /   PANTRY','02   /   CEREAL','03   /   MEALS','04   /   SUPPLIES']
    for j,z in enumerate((-99.66,-96.63,-93.61,-90.64)):
        for s in (-1,1):
            b((-24.78,1.567,z+s*1.352),(.106,2.725,.069),'metal')
            b((-24.78,.342,z+s*1.352),(.153,.248,.118),'dark')
            for h in (1.482,1.932,2.37):
                b((-25.125,h,z+s*1.309),(.715,.054,.054),'trim')
        b((-25.108,2.972,z),(.873,.346,2.785),'green')
        m.sign((-24.662,2.972,z),2.602,.315,classes[j],yaw=90,style='green')
        b((-24.744,2.766,z),(.108,.042,2.614),'lamp')
        for row,y in enumerate((1.54,1.99,2.43)):
            sticker(-24.715,y,z,2.547,.058,'metal')
            for k in range(7):
                at=z-1.05+k*.346
                sticker(-24.708,y,at,.196,.075,'yellow' if (j+k+row)%5==0 else 'ivory')
                sticker(-24.705,y+.007,at+.034,.088,.017,'black')
                if row<2 and (k+round(y*10)+int(z))%6!=1:
                    sticker(-24.813,y+.223,at,.151,.02,'dark')
                    sticker(-24.824,y+.099,at,.222,.033,'stone')
        # Kick plates cover seams between older vendor shelf prefabs.
        b((-24.99,.264,z),(.541,.118,2.552),'dark')
    # Compressor grilles and gasketed glass door frames outside the existing bottle display.
    b((-16.822,2.426,-93.465),(1.046,.373,4.023),'metal')
    for j,z in enumerate((-94.703,-93.441,-92.179)):
        sticker(-17.353,2.429,z,1.155,.251,'vents',-1)
        b((-17.415,.997,z-.584),(.087,1.418,.062),'metal')
        b((-17.413,1.665,z),(.059,.033,1.118),'lamp')
        b((-17.413,.331,z),(.068,.072,1.226),'dark')
        b((-17.486,1.084,z+.479),(.054,.549,.044),'chrome')
        for y in (.822,1.346):
            b((-17.432,y,z+.479),(.126,.054,.053),'dark')
        for i in range(3):
            sticker(-17.403,.526,z-.369+i*.327,.187,.074,'yellow' if i==j else 'ivory',-1)
    b((-17.415,.997,-91.558),(.087,1.418,.077),'metal')
    for z in (-95.431,-91.46):
        b((-17.371,1.346,z),(.114,2.172,.087),'dark')
    # A hanging category lightbox, the same shopper-facing orientation as the cooler.
    for z in (-94.626,-92.247):
        b((-17.273,3.793,z),(.041,.753,.042),'metal')
    b((-17.273,3.226,-93.441),(.152,.462,3.202),'dark')
    m.sign((-17.359,3.226,-93.441),3.062,.415,'WATER   /   SOLD OUT',yaw=270,style='gold')
    # Hanging order notices, collection rail, and dispatch slip next to the rear door.
    b((-24.149,2.117,-87.276),(2.474,1.894,.083),'trim')
    b((-24.149,2.117,-87.333),(2.328,1.748,.044),'wood')
    m.sign((-24.149,2.797,-87.359),2.245,.321,'COMMUNITY   BOARD',yaw=180,style='navy')
    for i,(x,h) in enumerate([(-24.926,2.161),(-24.197,2.23),(-23.485,2.074)]):
        b((x,h,-87.367),(.555,.706,.017),'ivory')
        b((x,h+.32,-87.384),(.046,.037,.025),'red')
        for j in range(5):
            b((x,h+.14-j*.083,-87.379),(.443 if j<4 else .327,.026 if j else .091,.008),
              'metal' if j else ('green','red','blue')[i])
    b((-17.411,2.625,-87.265),(1.857,.768,.111),'metal')
    m.sign((-17.411,2.625,-87.33),1.784,.685,'STAFF ONLY|RECEIVING',yaw=180,style='black')
    # Upgrade exit-side utility cabinet. Keep it within the existing stock footprint.
    for z in (-90.32,-89.46,-88.516,-87.623):
        b((-16.354,2.535,z),(.131,1.67,.074),'metal')
    b((-16.467,2.892,-89.015),(.176,.34,2.754),'dark')
    m.sign((-16.565,2.892,-89.015),2.625,.302,'STOCK   /   RETURNS',yaw=270,style='navy')
    # The customer side of the checkout has an impulse rail with uncollected packets.
    b((-18.15,.716,-97.862),(.873,1.028,.259),'wood')
    b((-18.15,.293,-97.711),(.905,.175,.058),'dark')
    for x in (-18.591,-17.709):
        b((x,.748,-97.67),(.046,.935,.318),'metal')
    for j in range(3):
        h=.412+j*.273
        b((-18.15,h,-97.702),(.867,.038,.319),'stone')
        b((-18.15,h+.021,-97.543),(.883,.081,.037),'green')
        for i in range(5):
            if i+j==2 or j==2 and i==3:continue
            x=-18.478+i*.164
            b((x,h+.141,-97.649),(.139,.219,.089),('amber','red','ivory','blue','green')[(j+i)%5])
            b((x,h+.162,-97.597),(.115,.051,.019),'ivory' if i+j!=4 else 'blue')
            b((x,h+.029,-97.519),(.095,.034,.017),'yellow')
    b((-18.15,1.238,-97.735),(.962,.064,.584),'metal')
    b((-18.358,1.292,-97.785),(.27,.043,.295),'black')
    b((-18.358,1.321,-97.785),(.211,.021,.23),'glass')
    b((-18.356,1.335,-97.781),(.163,.014,.022),'red')
    # Printer slot and a receipt folded over the edge of the checkout.
    b((-17.948,1.343,-97.8),(.242,.143,.256),'dark')
    b((-17.948,1.353,-97.664),(.197,.025,.018),'black')
    m.quad([(-18.019,1.35,-97.654),(-17.876,1.35,-97.654),(-17.876,1.278,-97.44),
            (-18.019,1.278,-97.44)],'ivory',(0,1,0))
    b((-17.947,1.179,-97.437),(.143,.203,.009),'ivory')
    for j in range(5):
        b((-17.947,1.234-j*.026,-97.431),(.101,.007,.004),'dark')
    # Close the front jamb in front of the old green glass mullion to hide its seam.
    for x,w in ((-24.13,.595),(-18.235,.423)):
        b((x,1.592,-101.623),(w,2.677,.078),'trim')
        b((x,1.592,-101.564),(w-.104,2.533,.057),'glass')
        for y in (.57,1.61,2.642):
            b((x,y,-101.524),(w-.038,.047,.034),'metal')

def glass_fix(source):
    entry=next(e for e in source if e['name']=='Customer return glass -17.55')
    assert abs(entry['position']['x']+17.87)<.001 and not entry['colliders'] and not entry['scripts']
    return entry['id'],dict(position=dict(entry['position'],x=-18.235),scale=dict(entry['scale'],x=.36))
