from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich.align import Align
from rich.text import Text
from rich.style import Style
from rich import box
import os

console = Console()

class ConsoleUI:
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def pause(self):
        console.print("\n[bold red]Нажмите Enter, чтобы продолжить...[/bold red]")
        input()
        self.clear_screen()

    def print_header(self, animate=True):
        # Anime Girl ASCII Art + Decorative POIZON TEAM Header
        art_lines = [
            "⠄⠄⠄⢰⣧⣼⣯⠄⣸⣠⣶⣶⣦⣾⠄⠄⠄⠄⡀⠄⢀⣿⣿⠄⠄⠄⢸⡇⠄⠄",
            "⠄⠄⠄⣾⣿⠿⠿⠶⠿⢿⣿⣿⣿⣿⣦⣤⣄⢀⡅⢠⣾⣛⡉⠄⠄⠄⠸⢀⣿⠄",
            "⠄⠄⢀⡋⣡⣴⣶⣶⡀⠄⠄⠙⢿⣿⣿⣿⣿⣿⣴⣿⣿⣿⢃⣤⣄⣀⣥⣿⣿⠄",
            "⠄⠄⢸⣇⠻⣿⣿⣿⣧⣀⢀⣠⡌⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠿⠿⣿⣿⣿⠄",
            "⠄⢀⢸⣿⣷⣤⣤⣤⣬⣙⣛⢿⣿⣿⣿⣿⣿⣿⡿⣿⣿⡍⠄⠄⢀⣤⣄⠉⠋⣰",
            "⠄⣼⣖⣿⣿⣿⣿⣿⣿⣿⣿⣿⢿⣿⣿⣿⣿⣿⢇⣿⣿⡷⠶⠶⢿⣿⣿⠇⢀⣤",
            "⠘⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣽⣿⣿⣿⡇⣿⣿⣿⣿⣿⣿⣷⣶⣥⣴⣿⡗",
            "⢀⠈⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡟⠄",
            "⢸⣿⣦⣌⣛⣻⣿⣿⣧⠙⠛⠛⡭⠅⠒⠦⠭⣭⡻⣿⣿⣿⣿⣿⣿⣿⣿⡿⠃⠄",
            "⠘⣿⣿⣿⣿⣿⣿⣿⣿⡆⠄⠄⠄⠄⠄⠄⠄⠄⠹⠈⢋⣽⣿⣿⣿⣿⣵⣾⠃⠄",
            "⠄⠘⣿⣿⣿⣿⣿⣿⣿⣿⠄⣴⣿⣶⣄⠄⣴⣶⠄⢀⣾⣿⣿⣿⣿⣿⣿⠃⠄⠄",
            "⠄⠄⠈⠻⣿⣿⣿⣿⣿⣿⡄⢻⣿⣿⣿⠄⣿⣿⡀⣾⣿⣿⣿⣿⣛⠛⠁⠄⠄⠄",
            "⠄⠄⠄⠄⠈⠛⢿⣿⣿⣿⠁⠞⢿⣿⣿⡄⢿⣿⡇⣸⣿⣿⠿⠛⠁⠄⠄⠄⠄⠄",
            "⠄⠄⠄⠄⠄⠄⠄⠉⠻⣿⣿⣾⣦⡙⠻⣷⣾⣿⠃⠿⠋⠁⠄⠄⠄⠄⠄⢀⣠⣴",
            "⣿⣿⣿⣶⣶⣮⣥⣒⠲⢮⣝⡿⣿⣿⡆⣿⡿⠃⠄⠄⠄⠄⠄⠄⠄⣠⣴⣿⣿⣿"
        ]
        
        # Side decoration ASCII art
        side_art = [
            "⠄⠄⠄⠄⠄⠄⠄⠄⠄⢀⣠⠴⠒⢛⣋⣉⣉⣉⣉⣛⠓⠦⣤⣀⠄⠄⠄⠄⠄⠄",
            "⠄⠄⠄⠄⠄⠄⣠⠴⢚⡭⠖⠚⠉⠉⠁⠄⠄⠄⠄⠉⠉⠓⠲⢭⡓⢦⡀⠄⠄⠄",
            "⠄⠄⠄⠄⣠⢞⡥⠚⠉⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠉⠳⡝⢦⠄⠄",
            "⠄⠄⠄⣰⣫⠞⡤⡀⠄⢀⠄⠄⠄⠄⡀⠄⡀⠄⠄⡀⠄⠄⠄⠄⠄⠄⠘⣎⢧⠄",
            "⠄⠄⢰⣷⠇⠈⠛⣵⠄⠄⢁⡆⠄⢠⠇⠸⢼⡀⠾⠻⠢⡄⠄⠄⠄⠄⠄⠘⡾⡆",
            "⠄⠄⡏⡼⠄⠄⣼⠏⠄⢠⣾⠄⢀⡞⣳⡀⠈⣧⠄⠄⠄⢹⡄⢀⡶⣛⣓⣦⢹⣷",
            "⠄⢸⠁⡇⠄⣸⠁⠄⣠⢯⡇⢀⣾⣀⠄⢳⡄⢻⡄⠄⠄⠈⣿⣸⣸⠁⠄⢸⠈⢹",
            "⠄⢸⠄⡇⢠⠇⢀⡜⢁⣟⡴⠋⠄⠉⠉⠓⠻⡜⡇⠄⢀⣖⡿⠿⠋⠄⠄⠋⠉⢻",
            "⠄⢿⠄⣇⢸⡞⠁⢠⡾⠋⠄⠄⠄⠄⠄⠄⠄⢻⡇⠄⠸⣟⠁⠄⠄⡟⢦⠄⠄⣸",
            "⠄⢸⠄⠹⡾⡯⠿⠦⡄⠄⠄⠄⢀⣤⣦⣄⡀⠄⣧⠄⠄⠈⡷⠆⠄⣇⠸⡆⢾⡷",
            "⠄⢸⠄⠄⡇⣷⠄⠄⠄⠄⠄⠄⠄⠄⠄⠈⠙⠃⣿⠄⠄⠸⣇⠄⢀⣿⠄⠹⣾⠃",
            "⠄⢸⠄⠄⡇⣿⠄⠄⠘⠄⠄⠄⠄⠄⠄⠄⠄⠄⣿⠄⠄⢸⣿⣿⠉⢸⠄⠄⢙⠄",
            "⠄⠈⡇⠄⢧⢻⡀⠄⠄⣀⠄⠄⠄⣀⠄⠄⠄⠄⣿⠄⠄⢸⠉⢸⠄⠈⡇⠄⠄⢧",
            "⠄⠄⢹⠄⢸⠈⢷⣄⠄⠈⠃⠘⠉⠁⠄⠄⠄⣠⣿⠄⠄⡏⠄⠘⡀⠄⢿⠄⠄⠈",
            "⠄⠄⠄⢇⠄⢇⠄⠙⠳⣤⡀⠄⢀⣠⡤⢖⣋⡥⡇⠄⣸⠄⠄⠄⣇⠄⢹⡇⠄⠄"
        ]
        
        # Pad side art if needed
        while len(side_art) < len(art_lines):
            side_art.append("⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄⠄")
        
        from rich.table import Table
        
        grid = Table.grid(expand=False, padding=(0, 2))
        grid.add_column(justify="right")
        grid.add_column(justify="center")
        grid.add_column(justify="left")
        
        # Add decorative title to grid first
        title_lines = [
            "●▬▬▬▬▬▬▬▬▬▬▬▬ஜ۩۞۩ஜ▬▬▬▬▬▬▬▬▬▬▬▬●",
            "░░░░░░░░░░░░░░POIZON TEAM░░░░░░░░░░░░░",
            "●▬▬▬▬▬▬▬▬▬▬▬▬ஜ۩۞۩ஜ▬▬▬▬▬▬▬▬▬▬▬▬●"
        ]
        
        # Add decorative title rows to grid
        for title_line in title_lines:
            grid.add_row(
                Text("", style="bold red"),
                Text(title_line, style="bold red", justify="center"),
                Text("", style="bold red")
            )
        
        # Add a separator row
        grid.add_row(
            Text("", style="bold red"),
            Text("", style="bold red"),
            Text("", style="bold red")
        )
        
        # Add anime art rows
        for i in range(len(art_lines)):
            side_line = side_art[i] if i < len(side_art) else ""
            art_line = art_lines[i]
            
            grid.add_row(
                Text(side_line, style="bold red"),
                Text(art_line, style="bold red"),
                Text(side_line, style="bold red")
            )
        
        panel = Panel(
            grid,
            border_style="red",
            box=box.DOUBLE,
            subtitle="[bold white]⚠️  PRIVATE SOFTWARE  ⚠️[/bold white]"
        )
        console.print(Align.center(panel))

    def show_menu(self):
        # Side ASCII art for menu
        side_art = [
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠛⠁⠈⠛⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣦⠄⢰⡆⠄⣴⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡆⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⡿⢿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⡿⢿⣿⣿⣿",
            "⣿⣿⡿⠃⠄⠉⠛⠛⠛⠛⠃⠸⠇⠘⠛⠛⠛⠛⠉⠄⠘⢿⣿⣿",
            "⣿⣦⣄⠄⠛⠛⠛⠛⠛⠛⠛⢄⡠⠙⠛⠛⠛⠛⠛⠛⠄⣠⣴⣿",
            "⣿⣿⣿⣆⣠⣶⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣶⣄⣰⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⢸⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠃⢸⡇⠸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⠋⠄⠘⠃⠄⠙⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⡄⢠⣶⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿",
            "⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿"
        ]
        
        table = Table(
            show_header=True, 
            header_style="bold white on red",
            border_style="bold red",
            box=box.HEAVY_HEAD,
            title="[bold red]☠️ ПАНЕЛЬ УПРАВЛЕНИЯ ☠️[/bold red]",
            expand=False
        )
        table.add_column("ID", style="bold red", justify="center", width=4)
        table.add_column("ОПЕРАЦИЯ", style="bold white")
        table.add_column("СТАТУС", style="italic red", justify="right")

        actions = [
            ("1", "ДОБАВИТЬ АККАУНТ (Вход)", "ГОТОВО"),
            ("2", "СПИСОК СЕССИЙ", "ОЖИДАНИЕ"),
            ("3", "ЗАПУСТИТЬ АТАКУ (Спам)", "ЗАРЯЖЕНО"),
            ("4", "НАСТРОЙКИ ЗАДЕРЖЕК", "РУЧНОЙ"),
            ("5", "ПАРСЕР ЧАТОВ (Быстрый)", "АВТО"),
            ("6", "ПАРСЕР ЧАТОВ (Ручной)", "ВЫБОР"),
            ("7", "ПОИСК ЧАТОВ ПО ТЕМЕ", "ПОИСК"),
            ("8", "МЕНЕДЖЕР ШАБЛОНОВ", "НОВОЕ"),
            ("9", "PREMIUM ПАРСЕР (Global)", "BETA"),
            ("0", "ОТКЛЮЧИТЬСЯ (Выход)", "ОФФЛАЙН")
        ]

        for action_id, description, status in actions:
            table.add_row(action_id, description, status)

        grid = Table.grid(expand=False, padding=(0, 2))
        grid.add_column(justify="right")
        grid.add_column(justify="center")
        grid.add_column(justify="left")
        
        # Display side art
        side_display = "\n".join(side_art)
        
        grid.add_row(
            Text(side_display, style="bold red"),
            table,
            Text(side_display, style="bold red")
        )
        
        console.print(Align.center(grid))
        return Prompt.ask("[bold red]ВЫБЕРИТЕ ДЕЙСТВИЕ[/bold red]", choices=[a[0] for a in actions])

    def show_sessions(self, sessions):
        table = Table(
            title="[bold red]АКТИВНЫЕ СЕССИИ[/bold red]",
            border_style="red",
            box=box.HEAVY_EDGE
        )
        table.add_column("SESSION ID", style="bold white")
        table.add_column("СТАТУС", style="bold red")
        
        for session in sessions:
            table.add_row(session, "ПОДКЛЮЧЕНО 🔴")
            
        console.print(table)
        
        # Add option to clear sessions
        from rich.prompt import Confirm
        if sessions and Confirm.ask("[bold red]Очистить все сессии?[/bold red]", default=False):
            return True
        return False

    def get_targets_config(self):
        """Helper to get targets configuration"""
        console.print("[bold white]1. ЦЕЛИ (Пользователи)[/bold white]")
        target_source = Prompt.ask("[cyan]Источник[/cyan]", choices=["file", "manual"], default="file")
        
        usernames = []
        if target_source == "file":
            f_path = Prompt.ask("[cyan]Путь к файлу[/cyan]", default="usernames.txt")
            try:
                targets_config = {"type": "file", "path": f_path}
            except:
                targets_config = {"type": "file", "path": "usernames.txt"}
        else:
            console.print("[yellow]Введите юзернеймы (можно через запятую, пустая строка для завершения):[/yellow]")
            while True:
                u_input = Prompt.ask("[cyan]User(s)[/cyan]", default="")
                if not u_input:
                    break
                # Split by comma and add all
                parts = [p.strip() for p in u_input.split(',') if p.strip()]
                usernames.extend(parts)
            targets_config = {"type": "manual", "data": usernames}
        return targets_config

    def get_campaign_config(self):
        console.print(Panel("[bold red]⚠ НАСТРОЙКА АТАКИ ⚠[/bold red]", border_style="red"))
        
        # 1. Targets
        targets_config = self.get_targets_config()

        # 2. Messages / Templates
        console.print("\n[bold white]2. СООБЩЕНИЯ (Шаблоны)[/bold white]")
        msg_source = Prompt.ask("[cyan]Источник[/cyan]", choices=["file", "manual", "saved", "skip"], default="file")
        
        templates = [] # List of lists
        messages_config = {"type": "manual", "data": []}

        if msg_source == "file":
            f_path = Prompt.ask("[cyan]Путь к файлу[/cyan]", default="messages.txt")
            messages_config = {"type": "file", "path": f_path}
        elif msg_source == "saved":
            messages_config = {"type": "saved"} # Main.py will handle selection
        elif msg_source == "skip":
            messages_config = {"type": "skip"}
        else:
            console.print("[yellow]Введите шаблоны. Для каждого шаблона вводите сообщения по одному.[/yellow]")
            console.print("[yellow]Пустая строка завершает ввод текущего шаблона.[/yellow]")
            console.print("[yellow]Два раза Enter - завершить ввод всех шаблонов.[/yellow]")
            
            while True:
                console.print(f"[bold cyan]Шаблон #{len(templates)+1}[/bold cyan]")
                current_msgs = []
                while True:
                    msg = Prompt.ask(f"[cyan]Сообщение {len(current_msgs)+1} (Enter для завершения шаблона)[/cyan]", default="")
                    if not msg:
                        break
                    current_msgs.append(msg)
                
                if current_msgs:
                    templates.append(current_msgs)
                else:
                    break # Empty template means stop
            
            messages_config = {"type": "manual", "data": templates}

        # 3. Strategy
        console.print("\n[bold white]3. РЕЖИМ ОТПРАВКИ[/bold white]")
        strategy = Prompt.ask("[cyan]Выбор шаблона[/cyan]", choices=["random", "specific"], default="random")
        
        # 4. Forwarding
        console.print("\n[bold white]4. ПЕРЕСЫЛКА (Избранное)[/bold white]")
        from rich.prompt import Confirm
        forward_config = {"enabled": False}
        
        if Confirm.ask("[cyan]Включить пересылку сообщений?[/cyan]", default=False):
            count = int(Prompt.ask("[cyan]Количество последних сообщений из Избранного[/cyan]", default="1"))
            forward_config = {"enabled": True, "count": count}

        return {
            "targets": targets_config,
            "messages": messages_config,
            "strategy": strategy,
            "forward": forward_config
        }

    def select_template(self, templates):
        """Helper to let user pick a specific template from a list"""
        console.print("\n[bold white]ДОСТУПНЫЕ ШАБЛОНЫ:[/bold white]")
        for i, t in enumerate(templates):
            preview = " | ".join(t)
            console.print(f"{i+1}. {preview}")
        
        choice = int(Prompt.ask("[cyan]Выберите номер шаблона[/cyan]", default="1"))
        return max(0, min(choice - 1, len(templates) - 1))

    def get_parser_settings(self):
        console.print(Panel("[bold cyan]🔍 НАСТРОЙКИ ПАРСЕРА[/bold cyan]", border_style="cyan"))
        target_chat = Prompt.ask("[cyan]Ссылка или юзернейм чата (например @chat)[/cyan]")
        limit_str = Prompt.ask("[cyan]Лимит участников (Enter для всех)[/cyan]", default="")
        
        # Filters
        filters = {}
        
        # Premium Filter
        prem_choice = Prompt.ask("[cyan]Фильтр Premium? (y - только прем, n - без прем, Enter - все)[/cyan]", default="")
        if prem_choice.lower() == 'y':
            filters['premium'] = True
        elif prem_choice.lower() == 'n':
            filters['premium'] = False
            
        # Gender Filter
        gender_choice = Prompt.ask("[cyan]Фильтр по полу? (m - муж, f - жен, Enter - все)[/cyan]", default="")
        if gender_choice.lower() in ['m', 'f']:
            filters['gender'] = gender_choice.lower()

        limit = int(limit_str) if limit_str.isdigit() else None
        return target_chat, limit, filters

    def get_proxy_details(self):
        from rich.prompt import Confirm
        console.print(Panel("[bold yellow]🌐 НАСТРОЙКА СЕТЕВОГО МАРШРУТА[/bold yellow]", border_style="yellow"))
        
        if not Confirm.ask("[bold white]Использовать прокси-сервер (например, для смены IP)?[/bold white]", default=False):
            return None
            
        proxy_type = Prompt.ask("[cyan]Тип прокси[/cyan]", choices=["http", "socks5"], default="socks5")
        addr = Prompt.ask("[cyan]IP адрес[/cyan]")
        port = Prompt.ask("[cyan]Порт[/cyan]")
        username = Prompt.ask("[cyan]Логин (если есть)[/cyan]", default=None)
        password = Prompt.ask("[cyan]Пароль (если есть)[/cyan]", default=None)
        
        return {
            "type": proxy_type,
            "addr": addr,
            "port": port,
            "username": username,
            "password": password
        }

    def show_error(self, message):
        console.print(Panel(f"[bold red]❌ СИСТЕМНАЯ ОШИБКА: {message}[/bold red]", border_style="red", title="КРИТИЧЕСКИЙ СБОЙ"))

    def show_success(self, message):
        console.print(f"[bold white]✔ ОПЕРАЦИЯ УСПЕШНА:[/bold white] {message}")

    def get_search_query(self):
        console.print(Panel("[bold cyan]🔍 ПОИСК ЧАТОВ[/bold cyan]", border_style="cyan"))
        query = Prompt.ask("[cyan]Введите тему или ключевое слово для поиска[/cyan]")
        return query

    def show_search_results(self, results):
        if not results:
            console.print("[bold red]❌ Ничего не найдено по вашему запросу.[/bold red]")
            return

        table = Table(title=f"Результаты поиска ({len(results)})", border_style="green")
        table.add_column("Название", style="bold white")
        table.add_column("Юзернейм", style="cyan")
        table.add_column("Участников", style="yellow")

        for chat in results:
            table.add_row(
                chat['title'],
                chat['username'],
                str(chat['participants'])
            )
        
        console.print(table)
    def show_template_manager(self, templates):
        """
        Show template manager menu
        :param templates: dict of name -> list of messages
        """
        console.print(Panel("[bold magenta]📂 МЕНЕДЖЕР ШАБЛОНОВ[/bold magenta]", border_style="magenta"))
        
        table = Table(title="Сохраненные шаблоны", border_style="magenta")
        table.add_column("Название", style="bold white")
        table.add_column("Сообщения", style="cyan")
        
        for name, msgs in templates.items():
            preview = " | ".join(msgs)
            if len(preview) > 50:
                preview = preview[:47] + "..."
            table.add_row(name, preview)
            
        console.print(table)
        
        console.print("\n[bold white]ДЕЙСТВИЯ:[/bold white]")
        console.print("1. [green]Добавить новый[/green]")
        console.print("2. [red]Удалить шаблон[/red]")
        console.print("0. [yellow]Назад[/yellow]")
        
        return Prompt.ask("[magenta]Выбор[/magenta]", choices=["1", "2", "0"], default="0")

    def get_new_template_input(self):
        console.print("[bold green]СОЗДАНИЕ ШАБЛОНА[/bold green]")
        name = Prompt.ask("[cyan]Название шаблона[/cyan]")
        if not name: return None, None
        
        console.print("[yellow]Вводите сообщения по очереди. Пустая строка для завершения.[/yellow]")
        msgs = []
        while True:
            msg = Prompt.ask(f"[cyan]Сообщение {len(msgs)+1}[/cyan]", default="")
            if not msg:
                break
            msgs.append(msg)
            
        return name, msgs

    def get_template_to_delete(self, templates):
        name = Prompt.ask("[red]Введите название шаблона для удаления[/red]")
        return name

    def get_premium_search_settings(self):
        console.print(Panel("[bold magenta]💎 PREMIUM ПАРСЕР (Global)[/bold magenta]", border_style="magenta"))
        
        mode = Prompt.ask("[cyan]Режим ввода ключевых слов[/cyan]", choices=["manual", "auto"], default="manual")
        
        if mode == "manual":
            console.print("[yellow]Введите ключевые слова для поиска чатов (через запятую).[/yellow]")
            console.print("[italic]Пример: crypto, marketing, design[/italic]")
            keywords_str = Prompt.ask("[cyan]Ключевые слова[/cyan]")
            keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
        else:
            # Auto-generate / Popular keywords
            console.print("[bold green]🤖 Активирован режим АВТО-ГЕНЕРАЦИИ[/bold green]")
            console.print("[italic]Используем расширенную базу популярных запросов (RU/EN)...[/italic]")
            
            # Massive list of high-traffic keywords
            keywords = [
                # Crypto / Finance
                "crypto", "bitcoin", "btc", "ethereum", "eth", "usdt", "binance", "bybit", "okx", 
                "trading", "signals", "pump", "airdrop", "ton", "notcoin", "hamster", "blum",
                "invest", "forex", "money", "zarabotok", "cryptochat", "gem", "memecoin",
                "крипта", "биткоин", "эфир", "трейдинг", "сигналы", "памп", "аирдроп", "тон", 
                "ноткоин", "хомяк", "инвестиции", "форекс", "деньги", "заработок", "арбитраж", "p2p",
                
                # Business / Work
                "business", "startup", "marketing", "smm", "seo", "freelance", "work", "jobs",
                "vacancy", "remote", "udalenka", "temshik", "dark", "arbitrage", "traffic",
                "бизнес", "стартап", "маркетинг", "смм", "сео", "фриланс", "работа", "вакансии",
                "удаленка", "темщик", "арбитраж", "трафик", "схемы", "услуги", "барахолка",
                
                # Social / Dating
                "chat", "talk", "dating", "love", "friends", "girls", "boys", "meet",
                "moscow", "piter", "kiev", "minsk", "kazakhstan", "usa", "dubai",
                "чат", "общение", "знакомства", "любовь", "друзья", "девушки", "парни", "встречи",
                "москва", "питер", "киев", "минск", "казахстан", "россия", "украина",
                
                # Games
                "games", "roblox", "minecraft", "cs2", "csgo", "dota2", "pubg", "mobile",
                "brawlstars", "standoff", "fortnite", "gta", "samp", "steam",
                "игры", "роблокс", "майнкрафт", "кс2", "дота", "пабг", "бравл", "стандофф",
                
                # Other
                "news", "humor", "memes", "films", "music", "auto", "cars", "sport", "betting",
                "casino", "slots", "shop", "marketplace", "sale",
                "новости", "юмор", "мемы", "кино", "музыка", "авто", "спорт", "ставки",
                "казино", "слоты", "магазин", "продажа", "куплю"
            ]
            
            import random
            random.shuffle(keywords)
            console.print(f"[dim]Загружено {len(keywords)} ключевых слов. Начинаем сканирование...[/dim]")
        
        return keywords
