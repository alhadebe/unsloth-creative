# SPDX-License-Identifier: AGPL-3.0-only
import asyncio
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "overlay")]
from apply_overlay import replace_once
from creative_policy import CreativePolicy, disabled


class Anchors(unittest.TestCase):
    def test_exact_anchor(self):
        self.assertEqual(replace_once("abc", "b", "x", "test"), "axc")

    def test_drift_or_duplicate_fails_closed(self):
        for text in ("abc", "xx"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                replace_once(text, "x", "z", "test")


class Policy(unittest.TestCase):
    def test_blocked_features(self):
        for path in ("/api/train", "/api/train/run", "/api/data-recipe", "/api/export",
                     "/v1/chat/completions", "/v1/responses", "/v1/messages",
                     "/v1/fine_tuning/jobs", "/api/inference/chat/completions", "/mcp"):
            with self.subTest(path=path):
                self.assertTrue(disabled(path, "POST"))

    def test_retains_shared_and_media(self):
        for path in ("/api/auth/login", "/api/health", "/api/models", "/api/inference/images/generate",
                     "/api/inference/audio", "/api/inference/video", "/api/library",
                     "/v1/images/generations", "/v1/audio/speech", "/v1/videos",
                     "/v1/models", "/api/whisper", "/api/engines", "/api/train-other"):
            with self.subTest(path=path):
                self.assertFalse(disabled(path, "POST"))

    def test_update_guard(self):
        self.assertFalse(disabled("/api/llama/update", "GET"))
        self.assertTrue(disabled("/api/llama/update", "POST"))

    def test_asgi_response_and_pass_through(self):
        async def exercise(path):
            messages = []
            async def send(message):
                messages.append(message)
            async def receive():
                return {"type": "http.request", "body": b""}
            async def downstream(scope, receive, send):
                await send({"type": "http.response.start", "status": 200, "headers": []})
                await send({"type": "http.response.body", "body": b"original"})
            await CreativePolicy(downstream)({"type": "http", "path": path, "method": "POST"}, receive, send)
            return messages
        denied = asyncio.run(exercise("/v1/chat/completions"))
        self.assertEqual(denied[0]["status"], 404)
        self.assertIn("Not available", json.loads(denied[1]["body"])["detail"])
        allowed = asyncio.run(exercise("/v1/images/generations"))
        self.assertEqual(allowed[0]["status"], 200)
        self.assertEqual(allowed[1]["body"], b"original")


if __name__ == "__main__":
    unittest.main()
