import os
import csv
import asyncio
from telethon import TelegramClient
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
from config.settings import DATA_DIR

class ChatParser:
    def __init__(self, client: TelegramClient):
        self.client = client

    async def parse_chat(self, target_chat, limit=None, filters=None):
        """
        Parses members from a chat.
        :param target_chat: Username or link of the chat
        :param limit: Max number of members to parse (None for all)
        :param filters: Dict with filters {'premium': bool, 'gender': 'm'/'f'}
        :return: List of usernames
        """
        usernames = []
        try:
            # Join if not joined? For now assume user might need to be joined or it's public
            # Telethon iter_participants handles a lot of complexity
            
            # Sanitize input
            if "t.me/" in target_chat:
                target_chat = target_chat.split("t.me/")[-1].split("/")[0]
            if not target_chat.startswith("@") and not target_chat.startswith("+"):
                target_chat = f"@{target_chat}"

            print(f"🔄 Начинаю парсинг участников: {target_chat}...")
            
            try:
                # Try to join first if it's a public chat to ensure we can see members
                try:
                    from telethon.tl.functions.channels import JoinChannelRequest
                    await self.client(JoinChannelRequest(target_chat))
                except Exception:
                    pass # Already joined or can't join (private/banned), continue anyway

                # Try to iterate participants directly (Telethon handles resolution)
                async for user in self.client.iter_participants(target_chat, limit=limit):
                    if user.username:
                        if not user.bot:
                            # Apply filters
                            if self._check_filters(user, filters):
                                usernames.append(f"@{user.username}")
            except Exception as e:
                print(f"⚠️ Ошибка получения списка участников: {e}")
                print("🔄 Пробую собрать пользователей из сообщений...")
                return await self._parse_from_messages(target_chat, limit, filters)

            if not usernames:
                print("⚠️ Список участников пуст (возможно скрыт).")
                print("🔄 Пробую собрать пользователей из сообщений...")
                return await self._parse_from_messages(target_chat, limit, filters)
            
            return usernames

        except Exception as e:
            print(f"❌ Критическая ошибка парсинга: {e}")
            return usernames

    def _check_filters(self, user, filters):
        if not filters:
            return True
            
        # Premium check
        if 'premium' in filters:
            is_premium = getattr(user, 'premium', False)
            if filters['premium'] and not is_premium:
                return False
            if not filters['premium'] and is_premium:
                return False
        
        # Gender check (heuristic)
        if 'gender' in filters:
            first_name = user.first_name.lower() if user.first_name else ""
            is_female = first_name.endswith(('a', 'я'))
            target_gender = filters['gender']
            
            if target_gender == 'f' and not is_female:
                return False
            if target_gender == 'm' and is_female:
                return False
                
        return True

    async def _parse_from_messages(self, chat_input, limit=None, filters=None):
        """
        Parses users from chat messages.
        """
        usernames = set()
        # Scan up to 15000 messages or until we find enough users
        scan_limit = 15000 
        
        print(f"📨 Сканирую последние {scan_limit} сообщений...")
        
        try:
            async for message in self.client.iter_messages(chat_input, limit=scan_limit):
                if limit and len(usernames) >= limit:
                    break
                    
                if message.sender and hasattr(message.sender, 'username') and message.sender.username:
                    user = message.sender
                    if not user.bot:
                        if self._check_filters(user, filters):
                            # Add @ prefix
                            username = f"@{user.username}"
                            usernames.add(username)
                            print(f"\rFound: {len(usernames)}", end="")
                            
            print("") # Newline
            return list(usernames)
            
        except Exception as e:
            print(f"❌ Ошибка при парсинге сообщений: {e}")
            return list(usernames)

    async def create_storage_group(self, source_title):
        """
        Creates a new group to store parsed users.
        """
        from telethon.tl.functions.messages import CreateChatRequest
        
        group_title = f"user({source_title})"
        try:
            # CreateChatRequest takes a list of users to add initially. 
            # We can add 'me' or just empty list if allowed, but usually needs at least one user.
            # Often creating a channel is easier, but user asked for group.
            # For a basic group, we might need to add someone. 
            # Let's try creating with just 'me' or a bot if possible, or just empty.
            # Telethon CreateChatRequest: users (List[InputUser]), title (str)
            
            # NOTE: Creating a chat usually requires at least one other person.
            # If this fails, we might need to ask user for a bot username or similar.
            # However, let's try to find a workaround or catch the error.
            # Alternative: CreateChannelRequest (Broadcast) or Megagroup.
            # User said "group". 
            
            # Let's try CreateChannelRequest which allows creating a channel/megagroup without adding others immediately.
            from telethon.tl.functions.channels import CreateChannelRequest
            
            print(f"🔨 Создаю группу: {group_title}...")
            result = await self.client(CreateChannelRequest(
                title=group_title,
                about="Parsed users storage",
                megagroup=True # Create as supergroup (megagroup) which is standard now
            ))
            return result.chats[0]
            
        except Exception as e:
            print(f"❌ Ошибка создания группы: {e}")
            return None

    async def save_to_group(self, group_entity, usernames):
        """
        Sends usernames to the group in batches of 45.
        """
        if not usernames or not group_entity:
            return

        batch_size = 45
        total_batches = (len(usernames) + batch_size - 1) // batch_size
        
        print(f"📤 Отправка {len(usernames)} пользователей в группу (по {batch_size})...")
        
        for i in range(0, len(usernames), batch_size):
            batch = usernames[i:i + batch_size]
            message_text = "\n".join(batch)
            
            try:
                await self.client.send_message(group_entity, message_text)
                # Small delay to avoid flood wait
                await asyncio.sleep(1) 
            except Exception as e:
                print(f"❌ Ошибка отправки батча {i//batch_size + 1}: {e}")
        
        print("✅ Сохранение завершено!")

    async def search_chats(self, query, limit=10):
        """
        Searches for public chats by query.
        """
        from telethon.tl.functions.contacts import SearchRequest
        from telethon.tl.types import Channel, Chat
        
        print(f"🔍 Поиск чатов по запросу: '{query}'...")
        results = []
        
        try:
            # q: query string
            # limit: max results
            response = await self.client(SearchRequest(
                q=query,
                limit=limit
            ))
            
            # response.chats contains the chat objects
            # response.users contains users (we might ignore them if we only want groups)
            
            for chat in response.chats:
                if isinstance(chat, (Channel, Chat)):
                    # Filter for public groups/channels
                    if hasattr(chat, 'username') and chat.username:
                        title = chat.title
                        username = f"@{chat.username}"
                        participants_count = getattr(chat, 'participants_count', 'Unknown')
                        
                        results.append({
                            'title': title,
                            'username': username,
                            'participants': participants_count
                        })
                        
            return results
            
        except Exception as e:
            print(f"❌ Ошибка поиска: {e}")
            return []
