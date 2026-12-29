"""Behavioural model of the tape reader and punch ports (TAPE_MACHINE.md) for the reference and gate-level CPU runs.
Ports: 0x0FE0 R data under the fingers, W punch data latch; 0x0FE1 R status (bit0 reader ready, bit1 punch ready, bit2 reader tape out), W control
(bit0 strike, bit1 punch feed, bit2 reader feed; a command is a 0 to 1 edge).  Times in ms are turned into ticks with TICK_MS.
A channel goes not-ready 2 ticks after its command (armature leaving home / pawl moving) and ready again when the time is up."""
import random
class TapeDev:
    def __init__(self, src, tick_ms=1.4, feed_ms=40, settle_ms=5, strike_ms=30):
        self.src = list(src); self.spos = 0; self.dst = []; self.latch = 0; self.ctl = 0
        k = 1.0 / tick_ms
        self.d_feed = int(round((feed_ms + settle_ms) * k)); self.d_strike = int(round(strike_ms * k)); self.d_pfeed = int(round(feed_ms * k))
        self.t = {'r': None, 'p': None}; self.dur = {'r': 0, 'p': 0}; self.errors = []; self.rng = random.Random(3)
        self.row_started = 0
    def tick(self):
        for c in 'rp':
            if self.t[c] is not None:
                self.t[c] += 1
                if self.t[c] >= 2 + self.dur[c]: self.t[c] = None
    def ready(self, c): return self.t[c] is None or self.t[c] < 2
    def read(self, a):
        if a == 0x0FE0:
            if not self.ready('r'): self.errors.append('read data while reader moving'); return self.rng.randrange(256)
            return self.src[self.spos] if self.spos < len(self.src) else 0
        if a == 0x0FE1:
            return int(self.ready('r')) | int(self.ready('p')) << 1 | int(self.spos >= len(self.src)) << 2
        return 0
    def write(self, a, v):
        if a == 0x0FE0:
            if not self.ready('p'): self.errors.append('data latch changed while punching')
            self.latch = v; return
        if a == 0x0FE1:
            rise = v & ~self.ctl; self.ctl = v
            if rise & 1:
                if not self.ready('p') or self.t['p'] is not None: self.errors.append('strike while punch busy')
                else: self.dst.append(self.latch); self.t['p'] = 0; self.dur['p'] = self.d_strike
            if rise & 2:
                if self.t['p'] is not None and self.t['p'] >= 2: self.errors.append('punch feed while busy')
                else: self.t['p'] = 0; self.dur['p'] = self.d_pfeed
            if rise & 4:
                if self.t['r'] is not None and self.t['r'] >= 2: self.errors.append('reader feed while busy')
                else: self.spos += 1; self.t['r'] = 0; self.dur['r'] = self.d_feed
