import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..auth import get_current_user
from ..models import HMDevice, HMWaveformArchive, HMFaultEvent
from .schemas import InjectFaultRequest
from .websocket import ws_router


def create_router(service, simulator):
    router = APIRouter(prefix="/api/v1/health-monitor", tags=["health-monitor"], dependencies=[Depends(get_current_user)])
    router.include_router(ws_router(service))

    @router.get('/devices')
    def devices(): return service.list_devices()
    @router.get('/devices/{device_id}')
    def detail(device_id: str, db: Session = Depends(get_db)):
        d=db.query(HMDevice).filter_by(device_id=device_id).first()
        if not d: raise HTTPException(404,'not found')
        return {"device": {"device_id": d.device_id, "name": d.name, "status": d.status, "health_score": d.health_score}, "components": [], "sensor_points": [], "latest_features": service.feature_trend(device_id,'rms','1h')[-1:]}
    @router.get('/devices/{device_id}/features')
    def features(device_id: str, range: str='1h', feature: str='rms'): return service.feature_trend(device_id, feature, range)
    @router.get('/devices/{device_id}/health')
    def health(device_id: str, db: Session = Depends(get_db)):
        d=db.query(HMDevice).filter_by(device_id=device_id).first(); return {"health_score": d.health_score, "status": d.status, "risk_level": "medium", "main_reason": "规则引擎", "evidence": [], "updated_at": d.updated_at}
    @router.get('/devices/{device_id}/waveforms')
    def waveforms(device_id: str, db: Session = Depends(get_db)):
        return db.query(HMWaveformArchive).filter_by(device_id=device_id).order_by(HMWaveformArchive.timestamp.desc()).limit(20).all()
    @router.get('/waveforms/{waveform_id}')
    def waveform(waveform_id: str, db: Session = Depends(get_db)):
        w=db.query(HMWaveformArchive).filter_by(waveform_id=waveform_id).first(); z=np.load(w.file_path)
        amp=z['amplitude'][:5000]; sr=int(z['sample_rate']); t=(np.arange(len(amp))/sr).tolist()
        return {"waveform_id": waveform_id, "sample_rate": sr, "time": t, "amplitude": amp.tolist()}
    @router.get('/waveforms/{waveform_id}/spectrum')
    def spectrum(waveform_id: str, db: Session = Depends(get_db)):
        w=db.query(HMWaveformArchive).filter_by(waveform_id=waveform_id).first(); z=np.load(w.file_path)
        amp=z['amplitude'][:5000]; sr=int(z['sample_rate']); f=np.fft.rfftfreq(len(amp), 1/sr); s=np.abs(np.fft.rfft(amp)); m=f<=1000
        return {"frequency": f[m].tolist(), "amplitude": s[m].tolist()}
    @router.get('/devices/{device_id}/faults')
    def faults(device_id: str, db: Session = Depends(get_db)): return db.query(HMFaultEvent).filter_by(device_id=device_id).all()
    @router.get('/simulator/status')
    def sim(): return {"running": simulator.running, "started_at": simulator.started_at, "feature_interval_seconds": simulator.feature_interval, "waveform_archive_interval_seconds": simulator.waveform_interval, "device_count": len(service.list_devices_raw())}
    @router.post('/devices/{device_id}/inject-fault')
    def inject(device_id: str, req: InjectFaultRequest, db: Session = Depends(get_db)):
        d=db.query(HMDevice).filter_by(device_id=device_id).first(); d.current_fault_type=req.fault_type; d.current_fault_stage='early'; db.commit(); return {"ok":True}
    return router
