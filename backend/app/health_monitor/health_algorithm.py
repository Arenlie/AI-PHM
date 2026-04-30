class RuleHealthAlgorithm:
    def evaluate(self, f: dict, stage: str = "none"):
        if stage == "shutdown":
            return {"health_score": 0, "status": "shutdown", "risk_level": "critical", "main_reason": "设备停机", "evidence": ["fault_stage=shutdown"]}
        score = 100 - (f.get("rms",0)*6 + max(0,f.get("kurtosis",3)-3)*8 + max(0,f.get("temperature",40)-40)*0.5 + max(0,f.get("current",20)-20)*0.6 + max(0,f.get("oil_particles",10)-10)*0.4)
        score = max(0, min(100, score))
        status = "normal" if score >= 85 else "warning" if score >= 70 else "alarm" if score >= 30 else "shutdown"
        risk = {"normal":"low","warning":"medium","alarm":"high","shutdown":"critical"}[status]
        return {"health_score": round(score,2), "status": status, "risk_level": risk, "main_reason": "多指标劣化", "evidence": [f"rms={f.get('rms')}", f"temp={f.get('temperature')}"]}
