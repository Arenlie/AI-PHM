import os
from datetime import datetime, timedelta
import numpy as np
from sqlalchemy.orm import Session
from ..models import HMDevice, HMFeatureRecord, HMWaveformArchive, HMFaultEvent

class HealthService:
    def __init__(self, db_factory):
        self.db_factory = db_factory
        self.connections = set()

    async def broadcast(self, payload):
        dead=[]
        for ws in self.connections:
            try: await ws.send_json(payload)
            except Exception: dead.append(ws)
        for ws in dead: self.connections.discard(ws)

    def list_devices_raw(self):
        db: Session = self.db_factory(); rows = db.query(HMDevice).all(); db.close(); return rows
    def list_devices(self):
        db=self.db_factory(); out=[]
        for d in db.query(HMDevice).all():
            last=db.query(HMFeatureRecord).filter_by(device_id=d.device_id).order_by(HMFeatureRecord.timestamp.desc()).first()
            out.append({"device_id":d.device_id,"name":d.name,"device_type":d.device_type,"plant":d.plant,"status":d.status,"health_score":d.health_score,"current_fault_type":d.current_fault_type,"current_fault_stage":d.current_fault_stage,"latest_features": last and {"rms":last.rms,"temperature":last.temperature,"current":last.current},"updated_at":d.updated_at})
        db.close(); return out
    def save_feature(self, device_id, f, e):
        db=self.db_factory(); d=db.query(HMDevice).filter_by(device_id=device_id).first(); d.status=e['status']; d.health_score=e['health_score']; d.updated_at=datetime.utcnow()
        db.add(HMFeatureRecord(device_id=device_id, point_id=f"{device_id}_p1", timestamp=datetime.utcnow(), status=e['status'], health_score=e['health_score'], **f)); db.commit(); db.close()
    def feature_trend(self, device_id, feature, rng):
        h={"1h":1,"6h":6,"24h":24,"7d":24*7}.get(rng,1); db=self.db_factory(); since=datetime.utcnow()-timedelta(hours=h)
        rows=db.query(HMFeatureRecord).filter(HMFeatureRecord.device_id==device_id, HMFeatureRecord.timestamp>=since).order_by(HMFeatureRecord.timestamp.asc()).all(); db.close();
        return [{"timestamp":r.timestamp,"value":getattr(r,feature,None)} for r in rows]
    def save_waveform_file(self, device_id, fname, sample_rate, sig):
        day=datetime.utcnow().strftime('%Y-%m-%d'); d=f"backend/uploads/waveforms/{day}"; os.makedirs(d, exist_ok=True); p=f"{d}/{fname}"; np.savez(p, sample_rate=sample_rate, amplitude=sig); return p
    def save_waveform_index(self, wid, device_id, path, sr, dur, f, e):
        db=self.db_factory(); db.add(HMWaveformArchive(waveform_id=wid, device_id=device_id, point_id=f"{device_id}_p1", sample_rate=sr,duration=dur,file_path=path,rms=f['rms'],peak=f['peak'],status=e['status'])); db.commit(); db.close()
