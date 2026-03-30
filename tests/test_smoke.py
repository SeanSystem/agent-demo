import unittest
from agent_demo import hello

class TestSmoke(unittest.TestCase):
    def test_hello(self) -> None:
        self.assertEqual(hello(), "Hello from agent_demo")
