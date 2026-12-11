"""Station 07: wall-mounted services, floor drains, door gear and dispatch."""
from geometry import xyz


def build(m, scene):
    tags = {e["name"]: e for e in scene}
    assert xyz(tags["Ambulance station floor"]) == (-43,.08,-151)
    assert xyz(tags["Bays rear wall"]) == (-43,2.7,-158)
    assert all(tags["RS35District A_Dispatch"].get(k) for k in ("visible", "ActiveSelf"))
    pads = [xyz(e) for e in scene if e["name"] == "Survivor arrival"]
    assert sorted(pads)==[(-45.8,.23,-153.2),(-42.1,.23,-153.2),(-38.7,.23,-153.2)]
    m.group("RescueFit", (-43,2.5,-151))
    b,t,s=m.box,m.tube,m.sign
    def floor(x,z,w,d,y,key):
        m.quad([(x+u*w/2,y,z+v*d/2) for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))],key,(0,1,0))
    for side in (-1,1):
        # Side wall returns and steel covers. Keep the existing teal bumper stripe.
        def panel(z,y,r,w,h,d,col):
            b((-43+side*(8.325-r),y,z),(d,h,w),col)
        def tag(z,y,r,w,h,label,style):
            panel(z,y,r,w+.063,h+.056,.048,"dark")
            s((-43+side*(8.325-r-.032),y,z),w,h,label,yaw=270 if side==1 else 90,style=style)
        panel(-151, .521,.022,13.62,.697,.062,"panels")
        panel(-151, .244,.065,13.62,.145,.057,"dark")
        panel(-151,1.492,.03,13.62,.527,.082,"stone")
        panel(-151,3.153,.061,13.62,.188,.157,"metal")
        panel(-151,4.91,.074,13.62,.567,.135,"trim")
        for z in (-157.61,-154.198,-147.802,-144.39):
            panel(z,2.695,.061,.151,5.053,.13,"metal")
            panel(z,.525,.126,.239,.693,.112,"trim")
        # Wrap glazing returns into the masonry so the existing mullions read as inset.
        for z in (-154.105,-147.895):
            panel(z,2.423,.133,.093,1.211,.278,"metal")
        for y in (1.815,3.015):
            panel(-151,y,.127,6.346,.074,.279,"metal")
        panel(-151,1.773,.195,6.459,.072,.383,"chrome")
        panel(-151,2.746,.25,6.183,.032,.023,"metal")
        for z in (-153.5,-151.5,-149.5):
            panel(z,2.754,.278,.214,.074,.037,"dark")
        panel(-151,3.755,.046,6.201,.871,.061,"concrete")
        for z in (-153.116,-148.884):
            panel(z,3.755,.104,1.64,.629,.107,"trim")
            panel(z,3.755,.163,1.485,.487,.035,"vents")
        if side==1:
            tag(-151,3.749,.137,2.231,.538,"EMS   /   RESUPPLY","navy")
            tag(-145.83,2.868,.115,1.573,.42,"COMPRESSED AIR","black")
            # Service reel with hub, hose turns and retaining clip.
            panel(-145.83,2.01,.082,1.04,1.079,.1,"metal")
            def hub(start,end,r,k):
                t((-34.675-start,2.036,-145.83),(-34.675-end,2.036,-145.83),r,k,12)
            hub(.137,.174,.413,"red")
            hub(.174,.339,.332,"rubber")
            hub(.339,.378,.413,"red")
            hub(.378,.405,.211,"dark")
            hub(.406,.454,.094,"chrome")
            t((-34.921,2.046,-146.165),(-34.921,1.027,-146.165),.027,"rubber",6)
            panel(-146.165,1.108,.239,.077,.204,.087,"amber")
            panel(-146.165,1.173,.154,.157,.069,.21,"metal")
            # Sealed clean supply wall above the marked aisle.
            for i in range(3):
                z=-151.824+i*.824
                panel(z,1.006,.144,.795,1.348,.29,"trim")
                panel(z,1.006,.308,.741,1.253,.049,"ivory")
                panel(z,.971,.343,.734,.152,.024,"red")
                panel(z+.264,1.316,.358,.046,.26,.068,"metal")
                panel(z,1.448,.347,.312,.086,.019,"dark")
            panel(-151,1.699,.214,2.521,.065,.442,"chrome")
            panel(-151,1.264,.353,.204,.079,.021,"green")
            for dz in (-.071,.071):
                panel(-151+dz,1.264,.353,.079,.063,.021,"green")
        else:
            tag(-151,3.749,.137,2.231,.538,"MEDICAL   /   07","green")
            # Shift board with displaced paper slips and one vacant hook.
            panel(-146.12,2.092,.082,2.616,1.434,.122,"dark")
            panel(-146.12,2.064,.157,2.514,1.239,.058,"wood")
            tag(-146.12,2.709,.214,2.513,.344,"TRANSFER   /   NIGHT SHIFT","navy")
            for j in range(5):
                z=-147.076+.469*j
                if j!=3:
                    panel(z,2.027-.061*(j%2),.205,.392,.563,.018,"ivory")
                    for y,col in ((2.193,"red"),(2.103,"metal"),(1.973,"metal")):
                        panel(z,y-.061*(j%2),.221,.309,.026,.025,col)
                panel(z,2.339,.218,.063,.062,.083,"amber")
            tag(-155.953,2.76,.134,2.174,.56,"CONTROL   /   07","black")
    # Floor division joints and paired slot drains are above the slab, below lane paint.
    for z in (-155.91,-152.04,-148.08):
        floor(-43,z,16.51,.018,.163,"metal")
    for x in (-46.5,-39.4):
        for dx in (-2.155,2.155):
            floor(x+dx,-148.15,.025,7.07,.164,"trim")
        for j in range(6):
            z=-145.22-j*1.418
            floor(x,z,.278,1.396,.165,"dark")
            floor(x,z,.219,1.354,.168,"grid")
        floor(x,-153.727,3.323,.096,.164,"ivory")
    # Recesses at the header, overhead tracks and the open-door indicator facing drivers.
    for x in (-47.05,-38.95):
        b((x,4.329,-144.403),(7.543,.608,.423),"metal")
        b((x,4.308,-144.633),(6.704,.432,.071),"vents")
        b((x,4.006,-144.557),(7.443,.057,.228),"dark")
        for dx in (-3.593,3.593):
            xx=x+dx
            b((xx,4.228,-147.073),(.123,.136,5.212),"trim")
            b((xx,4.167,-147.073),(.161,.062,5.212),"chrome")
            b((xx,4.539,-148),(.072,.56,.074),"metal")
            b((xx,4.324,-144.68),(.373,.504,.225),"dark")
        xx=x-4.048
        b((xx,2.23,-144.209),(.251,.583,.115),"dark")
        for y,c in ((2.347,"rubber"),(2.108,"green")):
            t((xx,y,-144.263),(xx,y,-144.301),.087,c,8)
        # Retractable utility leads stow above the outside edges of both lanes.
        rx=x+(2.814 if x<-43 else -2.814)
        b((rx,4.712,-152),(.61,.107,.54),"dark")
        for dx in (-.201,.201):
            b((rx+dx,4.492,-152),(.056,.389,.154),"metal")
        for a,c,r,key in ((-.153,-.104,.258,"amber"),(-.104,.104,.203,"rubber"),
                          (.104,.153,.258,"amber"),(-.282,.282,.073,"chrome")):
            t((rx+a,4.355,-152),(rx+c,4.355,-152),r,key,10)
        t((rx,4.361,-151.809),(rx,3.381,-151.809),.024,"rubber",6)
        for y,key in ((3.364,"amber"),(3.269,"dark"),(3.174,"amber")):
            t((rx,y-.049,-151.809),(rx,y+.049,-151.809),.067,key,8)
    # Dispatch panel framing, active-unit status bars and pinned departure cards.
    b((-47.9,2.62,-157.775),(4.414,1.73,.072),"metal")
    b((-47.9,1.418,-157.731),(4.322,.621,.111),"dark")
    for i,k in enumerate(("green","amber","red")):
        x=-49.323+i*1.423
        b((x,1.419,-157.657),(1.334,.418,.055),"black")
        b((x-.533,1.419,-157.618),(.073,.30,.042),k)
        s((x+.071,1.42,-157.61),1.021,.312,("07   READY","04   DELAYED","02   OFFLINE")[i],style="black")
    for x in (-50.134,-45.651):
        b((x,2.264,-157.671),(.113,2.492,.115),"metal")
    # Two task strips above the tool bank and timecards at the locker line.
    for x in (-40.27,-38.141):
        b((x,3.029,-157.452),(2.053,.098,.534),"trim")
        b((x,2.965,-157.323),(1.864,.039,.151),"lamp")
    # Bench vice, magnetic small parts bins, visible case latches and toe kick.
    b((-40.742,1.435,-157.164),(.365,.093,.318),"metal")
    for dx in (-.097,.097):
        b((-40.742+dx,1.54,-157.164),(.081,.174,.221),"blue")
        b((-40.742+dx,1.635,-157.164),(.089,.034,.246),"chrome")
    t((-40.942,1.509,-157.164),(-40.394,1.509,-157.164),.034,"metal",6)
    t((-40.41,1.457,-157.164),(-40.41,1.708,-157.164),.02,"chrome",6)
    for j in range(4):
        x=-40.017+j*.313
        b((x,1.487,-157.443),(.306,.194,.244),"blue" if j%2 else "amber")
        b((x,1.587,-157.443),(.251,.012,.193),"dark")
        b((x,1.495,-157.311),(.172,.064,.022),"ivory")
    for x in (-38.326,-37.814):
        b((x,1.742,-156.955),(.068,.115,.074),"chrome")
    b((-38.07,1.601,-156.951),(.259,.078,.041),"ivory")
    for y in (1.534,1.668):
        b((-38.07,y,-156.951),(.074,.056,.041),"ivory")
    b((-39.229,.221,-156.807),(4.531,.089,.055),"dark")
    floor(-40.008,-156.208,2.582,1.084,.171,"rubber")
    floor(-40.008,-156.208,2.476,.981,.173,"grid")
    for x in (-41.245,-38.772):
        floor(x,-156.208,.076,1.044,.174,"warning")
    b((-44.121,2.448,-157.486),(3.56,.074,.57),"metal")
    b((-44.121,2.809,-157.708),(3.223,.582,.112),"trim")
