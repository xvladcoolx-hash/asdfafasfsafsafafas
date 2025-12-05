import unittest
import asyncio
from unittest.mock import MagicMock, AsyncMock
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.parser import ChatParser

class TestChatParser(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.parser = ChatParser(self.mock_client)

    def test_save_to_file(self):
        usernames = ["user1", "user2", "user3"]
        filename = "test_parsed.txt"
        
        filepath = self.parser.save_to_file(usernames, filename)
        
        self.assertTrue(os.path.exists(filepath))
        
        with open(filepath, 'r') as f:
            content = f.read().splitlines()
            self.assertEqual(content, usernames)
            
        # Cleanup
        os.remove(filepath)

    def test_parse_chat_logic(self):
        # Mock user objects
        user1 = MagicMock()
        user1.username = "valid_user"
        user1.bot = False
        
        user2 = MagicMock()
        user2.username = None # Should be ignored
        user2.bot = False
        
        user3 = MagicMock()
        user3.username = "bot_user"
        user3.bot = True # Should be ignored

        # Mock iter_participants
        async def mock_iter_participants(*args, **kwargs):
            for user in [user1, user2, user3]:
                yield user

        self.mock_client.iter_participants = mock_iter_participants

        # Run async test
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        usernames = loop.run_until_complete(self.parser.parse_chat("test_chat"))
        loop.close()

        self.assertEqual(usernames, ["valid_user"])

if __name__ == '__main__':
    unittest.main()
