"""Execute FC pacing and encounter functions on synthetic server observations.

This is an offline check of the FC decision logic. Physics, sight, damage events
and native monster movement are not simulated. Unknown statements fail the test.
"""
import ast
import math
import operator as op
import os
from pathlib import Path
import re
import textwrap
import unittest


def source():
    root = Path(__file__).resolve().parents[2]
    relative = 'Assets/RedSignal/Gameplay/DQInfectedDirector.fcg'
    path = root / relative
    if not path.exists():
        path = root.parent / 'RedSignal_WorldOfZombie' / relative
    return Path(os.getenv('RS_DIRECTOR_FCG', path)).read_text(encoding='utf-8-sig')


def body(fc, name):
    """Convert only the braces, booleans and field notation used by these functions."""
    found = re.search(r'(?ms)^([ \t]+)func ' + name + r'\([^)]*\)[^{]*\{(.*?)^\1\}', fc)
    if not found:
        raise AssertionError(f'Missing {name} in director')
    lines = []
    for line in textwrap.dedent(found[2]).splitlines():
        line = line.partition('//')[0].rstrip()
        if not line or line.strip() == '}':
            continue
        line = re.sub(r'List<[^{}]+>\{\}', '[]', line)
        if 'return List<Vector3>{' in line:
            line = re.sub(r'Vector3\{([^{}]+)\}', r'(\1)', line)
            line = line.replace('List<Vector3>{', '[').replace('}', ']')
        line = line.replace('} else if ', 'elif ').replace('} else', 'else')
        line = line.replace('var ', '').replace(' {', ':').replace('<Player>', '')
        line = line.replace('&&', 'and').replace('||', 'or').replace('Lists.Length', 'Length')
        lines.append(re.sub('!(?!=)', 'not ', line))
    return ast.parse('\n'.join(lines)).body


OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mod: op.mod, ast.Gt: op.gt, ast.Lt: op.lt,
       ast.GtE: op.ge, ast.LtE: op.le, ast.Eq: op.eq, ast.NotEq: op.ne}


def run(block, state, calls):
    """Small allowlist. No dynamic Python code execution or attribute lookup."""
    def target(node):
        if isinstance(node, ast.Name):
            return state, node.id
        if isinstance(node, ast.Subscript):
            return value(node.value), value(node.slice)
        raise AssertionError(ast.dump(node))

    def value(node):
        match node:
            case ast.Constant(v): return v
            case ast.List(items) | ast.Tuple(items): return tuple(map(value, items))
            case ast.Name() | ast.Subscript():
                obj, key = target(node)
                return obj[key]
            case ast.Attribute(p, field): return value(p)[field]
            case ast.Call(ast.Name(fn), args, []): return calls[fn](*map(value, args))
            case ast.BinOp(a, operation, b) | ast.Compare(a, [operation], [b]):
                return OPS[type(operation)](value(a), value(b))
            case ast.BoolOp(ast.And(), items): return all(map(value, items))
            case ast.BoolOp(ast.Or(), items): return any(map(value, items))
            case ast.UnaryOp(ast.Not(), test): return not value(test)
            case ast.UnaryOp(ast.USub(), test): return -value(test)
            case _: raise AssertionError(ast.dump(node))

    for stmt in block:
        match stmt:
            case ast.If(test, yes, no):
                result = run(yes if value(test) else no, state, calls)
                if result is not None:
                    return result
            case ast.For(ast.Tuple([ast.Name(i), ast.Name(x)]), items, loop, []):
                for state[i], state[x] in enumerate(value(items)):
                    result = run(loop, state, calls)
                    if result is not None:
                        return result
            case ast.While(test, loop, []):
                for _ in range(64):
                    if not value(test) or run(loop, state, calls) is ast.Break:
                        break
                else:
                    raise AssertionError('Unbounded entrance search')
            case ast.Assign([lhs], rhs):
                obj, key = target(lhs)
                obj[key] = value(rhs)
            case ast.AugAssign(lhs, action, rhs):
                obj, key = target(lhs)
                obj[key] = OPS[type(action)](obj[key], value(rhs))
            case ast.Expr(expr): value(expr)
            case ast.Break(): return ast.Break
            case ast.Return(None): return True
            case ast.Return(expr): return value(expr)
            case _: raise AssertionError(ast.dump(stmt))


