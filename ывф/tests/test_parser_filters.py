import unittest
import asyncio
from unittest.mock import MagicMock, AsyncMock
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.parser import ChatParser

class TestChatParserFilters(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.parser = ChatParser(self.mock_client)

    def test_filter_premium(self):
        # User 1: Premium
        u1 = MagicMock()
        u1.username = "premium_user"
        u1.premium = True
        u1.bot = False
        
        # User 2: Regular
        u2 = MagicMock()
        u2.username = "regular_user"
        u2.premium = False
        u2.bot = False

        async def mock_iter(*args, **kwargs):
            for u in [u1, u2]:
                yield u
        self.mock_client.iter_participants = mock_iter

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Test Premium Only
        res_prem = loop.run_until_complete(self.parser.parse_chat("chat", filters={'premium': True}))
        self.assertEqual(res_prem, ["premium_user"])
        
        # Test Non-Premium Only
        res_reg = loop.run_until_complete(self.parser.parse_chat("chat", filters={'premium': False}))
        self.assertEqual(res_reg, ["regular_user"])
        
        loop.close()

    def test_filter_gender(self):
        # User 1: Female (ends with a)
        u1 = MagicMock()
        u1.username = "anna"
        u1.first_name = "Anna"
        u1.bot = False
        
        # User 2: Male (ends with n)
        u2 = MagicMock()
        u2.username = "ivan"
        u2.first_name = "Ivan"
        u2.bot = False

        async def mock_iter(*args, **kwargs):
            for u in [u1, u2]:
                yield u
        self.mock_client.iter_participants = mock_iter

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Test Female
        res_f = loop.run_until_complete(self.parser.parse_chat("chat", filters={'gender': 'f'}))
        self.assertEqual(res_f, ["anna"])
        
        # Test Male
        res_m = loop.run_until_complete(self.parser.parse_chat("chat", filters={'gender': 'm'}))
        self.assertEqual(res_m, ["ivan"])
        
        loop.close()

if __name__ == '__main__':
    unittest.main()
