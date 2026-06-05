import mmh3
import math
import json
import time

class HyperLogLog:
    def __init__(self, p=5):
        self.p = p
        self.m = 1 << p
        self.registers = [0] * self.m
        self.alpha = self._get_alpha()
        self.small_range_correction = 5 * self.m / 2  # Поріг для малих значень

    def _get_alpha(self):
        if self.p <= 16:
            return 0.673
        elif self.p == 32:
            return 0.697
        else:
            return 0.7213 / (1 + 1.079 / self.m)

    def add(self, item):
        x = mmh3.hash(str(item), signed=False)
        j = x & (self.m - 1)
        w = x >> self.p
        self.registers[j] = max(self.registers[j], self._rho(w))

    def _rho(self, w):
        return len(bin(w)) - 2 if w > 0 else 32

    def count(self):
        Z = sum(2.0 ** -r for r in self.registers)
        E = self.alpha * self.m * self.m / Z
        
        if E <= self.small_range_correction:
            V = self.registers.count(0)
            if V > 0:
                return self.m * math.log(self.m / V)
        
        return E


if __name__ == "__main__":
    
    # Приклад використання
    hll = HyperLogLog(p=14)
    user_ids = set()

    time_hll = 0.0
    time_set = 0.0


    with open("lms_stage_access.log", "r", encoding="utf-8") as f:
        
        star_time = time.perf_counter()
        for line in f:
            clean_line = line.strip()
            if not clean_line:
                continue

            try:
                d = json.loads(clean_line)
                ip = d.get('remote_addr')
                if ip:
                    t0 = time.perf_counter()
                    hll.add(ip)
                    time_hll += time.perf_counter() - t0

                    t1 = time.perf_counter()
                    user_ids.add(ip)   
                    time_set += time.perf_counter() - t1

            except json.JSONDecodeError:
                continue

    # Оцінюємо кардинальність
    print("Результати порівняння:")
    print(f"{'':<25} {'Точний підрахунок':>20} {'HyperLogLog':>20}")
    print(f"{'Унікальні елементи':<25} {len(user_ids):>20} {float(hll.count()):>20.2f}")
    print(f"{'Час виконання (сек.)':<25} {time_set:>20.4f} {time_hll:>20.4f}")