class DirectorPacing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fc = source()
        cls.blocks = {name: body(fc, name) for name in ('Pressure', 'Pace', 'SetPhase')}

    def setUp(self):
        self.s = dict(phase=0, untilTime=0, cap=8, queue=0, left=0, true=True, false=False,
                      life=[100]*3, lastHit=[-10000]*3, intensity=[0]*3)
        self.calls = dict(Length=len, Distance=math.dist, Alive=lambda p: p['HP'] > 0,
                          Report=lambda *args: None,
                          Pace=lambda n: self.invoke('Pace', peak=n),
                          SetPhase=lambda v, t: self.invoke('SetPhase', value=v, duration=t))

    def invoke(self, name, **args):
        self.s.update(args)
        run(self.blocks[name], self.s, self.calls)

    def tick(self, ms, hp=(100, 100, 100), enemies=()):
        team = [dict(HP=h, Position=(40*i, 0, 0)) for i, h in enumerate(hp)]
        self.invoke('Pressure', now=ms, roster=team, infected=enemies, inContact=False,
                    hardStop=0 in hp, lastSpot=[(x, 0, 0) for x in enemies])
        return self.s['phase']

    def test_most_stressed_survivor_decides_peak(self):
        self.assertEqual(self.tick(0, (100, 100, 60)), 1)
        self.assertEqual(self.tick(3000, (100, 100, 60)), 1)
        self.assertEqual(self.tick(3500, (100, 100, 60)), 2)

    def test_two_hits_within_five_seconds_belong_to_same_person(self):
        self.assertEqual(self.tick(0, (95, 100, 100)), 0)
        self.assertEqual(self.tick(500, (95, 95, 100)), 0)
        self.assertEqual(self.tick(5000, (90, 95, 100)), 2)

    def test_expired_hit_does_not_suppress_reinforcements(self):
        self.tick(0, (95, 100, 100))
        self.assertEqual(self.tick(5500, (90, 100, 100)), 0)

    def test_down_then_recovery_and_interrupted_rest(self):
        self.assertEqual(self.tick(0, (0, 100, 100)), 2)
        self.assertEqual(self.s['intensity'][0], 100)
        for ms in range(500, 9001, 500):
            self.assertEqual(self.tick(ms, enemies=(81,)), 2)
        self.assertEqual(self.tick(9500), 3)
        self.assertEqual(self.tick(19000, enemies=(1,)), 2)
        self.assertEqual(self.tick(19500), 3)
        self.assertEqual(self.tick(29000), 3)
        self.assertEqual(self.tick(29500), 0)

    def test_crowd_pressure_is_local_and_capped(self):
        for ms in range(0, 15001, 500):
            self.tick(ms, enemies=(38, 42))
        self.assertEqual(self.s['intensity'], [0, 100, 0])

    def test_live_limit_alone_triggers_peak(self):
        self.assertEqual(self.tick(0, enemies=range(120, 127)), 0)
        self.assertEqual(self.tick(500, enemies=range(120, 128)), 1)


class TargetHandoff(unittest.TestCase):
    """Only a rush order with a lost target should interrupt native movement."""
    @classmethod
    def setUpClass(cls):
        fc = source()
        cls.block = body(fc, 'Retarget')

    def setUp(self):
        self.old = dict(Position=(4, 0, 0))
        self.new = dict(Position=(3, 0, 0))
        self.s = dict(j=1, m='runner', pos=(0, 0, 0), nil=None,
                      ordered=[False, True], assigned=[self.old, self.old],
                      standing=[self.new])
        self.orders = []
        self.calls = dict(Contain=op.contains, Distance=math.dist,
                          Nearest=lambda pos: next(iter(self.s['standing']), None),
                          PursuitTarget=lambda m, p: self.orders.append((m, p)))

    def test_native_and_valid_targets_are_left_alone(self):
        self.s['j'] = 0
        run(self.block, self.s, self.calls)
        self.s['j'] = 1
        self.s['standing'].append(self.old)
        run(self.block, self.s, self.calls)
        self.assertEqual(self.orders, [])
        self.assertIs(self.s['assigned'][1], self.old)

    def test_lost_target_handed_off_once(self):
        for _ in range(4):
            run(self.block, self.s, self.calls)
        self.assertEqual(self.orders, [('runner', self.new)])
        self.assertIs(self.s['assigned'][0], self.old)
        self.assertIs(self.s['assigned'][1], self.new)

    def test_no_handoff_until_a_survivor_is_near(self):
        for players in ([], [dict(Position=(27.1, 0, 0))]):
            self.s['standing'] = players
            run(self.block, self.s, self.calls)
            self.assertEqual(self.orders, [])
        self.s['standing'] = [self.new]
        run(self.block, self.s, self.calls)
        self.assertEqual(self.orders, [('runner', self.new)])


