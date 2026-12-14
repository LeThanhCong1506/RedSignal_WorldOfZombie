"""Offline FC starter inventory checks. Native inventory and clock calls are mocked."""
from pathlib import Path
import ast
import os
import re
import unittest
from test_director65 import body, run

root = Path(__file__).resolve().parents[2]
if not (root / "Assets/RedSignal/Gameplay/DQStarterLoadout.fcg").is_file():
    root = root.parent / "RedSignal_WorldOfZombie"
fc = Path(os.getenv('RS_LOADOUT_FCG', root / "Assets/RedSignal/Gameplay/DQStarterLoadout.fcg")).read_text(encoding='utf-8-sig')


def prepare():
    # The shared restricted FC evaluator supports only simple statements.
    # Evaluate one 200ms iteration at a time, with the scheduler outside the block.
    code = fc.replace("async func", "func").replace("wait ", "").replace("<Weapon>", "")
    code = code.replace("Lists.Remove", "Remove").replace("continue", "return false")
    code = re.sub(r'(?m)^([ \t]*)Log(Info|Warning)\(.*$', r'\1Note("\2")', code)
    code = re.sub(r'GetEquipments\(p, EquipmentSlotType.(\w+), out var (\w+), out var \w+\)',
                  r'\2 = GetEquipments(p, "\1")', code)
    code = re.sub(r'(AddItem|SwitchWeapon)\(([^\n]+), out var (\w+)\)', r'\3 = \1(\2)', code)
    return body(code, "Prepare")


class Starter(unittest.TestCase):
    def trial(self, *, a=None, b=None, held=None, main=None, reserve=0, delay=1, fail=0, active=True,
              monster=False, startup=0, roster_delay=0, switch_delay=0, reject_grant=False, count=0):
        calls_log = []
        p = dict(HP=200, PlayerStatus=1, CurrentItemInHand=held, MainWeapon=main, IsMonster=monster)
        slots = dict(PrimaryWeaponA=a, PrimaryWeaponB=b)
        s = dict(p=p, active=active, epoch=1, ticket=1, pending=[p], served=[], true=True, false=False,
                 PlayerStateType={'Alive': 1}, SwitchEquipSlot={k:k for k in slots}, Weapon='Weapon',
                 ItemIDType=dict(M4A1='starter', ARAmmo='ammo'), reserve=reserve)
        s['nil'] = None
        s.update(count=count, notes=[])
        held_code = body(fc, 'Held')

        def add(player, item, count):
            calls_log.append((item, count))
            if item == 'starter':
                if reject_grant:
                    return []
                s['delivery'] = s['attempt'] + delay
                s['count'] += 1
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
            if switch_delay:
                s['confirm'] = s['attempt'] + switch_delay
                s['selection'] = slots[slot]
            else:
                player['CurrentItemInHand'] = slots[slot]
            return True

        calls = dict(WaitForMillisecond=lambda ms: self.assertEqual(ms,200),
                     GetAllPlayers=lambda:[] if tick < roster_delay else [p], Contain=lambda xs,x:x in xs,
                     Remove=list.remove, Append=list.append, Length=len,
                     GetEquipments=read, GetItemCount=lambda p,item:s['reserve'] if item=='ammo' else s['count'],
                     AddItem=add, SwitchWeapon=switch, Note=s['notes'].append,
                     Held=lambda p,item:run(held_code, dict(p=p,item=item,nil=None), {}),
                     HasComponent=lambda it,typ:'ItemID' in it, typeof=lambda t:t)
        code = prepare()
        loop = next(i for i,node in enumerate(code) if isinstance(node, ast.While))
        run(code[:loop], s, calls)
        for tick in range(code[loop].test.comparators[0].value):
            p['PlayerStatus'] = int(tick >= startup)
            if tick == s.get('confirm'):
                p['MainWeapon'] = s['selection']
            result = run(code[loop].body, s, calls)
            if result is ast.Break:
                run(code[loop+1:], s, calls)
                break
            if result:
                break
        else:
            run(code[loop+1:], s, calls)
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

    def test_existing_primary_in_second_slot_seen_by_main_only(self):
        b = dict(ItemID='other')
        log,s = self.trial(a=dict(ItemID='starter'), b=b, main=b)
        self.assertEqual(log, [])
        self.assertEqual(s['served'], [s['p']])

    def test_main_visible_before_slots(self):
        log,s = self.trial(main=dict(ItemID='other'))
        self.assertEqual(log, [])
        self.assertEqual(s['served'], [s['p']])
        self.assertFalse(s['seenSlot'])

    def test_roster_can_arrive_late(self):
        log,s = self.trial(roster_delay=40, startup=50)
        self.assertEqual(s['served'], [s['p']])
        self.assertEqual(log.count(('starter',1)), 1)
        self.assertNotIn('Warning',s['notes'])

    def test_missing_component_does_not_block_switch(self):
        log,s = self.trial(b={'opaque':1})
        self.assertEqual(log, [('select','PrimaryWeaponB')])
        self.assertEqual(s['served'], [s['p']])

    def test_late_player_and_delayed_main_dont_restart_switch(self):
        log,s = self.trial(startup=27, delay=5, switch_delay=7)
        self.assertEqual(log, [('starter',1), ('ammo',90), ('select','PrimaryWeaponA')])
        self.assertEqual(s['served'], [s['p']])
        self.assertNotIn('Warning',s['notes'])

    def test_timeout_is_not_confirmation(self):
        log,s = self.trial(fail=100)
        self.assertFalse(s['served'] or s['pending'] or s['accepted'])
        self.assertTrue(s['seenSlot'])
        self.assertEqual(s['notes'].count('Warning'), 1)
        self.assertLessEqual(s['selections'], 13)
        self.assertEqual(log.count(('starter',1)), 1)

    def test_accepted_switch_without_held_item_is_not_confirmation(self):
        log,s = self.trial(switch_delay=100)
        self.assertTrue(s['accepted'])
        self.assertFalse(s['served'] or s['pending'])
        self.assertEqual(s['notes'].count('Warning'), 1)
        self.assertLessEqual(s['selections'], 5)

    def test_no_reissue_during_slot_delay_and_empty_grant_bounded(self):
        self.assertEqual(self.trial(delay=100)[0], [('starter',1)])
        self.assertEqual(self.trial(count=1)[0], [])
        self.assertEqual(self.trial(reject_grant=True)[0], [('starter',1)]*2)
        self.assertEqual(self.trial(startup=100)[0], [])
