#!/usr/bin/env python3
"""Gap Buffer - Text editor buffer with efficient cursor-local editing."""
import sys

class GapBuffer:
    def __init__(self, size=64):
        self.buf = [None] * size; self.gap_start = 0; self.gap_end = size
    def _grow(self, needed=64):
        new_size = len(self.buf) + needed
        new_buf = [None] * new_size
        new_buf[:self.gap_start] = self.buf[:self.gap_start]
        tail = len(self.buf) - self.gap_end
        new_buf[new_size-tail:] = self.buf[self.gap_end:]
        self.gap_end = new_size - tail; self.buf = new_buf
    def _move_gap(self, pos):
        if pos == self.gap_start: return
        if pos < self.gap_start:
            diff = self.gap_start - pos
            self.buf[self.gap_end-diff:self.gap_end] = self.buf[pos:self.gap_start]
            self.gap_start = pos; self.gap_end -= diff
        else:
            diff = pos - self.gap_start
            self.buf[self.gap_start:self.gap_start+diff] = self.buf[self.gap_end:self.gap_end+diff]
            self.gap_start += diff; self.gap_end += diff
    def insert(self, pos, text):
        self._move_gap(pos)
        for ch in text:
            if self.gap_start == self.gap_end: self._grow()
            self.buf[self.gap_start] = ch; self.gap_start += 1
    def delete(self, pos, count=1):
        self._move_gap(pos)
        self.gap_end = min(self.gap_end + count, len(self.buf))
    def text(self):
        return "".join(c for c in self.buf[:self.gap_start]) + "".join(c for c in self.buf[self.gap_end:] if c)
    def length(self): return len(self.buf) - (self.gap_end - self.gap_start)
    def char_at(self, i):
        if i < self.gap_start: return self.buf[i]
        return self.buf[self.gap_end + (i - self.gap_start)]
    def gap_size(self): return self.gap_end - self.gap_start

def main():
    gb = GapBuffer()
    print("=== Gap Buffer ===\n")
    gb.insert(0, "Hello World")
    print(f"Insert 'Hello World': '{gb.text()}' (len={gb.length()}, gap={gb.gap_size()})")
    gb.insert(5, ",")
    print(f"Insert ',' at 5:     '{gb.text()}'")
    gb.delete(5, 1)
    print(f"Delete at 5:         '{gb.text()}'")
    gb.insert(5, " Beautiful")
    print(f"Insert ' Beautiful': '{gb.text()}'")
    for i in range(1000): gb.insert(gb.length(), "x")
    print(f"\n1000 appends: len={gb.length()}, gap={gb.gap_size()}, buf={len(gb.buf)}")

if __name__ == "__main__":
    main()
