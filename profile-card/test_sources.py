import datetime as dt
import unittest
from shuffle import choose, route_for
from sources import select_people, favorites
from unittest.mock import patch

class TestCollections(unittest.TestCase):
    def test_follows_anilist_reordering(self):
        ids = [999, 188783, 8, 312796, 120649, 302094, 5, 3, 2, 1]
        for order in [ids,ids[::-1],ids[:3],[]]:
            nodes = [{"id":i} for i in order]
            self.assertEqual([n["id"] for n,_ in select_people(nodes)], order[:8])

    @patch("sources.read")
    def test_only_fetch_first_eight(self, read):
        read.return_value = b'{"data":{"User":{"favourites":{"characters":{"nodes":[{"id":3},{"id":2}]}}}}}'
        self.assertEqual(favorites(),[{"id":3},{"id":2}])
        read.assert_called_once()
        payload = read.call_args.args[1]
        self.assertEqual(payload["variables"]["limit"], 8)
        self.assertIn("characters(page:1,perPage:$limit)", payload["query"])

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
