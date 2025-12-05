import unittest
import asyncio
from unittest.mock import MagicMock, AsyncMock
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.parser import ChatParser

class TestChatParserEnhanced(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.parser = ChatParser(self.mock_client)

    def test_create_storage_group(self):
        # Mock client call for CreateChannelRequest
        async def mock_call(request):
            mock_result = MagicMock()
            mock_chat = MagicMock()
            mock_chat.id = 12345
            mock_result.chats = [mock_chat]
            return mock_result

        self.mock_client = AsyncMock()
        self.mock_client.side_effect = mock_call
        self.parser.client = self.mock_client

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            group = loop.run_until_complete(self.parser.create_storage_group("test_chat"))
            self.assertIsNotNone(group)
            self.assertEqual(group.id, 12345)
        finally:
            loop.close()

    def test_save_to_group_batching(self):
        # Mock client send_message
        self.mock_client.send_message = AsyncMock()
        
        usernames = [f"user{i}" for i in range(100)] # 100 users
        group_entity = MagicMock()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.parser.save_to_group(group_entity, usernames))
        finally:
            loop.close()

        # Should be called 3 times: 45, 45, 10
        self.assertEqual(self.mock_client.send_message.call_count, 3)

if __name__ == '__main__':
    unittest.main()
