#!/usr/bin/env python3
"""Gap Buffer — text editor buffer with O(1) local edits."""
class GapBuffer:
    def __init__(self, capacity=64):
        self.buf = ['\0'] * capacity; self.gap_start = 0; self.gap_end = capacity
    def _move_gap(self, pos):
        if pos < self.gap_start:
            diff = self.gap_start - pos
            self.buf[self.gap_end - diff:self.gap_end] = self.buf[pos:self.gap_start]
            self.gap_start = pos; self.gap_end -= diff
        elif pos > self.gap_start:
            diff = pos - self.gap_start
            self.buf[self.gap_start:self.gap_start + diff] = self.buf[self.gap_end:self.gap_end + diff]
            self.gap_start += diff; self.gap_end += diff
    def _grow(self):
        new_cap = len(self.buf) * 2
        extra = new_cap - len(self.buf)
        self.buf[self.gap_end:self.gap_end] = ['\0'] * extra
        self.gap_end += extra
    def insert(self, pos, text):
        self._move_gap(pos)
        for ch in text:
            if self.gap_start == self.gap_end: self._grow()
            self.buf[self.gap_start] = ch; self.gap_start += 1
    def delete(self, pos, length=1):
        self._move_gap(pos); self.gap_end = min(self.gap_end + length, len(self.buf))
    def __str__(self):
        return ''.join(self.buf[:self.gap_start] + self.buf[self.gap_end:])
    def __len__(self): return len(self.buf) - (self.gap_end - self.gap_start)
if __name__ == "__main__":
    gb = GapBuffer(16)
    gb.insert(0, "Hello World"); print(f"'{gb}' (len={len(gb)})")
    gb.insert(5, ", Beautiful"); print(f"'{gb}'")
    gb.delete(5, 11); print(f"'{gb}'")
