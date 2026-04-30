import numpy as np

def extract_features(signal, sample_rate, base_freq_hz):
    x = np.asarray(signal)
    rms = float(np.sqrt(np.mean(x**2))); peak = float(np.max(np.abs(x))); p2p = float(np.max(x)-np.min(x))
    mean_abs = float(np.mean(np.abs(x))) + 1e-9
    kurtosis = float(np.mean((x - np.mean(x))**4) / (np.var(x)**2 + 1e-9))
    crest = peak/(rms+1e-9); shape = rms/mean_abs; impulse = peak/mean_abs
    f = np.fft.rfftfreq(len(x), d=1.0/sample_rate); s = np.abs(np.fft.rfft(x))
    def amp(fr):
        idx = int(np.argmin(np.abs(f-fr))); return float(s[idx])
    return {"rms":rms,"peak":peak,"peak_to_peak":p2p,"kurtosis":kurtosis,"crest_factor":crest,"shape_factor":shape,"impulse_factor":impulse,"freq_1x_amp":amp(base_freq_hz),"freq_2x_amp":amp(base_freq_hz*2),"freq_3x_amp":amp(base_freq_hz*3)}
