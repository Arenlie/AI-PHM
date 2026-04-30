import asyncio
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, SessionLocal, get_db
from .models import User, UserPermission, ExtensionPage, HMDevice
from .extensions.registry import DEFAULT_EXTENSIONS
from .extensions.router import router as ext_router
from .auth import pwd, create_token
from .health_monitor.service import HealthService
from .health_monitor.simulator import HealthSimulator
from .health_monitor.router import create_router

app = FastAPI(title='AII-PHM')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

service = HealthService(SessionLocal)
simulator = HealthSimulator(service)
app.include_router(ext_router)
app.include_router(create_router(service, simulator))

@app.post('/api/v1/auth/register')
def register(data: dict, db: Session = Depends(get_db)):
    if db.query(User).filter_by(username=data['username']).first(): raise HTTPException(400,'exists')
    u=User(username=data['username'], password_hash=pwd.hash(data['password']), role='user'); db.add(u); db.commit(); db.refresh(u)
    db.add(UserPermission(user_id=u.id, permission='ext.device_health_dashboard')); db.commit(); return {'ok':True}

@app.post('/api/v1/auth/login')
def login(data: dict, db: Session = Depends(get_db)):
    u=db.query(User).filter_by(username=data['username']).first()
    if not u or not pwd.verify(data['password'], u.password_hash): raise HTTPException(401,'bad creds')
    return {'access_token': create_token({'sub':u.username}), 'token_type':'bearer'}

@app.on_event('startup')
async def startup():
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    for e in DEFAULT_EXTENSIONS:
        if not db.query(ExtensionPage).filter_by(code=e['code']).first(): db.add(ExtensionPage(**e))
    if not db.query(User).filter_by(username='admin').first():
        db.add(User(username='admin', password_hash=pwd.hash('admin123'), role='admin'))
    devices=[('fan_001','1#离心式风机','centrifugal_fan'),('fan_002','2#离心式风机','centrifugal_fan'),('fan_003','3#离心式风机','centrifugal_fan'),('mill_001','1#球磨机','ball_mill'),('mill_002','2#球磨机','ball_mill'),('mill_003','3#球磨机','ball_mill'),('pump_001','1#循环水泵','water_pump'),('pump_002','2#循环水泵','water_pump'),('conveyor_001','1#皮带输送机','belt_conveyor'),('conveyor_002','2#皮带输送机','belt_conveyor')]
    for d in devices:
        if not db.query(HMDevice).filter_by(device_id=d[0]).first(): db.add(HMDevice(device_id=d[0],name=d[1],device_type=d[2]))
    db.commit(); db.close()
    asyncio.create_task(simulator.run())
