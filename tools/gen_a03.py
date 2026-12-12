"""A03 - Xúc xắc điện tử (Nhóm 2: 3 D-FF, cổng AND/OR/NOT, 7 LED).

Bộ đếm mod-6 n = 0..5, mặt hiển thị v = n + 1 (trạng thái khởi động 000 = mặt 1).
  CLKg = CLK·ROLL                      (clock có cổng: giữ ROLL thì đếm, thả thì dừng)
  D0 = Q0'·(Q2·Q1)'                    D1 = Q2'·(Q1·Q0' + Q1'·Q0)
  D2 = Q2'·Q1·Q0 + Q2·Q1'·Q0'          (110, 111 -> 000: tự sửa)
4 ngõ điều khiển LED (các chấm đối xứng đi theo cặp):
  C  (chấm giữa)            = Q0'               mặt 1, 3, 5
  P1 (chéo trên-trái/dưới-phải) = Q2+Q1+Q0      mặt 2..6
  P2 (chéo trên-phải/dưới-trái) = Q2+Q1·Q0      mặt 4, 5, 6
  P3 (cặp giữa trái/phải)   = Q2·Q0             mặt 6
Velxio không cho Signal Generator làm clock FF (B04 mục 4) nên CLK là công tắc gạt;
mạch thật dùng xung 1-10 kHz. Cách dùng:
  python3 tools/gen_a03.py A03-xuc-xac/A03-xuc-xac.vlx
"""
import itertools, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from vlx import Project
from vlx_extra import Circuit, route_for_demo

