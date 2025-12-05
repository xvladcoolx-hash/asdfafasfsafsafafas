import asyncio
import random
import sys

def parse_delay_input(delay_str):
    """Парсит ввод задержки: число или диапазон (например, '2-5')"""
    if isinstance(delay_str, int):
        return delay_str
        
    if '-' in str(delay_str):
        try:
            min_delay, max_delay = map(int, delay_str.split('-'))
            return random.randint(min_delay, max_delay)
        except:
            return int(delay_str) if str(delay_str).isdigit() else 5
    else:
        return int(delay_str) if str(delay_str).isdigit() else 5

def validate_delay_input(delay_str):
    """Проверяет корректность ввода задержки"""
    if '-' in str(delay_str):
        parts = str(delay_str).split('-')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[0]) <= int(parts[1])
    return str(delay_str).isdigit()

async def input_with_timeout(prompt, timeout=120):
    """Ввод с таймаутом"""
    print(prompt, end='', flush=True)
    try:
        user_input = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline),
            timeout=timeout
        )
        return user_input.strip()
    except asyncio.TimeoutError:
        print("\n⏰ Таймаут ввода!")
        return None
