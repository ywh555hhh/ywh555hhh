import datetime as dt
import unittest
from shuffle import choose, route_for
from sources import PINS, select_people

class TestCollections(unittest.TestCase):
    def test_pins_and_replacements(self):
        nodes = {i:{"id":i} for i,_ in reversed(PINS)}
        nodes[999] = {"id":999}
        self.assertEqual([n["id"] for n,_ in select_people(nodes)], [i for i,_ in PINS])
        del nodes[PINS[0][0]]
        self.assertEqual([n["id"] for n,_ in select_people(nodes)], [999]+[i for i,_ in PINS[1:]])

    def test_daily_draw(self):
        d = dt.date(2026, 1, 1)
        catalog = [f"family{i}_pose{j}" for i in range(19) for j in range(3)]
        yesterday = set()
        for k in range(60):
            selected = choose(d+dt.timedelta(days=k),catalog)
            self.assertEqual(len(set(selected)),8)
            self.assertFalse(yesterday.intersection(selected))
            yesterday=set(selected)
        self.assertNotEqual(route_for(d)[0],route_for(d+dt.timedelta(days=1))[0])
        self.assertEqual(route_for(d)[1][0],route_for(d)[1][-1])
