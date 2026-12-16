import io
import os
import json
import unittest
from unittest.mock import patch
from live import top_games, fetch_games


def sample(app, minutes):
    return {"appid": app, "name": "Test " + str(app), "playtime_2weeks": minutes}


class TestSteam(unittest.TestCase):
    def test_four_most_played(self):
        games = [sample(i, m) for i, m in enumerate([30, 200, 150, 40, 50, 600], 1)]
        result = top_games({"games": games})
        self.assertEqual([r["id"] for r in result], [6, 2, 3, 5])
        self.assertEqual([r["minutes"] for r in result], [600, 200, 150, 50])

    def test_missing_and_zero(self):
        rows = top_games({"games": [sample(2, 0), sample(7, 55)]})
        self.assertEqual(rows, [dict(id=7, name="Test 7", minutes=55)])

    def test_no_fallback_to_lifetime(self):
        with self.assertRaises(ValueError):
            top_games({"games":[sample(1,22),{"appid":2,"playtime_forever":9999}]})
        self.assertEqual(top_games({"games":[dict(sample(1,22),playtime_forever=9999)]})[0]["minutes"],22)

    @patch.dict(os.environ, STEAM_USER_ID="1")
    def test_other_account(self):
        with self.assertRaises(ValueError):
            fetch_games()

    def test_empty(self):
        self.assertEqual(top_games({"total_count": 0}), [])
        self.assertEqual(top_games({"games": []}), [])

    def test_private_or_unavailable(self):
        for case in [None, {}, {"total_count": 2}, {"games": [{"appid": 4}]}]:
            with self.assertRaises(ValueError):
                top_games(case)

    def test_new_game_and_ties(self):
        first = top_games({"games": [sample(5, 5), sample(3, 5), sample(5, 4)]})
        self.assertEqual([r["id"] for r in first], [3, 5])
        self.assertEqual(top_games({"games": [sample(9, 6)]})[0]["id"], 9)

    @patch.dict(os.environ, STEAM_TOKEN="offline", STEAM_USER_ID="76561198757948588")
    @patch("live.urllib.request.urlopen")
    def test_single_request(self, request):
        request.return_value = io.BytesIO(json.dumps(
            {"response": {"games": [sample(7, 66)]}}).encode())
        self.assertEqual(fetch_games()[0]["minutes"], 66)
        request.assert_called_once()
        self.assertIn("GetRecentlyPlayedGames/v1/", request.call_args.args[0])
        self.assertIn("count=0", request.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
