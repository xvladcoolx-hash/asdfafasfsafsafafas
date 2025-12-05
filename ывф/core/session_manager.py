import os
import json
import asyncio
import python_socks
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError
from config.settings import API_ID, API_HASH, SESSIONS_DIR
from core.utils import input_with_timeout

class SessionManager:
    def __init__(self):
        self.api_id = API_ID
        self.api_hash = API_HASH
        self.sessions_dir = SESSIONS_DIR
        self.proxies_file = os.path.join(self.sessions_dir, 'proxies.json')
        self._ensure_proxies_file()
        self.active_clients = {} # Cache for active clients
        self.temp_clients = {} # Cache for clients in auth process (phone sent, waiting for code)

    async def request_code_web(self, session_name, phone, proxy_config=None):
        """Web: Step 1 - Request code"""
        self._validate_session_name(session_name)
        session_path = os.path.join(self.sessions_dir, session_name)
        
        if proxy_config:
            self._save_proxy(session_name, proxy_config)
        proxy = self._get_proxy_for_session(session_name)
        
        client = TelegramClient(
            session_path, self.api_id, self.api_hash, proxy=proxy,
            device_model="Desktop", system_version="Windows 10", app_version="1.0.0", system_lang_code="en"
        )
        
        await client.connect()
        
        if await client.is_user_authorized():
            self.active_clients[session_name] = client
            return "authorized"
            
        try:
            sent = await client.send_code_request(phone)
            self.temp_clients[session_name] = {"client": client, "phone": phone, "phone_code_hash": sent.phone_code_hash}
            return "code_sent"
        except Exception as e:
            await client.disconnect()
            raise e

    async def sign_in_web(self, session_name, code, password=None):
        """Web: Step 2 - Sign in with code (and password if needed)"""
        if session_name not in self.temp_clients:
            raise Exception("Session init not found. Request code first.")
            
        data = self.temp_clients[session_name]
        client = data["client"]
        phone = data["phone"]
        phone_code_hash = data["phone_code_hash"]
        
        try:
            try:
                await client.sign_in(phone=phone, code=code, phone_code_hash=phone_code_hash)
            except SessionPasswordNeededError:
                if password:
                    await client.sign_in(password=password)
                else:
                    return "password_needed"
            
            # Success
            self.active_clients[session_name] = client
            del self.temp_clients[session_name]
            return "authorized"
            
        except Exception as e:
            # Don't disconnect immediately, allow retry? 
            # Usually if code is wrong, we can retry.
            raise e

    # ... (existing methods) ...

    async def get_client(self, session_name):
        """Возвращает клиент для существующей сессии (с кэшированием)"""
        
        # Check cache first
        if session_name in self.active_clients:
            client = self.active_clients[session_name]
            if client.is_connected():
                return client
            else:
                # If disconnected, try to reconnect
                try:
                    await client.connect()
                    return client
                except Exception as e:
                    print(f"⚠️ Не удалось переподключить кэшированный клиент: {e}")
                    del self.active_clients[session_name]

        session_path = os.path.join(self.sessions_dir, session_name)
        if not os.path.exists(session_path + '.session'):
            print(f"❌ Сессия '{session_name}' не найдена!")
            return None
            
        proxy = self._get_proxy_for_session(session_name)
        client = TelegramClient(
            session_path, 
            self.api_id, 
            self.api_hash, 
            proxy=proxy,
            device_model="Desktop",
            system_version="Windows 10",
            app_version="1.0.0",
            system_lang_code="en"
        )
        
        try:
            await client.connect()
            self.active_clients[session_name] = client # Cache the connected client
        except Exception as e:
            print(f"❌ Ошибка подключения к сессии '{session_name}' (прокси?): {e}")
            return None
        
        if not await client.is_user_authorized():
            print(f"⚠️ Сессия '{session_name}' не авторизована!")
            return None
            
        return client

    def _ensure_proxies_file(self):
        if not os.path.exists(self.proxies_file):
            with open(self.proxies_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)

    def _save_proxy(self, session_name, proxy_config):
        proxies = self._load_proxies()
        proxies[session_name] = proxy_config
        with open(self.proxies_file, 'w', encoding='utf-8') as f:
            json.dump(proxies, f, indent=4)

    def _load_proxies(self):
        try:
            with open(self.proxies_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}

    def _get_proxy_for_session(self, session_name):
        proxies = self._load_proxies()
        proxy_data = proxies.get(session_name)
        
        if not proxy_data:
            return None
            
        # Convert dict to tuple format expected by Telethon if needed, 
        # or return dict if it matches python_socks format.
        # Telethon supports dicts:
        # {
        #     'proxy_type': 'socks5',
        #     'addr': 'localhost',
        #     'port': 1080,
        #     'username': 'user',
        #     'password': 'password',
        #     'rdns': True
        # }
        
        # Map string type to python_socks constant
        p_type = python_socks.ProxyType.SOCKS5 if proxy_data['type'] == 'socks5' else python_socks.ProxyType.HTTP
        
        return {
            'proxy_type': p_type,
            'addr': proxy_data['addr'],
            'port': int(proxy_data['port']),
            'username': proxy_data.get('username'),
            'password': proxy_data.get('password'),
            'rdns': True
        }

    def list_sessions(self):
        """Возвращает список доступных сессий (имен файлов без расширения)"""
        sessions = []
        if os.path.exists(self.sessions_dir):
            for file in os.listdir(self.sessions_dir):
                if file.endswith('.session') and not file.startswith('journal'):
                    # Exclude journal files if any, and ensure valid name
                    name = file.replace('.session', '')
                    if name:
                        sessions.append(name)
        return sessions

    async def create_session(self, session_name, proxy_config=None):
        """Создает новую сессию с интерактивным входом"""
        self._validate_session_name(session_name)
        session_path = os.path.join(self.sessions_dir, session_name)
        
        # Save proxy config if provided
        if proxy_config:
            self._save_proxy(session_name, proxy_config)
            
        proxy = self._get_proxy_for_session(session_name)
        
        client = TelegramClient(
            session_path, 
            self.api_id, 
            self.api_hash, 
            proxy=proxy,
            device_model="Desktop",
            system_version="Windows 10",
            app_version="1.0.0",
            system_lang_code="en"
        )
        
        try:
            await client.connect()
        except Exception as e:
            print(f"❌ Ошибка подключения (возможно, неверный прокси): {e}")
            return None
        
        if not await client.is_user_authorized():
            print(f"🔐 Авторизация для сессии '{session_name}'")
            phone = await input_with_timeout("📱 Введите номер телефона (+7...): ")
            if not phone:
                return None
            
            try:
                from rich.prompt import Confirm
                force_sms = Confirm.ask("[bold yellow]Отправить код по СМС? (Иначе придет в приложение)[/bold yellow]", default=False)
                
                await client.send_code_request(phone, force_sms=force_sms)
                code = await input_with_timeout("📲 Введите код из Telegram: ")
                if not code:
                    return None
                
                try:
                    await client.sign_in(phone=phone, code=code)
                except SessionPasswordNeededError:
                    password = await input_with_timeout("🔐 Введите облачный пароль (2FA): ")
                    await client.sign_in(password=password)
            except Exception as e:
                print(f"❌ Ошибка авторизации: {e}")
                return None
        
        self.active_clients[session_name] = client # Cache the new client
        return client

    async def get_client(self, session_name):
        """Возвращает клиент для существующей сессии (с кэшированием)"""
        
        # Check cache first
        if session_name in self.active_clients:
            client = self.active_clients[session_name]
            if client.is_connected():
                return client
            else:
                # If disconnected, try to reconnect
                try:
                    await client.connect()
                    return client
                except Exception as e:
                    print(f"⚠️ Не удалось переподключить кэшированный клиент: {e}")
                    del self.active_clients[session_name]

        session_path = os.path.join(self.sessions_dir, session_name)
        if not os.path.exists(session_path + '.session'):
            print(f"❌ Сессия '{session_name}' не найдена!")
            return None
            
        proxy = self._get_proxy_for_session(session_name)
        client = TelegramClient(
            session_path, 
            self.api_id, 
            self.api_hash, 
            proxy=proxy,
            device_model="Desktop",
            system_version="Windows 10",
            app_version="1.0.0",
            system_lang_code="en"
        )
        
        try:
            await client.connect()
            self.active_clients[session_name] = client # Cache the connected client
        except Exception as e:
            print(f"❌ Ошибка подключения к сессии '{session_name}' (прокси?): {e}")
            return None
        
        if not await client.is_user_authorized():
            print(f"⚠️ Сессия '{session_name}' не авторизована!")
            return None
            
        return client

    def clear_sessions(self):
        """Удаляет все файлы сессий"""
        if not os.path.exists(self.sessions_dir):
            return 0
        
        count = 0
        for file in os.listdir(self.sessions_dir):
            if file.endswith('.session'):
                try:
                    os.remove(os.path.join(self.sessions_dir, file))
                    count += 1
                except Exception as e:
                    print(f"❌ Ошибка при удалении {file}: {e}")
        
        if os.path.exists(self.proxies_file):
            try:
                os.remove(self.proxies_file)
            except:
                pass
                
        return count

    def _validate_session_name(self, session_name):
        """Validates session name to prevent path traversal."""
        if not session_name or not session_name.replace('_', '').isalnum():
            raise ValueError("Invalid session name. Only alphanumeric and underscores allowed.")
        if '..' in session_name or '/' in session_name or '\\' in session_name:
            raise ValueError("Invalid session name. Path traversal detected.")
