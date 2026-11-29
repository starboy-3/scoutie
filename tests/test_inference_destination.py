"""Outbound model requests cannot choose arbitrary hosts or follow redirects."""
import io
import json
import unittest
from unittest.mock import MagicMock, patch

from app import server


class InferenceDestinationTests(unittest.TestCase):
    def test_cloud_destination_is_fixed(self):
        cfg = {"deployment_id": "deployed", "base_url": "https://inference.distillabs.ai/v1"}
        with patch.object(server, "HTTPSConnection") as connect:
            server.inference_connection(cfg, 150)
            connect.assert_called_once_with("inference.distillabs.ai", timeout=150)

    def test_local_destination_is_explicit(self):
        with patch.object(server, "HTTPConnection") as connect:
            server.inference_connection({"base_url": "http://127.0.0.1:8000/v1"}, 3)
            connect.assert_called_once_with("127.0.0.1", 8000, timeout=3)

    def test_arbitrary_and_confusing_destinations_are_rejected(self):
        urls = ["http://169.254.169.254/latest/meta-data", "file:///etc/passwd",
                "https://inference.distillabs.ai.evil.example/v1",
                "https://inference.distillabs.ai@evil.example/v1",
                "https://inference.distillabs.ai/v1?redirect=elsewhere",
                "https://inference.distillabs.ai:8443/v1", "http://127.0.0.1:9000/v1"]
        for url in urls:
            for deployed in (None, "deployed"):
                with self.subTest(url=url, deployed=deployed), self.assertRaises(server.AppError):
                    server.inference_connection({"base_url": url, "deployment_id": deployed}, 1)

    def test_provider_redirect_is_not_followed(self):
        conn = MagicMock()
        conn.getresponse.return_value.status = 307
        with patch.object(server, "inference_connection", return_value=conn):
            with self.assertRaises(server.ProviderError):
                server.inference_json({}, payload={"messages": []}, key="test-only", timeout=1)
        self.assertEqual(conn.request.call_count, 1)
        self.assertEqual(conn.request.call_args.args[:2], ("POST", "/v1/chat/completions"))
        conn.close.assert_called_once()

    def test_prompt_urls_stay_in_body(self):
        conn = MagicMock()
        response = io.BytesIO(b'{"choices": []}')
        response.status = 200
        conn.getresponse.return_value = response
        payload = {"messages": [{"role": "user", "content": "http://169.254.169.254/"}]}
        with patch.object(server, "inference_connection", return_value=conn):
            self.assertEqual(server.inference_json({}, payload=payload, key="test-only", timeout=1), {"choices": []})
        self.assertEqual(conn.request.call_args.args[:2], ("POST", "/v1/chat/completions"))
        self.assertEqual(json.loads(conn.request.call_args.kwargs["body"]), payload)
        conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
