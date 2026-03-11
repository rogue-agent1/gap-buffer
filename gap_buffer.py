#!/usr/bin/env python3
"""Gap buffer — text editor data structure with O(1) local edits.

One file. Zero deps. Does one thing well.

A contiguous array with a gap at the cursor. Insert/delete at cursor = O(1).
Moving cursor = O(gap move distance). Used in Emacs, many classic editors.
"""
import sys, time

class GapBuffer:
    def __init__(self, initial="", gap_size=64):
        self._gap_size = gap_size
        n = len(initial)
        self._buf = list(initial) + ['\0'] * gap_size
        self._gap_start = n
        self._gap_end = n + gap_size
        self._size = n

    def _move_gap(self, pos):
        if pos == self._gap_start:
            return
        if pos < self._gap_start:
            dist = self._gap_start - pos
            self._buf[self._gap_end - dist:self._gap_end] = self._buf[pos:pos + dist]
            self._gap_start = pos
            self._gap_end -= dist
        else:
            dist = pos - self._gap_start
            self._buf[self._gap_start:self._gap_start + dist] = self._buf[self._gap_end:self._gap_end + dist]
            self._gap_start += dist
            self._gap_end += dist

    def _grow(self):
        extra = max(self._gap_size, self._size // 2)
        self._buf[self._gap_end:self._gap_end] = ['\0'] * extra
        self._gap_end += extra

    def insert(self, pos, text):
        self._move_gap(pos)
        for ch in text:
            if self._gap_start == self._gap_end:
                self._grow()
            self._buf[self._gap_start] = ch
            self._gap_start += 1
            self._size += 1

    def delete(self, pos, length=1):
        self._move_gap(pos)
        actual = min(length, self._size - pos)
        self._gap_end += actual
        self._size -= actual

    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return str(self)[idx]
        if idx < 0:
            idx += self._size
        if idx < self._gap_start:
            return self._buf[idx]
        return self._buf[idx + (self._gap_end - self._gap_start)]

    def __len__(self):
        return self._size

    def __str__(self):
        return ''.join(self._buf[:self._gap_start]) + ''.join(self._buf[self._gap_end:self._gap_end + self._size - self._gap_start])

    def cursor_at(self):
        return self._gap_start

    def gap_info(self):
        return f"gap=[{self._gap_start}..{self._gap_end}), size={self._gap_end - self._gap_start}, total_buf={len(self._buf)}"

def main():
    gb = GapBuffer("Hello, World!")
    print(f"Initial:  '{gb}' (len={len(gb)})")
    print(f"  {gb.gap_info()}")

    gb.insert(7, "Beautiful ")
    print(f"Insert:   '{gb}'")

    gb.delete(7, 10)
    print(f"Delete:   '{gb}'")

    gb.insert(5, " Cruel")
    print(f"Insert:   '{gb}'")
    print(f"  char[0]='{gb[0]}', char[-1]='{gb[-1]}'")

    # Performance: sequential typing simulation
    gb2 = GapBuffer("", gap_size=128)
    t0 = time.perf_counter()
    for i in range(100000):
        gb2.insert(len(gb2), "x")
    dt = time.perf_counter() - t0
    print(f"\n100K sequential inserts: {dt*1000:.1f}ms")

    # Performance: random position edits
    gb3 = GapBuffer("a" * 10000)
    import random
    random.seed(42)
    t0 = time.perf_counter()
    for _ in range(10000):
        pos = random.randint(0, len(gb3))
        gb3.insert(pos, "b")
    dt = time.perf_counter() - t0
    print(f"10K random inserts on 10K buffer: {dt*1000:.1f}ms")

if __name__ == "__main__":
    main()
