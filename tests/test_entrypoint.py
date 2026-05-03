import json
import os
import pathlib
import stat
import subprocess
import tempfile
import textwrap
import time
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
ENTRYPOINT = ROOT / "docker" / "entrypoint.sh"


class EntrypointTests(unittest.TestCase):
    def test_bootstraps_nanobot_config_and_starts_background_services(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = pathlib.Path(tmp_dir)
            bin_dir = temp_root / "bin"
            home_dir = temp_root / "home"
            log_dir = temp_root / "logs"
            state_dir = temp_root / "state"
            nanobot_src_dir = temp_root / "nanobot-src" / "webui"
            workspace_dir = temp_root / "workspace"

            for path in (bin_dir, home_dir, log_dir, state_dir, nanobot_src_dir, workspace_dir):
                path.mkdir(parents=True, exist_ok=True)

            self._write_executable(
                bin_dir / "nanobot",
                f"""#!/bin/sh
                printf '%s\n' "$*" > "{state_dir / 'nanobot.args'}"
                sleep 0.1
                """,
            )
            self._write_executable(
                bin_dir / "opencode",
                f"""#!/bin/sh
                printf '%s\n' "$*" > "{state_dir / 'opencode.args'}"
                sleep 0.1
                """,
            )
            self._write_executable(
                bin_dir / "npm",
                f"""#!/bin/sh
                printf '%s\n' "$*" > "{state_dir / 'npm.args'}"
                printf '%s\n' "$NANOBOT_API_URL" > "{state_dir / 'npm.api_url'}"
                sleep 0.1
                """,
            )
            self._write_executable(
                bin_dir / "nginx",
                f"""#!/bin/sh
                printf '%s\n' "$*" > "{state_dir / 'nginx.args'}"
                exit 0
                """,
            )

            env = os.environ.copy()
            env.update(
                {
                    "HOME": str(home_dir),
                    "PATH": f"{bin_dir}:{env['PATH']}",
                    "SERVICE_LOG_DIR": str(log_dir),
                    "OPENCODE_PORT": "4096",
                    "NANOBOT_PORT": "18790",
                    "NANOBOT_WS_PORT": "18791",
                    "NANOBOT_SRC_DIR": str(temp_root / "nanobot-src"),
                    "WORKSPACE_DIR": str(workspace_dir),
                }
            )

            subprocess.run(
                [str(ENTRYPOINT)],
                check=True,
                cwd=ROOT,
                env=env,
            )

            config = json.loads((home_dir / ".nanobot" / "config.json").read_text())
            websocket = config["channels"]["websocket"]

            self.assertTrue(websocket["enabled"])
            self.assertEqual(websocket["host"], "127.0.0.1")
            self.assertEqual(websocket["port"], 18791)
            self.assertEqual(websocket["path"], "/")
            self.assertNotIn("token_issue_path", websocket)

            self._wait_for_file(state_dir / "nanobot.args")
            self._wait_for_file(state_dir / "opencode.args")
            self._wait_for_file(state_dir / "npm.args")
            self._wait_for_file(state_dir / "npm.api_url")

            self.assertIn("gateway", (state_dir / "nanobot.args").read_text())
            self.assertIn("web --hostname 127.0.0.1 --port 4096 --base-path /opencode", (state_dir / "opencode.args").read_text())
            self.assertEqual((state_dir / "npm.args").read_text().strip(), "run dev")
            self.assertEqual((state_dir / "npm.api_url").read_text().strip(), "http://127.0.0.1:18791")
            self.assertEqual((state_dir / "nginx.args").read_text().strip(), "-g daemon off;")

    @staticmethod
    def _write_executable(path: pathlib.Path, body: str) -> None:
        path.write_text(textwrap.dedent(body))
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    @staticmethod
    def _wait_for_file(path: pathlib.Path, timeout_s: float = 1.0) -> None:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if path.exists():
                return
            time.sleep(0.02)
        raise AssertionError(f"expected file was not created: {path}")


if __name__ == "__main__":
    unittest.main()
