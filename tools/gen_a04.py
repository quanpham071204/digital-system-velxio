"""A04 - Quiz buzzer 4 đội (Nhóm 2: 4 D-FF, cổng OR/NOR). Không dùng clock ngoài.

Linh kiện flip-flop-d của Velxio không có PRE/CLR (xem B08), nên RESET cũng
phải đi qua chân CLK. Mỗi đội Bi (công tắc gạt) tạo clock riêng:
  CLKi = RESET + Bi·Q̄i,   Bi·Q̄i = NOR(NOR(Bi, Bi), Qi)
  -> đội đã thắng (Qi=1) bấm lại không tạo cạnh; RESET luôn tạo cạnh cho đội thắng.
  ANY = Q1+Q2+Q3+Q4 -> LED BUZZER
  H1 = ANY, H2 = H1+B1, H3 = H2+B2, H4 = H3+B3   (ưu tiên khi trùng cạnh)
  Di = NOR(Hi, RESET)
Cách dùng: python3 tools/gen_a04.py A04-quiz-buzzer/A04-quiz-buzzer.vlx
"""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vlx import Project
from vlx_extra import Circuit, route_for_demo

p = Project('A04 - Quiz buzzer 4 doi'); p.power(40, 800)
btn = [p.switch(f'B{i}', 160, 80 + 130 * (i - 1)) for i in range(1, 5)]
rst = p.switch('RESET', 160, 620)
idx = 0
def g(kind, a, b):
    global idx
    n = idx; idx += 1
    return p.gate(kind, f'g{n}', 380 + 150 * (n // 6), 60 + 105 * (n % 6), a, b)
OR = lambda a, b: g('or', a, b)
NOR = lambda a, b: g('nor', a, b)
q = [(f'ff{i+1}', 'Q') for i in range(4)]
clk = [OR(rst, NOR(NOR(b, b), q[i])) for i, b in enumerate(btn)]
ff = [p.ff('d', f'ff{i+1}', 1050, 80 + 150 * i, clk[i]) for i in range(4)]
any_ = OR(OR(q[0], q[1]), OR(q[2], q[3]))
h = [any_]
for b in btn[:3]: h.append(OR(h[-1], b))
for i in range(4):
    p.wire(NOR(h[i], rst), (f'ff{i+1}', 'D'))
for i in range(4): p.led(q[i], f'led_d{i+1}', 1400, 80 + 130 * i, f'Doi {i+1}', 'green')
p.led(any_, 'led_buzzer', 1400, 620, 'BUZZER', 'red')
route_for_demo(p); path = sys.argv[1]; p.save(path)

# ── Kiểm chứng trên file .vlx đã lưu ────────────────────────────────────────
NAMES = ['B1', 'B2', 'B3', 'B4', 'RESET']
def ins(v): return {n: (v >> k) & 1 for k, n in enumerate(NAMES)}
def st(qs): return {f'ff{i+1}': qs[i] for i in range(4)}
LEGAL = [(0, 0, 0, 0)] + [tuple(int(i == j) for j in range(4)) for i in range(4)]

def reference(qs, old, new):
    """Hành vi mong muốn khi đầu vào đổi từ old sang new trong cùng một lúc."""
    o, n = ins(old), ins(new)
    if n['RESET'] and not o['RESET']:
        return (0, 0, 0, 0)
    if any(qs):
        return qs                        # đã có đội thắng: khóa
    if n['RESET']:
        return qs                        # đang giữ RESET: không ai thắng
    # Đội i thắng khi có cạnh lên Bi và không đội số nhỏ hơn nào đang giữ nút
    # (ưu tiên theo mức: chống trường hợp hai cạnh lên trùng thời điểm).
    # Lúc chưa ai thắng CLKi = Bi + RESET (nhả RESET đúng lúc bấm Bi: không có cạnh).
    win = [i for i in range(4) if n[f'B{i+1}'] and not (o[f'B{i+1}'] or o['RESET'])
           and not any(n[f'B{j+1}'] for j in range(i))]
    if not win:
        return qs
    return tuple(int(i == win[0]) for i in range(4))

cases = 0
for qs, old, new in itertools.product(LEGAL, range(32), range(32)):
    c = Circuit(path, inputs=ins(new), state=st(qs))
    leds = c.leds()
    assert [leds[f'led_d{i+1}'] for i in range(4)] == list(qs)
    assert leds['led_buzzer'] == int(any(qs))
    got = c.step(ins(old)); got = tuple(got[f'ff{i+1}'] for i in range(4))
    exp = reference(qs, old, new)
    assert got == exp, (qs, ins(old), ins(new), got, exp)
    assert sum(got) <= 1
    cases += 1
print(f'Saved VLX: 5 trang thai hop le x 32 x 32 dau vao = {cases}/{cases} PASS')

# Khả đạt: từ 0000, mọi chuỗi đầu vào chỉ đến trạng thái hợp lệ (tối đa 1 đèn)
seen = {((0, 0, 0, 0), 0)}; todo = list(seen)
while todo:
    qs, old = todo.pop()
    for new in range(32):
        c = Circuit(path, inputs=ins(new), state=st(qs))
        nx = c.step(ins(old)); nx = (tuple(nx[f'ff{i+1}'] for i in range(4)), new)
        if nx not in seen: seen.add(nx); todo.append(nx)
states = sorted({s for s, _ in seen})
assert all(sum(s) <= 1 for s in states)
print('Kha dat tu 0000:', states, f'({len(seen)} cap trang thai/dau vao) PASS')

# Kịch bản minh họa
seq = [('Doi 3 bam', 0b00100), ('Doi 1 bam sau', 0b00101), ('Tha het', 0), ('Doi 3 bam lai', 0b00100),
       ('Tha', 0), ('RESET', 0b10000), ('Tha RESET', 0), ('Doi 2 & 4 cung luc', 0b01010), ('Tha', 0),
       ('RESET', 0b10000), ('Tha RESET', 0)]
qs, old = (0, 0, 0, 0), 0
for label, v in seq:
    c = Circuit(path, inputs=ins(v), state=st(qs)); nx = c.step(ins(old))
    qs = tuple(nx[f'ff{i+1}'] for i in range(4)); old = v
    print(f'  {label:20s} -> den {"".join(map(str, qs))} buzzer {int(any(qs))}')
print('Cong:', idx, '(OR', sum(1 for x in p.comps if x['metadataId'] == 'logic-gate-or'),
      ', NOR', sum(1 for x in p.comps if x['metadataId'] == 'logic-gate-nor'), '), 4 D-FF')
