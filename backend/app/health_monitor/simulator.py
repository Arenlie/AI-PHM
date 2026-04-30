import asyncio, os, uuid
from datetime import datetime
import numpy as np
from .feature_extractor import extract_features
from .health_algorithm import RuleHealthAlgorithm

class HealthSimulator:
    def __init__(self, service):
        self.service = service
        self.running = False
        self.started_at = None
        self.alg = RuleHealthAlgorithm()
        self.feature_interval = int(os.getenv("HEALTH_FEATURE_INTERVAL_SECONDS", "1"))
        self.waveform_interval = int(os.getenv("HEALTH_WAVEFORM_ARCHIVE_INTERVAL_SECONDS", "600"))
        self._last_wave = datetime.utcnow()

    async def run(self):
        self.running = True; self.started_at = datetime.utcnow()
        while self.running:
            updates = []
            for d in self.service.list_devices_raw():
                sr, dur = 32768, 0.1
                t = np.arange(int(sr*dur))/sr
                sig = 0.8*np.sin(2*np.pi*25*t) + 0.3*np.sin(2*np.pi*50*t) + 0.1*np.random.randn(len(t))
                feats = extract_features(sig, sr, 25)
                feats.update({"temperature": float(50+6*np.random.rand()), "current": float(25+8*np.random.rand()), "oil_particles": float(8+10*np.random.rand()), "voltage": 380.0})
                evaled = self.alg.evaluate(feats, d.current_fault_stage)
                self.service.save_feature(d.device_id, feats, evaled)
                updates.append({"device_id": d.device_id, "name": d.name, "status": evaled["status"], "health_score": evaled["health_score"], "features": {k: feats[k] for k in ["rms","peak","kurtosis","temperature","current","oil_particles"]}})
                if (datetime.utcnow() - self._last_wave).total_seconds() >= self.waveform_interval:
                    wf = f"{d.device_id}_{int(datetime.utcnow().timestamp())}.npz"
                    path = self.service.save_waveform_file(d.device_id, wf, sr, sig)
                    self.service.save_waveform_index(str(uuid.uuid4()), d.device_id, path, sr, dur, feats, evaled)
            if updates:
                await self.service.broadcast({"type":"feature_update","timestamp":datetime.utcnow().isoformat(),"devices":updates})
            if (datetime.utcnow() - self._last_wave).total_seconds() >= self.waveform_interval:
                self._last_wave = datetime.utcnow()
            await asyncio.sleep(self.feature_interval)
