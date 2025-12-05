import asyncio
import sys
import traceback

try:
    from unittest.mock import AsyncMock, MagicMock
    from core.spammer import Spammer
except ImportError as e:
    print(f"IMPORT ERROR: {e}")
    traceback.print_exc()
    sys.exit(1)

async def test_templates():
    print("Testing Template Logic...")
    
    try:
        # Mock client
        client = AsyncMock()
        client.get_entity = AsyncMock(return_value="entity")
        client.send_message = AsyncMock()
        
        delays = {'typing_duration': '0', 'between_messages': '0', 'between_users': '0'}
        spammer = Spammer(client, delays)
        spammer.simulate_typing = AsyncMock() # Skip delay
        
        usernames = ['user1', 'user2']
        
        # Test 1: Specific Template (No Random)
        print("\nTest 1: Specific Template")
        templates = [['Hello', 'World']]
        await spammer.run_campaign(usernames, templates, randomize=False)
        
        # Expect: user1 gets Hello, World; user2 gets Hello, World. Total 4 messages.
        assert client.send_message.call_count == 4
        print("✅ Message count correct")
        
        # Test 2: Random Template
        print("\nTest 2: Random Template")
        client.send_message.reset_mock()
        templates = [['A'], ['B']]
        # We can't easily predict random, but we can check if it runs without error
        await spammer.run_campaign(usernames, templates, randomize=True)
        assert client.send_message.call_count == 2
        print("✅ Random execution finished")
        
    except Exception as e:
        print(f"RUNTIME ERROR: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_templates())
