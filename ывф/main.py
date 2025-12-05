import asyncio
import os
import sys
import argparse
from config.settings import DEFAULT_DELAYS, DATA_DIR
from core.session_manager import SessionManager
from core.spammer import Spammer
from core.parser import ChatParser
from core.template_manager import TemplateManager
from core.searcher import PremiumSearcher
from ui.console import ConsoleUI

async def main():
    # CLI Argument Parsing
    parser = argparse.ArgumentParser(description="Ultimate Telegram Spammer")
    parser.add_argument("--add-account", help="Add a new account with the given name")
    parser.add_argument("--spam", action="store_true", help="Start spamming immediately")
    parser.add_argument("--session", help="Name of the session to use")
    parser.add_argument("--users", help="Path to usernames file")
    parser.add_argument("--messages", help="Path to messages file")
    parser.add_argument("--delay-msg", help="Delay between messages (e.g. '5' or '2-5')")
    
    args = parser.parse_args()

    ui = ConsoleUI()
    session_manager = SessionManager()
    template_manager = TemplateManager()
    
    # Ensure data files exist
    if not os.path.exists(os.path.join(DATA_DIR, 'usernames.txt')):
        with open(os.path.join(DATA_DIR, 'usernames.txt'), 'w') as f:
            f.write("me\n")
    if not os.path.exists(os.path.join(DATA_DIR, 'messages.txt')):
        with open(os.path.join(DATA_DIR, 'messages.txt'), 'w', encoding='utf-8') as f:
            f.write("Привет! Это тестовое сообщение.\n")

    ui.print_header()

    # Handle CLI arguments
    if args.add_account:
        await session_manager.create_session(args.add_account)
        ui.show_success(f"Аккаунт {args.add_account} добавлен!")
        return

    # Direct Spam Mode via CLI
    if args.spam:
        if not args.session:
            ui.show_error("Для режима --spam необходимо указать сессию через --session!")
            return
        
        client = await session_manager.get_client(args.session)
        if not client:
            return

        # Determine files
        u_file = args.users if args.users else 'usernames.txt'
        m_file = args.messages if args.messages else 'messages.txt'
        
        # Update delays if provided
        if args.delay_msg:
            DEFAULT_DELAYS['between_messages'] = args.delay_msg

        try:
            # Try to find files in current dir or data dir
            u_path = u_file if os.path.exists(u_file) else os.path.join(DATA_DIR, u_file)
            m_path = m_file if os.path.exists(m_file) else os.path.join(DATA_DIR, m_file)

            with open(u_path, 'r') as f:
                usernames = [line.strip() for line in f if line.strip()]
            
            with open(m_path, 'r', encoding='utf-8') as f:
                messages = [line.strip() for line in f if line.strip()]
                
            spammer = Spammer(client, DEFAULT_DELAYS)
            # CLI mode only supports simple messages for now, or we could adapt it
            # For now, let's assume simple message list
            templates = [[m] for m in messages]
            await spammer.run_campaign(usernames, templates)
            return

        except FileNotFoundError:
            ui.show_error(f"Файлы не найдены: {u_file} или {m_file}")
            return

    ui.clear_screen()
    ui.print_header(animate=True)

    while True:
        # Header is already printed on first run, or after clear
        choice = ui.show_menu()

        if choice == "1":
            name = input("Введите имя новой сессии: ")
            proxy_config = ui.get_proxy_details()
            if await session_manager.create_session(name, proxy_config):
                ui.show_success("Сессия создана!")
            else:
                ui.show_error("Не удалось создать сессию")
            ui.pause()

        elif choice == "2":
            sessions = session_manager.list_sessions()
            should_clear = ui.show_sessions(sessions)
            if should_clear:
                count = session_manager.clear_sessions()
                ui.show_success(f"Удалено сессий: {count}")
            ui.pause()

        elif choice == "3":
            sessions = session_manager.list_sessions()
            if not sessions:
                ui.show_error("Нет активных сессий! Добавьте аккаунт.")
                ui.pause()
                continue
            
            ui.show_sessions(sessions)
            session_name = input("Введите имя сессии для работы: ")
            
            client = await session_manager.get_client(session_name)
            if not client:
                ui.pause()
                continue

            config = ui.get_campaign_config()
            
            # 1. Prepare Targets
            usernames = []
            if config['targets']['type'] == 'file':
                try:
                    path = config['targets']['path']
                    full_path = path if os.path.exists(path) else os.path.join(DATA_DIR, path)
                    with open(full_path, 'r') as f:
                        usernames = [line.strip() for line in f if line.strip()]
                except FileNotFoundError:
                    ui.show_error(f"Файл целей не найден: {config['targets']['path']}")
                    ui.pause()
                    continue
            else:
                usernames = config['targets']['data']

            if not usernames:
                ui.show_error("Список целей пуст!")
                ui.pause()
                continue

            # 2. Prepare Templates / Forwarding
            templates = []
            message_ids = []
            
            # 2.1 Load Templates (Step 2)
            if config['messages']['type'] != 'skip':
                if config['messages']['type'] == 'file':
                    try:
                        path = config['messages']['path']
                        full_path = path if os.path.exists(path) else os.path.join(DATA_DIR, path)
                        with open(full_path, 'r', encoding='utf-8') as f:
                            for line in f:
                                if line.strip():
                                    msgs = [line.strip()]
                                    templates.append(msgs)
                    except FileNotFoundError:
                        ui.show_error(f"Файл сообщений не найден: {config['messages']['path']}")
                        ui.pause()
                        continue
                elif config['messages']['type'] == 'saved':
                    saved_templates = template_manager.load_templates()
                    if not saved_templates:
                        ui.show_error("Нет сохраненных шаблонов! Создайте их в Менеджере шаблонов.")
                        ui.pause()
                        continue
                    templates = list(saved_templates.values())
                else:
                    templates = config['messages']['data']

            # 2.2 Load Forwarding (Step 4)
            if config['forward']['enabled']:
                count = config['forward']['count']
                try:
                    print(f"📥 Получение {count} сообщений из Избранного...")
                    history = await client.get_messages('me', limit=count)
                    # Get IDs in correct order (oldest to newest or newest to oldest? usually newest comes first in history)
                    # history is usually newest first. If we want to forward in order, we might want to reverse.
                    # But forward_messages usually handles list order.
                    message_ids = [msg.id for msg in history]
                    if not message_ids:
                        ui.show_error("В Избранном нет сообщений!")
                        ui.pause()
                        continue
                except Exception as e:
                    ui.show_error(f"Ошибка получения сообщений: {e}")
                    ui.pause()
                    continue

            if not templates and not message_ids:
                ui.show_error("Не выбраны ни сообщения, ни пересылка!")
                ui.pause()
                continue

            # 3. Apply Strategy & Run
            spammer = Spammer(client, DEFAULT_DELAYS)
            
            # Determine randomization
            randomize = False
            if config['strategy'] == 'specific':
                if len(templates) > 1:
                    idx = ui.select_template(templates)
                    templates = [templates[idx]] # Keep only the selected one
            else:
                randomize = True
            
            # Run combined campaign
            await spammer.run_campaign(usernames, templates, message_ids, randomize=randomize)
            
            ui.pause()

        elif choice == "4":
            # Settings
            # TODO: Implement settings editor
            print("Настройки задержек находятся в config/settings.py")
            ui.pause()

        elif choice == "5" or choice == "6":
            # 5 = Quick (Auto), 6 = Manual (Select)
            sessions = session_manager.list_sessions()
            if not sessions:
                ui.show_error("Нет активных сессий! Добавьте аккаунт.")
                ui.pause()
                continue
            
            client = None
            if choice == "5":
                # Quick mode: use first session
                session_name = sessions[0]
                ui.show_success(f"Авто-выбор сессии: {session_name}")
                client = await session_manager.get_client(session_name)
            else:
                # Manual mode
                ui.show_sessions(sessions)
                session_name = input("Введите имя сессии для парсинга: ")
                client = await session_manager.get_client(session_name)

            if not client:
                ui.pause()
                continue

            target_chat, limit, filters = ui.get_parser_settings()
            
            parser = ChatParser(client)
            usernames = await parser.parse_chat(target_chat, limit, filters)
            
            if usernames:
                # Create storage group
                chat_title = target_chat.split('/')[-1].replace('@', '')
                storage_group = await parser.create_storage_group(chat_title)
                
                if storage_group:
                    await parser.save_to_group(storage_group, usernames)
                    ui.show_success(f"Собрано {len(usernames)} пользователей. Сохранено в группу user({chat_title})")
                else:
                    ui.show_error("Не удалось создать группу для сохранения")
            else:
                ui.show_error("Не удалось собрать пользователей или список пуст")
            
            ui.pause()

        elif choice == "7":
            # Search Chats
            sessions = session_manager.list_sessions()
            if not sessions:
                ui.show_error("Нет активных сессий! Сначала добавьте аккаунт.")
                ui.pause()
                continue
                
            # Auto-select first session for search
            client = await session_manager.get_client(sessions[0])
            if not client:
                ui.pause()
                continue
                
            query = ui.get_search_query()
            parser = ChatParser(client)
            results = await parser.search_chats(query)
            ui.show_search_results(results)
            ui.pause()

        elif choice == "8":
            # Template Manager
            while True:
                ui.clear_screen()
                templates = template_manager.load_templates()
                action = ui.show_template_manager(templates)
                
                if action == "1": # Add
                    name, msgs = ui.get_new_template_input()
                    if name and msgs:
                        template_manager.save_template(name, msgs)
                        ui.show_success(f"Шаблон '{name}' сохранен!")
                    else:
                        ui.show_error("Некорректные данные")
                    ui.pause()
                    
                elif action == "2": # Delete
                    name = ui.get_template_to_delete(templates)
                    if template_manager.delete_template(name):
                        ui.show_success(f"Шаблон '{name}' удален!")
                    else:
                        ui.show_error("Шаблон не найден")
                    ui.pause()
                    
                elif action == "0": # Back
                    break

        elif choice == "9":
            # Premium Searcher
            sessions = session_manager.list_sessions()
            if not sessions:
                ui.show_error("Нет активных сессий! Сначала добавьте аккаунт.")
                ui.pause()
                continue
                
            # Manual selection
            ui.show_sessions(sessions)
            session_name = input("Введите имя сессии для поиска: ")
            
            client = await session_manager.get_client(session_name)
            if not client:
                ui.pause()
                continue
                
            keywords = ui.get_premium_search_settings()
            if keywords:
                searcher = PremiumSearcher(client)
                users = await searcher.search_and_scrape(keywords)
                await searcher.save_to_file()
            
            ui.pause()
        
        elif choice == "0":
            ui.clear_screen()
            sys.exit()
        
        # Re-print header after clear (Static, no animation to save time)
        ui.print_header(animate=False)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nВыход...")
