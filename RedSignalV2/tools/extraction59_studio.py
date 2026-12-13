"""Dedicated Studio survey for the Meridian to tower retreat."""
from studio_v2 import D,read,write
from round56_studio import photo

def parkcams():
    return [
    ('parkPlan',[-1,51,60],[89.996,0,0]),
    ('parkCross',[-7,1.79,45.98],[4,0,0]),
    ('parkPath',[-8.26,1.80,62.55],[6,88,0]),
    ('parkTurn',[3.67,1.75,62.61],[6,83,0]),
    ('parkAid',[14.87,1.69,61.93],[3,322,0]),
    ('parkCanopy',[14.03,1.72,64.4],[-6,0,0]),
    ('parkHigh',[1.36,19,42.5],[22,17,0]),
    ('parkGate',[-17.38,1.83,47.24],[5,78,0]),
    ('parkBack',[-8.19,1.86,57.41],[-6,200,0]),
    ('parkLobby',[14,1.85,73.29],[4,0,0]),
    ('parkReverse',[14.02,1.92,78.48],[6,180,0]),
    ('parkSpire',[-8,10.43,36],[-13,24,0]),
    ('parkRoute',[-30,37,7],[23,33,0]),
    ('parkNight',[-11,1.8,50.12],[5,25,0])]
def cams():
    import extraction59_lift as lift,extraction59_pad as pad,extraction59_escape as escape
    return list(escape.views())+list(lift.views())+list(pad.views())

def run(s,cmd,*args):
    if cmd in ('pre','post'):
        if args:
            import importlib
            assert args[0] in ('escape','lift','pad')
            rows=list(importlib.import_module('extraction59_'+args[0]).views())
        else:rows=parkcams()
        name='extraction59_'+cmd+('_'+args[0] if args else '')
        assert len({r[0] for r in rows})==len(rows)
        return photo(s,name,rows,(1008,656))
    from extraction59_mount import perform
    return perform(s,cmd,*args)
