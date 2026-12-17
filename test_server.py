import unittest
from unittest.mock import Mock, patch

import server


class GameTests(unittest.TestCase):
    def setUp(self):
        server.app.config.update(TESTING=True, OFFLINE=True)
        self.client = server.app.test_client()

    def new_round(self, tribe):
        with patch.object(server.random, "choice", return_value=tribe):
            return self.client.get("/")

    def test_two_rounds_in_offline_mode_never_fetch_and_count_wins(self):
        with patch.object(server.requests, "get") as fetch:
            page = self.new_round("goblin")
            self.assertIn(b"Haste", page.data)
            result = self.client.post("/guess", data={"tribe": "goblin"})
            self.assertIn(b"one imaginary tribe token", result.data)
            self.assertIn(b"1 correct guesses", result.data)
            repeated = self.client.post("/guess", data={"tribe": "goblin"})
            self.assertEqual(repeated.status_code, 302)
            self.new_round("elf")
            result = self.client.post("/guess", data={"tribe": "elf"})
            self.assertIn(b"2 correct guesses", result.data)
        fetch.assert_not_called()

    def test_wrong_and_empty_guess_remain_playable(self):
        self.new_round("elf")
        self.assertEqual(self.client.post("/guess").status_code, 200)
        wrong = self.client.post("/guess", data={"tribe": "dragon"})
        self.assertIn(b"Try Again", wrong.data)

    def test_network_failure_does_not_lose_a_correct_guess(self):
        server.app.config["OFFLINE"] = False
        self.new_round("elf")
        with patch.object(server.requests, "get", side_effect=server.requests.Timeout):
            result = self.client.post("/guess", data={"tribe": "elf"})
        self.assertIn(b"Card image unavailable", result.data)
        self.assertIn(b"1 correct guesses", result.data)

    def test_supported_live_reward_reads_split_face_image(self):
        response = Mock(**{"json.return_value": {
            "card_faces": [{"image_uris": {"normal": "https://example.invalid/sample.jpg"}}],
            "colors": ["G"],
        }})
        with patch.object(server.requests, "get", return_value=response) as fetch:
            image, colors = server.get_random_card_image_url("elf")
        self.assertEqual(image, "https://example.invalid/sample.jpg")
        self.assertEqual(colors, ["G"])
        self.assertEqual(fetch.call_args.kwargs["timeout"], 6)
        self.assertEqual(fetch.call_args.kwargs["params"]["q"], "type:creature type:elf")
