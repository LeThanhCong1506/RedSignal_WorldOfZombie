"""Offline FC starter inventory checks. Native inventory and clock calls are mocked."""
from pathlib import Path
import ast
import re
import unittest
from test_director65 import body, run

root = Path(__file__).resolve().parents[2]
if not (root / "Assets/RedSignal/Gameplay/DQStarterLoadout.fcg").is_file():
    root = root.parent / "RedSignal_WorldOfZombie"
fc = (root / "Assets/RedSignal/Gameplay/DQStarterLoadout.fcg").read_text(encoding='utf-8-sig')


def prepare():
    # The shared restricted FC evaluator supports only simple statements.
    # Evaluate one 200ms iteration at a time, with the scheduler outside the block.
    code = fc.replace("async func", "func").replace("wait ", "").replace("<Weapon>", "")
    code = code.replace("Lists.Remove", "Remove").replace("continue", "return false")
    code = re.sub(r'GetEquipments\(p, EquipmentSlotType.(\w+), out var (\w+), out var \w+\)',
                  r'\2 = GetEquipments(p, "\1")', code)
    code = re.sub(r'(AddItem|SwitchWeapon)\(([^\n]+), out var (\w+)\)', r'\3 = \1(\2)', code)
    return body(code, "Prepare")


class Starter(unittest.TestCase):
    def trial(self, *, a=None, b=None, held=None, reserve=0, delay=1, fail=0, active=True, monster=False):
        calls_log = []
        p = dict(HP=200, PlayerStatus=1, CurrentItemInHand=held, IsMonster=monster)
        slots = dict(PrimaryWeaponA=a, PrimaryWeaponB=b)
        s = dict(p=p, active=active, epoch=1, ticket=1, pending=[p], served=[], true=True, false=False,
                 PlayerStateType={'Alive': 1}, SwitchEquipSlot={k:k for k in slots}, Weapon='Weapon',
                 ItemIDType=dict(M4A1='starter', ARAmmo='ammo'), reserve=reserve)
        s['nil'] = None

        def add(player, item, count):
            calls_log.append((item, count))
            if item == 'starter':
                s['delivery'] = s['attempt'] + delay
            else:
                s['reserve'] += count
            return [item]

        def read(player, slot):
            if s.get('delivery') == s['attempt']:
                slots['PrimaryWeaponA'] = dict(ItemID='starter')
            return slots[slot]

        def switch(player, slot):
            nonlocal fail
            calls_log.append(('select', slot))
            if fail > 0:
                fail -= 1
                return False
            player['CurrentItemInHand'] = slots[slot]
            return True

        calls = dict(WaitForMillisecond=lambda ms: self.assertEqual(ms,200),
                     GetAllPlayers=lambda:[p], Contain=lambda xs,x:x in xs,
                     Remove=list.remove, Append=list.append, Length=len,
                     GetEquipments=read, GetItemCount=lambda p,item:s['reserve'] if item=='ammo' else 0,
                     AddItem=add, SwitchWeapon=switch, Confirm=lambda p,item:p['CurrentItemInHand']==item,
                     HasComponent=lambda it,typ:'ItemID' in it, typeof=lambda t:t)
        code = prepare()
        loop = next(i for i,node in enumerate(code) if isinstance(node, ast.While))
        run(code[:loop], s, calls)
        for _ in range(code[loop].test.comparators[0].value):
            if run(code[loop].body, s, calls):
                break
        return calls_log, s

    def test_empty_loadout_delayed_slot_and_switch(self):
        log,s = self.trial(delay=4, fail=2)
        self.assertEqual(log, [('starter',1), ('ammo',90)]+[('select','PrimaryWeaponA')]*3)
        self.assertEqual(s['served'], [s['p']])
        self.assertFalse(s['pending'])

    def test_existing_second_slot(self):
        self.assertEqual(self.trial(b=dict(ItemID='other'))[0], [('select','PrimaryWeaponB')])

    def test_keeps_active_primary(self):
        b = dict(ItemID='other')
        self.assertEqual(self.trial(a=dict(ItemID='starter'),b=b,held=b)[0], [])

    def test_only_missing_reserve(self):
        item = dict(ItemID='starter')
        self.assertEqual(self.trial(a=item,held=item,reserve=61)[0], [('ammo',29)])
        self.assertEqual(self.trial(a=item,held=item,reserve=110)[0], [])

    def test_cancellation_and_monsters(self):
        self.assertEqual(self.trial(active=False)[0], [])
        self.assertEqual(self.trial(monster=True)[0], [])
