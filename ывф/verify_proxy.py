
import os
import json
import asyncio
from core.session_manager import SessionManager

async def test_proxy_storage():
    print("Testing Proxy Storage...")
    sm = SessionManager()
    
    session_name = "test_session_proxy"
    proxy_config = {
        "type": "socks5",
        "addr": "1.2.3.4",
        "port": "1080",
        "username": "user",
        "password": "pass"
    }
    
    # Test saving (using private method for test)
    print(f"Saving proxy for {session_name}...")
    sm._save_proxy(session_name, proxy_config)
    
    # Verify file exists
    if not os.path.exists(sm.proxies_file):
        print("FAIL: proxies.json not created")
        return
        
    # Verify content
    with open(sm.proxies_file, 'r') as f:
        data = json.load(f)
        if data.get(session_name) != proxy_config:
            print(f"FAIL: Saved data mismatch. Got {data.get(session_name)}")
            return
            
    print("PASS: Proxy saved correctly.")
    
    # Test loading
    print("Testing Proxy Loading...")
    loaded_proxy = sm._get_proxy_for_session(session_name)
    
    expected_proxy = {
        'proxy_type': 2, # SOCKS5
        'addr': '1.2.3.4',
        'port': 1080,
        'username': 'user',
        'password': 'pass',
        'rdns': True
    }
    
    # Compare fields
    for k, v in expected_proxy.items():
        if loaded_proxy.get(k) != v:
             print(f"FAIL: Loaded proxy mismatch on {k}. Got {loaded_proxy.get(k)}, expected {v}")
             return

    print("PASS: Proxy loaded and converted correctly.")
    
    # Cleanup
    # os.remove(sm.proxies_file)
    print("Done.")

if __name__ == "__main__":
    asyncio.run(test_proxy_storage())
