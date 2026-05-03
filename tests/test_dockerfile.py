import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCKERFILE = ROOT / "Dockerfile"


class DockerfileTests(unittest.TestCase):
    def test_builds_opencode_from_feature_branch(self) -> None:
        content = DOCKERFILE.read_text()

        self.assertIn('ARG OPENCODE_GIT_OWNER="ramonpaolo"', content)
        self.assertIn('ARG OPENCODE_GIT_REF="feat/subpath-support"', content)
        self.assertIn('git clone --depth 1 --branch "${OPENCODE_GIT_REF}" "https://github.com/${OPENCODE_GIT_OWNER}/opencode.git" /tmp/opencode-src', content)
        self.assertIn('bun install --frozen-lockfile', content)
        self.assertIn('bun run --cwd packages/opencode build --single --skip-install', content)
        self.assertIn("find /tmp/opencode-src/packages/opencode/dist -path '*/bin/opencode' -type f", content)
        self.assertNotIn('npm install -g opencode-ai@latest', content)

    def test_builds_nanobot_from_main_repository_checkout(self) -> None:
        content = DOCKERFILE.read_text()

        self.assertIn('ARG NANOBOT_GIT_OWNER="HKUDS"', content)
        self.assertIn('ARG NANOBOT_GIT_REF="main"', content)
        self.assertIn('git clone --depth 1 --branch "${NANOBOT_GIT_REF}" "https://github.com/${NANOBOT_GIT_OWNER}/nanobot.git" /tmp/nanobot-src', content)
        self.assertIn('python3 -m pip install --no-cache-dir "${NANOBOT_SRC_DIR}"', content)
        self.assertIn('npm install', content)
        self.assertNotIn('base: "/nanobot/"', content)


if __name__ == "__main__":
    unittest.main()
