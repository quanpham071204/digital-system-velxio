"""A06 - Bộ đếm xe bãi đỗ 6 chỗ, báo đầy (Nhóm 2: JK + T Flip-Flop, AND/OR/NOT/NOR).

CLK là clock hệ thống (công tắc gạt; Velxio không cho Signal Generator làm clock FF).
VAO, RA là mức cảm biến/nút. Hai JK-FF nhớ mức ở nhịp trước (J = x, K = x') để
tách sườn: mỗi lần bấm chỉ đếm 1 lần dù giữ nhiều nhịp.
  PV = VAO·FV'     PR = RA·FR'                     (xung "xe vào", "xe ra")
  E  = PV ⊕ PR = PV·PR' + PV'·PR                   ("đếm"; vào+ra cùng nhịp -> giữ nguyên)
  FULL = Q2·Q1 (110, và 111 cấm)    EMPTY = NOR(Q2, Q1+Q0)
  UP = E·PV·FULL'   DN = E·PV'·EMPTY'              (chiều = PV)
  T0 = UP + DN   T1 = UP·Q0 + DN·Q0'   T2 = UP·Q1·Q0 + DN·Q1'·Q0'
LED: Q2 Q1 Q0 (nhị phân), CON CHO (xanh) = FULL', HET CHO (đỏ) = FULL.
Cách dùng: python3 tools/gen_a06.py A06-bai-do-xe/A06-bai-do-xe.vlx
"""
import itertools, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from vlx import Project
from vlx_extra import Circuit, route_for_demo

p = Project('A06 - Bai do xe 6 cho'); p.power(40, 800)
clk, vao, ra = [p.switch(n, 160, y) for n, y in zip(('CLK', 'VAO', 'RA'), (100, 260, 420))]
idx = 0
def g(kind, *xs):
    global idx
    n = idx; idx += 1
    return p.gate(kind, f'g{n}', 380 + 150 * (n // 6), 60 + 105 * (n % 6), *xs)
AND = lambda a, b: g('and', a, b); OR = lambda a, b: g('or', a, b)
NOT = lambda a: g('not', a); NOR = lambda a, b: g('nor', a, b)
fv = p.ff('jk', 'ffv', 1250, 560, clk, J=vao, K=NOT(vao))
fr = p.ff('jk', 'ffr', 1250, 700, clk, J=ra, K=NOT(ra))
ff = [p.ff('t', f'ff{i}', 1250, 100 + 140 * i, clk) for i in range(3)]
q = [f[0] for f in ff]; nq = [f[1] for f in ff]
pv = AND(vao, fv[1]); pr = AND(ra, fr[1])
e = OR(AND(pv, NOT(pr)), AND(NOT(pv), pr))
full = AND(q[2], q[1]); empty = NOR(q[2], OR(q[1], q[0]))
up = AND(AND(e, pv), NOT(full))
dn = AND(AND(e, NOT(pv)), NOT(empty))
t0 = OR(up, dn)
t1 = OR(AND(up, q[0]), AND(dn, nq[0]))
t2 = OR(AND(up, AND(q[1], q[0])), AND(dn, AND(nq[1], nq[0])))
for i, t in enumerate((t0, t1, t2)): p.wire(t, (f'ff{i}', 'T'))
for i in range(3): p.led(q[2 - i], f'led_q{2-i}', 1600, 100 + 120 * i, f'Q{2-i}', 'yellow')
p.led(NOT(full), 'led_con', 1600, 500, 'CON CHO', 'green')
p.led(full, 'led_het', 1600, 620, 'HET CHO', 'red')
route_for_demo(p); path = sys.argv[1]; p.save(path)

# ── Kiểm chứng trên file .vlx đã lưu ────────────────────────────────────────
def st(n, a=0, b=0):
    d = {f'ff{i}': (n >> i) & 1 for i in range(3)}; d.update(ffv=a, ffr=b); return d
def num(s): return sum(s[f'ff{i}'] << i for i in range(3))
def reference(n, a, b, V, R):
    """Trạng thái kế tại cạnh lên CLK: (n', FV', FR')."""
    pv, pr = V and not a, R and not b
    if pv and not pr and n < 6: n += 1
    elif pr and not pv and n > 0: n = 6 if n == 7 else n - 1
    return n, V, R
cases = 0
for n, a, b, V, R, (old, new) in itertools.product(range(8), (0, 1), (0, 1), (0, 1), (0, 1),
                                                    ((0, 1), (1, 1), (1, 0), (0, 0))):
    c = Circuit(path, inputs={'CLK': new, 'VAO': V, 'RA': R}, state=st(n, a, b))
    leds = c.leds()
    assert leds['led_het'] == int(n >= 6) and leds['led_con'] == int(n < 6)
    assert [leds[f'led_q{i}'] for i in range(3)] == [(n >> i) & 1 for i in range(3)]
    got = c.step({'CLK': old, 'VAO': V, 'RA': R})
    exp = reference(n, a, b, V, R) if (old, new) == (0, 1) else (n, a, b)
    assert (num(got), got['ffv'], got['ffr']) == exp, (n, a, b, V, R, old, new, got, exp)
    cases += 1
print(f'Saved VLX: 8 dem x 4 suon x 4 dau vao x 4 kieu CLK = {cases}/{cases} PASS')

def clock(s, V, R):
    return Circuit(path, inputs={'CLK': 1, 'VAO': V, 'RA': R}, state=s).step({'CLK': 0, 'VAO': V, 'RA': R})
def run(events, s=None):
    """events: list (VAO, RA) giữ trong 1 nhịp clock. Trả về số đếm sau mỗi nhịp."""
    s = s or st(0); out = []
    for V, R in events:
        s = clock(s, V, R); out.append(num(s))
    return s, out
# Khả đạt từ 0: chỉ 0..6
seen, todo = {(0, 0, 0)}, [(0, 0, 0)]
while todo:
    n, a, b = todo.pop()
    for V, R in itertools.product((0, 1), repeat=2):
        s = clock(st(n, a, b), V, R); nx = (num(s), s['ffv'], s['ffr'])
        if nx not in seen: seen.add(nx); todo.append(nx)
assert {x[0] for x in seen} == set(range(7))
print('Kha dat tu 0: so dem chi 0..6 PASS')
press = lambda V, R, k=1: [(V, R)] * k + [(0, 0)]
_, a = run(sum((press(1, 0) for _ in range(8)), []))
print('8 xe vao (moi lan nhan 1 nhip, nha 1 nhip):', a[1::2])
_, b = run(press(1, 0, 5))
print('Giu VAO 5 nhip roi nha (dem 1 lan):', b)
s, _ = run(sum((press(1, 0) for _ in range(3)), []))
_, c = run(press(1, 1) + press(1, 0) + [(1, 1), (1, 0), (0, 0)], s)
print('Tu 3: vao+ra cung nhip, vao, roi giu vao+ra va nha ra:', c)
_, d = run(sum((press(0, 1) for _ in range(3)), []))
print('Bai rong, 3 xe ra:', d[1::2])
rng = random.Random(2353011); s = st(0); lo, hi = 9, -1
for _ in range(3000):
    s = clock(s, rng.random() < 0.4, rng.random() < 0.4); lo = min(lo, num(s)); hi = max(hi, num(s))
    assert 0 <= num(s) <= 6
print(f'3000 nhip ngau nhien: dem trong [{lo}, {hi}] PASS')
print('Cong:', idx, {k: sum(1 for x in p.comps if x['metadataId'] == 'logic-gate-' + k) for k in ('and', 'or', 'not', 'nor')},
      '3 T-FF + 2 JK-FF')
