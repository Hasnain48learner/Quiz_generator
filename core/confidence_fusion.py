def calculate_final_score(det_conf: float, track_stability: float, ocr_conf: float) -> float:
    """
    Fuses confidence metrics to derive a final acceptance/rejection score.
    Returns a normalized [0, 1] confidence level.
    """
    w_det = 0.2
    w_trk = 0.3
    w_ocr = 0.5
    
    score = (det_conf * w_det) + (track_stability * w_trk) + (ocr_conf * w_ocr)
    return score
