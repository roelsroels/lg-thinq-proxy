import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("proxy", pathlib.Path(__file__).resolve().parents[1] / "lg-thinq-proxy.py")
proxy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proxy)


class ProxyTests(unittest.TestCase):
    def test_wake(self):
        raw = bytes.fromhex("020000000001")
        self.assertEqual(proxy.wake_packet("02:00:00:00:00:01"), b"\xff"*6 + raw*16 + b"\x00"*6 + b"THINQ")
        self.assertEqual(len(proxy.wake_packet("02:00:00:00:00:01")), 113)
        with self.assertRaises(ValueError):
            proxy.wake_packet("00")

    def test_search(self):
        self.assertEqual(proxy.search_target(b'M-SEARCH * HTTP/1.1\r\nMAN: "ssdp:discover"\r\nST: test\r\n\r\n'), "test")
        self.assertIsNone(proxy.search_target(b"NOTIFY * HTTP/1.1"))
        self.assertIsNone(proxy.search_target(b"M-SEARCH * HTTP/1.1\r\nST: test"))

    def test_response(self):
        result = proxy.response("192.0.2.1", "test", {"port": 1524, "uuid": "example", "server": "test"}, 1800)
        self.assertIn(b"Location: http://192.0.2.1:1524/\r\n", result)
        self.assertTrue(result.endswith(b"\r\n\r\n"))

    def test_limit(self):
        limiter = proxy.RateLimiter(2)
        self.assertTrue(limiter.allow("a"))
        self.assertTrue(limiter.allow("a"))
        self.assertFalse(limiter.allow("a"))
        self.assertTrue(limiter.allow("b"))


if __name__ == "__main__":
    unittest.main()
