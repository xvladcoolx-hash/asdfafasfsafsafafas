import asyncio
from telethon import functions, types
from telethon.errors import FloodWaitError
import os

class PremiumSearcher:
    def __init__(self, client):
        self.client = client
        self.found_users = set()

    async def search_and_scrape(self, keywords, limit_per_chat=100):
        """
        Поиск чатов по ключевым словам и сбор Premium пользователей.
        """
        print(f"🚀 Начинаем поиск Premium пользователей по {len(keywords)} запросам...")
        
        for keyword in keywords:
            print(f"\n🔍 Поиск чатов по запросу: '{keyword}'...")
            found_chats = []
            
            try:
                # 1. Direct Chat Search
                result = await self.client(functions.contacts.SearchRequest(
                    q=keyword,
                    limit=20
                ))
                
                # FIX: Don't filter by 'left' or 'kicked' because for new chats 'left' is True
                chats = [c for c in result.chats]
                found_chats.extend(chats)
                
                # 2. Fallback: Global Message Search (if few chats found)
                if len(found_chats) < 5:
                    print(f"   ⚠️ Мало чатов ({len(found_chats)}), пробуем поиск по сообщениям...")
                    try:
                        msg_result = await self.client(functions.messages.SearchGlobalRequest(
                            q=keyword,
                            filter=types.InputMessagesFilterEmpty(),
                            min_date=None,
                            max_date=None,
                            offset_rate=0,
                            offset_peer=types.InputPeerEmpty(),
                            offset_id=0,
                            limit=15
                        ))
                        
                        # Extract chats from message results
                        for chat in msg_result.chats:
                            if isinstance(chat, (types.Chat, types.Channel)):
                                # Avoid duplicates
                                if not any(c.id == chat.id for c in found_chats):
                                    found_chats.append(chat)
                                    
                    except Exception as e:
                        print(f"   ⚠️ Ошибка глобального поиска сообщений: {e}")

                print(f"   Найдено {len(found_chats)} чатов.")

                for chat in found_chats:
                    if isinstance(chat, (types.Chat, types.Channel)):
                        chat_title = getattr(chat, 'title', 'Unknown')
                        chat_username = getattr(chat, 'username', 'No Username')
                        print(f"   📂 Сканируем: {chat_title} (@{chat_username})")
                        
                        try:
                            # Итерация по участникам
                            count = 0
                            async for user in self.client.iter_participants(chat, limit=limit_per_chat):
                                if user.premium and not user.bot:
                                    if user.username:
                                        u_str = user.username
                                    else:
                                        continue 
                                    
                                    if u_str not in self.found_users:
                                        self.found_users.add(u_str)
                                        count += 1
                                        print(f"      💎 Найдено: @{u_str}")
                            
                            if count > 0:
                                print(f"      ✅ Собрано {count} новых Premium пользователей.")
                            else:
                                print("      ❌ Premium пользователи не найдены или скрыты.")

                        except Exception as e:
                            print(f"      ⚠️ Ошибка сканирования чата: {e}")
                            
            except Exception as e:
                print(f"❌ Ошибка поиска по '{keyword}': {e}")

        return list(self.found_users)

    async def save_to_file(self, filename="premium_users.txt"):
        if not self.found_users:
            print("⚠️ Нет пользователей для сохранения.")
            return

        # Ensure directory exists if path has one
        directory = os.path.dirname(filename)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        with open(filename, 'a', encoding='utf-8') as f:
            for user in self.found_users:
                f.write(f"{user}\n")
        print(f"\n💾 Успешно сохранено {len(self.found_users)} уникальных пользователей в '{filename}'")
