import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPOSE = ROOT / "docker-compose.yml"


class DockerComposeTests(unittest.TestCase):
    def test_has_local_development_service(self) -> None:
        content = COMPOSE.read_text()

        self.assertIn("services:", content)
        self.assertIn("app:", content)
        self.assertIn("build:", content)
        self.assertIn("context: .", content)
        self.assertIn("dockerfile: Dockerfile", content)
        self.assertIn('- "${HOST_PORT:-8080}:80"', content)
        self.assertIn("GIT_TOKEN: ${GIT_TOKEN:-}", content)
        self.assertIn("OPENROUTER_API_KEY: ${OPENROUTER_API_KEY:-}", content)
        self.assertIn("OPENAI_API_KEY: ${OPENAI_API_KEY:-}", content)


if __name__ == "__main__":
    unittest.main()
