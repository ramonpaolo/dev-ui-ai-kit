import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "docker" / "nginx.conf"


class NginxConfigTests(unittest.TestCase):
    def test_exposes_only_prefixed_public_routes(self) -> None:
        content = CONFIG.read_text()

        self.assertIn("listen 80;", content)
        self.assertIn("location = /opencode", content)
        self.assertIn("location /opencode/", content)
        self.assertIn("location / {", content)
        self.assertIn("proxy_pass http://127.0.0.1:4096;", content)
        self.assertIn("proxy_pass http://127.0.0.1:5173;", content)
        self.assertNotIn("location = /nanobot", content)
        self.assertNotIn("location /nanobot/", content)
        self.assertNotIn("/nanobot/ws", content)
        self.assertNotIn("proxy_redirect ~^(/.*)$ /nanobot$1;", content)

    def test_opencode_uses_native_base_path_proxy(self) -> None:
        content = CONFIG.read_text()

        opencode_block = content.split("location /opencode/ {")[1].split("location / {")[0]

        self.assertNotIn("rewrite ^/opencode", opencode_block)
        self.assertNotIn("sub_filter", opencode_block)
        self.assertNotIn("proxy_hide_header Content-Security-Policy;", opencode_block)

    def test_nanobot_root_proxies_to_dev_server(self) -> None:
        content = CONFIG.read_text()

        root_block = content.split("location / {")[1].split("}", 1)[0]

        self.assertIn("proxy_pass http://127.0.0.1:5173;", root_block)
        self.assertIn("proxy_set_header Host $proxy_host;", root_block)
        self.assertNotIn("proxy_set_header Host $host;", root_block)
        self.assertIn("proxy_set_header Upgrade $http_upgrade;", root_block)
        self.assertIn("proxy_set_header Connection $connection_upgrade;", root_block)


if __name__ == "__main__":
    unittest.main()
