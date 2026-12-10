"""West-facing East Station. The public concourse is open, platforms closed."""
from math import pi, sin, cos


def changes(a):
    by_id={e['id']:e for e in a}
    old=by_id['FaMWnMVX']
    if old['name']!='Station headhouse A' or old.get('visible') is not False:
        raise ValueError('Recheck the Station headhouse A prefab')
    if by_id['RLuVnVYc'].get('ActiveSelf'):
        raise ValueError('Legacy station board has been re-enabled')
    updates={}
    for eid,role,base in [('QjFQlS3V','facade',4.60),('hDtVBOAm','flank',4.606)]:
        e=by_id[eid]
        if e['name']!='DQ Station headhouse A '+role:
            raise ValueError('Unexpected facade '+eid)
        top=e['position']['y']+.5*e['scale']['y']
        if abs(top-10.1)>.02:
            raise ValueError('Station shell top changed')
        updates[eid]=dict(position={**e['position'],'y':.5*(top+base)},
                          scale={**e['scale'],'y':top-base})

    for eid,name in [('FaMWnMVX','Station headhouse A'),('E1xKWcRf','Printed rail departures'),
                     ('EFlDElry','Concourse recessed doorway')]:
        if by_id[eid]['name'] != name or by_id[eid].get('scripts'):
            raise ValueError('Unexpected station panel '+eid)
        updates[eid]=dict(ActiveSelf=False)
    # Move both sliding panels to their open pockets. Keep existing canopy,
    # lintel, baggage, queue rails, loudspeaker and departure-board hardware.
    for eid,z in [('TKnGX78u',17.77),('iPUJYR4h',22.43)]:
        updates[eid]=dict(position={**by_id[eid]['position'],'z':z})
    updates['zdm4stQH']=dict(position=dict(x=147.95,y=.131,z=20.1),
                             scale=dict(x=1.10,y=.14,z=3.70))
    # Old bollard stood directly on the southern queue handrail.
    updates['IR3c6uVJ']=dict(position=dict(x=147.6,y=.535,z=22.72))
    return updates


