import os
import pathlib
import subprocess
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "docker" / "git-askpass.sh"


class GitAskpassTests(unittest.TestCase):
    def test_returns_github_pat_credentials(self) -> None:
        env = os.environ.copy()
        env["GIT_TOKEN"] = "ghp_test_token"

        username = subprocess.run(
            [str(SCRIPT), "Username for 'https://github.com':"],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        password = subprocess.run(
            [str(SCRIPT), "Password for 'https://github.com':"],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )

        self.assertEqual(username.stdout.strip(), "x-access-token")
        self.assertEqual(password.stdout.strip(), "ghp_test_token")


if __name__ == "__main__":
    unittest.main()