p = Project('A03 - Xuc xac dien tu'); p.power(40, 800)
clk = p.switch('CLK', 160, 100); roll = p.switch('ROLL', 160, 260)
idx = 0
def g(kind, *xs):
    global idx
    n = idx; idx += 1
    return p.gate(kind, f'g{n}', 380 + 150 * (n // 6), 60 + 105 * (n % 6), *xs)
AND = lambda a, b: g('and', a, b); OR = lambda a, b: g('or', a, b); NOT = lambda a: g('not', a)
clkg = AND(clk, roll)
ff = [p.ff('d', f'ff{i}', 1150, 100 + 150 * i, clkg) for i in range(3)]
q = [f[0] for f in ff]; nq = [f[1] for f in ff]
q21 = AND(q[2], q[1])
d0 = AND(nq[0], NOT(q21))
d1 = AND(nq[2], OR(AND(q[1], nq[0]), AND(nq[1], q[0])))
d2 = OR(AND(AND(nq[2], q[1]), q[0]), AND(AND(q[2], nq[1]), nq[0]))
for i, d in enumerate((d0, d1, d2)): p.wire(d, (f'ff{i}', 'D'))
C = nq[0]
P1 = OR(q[2], OR(q[1], q[0]))
P2 = OR(q[2], AND(q[1], q[0]))
P3 = AND(q[2], q[0])
# Mặt xúc xắc 3x3: (hàng, cột) -> tín hiệu
X0, Y0, S = 1450, 80, 150
dots = {'tl': ((0, 0), P1), 'br': ((2, 2), P1), 'tr': ((0, 2), P2), 'bl': ((2, 0), P2),
        'ml': ((1, 0), P3), 'mr': ((1, 2), P3), 'c': ((1, 1), C)}
for name, ((r, c), sig) in dots.items():
    p.led(sig, f'led_{name}', X0 + c * S, Y0 + r * S, name.upper(), 'red')
for i in range(3): p.led(q[i], f'led_q{i}', 1450, 560 + 80 * i, f'Q{i}', 'green')
route_for_demo(p); path = sys.argv[1]; p.save(path)

# ── Kiểm chứng trên file .vlx đã lưu ────────────────────────────────────────
def st(n): return {f'ff{i}': (n >> i) & 1 for i in range(3)}
def num(s): return sum(s[f'ff{i}'] << i for i in range(3))
FACE = {1: {'c'}, 2: {'tl', 'br'}, 3: {'tl', 'br', 'c'}, 4: {'tl', 'br', 'tr', 'bl'},
        5: {'tl', 'br', 'tr', 'bl', 'c'}, 6: {'tl', 'br', 'tr', 'bl', 'ml', 'mr'}}
cases = 0
for n, R, (old, new) in itertools.product(range(8), (0, 1), ((0, 1), (1, 1), (1, 0), (0, 0))):
    c = Circuit(path, inputs={'CLK': new, 'ROLL': R}, state=st(n))
    exp = ((n + 1) % 6 if n < 6 else 0) if (R and (old, new) == (0, 1)) else n
    assert num(c.step({'CLK': old, 'ROLL': R})) == exp, (n, R, old, new)
    cases += 1
# ROLL đổi đúng lúc CLK=1 cũng không được tạo đếm sai ngoài ý (cạnh của CLKg)
for n, ck in itertools.product(range(6), (0, 1)):
    c = Circuit(path, inputs={'CLK': ck, 'ROLL': 1}, state=st(n))
    exp = (n + 1) % 6 if ck else n            # ROLL 0->1 khi CLK=1: CLKg có cạnh lên
    assert num(c.step({'CLK': ck, 'ROLL': 0})) == exp; cases += 1
    c = Circuit(path, inputs={'CLK': ck, 'ROLL': 0}, state=st(n))
    assert num(c.step({'CLK': ck, 'ROLL': 1})) == n; cases += 1   # thả ROLL: giữ nguyên
print(f'Saved VLX: {cases}/{cases} truong hop chuyen trang thai PASS')
for n in range(6):
    leds = Circuit(path, inputs={'CLK': 0, 'ROLL': 0}, state=st(n)).leds()
    on = {k[4:] for k, v in leds.items() if v and not k.startswith('led_q')}
    assert on == FACE[n + 1], (n, on)
print('6/6 mat xuc xac dung hinh cham PASS; 4 ngo dieu khien C, P1, P2, P3')
for n in (6, 7):
    nx = num(Circuit(path, inputs={'CLK': 1, 'ROLL': 1}, state=st(n)).step({'CLK': 0, 'ROLL': 1}))
    print(f'  trang thai cam {n:03b} -> {nx:03b} sau 1 canh (tu sua)')
# Khả đạt từ 000 với mọi chuỗi CLK/ROLL: chỉ 0..5 (mặt 1..6)
seen, todo = {(0, 0, 0)}, [(0, 0, 0)]
while todo:
    n, ck, R = todo.pop()
    for ck2, R2 in itertools.product((0, 1), repeat=2):
        nx = (num(Circuit(path, inputs={'CLK': ck2, 'ROLL': R2}, state=st(n)).step({'CLK': ck, 'ROLL': R})), ck2, R2)
        if nx not in seen: seen.add(nx); todo.append(nx)
assert {s for s, _, _ in seen} == set(range(6))
print('Kha dat tu 000: chi n=0..5 (mat 1..6), khong bao gio 0 hoac 7 PASS')

# ── 60 lần tung (mô hình thời gian, không phải đo trên Velxio) ──────────────
# Clock 5 kHz; người giữ ROLL ngẫu nhiên 0,30-1,50 s (seed cố định để tái lập).
F = 5000; rng = random.Random(2353011)
NEXT = [num(Circuit(path, inputs={'CLK': 1, 'ROLL': 1}, state=st(n)).step({'CLK': 0, 'ROLL': 1}))
        for n in range(8)]                          # bảng chuyển đọc từ file .vlx
state = 0; rolls = []
for _ in range(60):
    pulses = int(rng.uniform(0.30, 1.50) * F)       # số cạnh lên trong lúc giữ
    for _ in range(pulses): state = NEXT[state]
    rolls.append(state + 1)
freq = {v: rolls.count(v) for v in range(1, 7)}
chi2 = sum((freq[v] - 10) ** 2 / 10 for v in freq)
print('60 lan tung:', ''.join(map(str, rolls)))
print('Tan suat:', freq, f'chi2={chi2:.2f} (nguong 5% df=5: 11.07)', 'DAT' if chi2 < 11.07 else 'KHONG DAT')
print('Cong:', idx, {k: sum(1 for x in p.comps if x['metadataId'] == 'logic-gate-' + k) for k in ('and', 'or', 'not')}, '3 D-FF, 7 LED')
