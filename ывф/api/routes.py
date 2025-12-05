from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import json
from core.session_manager import SessionManager
from core.spammer import Spammer
from core.parser import ChatParser
from core.parser import ChatParser
from config.settings import DEFAULT_DELAYS
from core.auth import verify_token, LoginRequest
from fastapi import Depends

router = APIRouter()
session_manager = SessionManager()

# Global state for active spammer
active_spammer_task = None
stop_spammer_flag = False
log_queues: List[asyncio.Queue] = []

# Models
class SessionCreate(BaseModel):
    session_name: str
    phone: str
    proxy: Optional[dict] = None

class SessionVerify(BaseModel):
    session_name: str
    code: str
    password: Optional[str] = None

class SpamConfig(BaseModel):
    session_name: str
    usernames: List[str]
    templates: List[List[str]]
    message_ids: Optional[List[int]] = None
    randomize: bool = False
    delays: Optional[dict] = None

class ParserConfig(BaseModel):
    session_name: str
    target: str
    limit: Optional[int] = None
    filters: Optional[dict] = None

# Logging Helper
async def broadcast_log(message: str):
    print(f"[WEB LOG] {message}") # Also print to console
    for queue in log_queues:
        await queue.put(message)

# Routes
@router.post("/login")
async def login(data: LoginRequest):
    from core.auth import ADMIN_PASSWORD
    if data.password == ADMIN_PASSWORD:
        return {"token": data.password}
    raise HTTPException(status_code=401, detail="Invalid password")

@router.get("/sessions", dependencies=[Depends(verify_token)])
async def list_sessions():
    return {"sessions": session_manager.list_sessions()}

@router.post("/sessions/request_code", dependencies=[Depends(verify_token)])
async def request_code(data: SessionCreate):
    try:
        status = await session_manager.request_code_web(data.session_name, data.phone, data.proxy)
        return {"status": status}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/sessions/verify", dependencies=[Depends(verify_token)])
async def verify_session(data: SessionVerify):
    try:
        status = await session_manager.sign_in_web(data.session_name, data.code, data.password)
        return {"status": status}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/spam/start", dependencies=[Depends(verify_token)])
async def start_spam(config: SpamConfig):
    global active_spammer_task, stop_spammer_flag
    
    if active_spammer_task and not active_spammer_task.done():
        raise HTTPException(status_code=400, detail="Campaign already running")
        
    client = await session_manager.get_client(config.session_name)
    if not client:
        raise HTTPException(status_code=400, detail="Session not connected")
        
    delays = config.delays if config.delays else DEFAULT_DELAYS
    spammer = Spammer(client, delays, logger_callback=broadcast_log)
    
    stop_spammer_flag = False
    
    async def run_wrapper():
        try:
            await broadcast_log("--- ЗАПУСК КАМПАНИИ ---")
            await spammer.run_campaign(config.usernames, config.templates, config.message_ids, config.randomize)
        except Exception as e:
            await broadcast_log(f"CRITICAL ERROR: {e}")
        finally:
            await broadcast_log("--- КАМПАНИЯ ЗАВЕРШЕНА ---")

    active_spammer_task = asyncio.create_task(run_wrapper())
    return {"status": "started"}

@router.post("/spam/stop", dependencies=[Depends(verify_token)])
async def stop_spam():
    global active_spammer_task
    if active_spammer_task:
        active_spammer_task.cancel()
        await broadcast_log("!!! ОСТАНОВКА ПО ТРЕБОВАНИЮ !!!")
        return {"status": "stopped"}
    return {"status": "not_running"}

@router.post("/parser/parse", dependencies=[Depends(verify_token)])
async def run_parser(config: ParserConfig):
    client = await session_manager.get_client(config.session_name)
    if not client:
        raise HTTPException(status_code=400, detail="Session not connected")
        
    parser = ChatParser(client)
    # We need to capture parser logs too, but parser uses print. 
    # For now, we just run it and return results. 
    # Ideally, refactor parser to use callback too.
    
    await broadcast_log(f"Запуск парсера: {config.target}")
    try:
        usernames = await parser.parse_chat(config.target, config.limit, config.filters)
        await broadcast_log(f"Парсинг завершен. Найдено: {len(usernames)}")
        return {"usernames": usernames}
    except Exception as e:
        await broadcast_log(f"Ошибка парсера: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.websocket("/logs")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    queue = asyncio.Queue()
    log_queues.append(queue)
    try:
        while True:
            message = await queue.get()
            await websocket.send_text(message)
    except WebSocketDisconnect:
        log_queues.remove(queue)

# --- Template Management Endpoints ---

@router.get("/templates", dependencies=[Depends(verify_token)])
async def list_templates():
    from core.template_manager import TemplateManager
    tm = TemplateManager()
    return {"templates": tm.load_templates()}

class TemplateItem(BaseModel):
    name: str
    messages: List[str]

@router.post("/templates", dependencies=[Depends(verify_token)])
async def save_template(item: TemplateItem):
    from core.template_manager import TemplateManager
    tm = TemplateManager()
    tm.save_template(item.name, item.messages)
    return {"status": "saved", "name": item.name}

@router.delete("/templates/{name}", dependencies=[Depends(verify_token)])
async def delete_template(name: str):
    from core.template_manager import TemplateManager
    tm = TemplateManager()
    if tm.delete_template(name):
        return {"status": "deleted", "name": name}
    raise HTTPException(status_code=404, detail="Template not found")

# --- Settings Endpoints ---

class DelaysConfig(BaseModel):
    between_messages: str
    between_users: str
    spam_check_interval: int
    typing_duration: str

@router.get("/settings/delays", dependencies=[Depends(verify_token)])
async def get_delays():
    return DEFAULT_DELAYS

@router.post("/settings/delays", dependencies=[Depends(verify_token)])
async def update_delays(delays: DelaysConfig):
    # Update global DEFAULT_DELAYS
    # Note: In a real app, we might want to persist this to a file
    DEFAULT_DELAYS['between_messages'] = delays.between_messages
    DEFAULT_DELAYS['between_users'] = delays.between_users
    DEFAULT_DELAYS['spam_check_interval'] = delays.spam_check_interval
    DEFAULT_DELAYS['typing_duration'] = delays.typing_duration
    return {"status": "updated", "delays": DEFAULT_DELAYS}
