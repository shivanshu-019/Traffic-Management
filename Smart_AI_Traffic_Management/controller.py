import time
from collections import defaultdict

APPROACHES = ["north", "east", "south", "west"]

class TrafficController:
    """Safe software-only intersection simulation. It does not operate real signals."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.mode = "adaptive"
        self.densities = {a: 0.0 for a in APPROACHES}
        self.green_times = {a: 15 for a in APPROACHES}
        self.phase_index = 0
        self.phase_started = time.time()
        self.phase_duration = 15
        self.emergency = None
        self.events = []
        self.last_violation_check = 0

    def set_mode(self, mode):
        self.mode = mode

    def update_densities(self, counts):
        # PCU weights from the synopsis; detector classes available in COCO are approximate.
        weights = {"car": 1.0, "motorcycle": 0.5, "bus": 3.0, "truck": 3.0}
        # Video frame has no directional lane calibration in this basic laptop demo.
        # Calculate aggregate PCU and distribute evenly across four approaches.
        total_pcu = sum(counts.get(kind, 0) * weight for kind, weight in weights.items())
        each = total_pcu / 4.0
        for a in APPROACHES:
            self.densities[a] = round(each, 2)
        if self.mode == "adaptive":
            self._calculate_green_times()

    def _calculate_green_times(self):
        total = sum(self.densities.values())
        minimum, maximum = 10, 45
        available = 120 - 4 * minimum
        if total <= 0:
            self.green_times = {a: 30 for a in APPROACHES}
            return
        for a in APPROACHES:
            value = minimum + (self.densities[a] / total) * available
            self.green_times[a] = int(max(minimum, min(maximum, value)))

    def request_emergency(self, approach):
        if approach not in APPROACHES:
            return
        self.emergency = approach
        self.events.insert(0, {"time": time.strftime("%Y-%m-%d %H:%M:%S"),
                               "type": "EMERGENCY PRIORITY (MANUAL DEMO)",
                               "details": f"Priority requested for {approach.upper()} approach"})
        self.phase_index = APPROACHES.index(approach)
        self.phase_started = time.time()
        self.phase_duration = 12

    def current_states(self):
        status = self.get_status()
        return status["signals"]

    def tick(self):
        now = time.time()
        if self.emergency:
            if now - self.phase_started >= self.phase_duration:
                self.emergency = None
                self.phase_index = (self.phase_index + 1) % 4
                self.phase_started = now
            return
        duration = 20 if self.mode == "fixed" else self.green_times[APPROACHES[self.phase_index]]
        self.phase_duration = duration
        if now - self.phase_started >= duration + 3:  # simulated amber/clearance interval
            self.phase_index = (self.phase_index + 1) % 4
            self.phase_started = now

    def get_status(self):
        self.tick()
        active = APPROACHES[self.phase_index]
        signals = {a: ("GREEN" if a == active else "RED") for a in APPROACHES}
        if self.emergency:
            signals = {a: ("GREEN" if a == self.emergency else "RED") for a in APPROACHES}
        return {"mode": self.mode, "active": self.emergency or active,
                "signals": signals, "densities": self.densities,
                "green_times": self.green_times, "emergency": self.emergency,
                "phase_remaining": max(0, int(self.phase_duration - (time.time()-self.phase_started)))}
