import numpy as np

def cosine_sim(a, b):
    a = np.array(a, dtype=np.float32)
    b = np.array(b, dtype=np.float32)
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) or 1e-8
    return float(np.dot(a, b) / denom)

def sim_to_conf(sim: float, threshold: float = 0.35) -> float:
    # 1.0 when sim==1, ~0 when sim<=threshold
    conf = max(0.0, (sim - threshold) / (1.0 - threshold))
    return round(conf, 4)
