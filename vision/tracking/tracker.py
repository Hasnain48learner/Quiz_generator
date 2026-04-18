class Tracker:
    def __init__(self, max_age=30, n_init=3, iou_thresh=0.5):
        self.max_age = max_age
        self.n_init = n_init
        self.iou_thresh = iou_thresh
        self.next_id = 1
        
    def update(self, detections: list) -> list[tuple[tuple, int]]:
        """
        detections: list of ((x1, y1, x2, y2), conf, cls)
        Returns list of ((x1, y1, x2, y2), track_id)
        """
        # Naive simulation of ByteTrack for pipeline flow definition
        results = []
        for det in detections:
            bbox, conf, cls = det
            track_id = self.next_id
            self.next_id += 1
            results.append((bbox, track_id))
            
        return results