class Encounters(unittest.TestCase):
    lobby = (-4.55, 0.2, 26.83)
    stairs = (6.25, 4, 29)
    roof = (-10.3, 8.35, 31.6)

    @classmethod
    def setUpClass(cls):
        fc = source()
        names = 'ResetRun Encounters Inside Offer Send Entrances'
        cls.blocks = {name: body(fc, name) for name in names.split()}

    def setUp(self):
        self.s = dict(true=True, false=False, infected=[])
        self.open = True
        self.calls = dict(
            Length=len, RandomInt=lambda lo, hi: hi - 1, Report=lambda *args: None,
            ClearHorde=self.s['infected'].clear, SpawnOne=self.spawn, Blocked=lambda: None,
            Offer=lambda l, n, b: self.invoke('Offer', lane=l, amount=n, story=b),
            Entrances=lambda lane: self.invoke('Entrances', lane=lane),
            Inside=lambda *v: self.invoke('Inside', **dict(zip('x1 x2 y1 y2 z1 z2'.split(), v))))
        self.reset()

    def invoke(self, name, **args):
        self.s.update(args)
        return run(self.blocks[name], self.s, self.calls)

    def reset(self):
        self.invoke('ResetRun')
        self.s.update(cap=8, now=0, standing=[{}]*3)

    def spawn(self, pos, rush):
        if self.open:
            self.s['infected'].append(self.s['queue'])
        return self.open

    def move(self, ms, pos, opened=False):
        team = [dict(Position=dict(zip('XYZ', pos)))]*3
        self.invoke('Encounters', now=ms, standing=team, opened=opened)
        self.invoke('Send')
        return self.s['infected']

    def test_both_routes_only_fire_once(self):
        for x in (-20.9, -40):
            self.reset()
            for i, pos in enumerate([(-42, .2, -143), (x, .2, -90), (x, .2, -57), (-23, .2, -12)]):
                self.s['infected'].clear()
                self.assertEqual(self.move(i*6000, pos), [i+1])
                self.assertEqual(self.move(i*6000+5000, pos), [i+1])

    def test_story_priority_and_cap_include_survivors(self):
        self.s['infected'].extend([3]*7)
        self.calls['Offer'](5, 4, True)
        self.calls['Offer'](6, 3, False)
        self.assertEqual((self.s['queue'], self.s['left']), (5, 1))
        self.invoke('Send')
        self.calls['Offer'](7, 4, True)
        self.invoke('Send', now=500)
        self.assertEqual(self.s['infected'], [3]*7 + [5])

    def test_squad_sizes_scale_the_opening_burst(self):
        for count in (1, 2, 3):
            self.s['standing'] = [{}]*count
            self.calls['Offer'](5, 4, True)
            self.assertEqual(self.s['left'], count + 1)

    def test_shutter_backup_six_seconds_or_skipped_under_pressure(self):
        for stop in (False, True):
            self.reset()
            for ms in range(0, 6000, 500):
                self.move(ms, self.lobby, True)
            self.assertEqual(self.s['infected'], [5]*4)
            self.s['hardStop'] = stop
            self.move(6000, self.lobby, True)
            self.s['hardStop'] = False
            for ms in range(6500, 12000, 500):
                self.move(ms, self.lobby, True)
            self.assertEqual(self.s['infected'], [5]*4 + ([] if stop else [6]*3))

    def test_stairs_cancel_pending_spawns_and_skip_backup(self):
        self.move(0, self.lobby, True)
        self.move(500, self.stairs, True)
        self.move(6000, self.stairs, True)
        self.assertEqual(self.move(6500, self.lobby, True), [5])
        self.assertEqual(self.move(7000, self.roof), [5, 7])

    def test_no_debt_after_rejected_entrances(self):
        self.open = False
        self.move(0, self.lobby, True)
        self.open = True
        self.assertEqual(self.move(500, self.lobby, True), [])

    def test_short_retries_only_for_garage_backup_and_escape(self):
        for lane in range(1, 12):
            with self.subTest(lane=lane):
                self.reset()
                self.open = False
                self.calls['Offer'](lane, 1, False)
                self.invoke('Send')
                self.open = True
                self.invoke('Send', now=500)
                self.assertEqual(self.s['infected'], [])
                self.invoke('Send', now=1000)
                expected = [lane] if lane in (1, 6, 8) else []
                self.assertEqual(self.s['infected'], expected)
                self.assertEqual(self.s['queue'], 0)

    def test_three_retries_then_no_backlog(self):
        self.open = False
        self.calls['Offer'](1, 2, False)
        for ms in (0, 1000, 2000):
            self.invoke('Send', now=ms)
            self.assertEqual(self.s['queue'], 1)
            self.assertEqual(self.s['left'], 2)
            self.assertEqual(self.s['expire'], 4500)
        self.invoke('Send', now=3000)
        self.open = True
        self.invoke('Send', now=4000)
        self.assertEqual(self.s['queue'], 0)
        self.assertEqual(self.s['infected'], [])

    def test_retry_rechecks_cap_pressure_and_deadline(self):
        for reason in ('cap', 'knockdown', 'fade', 'relax', 'expired'):
            with self.subTest(reason=reason):
                self.reset()
                self.open = False
                self.calls['Offer'](8, 2, False)
                self.invoke('Send')
                self.open = True
                self.s['hardStop'] = reason == 'knockdown'
                self.s['phase'] = {'fade': 2, 'relax': 3}.get(reason, 0)
                if reason == 'cap':
                    self.s['infected'].extend([7]*self.s['cap'])
                self.invoke('Send', now=4500 if reason == 'expired' else 1000)
                self.assertEqual(self.s['queue'], 0)
                self.assertNotIn(8, self.s['infected'])
                self.s.update(phase=0, hardStop=False)
                self.s['infected'].clear()
                self.invoke('Send', now=5000)
                self.assertEqual(self.s['infected'], [])

    def test_stair_exit_cancels_blocked_backup(self):
        for ms in range(0, 6000, 500):
            self.move(ms, self.lobby, True)
        self.open = False
        self.move(6000, self.lobby, True)
        self.assertEqual(self.s['queue'], 6)
        self.open = True
        self.move(7000, self.stairs, True)
        self.assertEqual(self.s['queue'], 0)
        self.assertEqual(self.move(8000, self.lobby, True), [5]*4)

    def test_native_create_failure_is_not_a_visibility_retry(self):
        def failed(pos, rush):
            self.s['createFailed'] = True
            return False
        self.calls['SpawnOne'] = failed
        self.calls['Offer'](1, 2, False)
        self.invoke('Send')
        self.assertEqual(self.s['queue'], 0)
        self.assertEqual(self.s['left'], 0)

    def test_roof_cadence_ends_after_four_reinforcement_windows(self):
        for window, count in enumerate((4, 3, 3, 3, 3, 0)):
            self.s['infected'].clear()
            for ms in range(0, 15000, 500):
                self.move(window*15000 + ms, self.roof)
            self.assertEqual(self.s['infected'], [7]*count)

    def test_park_tower_and_safe_upper_pad(self):
        route = [(-17,.2,47), (-7,.2,62), (14,.2,77), (25.3,.3,100)]
        for i, pos in enumerate(route):
            self.move(i*6000, pos)
        self.assertEqual(self.s['infected'], [8, 9, 10, 11])
        self.move(18500, (25.3,33.6,116))
        self.assertEqual(self.move(19000, self.roof), [8, 9, 10, 11])
        for lane in range(1, 12):
            for x, y, z in self.calls['Entrances'](lane):
                self.assertLess(y, 10)
                self.assertFalse(22 < x < 29 and z > 111)

    def test_late_arrival_on_other_lane_cannot_rearm_intro(self):
        self.move(0, (-20.9, .2, -68))
        self.move(5500, (-40, .2, -90))
        self.move(11000, (-42, .2, -145))
        self.assertEqual(self.s['infected'], [3])

    def test_lone_player_on_d2_does_not_end_ground_encounter(self):
        team = [dict(Position=dict(zip('XYZ', p))) for p in
                [(25.3, 33.6, 116), (25.3, .3, 100), (25.3, .3, 100)]]
        self.invoke('Encounters', now=7000, standing=team, opened=True)
        self.assertFalse(self.s['padClear'])
        self.assertEqual(self.s['queue'], 11)
        self.invoke('Encounters', now=7500, standing=team[:1], opened=True)
        self.assertTrue(self.s['padClear'])
        self.assertEqual(self.s['queue'], 0)