def build(m,a):
    changes(a)
    def b(x,y,z,w,h,d,k,block=False):
        m.box((x,y,z),(w,h,d),k)
        if block:
            m.collision((x,y,z),(w,h,d))
    def west(x,y,z,w,h,text,style='navy'):
        m.sign((x,y,z),w,h,text,yaw=-90,style=style)

    m.group('East_Station',(155,2.4,14))
    # The two solid, overlapping outer shells now start at 4.60 m.
    b(155,.157,14,13.05,.084,23.06,'tile',True)
    b(155,4.49,14,13.42,.25,23.38,'ceiling',True)
    b(155,4.31,14,13.65,.15,23.52,'metal')
    b(155,4.268,14,13.73,.07,23.58,'amber')
    b(161.40,2.25,14,.24,4.14,23.06,'brick',True)
    for z in (2.60,25.40):
        b(155,2.25,z,12.94,4.14,.26,'stone',True)
        b(155,2.36,z,12.39,2.65,.32,'glass')
        b(155,.982,z,12.65,.14,.40,'metal')
        b(155,3.21,z,12.78,.09,.39,'chrome')
        for i in range(9):
            b(149+i*1.5,2.33,z,.092,2.79,.38,'metal')
    # West portal from z=18.49 to 21.71. Infill above it but keep the
    # 2.30 m approach clear at the queue rails and open inward to the hall.
    for start,end,count in ((2.48,18.49,8),(21.71,25.52,2)):
        d=end-start
        z=(start+end)*.5
        b(148.60,2.25,z,.24,4.14,d,'glass',True)
        b(148.60,.53,z,.35,.69,d,'stone')
        b(148.60,.91,z,.41,.1,d,'chrome')
        b(148.60,3.57,z,.34,.13,d,'metal')
        b(148.60,3.93,z,.36,.48,d,'vents')
        for i in range(count+1):
            b(148.60,2.28,start+d*i/count,.41,4.15,.112,'metal')
    b(148.6,3.79,20.10,.25,1.08,3.21,'panels',True)
    # Return from the original lintel to the new recessed rear face.
    b(148.53,3.27,20.10,.59,.16,3.35,'metal')
    b(148.42,3.97,20.10,.18,.66,4.45,'dark')
    west(148.316,3.97,20.10,4.32,.57,'EAST STATION','green')
    for z in (18.49,21.71):
        b(148.36,1.72,z,.66,3.08,.127,'chrome')
        b(148.10,1.64,z,.09,.17,1.01,'amber')
        b(148.18,3.13,z,.74,.12,.22,'metal')
    for z in (19.44,20.76):
        b(147.74,3.38,z,.73,.055,.18,'lamp')
    # Existing frame spans x=147.645..147.855 and z=11..16.
    west(147.624,2.53,13.5,4.92,1.91,'EAST STATION|11:40 PM   CANCELED','black')
    for z in (11.18,15.82):
        b(147.58,3.55,z,.26,.13,.21,'red')
    # Exterior east face. Secondary equipment bays describe the track side.
    for j in range(6):
        z=4.62+3.75*j
        b(161.55,2.57,z,.18,1.97,2.94,'metal')
        b(161.66,2.57,z,.07,1.80,2.78,'vents' if j%3==1 else 'glass')
        b(161.61,1.54,z,.31,.115,3.01,'stone')
        b(161.714,2.57,z,.07,1.82,.065,'chrome')
    for x in (148.51,161.46):
        for z in (2.57,25.43):
            b(x,2.29,z,.61,4.30,.58,'stone')
            b(x,.46,z,.68,.54,.66,'metal')
    # Steel beams and suspended light pairs follow the waiting-room bays.
    for i in range(6):
        z=4.53+3.80*i
        b(155,4.11,z,12.78,.28,.125,'metal')
        b(155,3.963,z,12.78,.06,.30,'chrome')
        for x in (151.4,157.6):
            b(x,3.89,z,3.61,.083,.28,'dark')
            b(x,3.835,z,3.49,.054,.22,'lamp')
    for x in (149.18,160.82):
        b(x,4.12,14,.28,.26,22.55,'vents')
        b(x,4.03,14,.40,.056,22.55,'chrome')
    for z in (8.25,16.1):
        b(161.245,2.20,z,.29,4.16,.31,'metal')
        b(161.69,2.26,z,.22,4.19,.23,'chrome')
    # Flush wayfinding inset. Keep the 20.1 m centreline free to the gates.
    b(153.72,.202,20.91,10.12,.006,.26,'yellow')
    b(154.95,.202,12.22,.26,.006,17.02,'yellow')
    for z in (17.72,22.36):
        b(154.95,.206,z,11.92,.009,.047,'metal')

    m.group('East_Platforms',(157,2.1,14))
    # Each concourse gate has an individual recessed shutter, clear signage,
    # control panel and movable barrier. No playable train in this level.
    for number,z in enumerate((20.10,6.15),1):
        b(160.77,2.14,z,1.14,3.92,5.38,'stone',True)
        b(160.10,1.65,z,.24,2.98,4.65,'metal')
        b(159.948,1.62,z,.092,2.88,4.19,'vents')
        for j in range(9):
            b(159.889,.34+j*.303,z,.043,.032,4.16,'chrome')
        for s in (-1,1):
            b(159.97,1.68,z+s*2.17,.45,3.02,.20,'dark')
            b(159.86,3.405,z+s*2.13,.19,.28,.27,'red')
        b(160.04,3.40,z,.38,.71,4.62,'metal')
        west(159.837,3.40,z,3.75,.54,'PLATFORM 0'+str(number)+'   /   CLOSED','red')
        b(159.16,.996,z,.12,.37,4.36,'warning',True)
        for dz in (-1.79,1.79):
            b(159.16,.72,z+dz,.095,1.04,.09,'chrome')
            b(159.16,.235,z+dz,.56,.073,.46,'metal')
        west(159.08,.995,z,1.87,.302,'NO ENTRY','black')
    # Ticket office. Two offset ticket windows with countertops, small pass
    # trays, individual number displays and a closed staff-side door.
    b(159.68,2.16,13.03,3.39,3.94,6.98,'panels',True)
    b(157.962,1.52,13.03,.15,2.65,6.79,'wood')
    b(157.833,.32,13.03,.165,.235,6.78,'metal')
    b(157.742,1.19,13.03,.64,.113,6.76,'stone')
    for j,z in enumerate((11.40,14.66),1):
        b(157.79,2.13,z,.25,1.74,3.12,'metal')
        b(157.64,2.12,z,.08,1.56,2.95,'glasslit' if j==2 else 'glass')
        b(157.56,2.12,z,.083,1.55,.087,'chrome')
        b(157.55,1.253,z,.35,.023,.69,'metal')
        b(157.60,1.51,z-.95,.17,.31,.20,'black')
        b(157.695,3.32,z,.58,.50,3.18,'dark')
        west(157.39,3.32,z,3.0,.43,'TICKETS   0'+str(j),'navy')
    b(157.78,1.75,13.03,.24,.20,.15,'lamp')
    b(159.65,1.43,16.54,1.14,2.47,.14,'metal')
    b(159.65,1.49,16.65,.91,2.37,.08,'blue')
    m.sign((159.65,1.98,16.697),.73,.26,'STAFF',style='black')
    b(159.98,1.27,16.723,.052,.27,.069,'chrome')
    # Ticketing kiosk and route map against north wall, east of the exit.
    m.sign((154.8,2.6,25.21),3.94,1.35,'SERVICE SUSPENDED|USE WEST EXIT',yaw=180,style='red')
    for x in (150.65,151.91):
        b(x,1.30,24.66,1.14,2.22,.71,'blue',True)
        b(x,1.76,24.285,.91,.68,.11,'black')
        b(x,1.76,24.21,.77,.53,.055,'glasslit')
        b(x,1.28,24.23,1.06,.146,.27,'chrome')
        b(x,.81,24.296,.55,.10,.07,'black')
        b(x,2.31,24.277,.91,.094,.124,'lamp')
    # Analog clock stopped at 23:40. The dial faces the west entrance.
    y,z=3.16,20.10
    m.tube((154.50,y,z),(154.74,y,z),.56,'metal',sides=20)
    m.tube((154.47,y,z),(154.50,y,z),.487,'ivory',sides=20)
    b(154.59,3.945,z,.098,.61,.11,'metal')
    for n in range(12):
        t=n*pi/6
        m.tube((154.444,y+.398*cos(t),z-.398*sin(t)),
               (154.444,y+.461*cos(t),z-.461*sin(t)),.018,'black',sides=4)
    for angle,r in ((40*pi/30,.39),((11+40/60)*pi/6,.255)):
        m.tube((154.41,y,z),(154.41,y+r*cos(angle),z-r*sin(angle)),.027,'red',sides=6)
    b(154.4,y,z,.066,.088,.088,'black')

    m.group('East_Waiting',(153,1.8,11))
    # Separate waiting bays from circulation to both ticket windows.
    for x,side in ((150.37,-1),(153.62,1)):
        for z in (6.20,10.75,15.30):
            m.collision((x,.773,z),(.81,1.16,3.23))
            b(x,.51,z,.55,.14,3.18,'metal')
            for dz in (-1.17,1.17):
                b(x,.382,z+dz,.24,.36,.116,'chrome')
                b(x,.227,z+dz,.69,.054,.21,'metal')
            for j in range(4):
                q=z-.80*1.5+j*.80
                b(x,.65,q,.69,.122,.753,'wood')
                b(x+.314*side,1.022,q,.114,.657,.753,'wood')
                b(x+.372*side,1.24,q,.065,.062,.751,'amber')
            for dz in (-1.59,0,1.59):
                b(x,.822,z+dz,.52,.29,.052,'chrome')
    b(152,.43,10.18,.44,.47,.64,'green',True)
    b(152,.687,10.18,.16,.071,.27,'metal')
    for z in (9.99,10.39):
        b(152,.437,z,.45,.48,.044,'dark')
    for i in range(3):
        m.box((151.92+.20*i,.207,10.86+.12*i),(.147,.012,.26),'ivory',yaw=19*i)
    # Reassuring exit landmark on the return trip, below the inner lintel.
    b(148.89,3.64,20.1,.36,.48,2.39,'green')
    m.sign((149.08,3.64,20.10),2.17,.39,'WEST EXIT',yaw=90,style='green')
