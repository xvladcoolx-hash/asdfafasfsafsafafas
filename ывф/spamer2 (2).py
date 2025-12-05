import asyncio
import random
import os
import sys
import re
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    UsernameNotOccupiedError,
    UsernameInvalidError,
    FloodWaitError,
    PeerFloodError,
    UserBannedInChannelError,
    ChatWriteForbiddenError,
    MessageTooLongError,
    ButtonUserPrivacyRestrictedError
)
from telethon.tl.types import InputPeerEmpty
from telethon import functions, types


class UltimateTelegramSpammer:
    def __init__(self):
        self.api_id = 2040
        self.api_hash = 'b18441a1ff607e10a989891a5462e627'
        self.client = None
        self.sent_count = 0
        self.failed_count = 0
        self.forward_count = 0
        self.user_counter = 0
        self.consecutive_failures = 0
        self.max_consecutive_failures = 3

        # ОБНОВЛЕННЫЕ ЗАДЕРЖКИ С ПОДДЕРЖКОЙ ДИАПАЗОНАМИ
        self.delays = {
            'between_messages': "5",
            'between_users': "15",
            'spam_check_interval': 7,
            'typing_duration': "1-2"
        }

    def parse_delay_input(self, delay_str):
        """Парсит ввод задержки: число или диапазон"""
        if '-' in delay_str:
            try:
                min_delay, max_delay = map(int, delay_str.split('-'))
                return random.randint(min_delay, max_delay)
            except:
                return int(delay_str) if delay_str.isdigit() else 5
        else:
            return int(delay_str) if delay_str.isdigit() else 5

    def validate_delay_input(self, delay_str):
        """Проверяет корректность ввода задержки"""
        if '-' in delay_str:
            parts = delay_str.split('-')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                return int(parts[0]) <= int(parts[1])
        return delay_str.isdigit()

    async def input_with_timeout(self, prompt, timeout=120):
        """Ввод с таймаутом чтобы не зависало"""
        print(prompt, end='', flush=True)
        try:
            user_input = await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline),
                timeout=timeout
            )
            return user_input.strip()
        except asyncio.TimeoutError:
            print("\n⏰ Таймаут! Перезапусти скрипт.")
            return None

    def get_custom_delays(self):
        """Настройка пользовательских задержек с поддержкой диапазонов"""
        print("\n⏰ НАСТРОЙКА ЗАДЕРЖЕК (число или мин-макс)")
        print("=" * 40)
        print("Примеры: 3 - всегда 3 секунды")
        print("          2-5 - случайно от 2 до 5 секунд")

        try:
            # ЗАДЕРЖКА МЕЖДУ СООБЩЕНИЯМИ
            while True:
                delay_msg = input("Задержка между сообщениями (по умолчанию 5): ").strip()
                if not delay_msg:
                    self.delays['between_messages'] = "5"
                    break
                elif self.validate_delay_input(delay_msg):
                    self.delays['between_messages'] = delay_msg
                    break
                else:
                    print("❌ Введите число (3) или диапазон (2-5)!")

            # ЗАДЕРЖКА МЕЖДУ ПОЛЬЗОВАТЕЛЯМИ
            while True:
                delay_users = input("Задержка между пользователями (по умолчанию 15): ").strip()
                if not delay_users:
                    self.delays['between_users'] = "15"
                    break
                elif self.validate_delay_input(delay_users):
                    self.delays['between_users'] = delay_users
                    break
                else:
                    print("❌ Введите число (3) или диапазон (2-5)!")

            # СИМУЛЯЦИЯ НАБОРА ТЕКСТА
            while True:
                typing_delay = input("Длительность симуляции набора (секунды, по умолчанию 1-2): ").strip()
                if not typing_delay:
                    self.delays['typing_duration'] = "1-2"
                    break
                elif self.validate_delay_input(typing_delay):
                    self.delays['typing_duration'] = typing_delay
                    break
                else:
                    print("❌ Введите число (1) или диапазон (1-3)!")

            # ИНТЕРВАЛ ПРОВЕРКИ СПАМ-БЛОКА
            while True:
                check_interval = input("Проверять спам-блок каждые N пользователей (по умолчанию 7): ").strip()
                if not check_interval:
                    self.delays['spam_check_interval'] = 7
                    break
                elif check_interval.isdigit() and int(check_interval) > 0:
                    self.delays['spam_check_interval'] = int(check_interval)
                    break
                else:
                    print("❌ Введите положительное число!")

            print(f"\n✅ Задержки установлены:")
            print(f"   📝 Между сообщениями: {self.delays['between_messages']} сек")
            print(f"   👥 Между пользователями: {self.delays['between_users']} сек")
            print(f"   ⌨️  Симуляция набора: {self.delays['typing_duration']} сек")
            print(f"   🔍 Проверка спам-блока: каждые {self.delays['spam_check_interval']} пользователей")

            confirm = input("\nПодтвердить эти настройки? (y/n): ").strip().lower()
            if confirm != 'y':
                print("🔄 Возврат к настройке задержек...")
                return self.get_custom_delays()

        except Exception as e:
            print(f"❌ Ошибка настройки задержек: {e}")
            print("🔄 Использую значения по умолчанию")
            self.delays = {
                'between_messages': "5",
                'between_users': "15",
                'spam_check_interval': 7,
                'typing_duration': "1-2"
            }

    async def simulate_typing(self, entity, duration_str=None):
        """ОЧЕНЬ БЫСТРАЯ симуляция набора текста"""
        if not duration_str:
            duration_str = self.delays['typing_duration']
        
        typing_duration = self.parse_delay_input(duration_str)
        
        try:
            # ОЧЕНЬ короткая симуляция - максимум 3 секунды
            typing_duration = min(typing_duration, 3)
            await self.client(functions.messages.SetTypingRequest(
                peer=entity,
                action=types.SendMessageTypingAction()
            ))
            print(f"   ⌨️  Симуляция набора ({typing_duration} сек)...")
            await asyncio.sleep(typing_duration)
        except Exception as e:
            print(f"   ⚠️  Ошибка симуляции набора: {e}")

    async def initialize_working_auth(self):
        """РАБОЧАЯ АВТОРИЗАЦИЯ"""
        print("🔐 ЗАПУСК ПРОВЕРЕННОЙ АВТОРИЗАЦИИ")
        print("=" * 50)

        try:
            self.client = TelegramClient('working_session', self.api_id, self.api_hash)
            print("✅ Клиент инициализирован")

            await self.client.connect()
            print("✅ Подключение установлено")

            if not await self.client.is_user_authorized():
                print("❌ Требуется авторизация")

                # Ввод номера
                phone = await self.input_with_timeout("📱 Введи номер телефона (+7...): ")
                if not phone:
                    return False

                print(f"📞 Отправляю код для {phone}...")

                # Отправка кода
                try:
                    sent_code = await self.client.send_code_request(phone)
                    print(f"✅ Код отправлен. Тип: {sent_code.type}")
                except Exception as e:
                    print(f"❌ Ошибка отправки кода: {e}")
                    return False

                # Ввод кода
                code = await self.input_with_timeout("📲 Введи код из Telegram: ")
                if not code:
                    return False

                print(f"🔢 Введен код: {code}")
                print("🔄 Пытаюсь войти...")

                try:
                    # ВХОД С КОДОМ
                    result = await self.client.sign_in(phone=phone, code=code)
                    print("🎉 УСПЕШНАЯ АВТОРИЗАЦИЯ!")

                except SessionPasswordNeededError:
                    print("🔐 Требуется облачный пароль (2FA)")
                    password = await self.input_with_timeout("Введи облачный пароль: ")
                    if password:
                        await self.client.sign_in(password=password)
                        print("🎉 2FA УСПЕШНО ПРОЙДЕНА!")
                    else:
                        return False

                except PhoneCodeInvalidError:
                    print("❌ НЕВЕРНЫЙ КОД! Перезапусти скрипт")
                    return False
                except Exception as e:
                    print(f"💥 Ошибка при входе: {e}")
                    return False

            else:
                print("✅ Уже авторизован")

            # Проверка
            me = await self.client.get_entity('me')
            print(f"👤 Вошли как: {me.first_name} @{me.username}")

            # Тестовое сообщение
            await self.client.send_message('me', '✅ Бот успешно авторизован!')
            print("✅ Тестовое сообщение отправлено")

            return True

        except Exception as e:
            print(f"💥 КРИТИЧЕСКАЯ ОШИБКА: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def enhanced_spam_check(self, username=None):
        """УЛУЧШЕННАЯ проверка спам-блока с детальным анализом"""
        print("🛡️  ЗАПУСК УЛУЧШЕННОЙ ПРОВЕРКИ СПАМ-БЛОКА...")
        
        try:
            spam_bot = await self.client.get_entity('@SpamBot')
            await self.client.send_message(spam_bot, '/start')
            print("✅ Команда /start отправлена @SpamBot")

            # Ждем ответа
            await asyncio.sleep(10)

            # Собираем последние сообщения от @SpamBot
            spam_messages = []
            async for message in self.client.iter_messages(spam_bot, limit=5):
                if message.sender_id == spam_bot.id and message.text:
                    spam_messages.append(message.text)
                    print(f"📨 @SpamBot: {message.text}")

            # Анализ сообщений от @SpamBot - УПРОЩЕННАЯ И УЛУЧШЕННАЯ ЛОГИКА
            if not spam_messages:
                print("⚠️  @SpamBot не ответил, продолжаю работу")
                return True

            full_text = " ".join(spam_messages).lower()
            
            # Ключевые слова, которые указывают на ОТСУТСТВИЕ ограничений
            no_restriction_keywords = [
                'good', 'no limits', 'you can', 'you’re allowed', 'no restrictions',
                'свободен', 'нет ограничений', 'все хорошо', 'ограничений нет'
            ]
            
            # Ключевые слова, которые указывают на НАЛИЧИЕ ограничений
            restriction_keywords = [
                'spam', 'block', 'restriction', 'ban', 'banned', 'limit', 'suspended',
                'спам', 'блок', 'ограничен', 'заблокирован', 'нарушение', 'нельзя'
            ]

            # Сначала проверяем на отсутствие ограничений
            for keyword in no_restriction_keywords:
                if keyword in full_text:
                    print(f"✅ @SpamBot сообщает: ограничений нет ('{keyword}')")
                    self.consecutive_failures = 0
                    return True

            # Затем проверяем на наличие ограничений
            for keyword in restriction_keywords:
                if keyword in full_text:
                    print(f"❌ ОБНАРУЖЕНЫ ОГРАНИЧЕНИЯ В @SpamBot! ('{keyword}')")
                    return False

            # Если не нашли четких указаний, считаем что ограничений нет
            print("⚠️  Не удалось четко определить статус от @SpamBot, продолжаю работу")
            return True

        except Exception as e:
            print(f"❌ Ошибка проверки спам-блока: {e}")
            print("⚠️  Продолжаю работу, но с осторожностью")
            return True

    async def safe_send_message(self, entity, message, max_retries=3):
        """УЛУЧШЕННАЯ безопасная отправка с детальной диагностикой ошибок"""
        for attempt in range(max_retries):
            try:
                # Симуляция набора перед отправкой
                await self.simulate_typing(entity)
                
                await self.client.send_message(entity, message)
                self.consecutive_failures = 0
                return True

            except FloodWaitError as e:
                wait_time = e.seconds
                print(f"⏳ Flood wait: {wait_time} секунд | Причина: превышен лимит запросов")
                print(f"   💡 Рекомендация: увеличьте задержки между сообщениями")
                await asyncio.sleep(wait_time)
                continue

            except PeerFloodError as e:
                print(f"❌ Peer Flood Error | Причина: массовые жалобы от пользователей")
                print(f"   💡 Рекомендация: смените аккаунт, этот временно заблокирован")
                
                # ПРОВЕРКА СПАМ-БЛОКА ПРИ КРИТИЧЕСКИХ ОШИБКАХ
                print("🛡️  Выполняю экстренную проверку спам-блока...")
                if await self.enhanced_spam_check():
                    print("🔄 Повторяю попытку после проверки спам-блока...")
                    self.consecutive_failures += 1
                    
                    if self.consecutive_failures >= self.max_consecutive_failures:
                        print("💥 ПРЕВЫШЕН ЛИМИТ ОШИБОК ПОСЛЕ ПРОВЕРКИ СПАМ-БЛОКА!")
                        print("🚨 СОФТ ОСТАНАВЛИВАЕТСЯ ДЛЯ ПРЕДОТВРАЩЕНИЯ БАНА!")
                        return False
                    
                    await asyncio.sleep(30)
                    continue
                else:
                    print("💥 КРИТИЧЕСКИЕ ОГРАНИЧЕНИЯ! СОФТ ОСТАНАВЛИВАЕТСЯ!")
                    return False

            except UserBannedInChannelError:
                print(f"❌ User Banned in Channel | Причина: бан в канале/чате")
                return False

            except ChatWriteForbiddenError:
                print(f"❌ Chat Write Forbidden | Причина: нет прав для отправки в этот чат")
                return False

            except MessageTooLongError:
                print(f"❌ Message Too Long | Причина: сообщение превышает лимит символов")
                return False

            except ButtonUserPrivacyRestrictedError:
                print(f"❌ Privacy Restricted | Причина: пользователь запретил сообщения")
                return False

            except UsernameNotOccupiedError:
                print(f"❌ Username Not Occupied | Причина: юзернейм не существует")
                return False

            except UsernameInvalidError:
                print(f"❌ Username Invalid | Причина: неверный формат юзернейма")
                return False

            # ДОБАВЛЯЕМ ОБРАБОТКУ НОВОЙ ОШИБКИ ALLOW_PAYMENT_REQUIRED_10
            except Exception as e:
                error_msg = str(e)
                if "ALLOW_PAYMENT_REQUIRED_10" in error_msg:
                    print(f"❌ ALLOW_PAYMENT_REQUIRED_10 | Причина: требуется верификация аккаунта Telegram")
                    print(f"   💡 Решение: пропускаем пользователя, это не спам-блок")
                    return False
                
                error_type = type(e).__name__
                print(f"❌ Ошибка отправки ({error_type}) на попытке {attempt + 1}: {str(e)}")
                
                # Для других ошибок тоже проверяем спам-блок, если они повторяются
                self.consecutive_failures += 1
                if self.consecutive_failures >= 2:
                    print("🛡️  Много ошибок подряд, проверяю спам-блок...")
                    if not await self.enhanced_spam_check():
                        print("💥 ОБНАРУЖЕНЫ ПРОБЛЕМЫ СО СПАМ-БЛОКОМ! ОСТАНАВЛИВАЮСЬ!")
                        return False
                    self.consecutive_failures = 1
                
                if "A wait of" in str(e) and "seconds is required" in str(e):
                    wait_match = re.search(r'A wait of (\d+) seconds', str(e))
                    if wait_match:
                        wait_time = int(wait_match.group(1))
                        print(f"⏳ Автоматическое ожидание: {wait_time} сек")
                        await asyncio.sleep(wait_time)
                        continue
                
                if attempt < max_retries - 1:
                    retry_delay = (attempt + 1) * 10
                    print(f"🔄 Повтор через {retry_delay} сек...")
                    await asyncio.sleep(retry_delay)
                    continue
                return False

        return False

    def debug_file_location(self):
        """Показывает где ищется файл messages.txt"""
        current_dir = os.getcwd()
        messages_path = os.path.join(current_dir, 'messages.txt')
        usernames_path = os.path.join(current_dir, 'usernames.txt')

        print(f"\n🔍 ДИАГНОСТИКА ФАЙЛОВ:")
        print(f"📁 Текущая папка: {current_dir}")
        print(f"📄 messages.txt существует: {os.path.exists(messages_path)}")
        print(f"📄 usernames.txt существует: {os.path.exists(usernames_path)}")

        if os.path.exists(messages_path):
            print(f"📏 messages.txt размер: {os.path.getsize(messages_path)} байт")

    def load_usernames(self):
        """Загрузка юзернеймов из файла или ручной ввод"""
        print("\n📋 ЗАГРУЗКА СПИСКА ЦЕЛЕЙ")
        print("1. Загрузить из файла usernames.txt")
        print("2. Ввести вручную через запятую")
        print("3. Использовать тестовый список (отправка себе)")

        choice = input("Выберите вариант (1/2/3): ").strip()

        if choice == "1":
            return self.load_from_file()
        elif choice == "2":
            return self.input_manual()
        else:
            return ['me']

    def load_from_file(self, filename='usernames.txt'):
        """Загрузка юзернеймов из файла"""
        file_path = os.path.join(os.getcwd(), filename)
        print(f"🔍 Ищу файл: {file_path}")

        try:
            if not os.path.exists(file_path):
                print(f"❌ Файл {filename} не найден! Создаю...")
                self.create_example_usernames_file(filename)
                return []

            with open(file_path, 'r', encoding='utf-8') as f:
                usernames = []
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if not line.startswith('@'):
                            line = '@' + line
                        usernames.append(line)

            print(f"✅ Загружено {len(usernames)} юзернеймов из {filename}")
            return usernames

        except Exception as e:
            print(f"❌ Ошибка загрузки файла: {e}")
            return []

    def input_manual(self):
        """Ручной ввод юзернеймов"""
        print("\n📝 Введите юзернеймы через запятую:")
        print("Пример: @user1, @user2, user3, @user4")

        input_text = input("Юзернеймы: ").strip()
        usernames = []

        for username in input_text.split(','):
            username = username.strip()
            if username:
                if not username.startswith('@'):
                    username = '@' + username
                usernames.append(username)

        print(f"✅ Добавлено {len(usernames)} юзернеймов")
        return usernames

    def create_example_usernames_file(self, filename):
        """Создание примера файла с юзернеймами"""
        file_path = os.path.join(os.getcwd(), filename)

        example_usernames = [
            "@username1",
            "@username2",
            "@username3",
            "# ДОБАВЬ СЮДА РЕАЛЬНЫЕ ЮЗЕРНЕЙМЫ",
            "# Каждый на новой строке",
            "# Можно писать без @ - бот добавит автоматически",
            "username4"
        ]

        with open(file_path, 'w', encoding='utf-8') as f:
            for username in example_usernames:
                f.write(username + '\n')

        print(f"✅ Создан файл: {file_path}")
        print("📝 Открой его в PyCharm и добавь реальные юзернеймы!")

    def load_message_templates(self):
        """Загрузка нескольких шаблонов сообщений с ВОЗВРАТОМ РАНДОМИЗАЦИИ"""
        print("\n📝 ВЫБОР ШАБЛОНОВ СООБЩЕНИЙ")
        print("=" * 40)
        
        templates = {}
        template_files = []
        
        # Поиск всех файлов шаблонов
        for file in os.listdir('.'):
            if file.startswith('messages') and file.endswith('.txt'):
                template_files.append(file)
        
        if not template_files:
            print("❌ Файлы шаблонов не найдены! Создаю examples...")
            self.create_example_templates()
            template_files = ['messages_default.txt', 'messages_marketing.txt', 'messages_personal.txt']
        
        # Загрузка всех шаблонов
        for template_file in template_files:
            template_name = template_file.replace('messages_', '').replace('.txt', '')
            if template_name == 'messages':
                template_name = 'default'
            
            messages = self.load_messages_from_file(template_file)
            if messages:
                templates[template_name] = messages
                print(f"✅ Загружен шаблон '{template_name}': {len(messages)} сообщений")
        
        if not templates:
            print("⚠️ Шаблоны не загружены! Использую стандартные")
            return {
                'default': ["Привет! Это тестовое сообщение"]
            }
        
        # Выбор шаблона пользователем - ВОЗВРАЩАЕМ РАНДОМИЗАЦИЮ
        print(f"\n🎯 Доступно шаблонов: {len(templates)}")
        print("0. Случайный выбор для каждого пользователя")
        for i, name in enumerate(templates.keys(), 1):
            print(f"{i}. {name} ({len(templates[name])} сообщений)")
        
        while True:
            choice = input(f"\nВыберите шаблон (0-{len(templates)}): ").strip()
            if choice == "0":
                return templates
            elif choice.isdigit() and 1 <= int(choice) <= len(templates):
                selected = list(templates.keys())[int(choice) - 1]
                return {selected: templates[selected]}
            else:
                print("❌ Неверный выбор!")

    def create_example_templates(self):
        """Создание примеров шаблонов"""
        templates = {
            'messages_default.txt': [
                "Привет! Как твои дела?",
                "Хотел с тобой познакомиться поближе",
                "Напиши мне, когда будет свободная минутка"
            ],
            'messages_marketing.txt': [
                "Специальное предложение только для тебя! 🎁",
                "Успей получить скидку 50% до конца недели 💰",
                "Эксклюзивный контент ждет тебя! 🔥"
            ],
            'messages_personal.txt': [
                "Привет! Я давно хотел с тобой пообщаться",
                "Твои посты очень интересные, хочу узнать тебя лучше",
                "Может быть, встретимся на кофе? ☕"
            ]
        }
        
        for filename, messages in templates.items():
            with open(filename, 'w', encoding='utf-8') as f:
                for message in messages:
                    f.write(message + '\n')
            print(f"✅ Создан файл: {filename}")

    def load_messages_from_file(self, filename='messages.txt'):
        """Загрузка сообщений из файла - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        file_path = os.path.join(os.getcwd(), filename)
        print(f"🔍 Ищу файл сообщений: {file_path}")

        try:
            if not os.path.exists(file_path):
                print(f"❌ Файл {filename} не найден! Создаю...")
                self.create_example_messages_file(filename)
                return ["Привет! Это тестовое сообщение"]

            # ЧИТАЕМ ФАЙЛ ПРАВИЛЬНО
            with open(file_path, 'r', encoding='utf-8') as f:
                messages = []
                for line in f:
                    line = line.strip()
                    # Игнорируем пустые строки и комментарии
                    if line and not line.startswith('#'):
                        messages.append(line)

            if not messages:
                print("⚠️ Файл сообщений пустой! Использую тестовое сообщение.")
                return ["Привет! Это тестовое сообщение"]

            print(f"✅ УСПЕШНО загружено {len(messages)} сообщений из файла:")
            for i, msg in enumerate(messages, 1):
                print(f"   {i}. {msg}")

            return messages

        except Exception as e:
            print(f"❌ Ошибка загрузки сообщений: {e}")
            return ["Привет! Это тестовое сообщение"]

    def create_example_messages_file(self, filename):
        """Создание примера файла с сообщениями"""
        file_path = os.path.join(os.getcwd(), filename)

        example_messages = [
            "Привет! Это первое сообщение для рассылки",
            "Второе сообщение - можно писать что угодно",
            "Третье сообщение с эмодзи 🚀",
            "# ДОБАВЬ СЮДА СВОИ СООБЩЕНИЯ",
            "# Каждое сообщение на новой строке",
            "# Пустые строки и строки с # игнорируются"
        ]

        with open(file_path, 'w', encoding='utf-8') as f:
            for message in example_messages:
                f.write(message + '\n')

        print(f"✅ Создан файл: {file_path}")
        print("📝 Открой его в PyCharm и добавь реальные сообщения!")

    async def get_saved_messages(self, limit=5):
        """Получение сообщений из избранного (Saved Messages)"""
        try:
            print("📁 Загружаю сообщения из избранного...")
            saved_messages = []

            async for message in self.client.iter_messages('me', limit=limit):
                saved_messages.append(message)

            print(f"✅ Загружено {len(saved_messages)} сообщений из избранного")
            return saved_messages

        except Exception as e:
            print(f"❌ Ошибка загрузки избранного: {e}")
            return []

    async def forward_saved_messages(self, entity, saved_messages, forward_count):
        """Пересылка сообщений из избранного - С ТОЧНЫМИ ЗАДЕРЖКАМИ"""
        if not saved_messages:
            return 0

        try:
            print(f"🔄 Пересылаю {min(forward_count, len(saved_messages))} сообщений из избранного...")

            forwarded = 0
            # Пересылаем указанное количество сообщений
            for i, message in enumerate(saved_messages[:forward_count]):
                try:
                    await self.client.forward_messages(entity, message)
                    forwarded += 1
                    self.forward_count += 1
                    print(f"   ✅ Переслано сообщение {i + 1}")

                    # ТОЧНАЯ ЗАДЕРЖКА МЕЖДУ ПЕРЕСЫЛКАМИ
                    if i < min(forward_count, len(saved_messages)) - 1:
                        delay = self.parse_delay_input(self.delays['between_messages'])
                        print(f"   ⏳ Точная задержка {delay} сек...")
                        await asyncio.sleep(delay)

                except Exception as e:
                    print(f"   ❌ Ошибка пересылки сообщения {i + 1}: {e}")

            return forwarded

        except Exception as e:
            print(f"❌ Ошибка пересылки для {entity}: {e}")
            return 0

    async def validate_username(self, username):
        """Проверка валидности юзернейма"""
        if username == 'me':
            return True

        try:
            entity = await self.client.get_entity(username)
            print(f"✅ {username} - существует")
            return True
        except (UsernameNotOccupiedError, UsernameInvalidError):
            print(f"❌ {username} - не существует или неверный формат")
            return False
        except Exception as e:
            print(f"⚠️ {username} - ошибка проверки: {e}")
            return False

    async def send_multiple_messages(self, username, messages):
        """Отправка нескольких сообщений конкретному пользователю - С ТОЧНЫМИ ЗАДЕРЖКАМИ"""
        try:
            if username == 'me':
                entity = await self.client.get_entity('me')
            else:
                entity = await self.client.get_entity(username)

            print(f"📤 Начинаю рассылку для {username}")
            print(f"   📝 Всего сообщений: {len(messages)}")
            print(f"   ⏰ Точная задержка между сообщениями: {self.delays['between_messages']} сек")

            success_count = 0

            for i, message in enumerate(messages, 1):
                try:
                    # Используем безопасную отправку с проверкой ошибок
                    if await self.safe_send_message(entity, message):
                        print(f"   ✅ Сообщение {i}/{len(messages)} отправлено")
                        success_count += 1
                        self.sent_count += 1
                    else:
                        print(f"   ❌ Не удалось отправить сообщение {i}")
                        self.failed_count += 1
                        
                        # ПРОВЕРКА СПАМ-БЛОКА ПОСЛЕ НЕУДАЧНОЙ ОТПРАВКИ
                        if self.consecutive_failures >= 2:
                            print("🛡️  Много неудачных отправок, проверяю спам-блок...")
                            if not await self.enhanced_spam_check(username):
                                print("💥 КРИТИЧЕСКИЕ ОГРАНИЧЕНИЯ! ПРЕКРАЩАЮ РАБОТУ!")
                                return False

                except Exception as e:
                    print(f"   ❌ Ошибка отправки сообщения {i}: {e}")
                    self.failed_count += 1

                # ТОЧНАЯ ЗАДЕРЖКА МЕЖДУ СООБЩЕНИЯМИ
                if i < len(messages):
                    delay = self.parse_delay_input(self.delays['between_messages'])
                    print(f"   ⏳ Точная задержка {delay} сек...")
                    await asyncio.sleep(delay)

            print(f"   📊 Итог для {username}: {success_count}/{len(messages)} успешно")
            return success_count > 0

        except Exception as e:
            print(f"❌ Критическая ошибка для {username}: {e}")
            self.failed_count += len(messages)
            
            # ПРОВЕРКА СПАМ-БЛОКА ПРИ КРИТИЧЕСКОЙ ОШИБКЕ
            print("🛡️  Критическая ошибка, проверяю спам-блок...")
            if not await self.enhanced_spam_check(username):
                print("💥 ОБНАРУЖЕНЫ ПРОБЛЕМЫ! ПРЕКРАЩАЮ РАБОТУ!")
                return False
            return False

    async def send_with_sequence(self, username, messages, saved_messages, forward_count):
        """Отправка с последовательностью: сначала сообщения, потом пересылка"""
        try:
            if username == 'me':
                entity = await self.client.get_entity('me')
            else:
                entity = await self.client.get_entity(username)

            print(f"📤 Начинаю рассылку для {username}")
            
            # ВСЕГДА ИСПОЛЬЗУЕМ ПОСЛЕДОВАТЕЛЬНОСТЬ: сначала сообщения, потом пересылка
            success = await self.sequence_messages_first(entity, messages, saved_messages, forward_count)
            return success

        except Exception as e:
            print(f"❌ Критическая ошибка для {username}: {e}")
            return False

    async def sequence_messages_first(self, entity, messages, saved_messages, forward_count):
        """Последовательность: сначала сообщения, потом пересылка"""
        success_count = 0
        
        # Сначала сообщения - СТРОГО ПО ПОРЯДКУ
        if messages:
            for i, message in enumerate(messages, 1):
                if await self.safe_send_message(entity, message):
                    print(f"   ✅ Сообщение {i}/{len(messages)} отправлено")
                    success_count += 1
                    self.sent_count += 1
                else:
                    print(f"   ❌ Ошибка сообщения {i}")
                    self.failed_count += 1
                
                if i < len(messages):
                    delay = self.parse_delay_input(self.delays['between_messages'])
                    await asyncio.sleep(delay)
        
        # Затем пересылка
        if saved_messages:
            # Задержка между сообщениями и пересылкой
            if messages:
                delay = self.parse_delay_input(self.delays['between_messages'])
                print(f"   ⏳ Задержка перед пересылкой: {delay} сек")
                await asyncio.sleep(delay)
            
            forwarded = await self.forward_saved_messages(entity, saved_messages, forward_count)
            success_count += forwarded
        
        return success_count > 0

    async def start_spam(self):
        """Основной цикл рассылки с улучшенной системой проверок"""
        print("🚀 ЗАПУСК УЛУЧШЕННОЙ РАССЫЛКИ С ЗАЩИТОЙ ОТ БАНА")
        
        # НАСТРОЙКА ЗАДЕРЖЕК С ДИАПАЗОНАМИ
        self.get_custom_delays()
        
        # ДИАГНОСТИКА ФАЙЛОВ
        self.debug_file_location()
        
        print("=" * 50)

        # ЗАГРУЗКА ШАБЛОНОВ - ВОЗВРАЩАЕМ РАНДОМИЗАЦИЮ
        templates = self.load_message_templates()
        
        # Проверяем, выбран ли случайный режим или конкретный шаблон
        if len(templates) > 1:
            # Случайный режим - несколько шаблонов
            print("🎲 Режим: СЛУЧАЙНЫЙ ШАБЛОН для каждого пользователя")
            print(f"📚 Доступно шаблонов: {len(templates)}")
            for name, messages in templates.items():
                print(f"   - {name}: {len(messages)} сообщений")
        else:
            # Конкретный шаблон
            template_name = list(templates.keys())[0]
            messages = templates[template_name]
            print(f"📋 Используется шаблон: '{template_name}'")
            print(f"   📝 Сообщений: {len(messages)}")
            for i, msg in enumerate(messages, 1):
                print(f"   {i}. {msg}")
        
        usernames = self.load_usernames()
        
        if not usernames:
            print("❌ Нет юзернеймов для рассылки!")
            return

        # Настройка пересылки
        print("\n🔄 НАСТРОЙКА ПЕРЕСЫЛКИ ИЗ ИЗБРАННОГО")
        use_forward = input("Пересылать сообщения из избранного? (y/n): ").strip().lower()

        saved_messages = []
        forward_count = 0

        if use_forward == 'y':
            try:
                forward_count = int(input("Сколько сообщений пересылать? (1-5): ").strip())
                forward_count = max(1, min(5, forward_count))

                saved_messages = await self.get_saved_messages(limit=forward_count)

                if not saved_messages:
                    print("❌ Не удалось загрузить сообщения из избранного!")
                    use_forward = 'n'
                else:
                    print(f"✅ Готово к пересылке {len(saved_messages)} сообщений")
            except ValueError:
                print("❌ Неверное число! Пересылка отключена.")
                use_forward = 'n'

        # ПЕРВОНАЧАЛЬНАЯ ПРОВЕРКА СПАМ-БЛОКА
        print("\n🔍 ВЫПОЛНЯЮ ПЕРВОНАЧАЛЬНУЮ ПРОВЕРКУ СПАМ-БЛОКА...")
        if not await self.enhanced_spam_check():
            print("💥 НЕВОЗМОЖНО ПРОДОЛЖИТЬ ИЗ-ЗА ОГРАНИЧЕНИЙ!")
            return

        # ВАЛИДАЦИЯ ЮЗЕРНЕЙМОВ
        print("\n🔍 ПРОВЕРКА ЮЗЕРНЕЙМОВ...")
        valid_usernames = []

        for username in usernames:
            if await self.validate_username(username):
                valid_usernames.append(username)
            await asyncio.sleep(1)

        print(f"\n✅ Валидных юзернеймов: {len(valid_usernames)}/{len(usernames)}")

        if not valid_usernames:
            print("❌ Нет валидных юзернеймов для рассылки!")
            return

        # ПОДТВЕРЖДЕНИЕ
        total_base_messages = len(valid_usernames) * len(next(iter(templates.values()))) if len(templates) == 1 else len(valid_usernames) * 3
        total_forward_messages = len(valid_usernames) * forward_count if use_forward == 'y' else 0
        total_messages = total_base_messages + total_forward_messages

        confirm = input(f"\n⚠️ Начать рассылку {total_messages} сообщений для {len(valid_usernames)} пользователей? (y/n): ")
        if confirm.lower() != 'y':
            print("❌ Рассылка отменена")
            return

        # РАССЫЛКА С УЛУЧШЕННОЙ СИСТЕМОЙ БЕЗОПАСНОСТИ
        print("\n🔥 НАЧИНАЮ УЛУЧШЕННУЮ РАССЫЛКУ С ЗАЩИТОЙ...")
        successful_users = 0

        for i, username in enumerate(valid_usernames, 1):
            self.user_counter += 1
            print(f"\n📍 Пользователь {i}/{len(valid_usernames)}: {username}")

            # ВЫБОР ШАБЛОНА ДЛЯ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ
            if len(templates) > 1:
                # СЛУЧАЙНЫЙ РЕЖИМ - выбираем случайный шаблон для каждого пользователя
                template_name = random.choice(list(templates.keys()))
                user_messages = templates[template_name]
                print(f"   🎲 Случайный шаблон: '{template_name}' ({len(user_messages)} сообщений)")
            else:
                # КОНКРЕТНЫЙ РЕЖИМ - используем один шаблон для всех
                template_name = list(templates.keys())[0]
                user_messages = templates[template_name]
                print(f"   📋 Шаблон: '{template_name}' ({len(user_messages)} сообщений)")

            # ПЕРИОДИЧЕСКАЯ ПРОВЕРКА СПАМ-БЛОКА
            if self.user_counter % self.delays['spam_check_interval'] == 0:
                print(f"🛡️  Плановная проверка спам-блока (каждые {self.delays['spam_check_interval']} пользователей)...")
                if not await self.enhanced_spam_check():
                    print("💥 ОБНАРУЖЕНЫ КРИТИЧЕСКИЕ ОГРАНИЧЕНИЯ! ПРЕКРАЩАЮ РАБОТУ!")
                    break

            # Используем новую систему отправки с последовательностями
            if use_forward == 'y':
                success = await self.send_with_sequence(username, user_messages, saved_messages, forward_count)
            else:
                success = await self.send_multiple_messages(username, user_messages)

            if success:
                successful_users += 1
                # Сбрасываем счетчик ошибок при успешной отправке
                self.consecutive_failures = max(0, self.consecutive_failures - 1)
            else:
                # ПРОВЕРКА СПАМ-БЛОКА ПОСЛЕ НЕУДАЧНОЙ РАССЫЛКИ
                print("🛡️  Неудачная рассылка, проверяю спам-блок...")
                if not await self.enhanced_spam_check():
                    print("💥 КРИТИЧЕСКИЕ ОГРАНИЧЕНИЯ! ПРЕКРАЩАЮ РАБОТУ!")
                    break

            # Задержка между пользователями с поддержкой диапазонов
            if i < len(valid_usernames):
                delay = self.parse_delay_input(self.delays['between_users'])
                print(f"⏳ Задержка {delay} сек до следующего пользователя...")
                await asyncio.sleep(delay)

        # СТАТИСТИКА
        print("\n" + "=" * 50)
        print("📊 УЛУЧШЕННАЯ РАССЫЛКА ЗАВЕРШЕНА!")
        print(f"✅ Успешно отправлено: {self.sent_count} сообщений")
        print(f"🔄 Переслано из избранного: {self.forward_count} сообщений")
        print(f"❌ Ошибок: {self.failed_count}")
        print(f"🎯 Обработано пользователей: {len(valid_usernames)}")
        print(f"👤 Успешных рассылок: {successful_users}")
        print(f"🚨 Последовательных ошибок: {self.consecutive_failures}")
        print("=" * 50)


async def main():
    spammer = UltimateTelegramSpammer()

    try:
        if await spammer.initialize_working_auth():
            await spammer.start_spam()
        else:
            print("❌ Не удалось авторизоваться")
    except SystemExit:
        print("💥 ПРОГРАММА ОСТАНОВЛЕНА ИЗ-ЗА КРИТИЧЕСКИХ ОШИБОК!")
    except Exception as e:
        print(f"💥 Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if spammer.client:
            await spammer.client.disconnect()


if __name__ == "__main__":
    print("🤖 ULTIMATE TELEGRAM SPAMMER v3.0")
    print("С УЛУЧШЕННОЙ ЗАЩИТОЙ ОТ БАНА!")
    print("=" * 50)
    asyncio.run(main())
