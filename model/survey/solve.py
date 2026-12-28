"""Recover camera poses and castle dimensions from hand-picked photo points (bundle adjustment).

Pixels are in the photos scaled to 1200 x 904. Run with Blender's Python:
  blender -b --factory-startup -P model/survey/solve.py
Writes cameras.json (poses in castle coordinates) and points.json.
Castle coordinates: front faces -Y, +X right, Z up, front bastion corners 10 units apart.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 903.5
P = {}  # point -> {view: (u, v)}


def p(name, **obs):
    P.setdefault(name, {}).update(obs)


# Views: R right, B back, L left, F front; diagonals BL, FL, FR
VIEWS = {'R': '163408316', 'B': '163425388', 'L': '163437662', 'F': '163454132',
         'BL': '163320833', 'FL': '163338295', 'FR': '163355556',
         'C1': '163622155', 'C2': '163601473', 'C3': '163636244', 'F2': '164640614'}  # courtyard from +X, +Y, -Y; front straight on

# bastion / outer wall corners: t top edge, m white/black line, b bottom
p('FR_A_t', R=(54, 637), F=(1186, 462), FR=(965, 667)); p('FR_A_m', R=(99, 827), F=(1148, 616), FR=(942, 866)); p('FR_A_b', R=(104, 855), F=(1144, 640), FR=(938, 893))
p('FR_B_t', R=(377, 632)); p('FR_B_m', R=(394, 818)); p('FR_B_b', R=(396, 843))
p('FR_C_t', R=(424, 585)); p('FR_C_m', R=(432, 764)); p('FR_C_b', R=(431, 798))
p('FR_D_t', F=(958, 461)); p('FR_E_t', F=(878, 438))
p('FL_A_t', F=(75, 451), L=(1172, 661), FL=(371, 618)); p('FL_A_m', F=(104, 604), L=(1104, 834), FL=(376, 808)); p('FL_A_b', F=(107, 626), L=(1098, 856), FL=(376, 832))
p('FL_B_t', L=(814, 634)); p('FL_B_m', L=(792, 805)); p('FL_B_b', L=(790, 826))
p('FL_C_m', L=(765, 757))
p('BR_A_t', R=(1181, 682), B=(28, 552)); p('BR_A_m', R=(1108, 854), B=(63, 710)); p('BR_A_b', R=(1096, 881), B=(69, 735))
p('BR_B_t', R=(878, 653)); p('BR_B_m', R=(832, 834)); p('BR_B_b', R=(825, 860))
p('BR_C_t', R=(835, 581)); p('BR_C_m', R=(790, 776))
p('BR_D_t', B=(304, 548)); p('BR_D_m', B=(321, 711)); p('BR_D_b', B=(322, 737))
p('BR_E_t', B=(335, 514)); p('BR_E_m', B=(364, 681))
p('BL_A_t', B=(1004, 562), L=(212, 424), BL=(636, 585)); p('BL_A_m', B=(959, 714), BL=(623, 742), L=(252, 573)); p('BL_A_b', B=(943, 774), BL=(618, 800))
p('WH_l_m', L=(332, 817), B=(1129, 640), BL=(941, 803)); p('WH_l_b', L=(334, 830), B=(1126, 652), BL=(937, 815))
p('WH_r_m', L=(688, 827), FL=(255, 589)); p('WH_r_b', L=(683, 844), FL=(256, 607))

# square towers, top corners; letters are the signs of x, y on the tower
p('TFR_pm', R=(236, 368), F=(1054, 288), FR=(857, 372)); p('TFR_pp', R=(353, 383)); p('TFR_mp', R=(376, 326), F=(956, 268)); p('TFR_mm', R=(263, 320), F=(972, 292), FR=(752, 350))
p('TBR_pm', R=(882, 400), B=(220, 325), F=(930, 190)); p('TBR_pp', R=(1020, 412), B=(182, 360)); p('TBR_mp', R=(990, 367), B=(262, 367), L=(415, 74)); p('TBR_mm', R=(863, 361), B=(302, 327), L=(486, 72), F=(877, 195))
p('TBL_pp', B=(793, 395), R=(854, 183), L=(296, 189)); p('TBL_mp', B=(900, 397), R=(847, 165), L=(266, 223)); p('TBL_mm', B=(882, 352), R=(771, 157)); p('TBL_pm', B=(786, 352), R=(780, 181), L=(390, 187))
p('TFR_mp', L=(742, 75)); p('TFR_mm', L=(802, 77))
p('RT_c', L=(409, 247), B=(1029, 284), R=(703, 91), F=(371, 151))

# roofs
p('MR_apex', B=(791, 312), R=(711, 165)); p('MR_pp', B=(742, 357), R=(769, 202)); p('MR_mp', B=(856, 352))
p('RW_apex', F=(662, 237), R=(402, 161), B=(637, 200)); p('RW_pm', F=(717, 275), R=(340, 191)); p('RW_pp', R=(452, 206), B=(598, 229))
p('RV_apex', L=(895, 257), F=(334, 241), B=(887, 216)); p('RV_mm', L=(984, 315), F=(272, 281)); p('RV_mp', L=(820, 320), B=(930, 252))
p('GR_ridge', B=(852, 294), R=(714, 136), F=(497, 166)); p('GR_pp', B=(857, 357), R=(761, 166)); p('GR_pm', F=(492, 212), R=(648, 160))
p('PU_lp', L=(281, 518), B=(1175, 427)); p('PU_lm', L=(835, 524), F=(201, 305)); p('PU_hp', L=(317, 360), B=(1083, 365)); p('PU_hm', L=(822, 398), F=(266, 272))
p('QL_lm', L=(725, 653), F=(190, 332)); p('QL_lp', L=(263, 652))
p('BX_t', F=(274, 295), L=(1010, 322)); p('BX_b', F=(280, 330), L=(1000, 363))
p('OC_a', F=(460, 261), L=(982, 169))

# inner arcade ring, outer top edge
p('IR1', B=(355, 412), R=(847, 419)); p('IR2', B=(318, 381), F=(880, 250), R=(785, 445))
p('IR3', B=(387, 286), F=(946, 312), R=(434, 429)); p('IR4', B=(430, 280), F=(902, 333), R=(384, 395))


# second pass: more points for the three diagonal views
p('BR_A_t', BL=(90, 317), FR=(1165, 270)); p('BR_D_t', BL=(207, 361)); p('BR_D_m', BL=(217, 496)); p('BR_D_b', BL=(220, 517)); p('BR_E_t', BL=(242, 350)); p('BR_E_m', BL=(262, 492))
p('BR_B_t', FR=(1112, 330)); p('BR_C_t', FR=(1040, 325)); p('BR_B_m', FR=(1090, 479)); p('BR_B_b', FR=(1087, 503))
p('TBR_mp', BL=(220, 225), FL=(719, 137), FR=(1002, 160)); p('TBR_pp', BL=(190, 213), FR=(1067, 166)); p('TBR_mm', BL=(290, 210), FL=(754, 150), FR=(969, 181)); p('TBR_pm', BL=(257, 197), FL=(787, 147), FR=(1039, 187))
p('TFR_mp', BL=(505, 157), FL=(950, 216)); p('TFR_pp', BL=(470, 150), FR=(901, 327)); p('TFR_mm', BL=(541, 147), FL=(1000, 230)); p('TFR_pm', FL=(1029, 227))
p('TBL_mp', BL=(567, 372)); p('TBL_pp', BL=(495, 340)); p('TBL_mm', BL=(639, 332))
p('RT_c', BL=(857, 310), FL=(335, 149), FR=(439, 95))
p('MR_apex', BL=(632, 285), FR=(565, 141)); p('MR_mp', BL=(640, 333)); p('MR_pp', FR=(632, 152))
p('RW_pp', BL=(636, 182), FR=(557, 227)); p('RW_apex', BL=(686, 161), FL=(807, 216), FR=(470, 213)); p('RW_pm', FL=(881, 243), FR=(479, 265))
p('RV_apex', BL=(950, 227), FL=(542, 272), FR=(252, 183)); p('RV_mp', BL=(960, 279), FL=(465, 295)); p('RV_mm', BL=(1000, 243), FL=(539, 336), FR=(192, 216))
p('GR_ridge', BL=(682, 275), FL=(482, 157), FR=(532, 119)); p('GR_pp', BL=(642, 340), FR=(565, 135)); p('GR_pm', FL=(502, 207), FR=(500, 165))
p('PU_lp', BL=(970, 538), FL=(187, 247)); p('PU_hm', BL=(1010, 320), FL=(401, 330)); p('PU_lm', BL=(1082, 372), FL=(317, 389)); p('PU_hp', BL=(862, 425))
p('QL_lp', BL=(1017, 642), FL=(145, 306)); p('QL_lm', BL=(1107, 472), FL=(234, 428))
p('BX_t', FL=(555, 352), FR=(180, 230)); p('BX_b', FL=(556, 389), FR=(189, 260))
p('OC_l', F=(442, 255), L=(952, 177), FL=(740, 269)); p('OC_a', FL=(764, 271), FR=(246, 210)); p('OC_b', F=(530, 261), FL=(810, 260), FR=(295, 226)); p('OC_r', F=(552, 245), FR=(356, 209))
p('FR_A_t', FL=(1107, 334)); p('FR_D_t', FL=(1020, 362), FR=(669, 552)); p('FR_E_t', FL=(955, 357), FR=(653, 504))
p('FL_A_t', FR=(77, 330)); p('FL_D_t', F=(302, 443), FR=(190, 357))
p('IR1', BL=(311, 290)); p('IR2', BL=(328, 254), FR=(950, 262))
p('TFR_pm_base', R=(273, 569), FR=(835, 568)); p('TBR_pp_base', R=(955, 607), B=(215, 528))


# third pass: courtyard and portal views
p('RW_apex', C1=(210, 190)); p('RW_pm', C1=(82, 257), F2=(690, 129)); p('RW_pp', C1=(299, 262), C2=(687, 18), C3=(245, 522))
p('MR_apex', C1=(759, 146), C3=(35, 82)); p('MR_pp', C1=(861, 204), C3=(204, 62)); p('GR_ridge', C1=(757, 92))
p('TBL_pm', C1=(872, 157), C3=(150, 22)); p('TBL_pp', C1=(1000, 172)); p('TBL_mm', C1=(852, 122)); p('TBL_mp', C1=(972, 130))
p('RV_apex', C1=(346, 49)); p('RV_mp', C1=(425, 72))
p('TFR_mp', C2=(195, 25), F2=(1031, 202)); p('TFR_pp', C2=(56, 22)); p('TFR_mm', F2=(1087, 175)); p('TBR_mm', C3=(997, 45)); p('TBR_pm', C3=(1140, 35))
p('IR4', C3=(1072, 833))
p('OC_l', F2=(237, 65)); p('OC_a', F2=(267, 55)); p('OC_b', F2=(372, 57)); p('OC_r', F2=(416, 71))
p('FR_D_t', F2=(1145, 392)); p('FR_E_t', F2=(1000, 402))
p('K_mm', C1=(500, 591), C2=(489, 369), C3=(650, 542)); p('K_mp', C1=(709, 602), C2=(452, 526), C3=(657, 375))
p('K_pp', C2=(82, 526), C3=(985, 382)); p('K_pm', C2=(172, 369), C3=(1034, 549))
p('PL_m', C1=(502, 564), C2=(764, 520), C3=(362, 729)); p('PL_p', C1=(715, 564), C2=(792, 769), C3=(417, 499))
p('BA_p', C1=(640, 394), C2=(898, 554), C3=(299, 454)); p('BA_m', C1=(576, 394), C2=(875, 479), C3=(262, 524))
p('LW_r', F=(822, 603), F2=(941, 727), FL=(935, 512), FR=(569, 664)); p('LW_l', F=(403, 598), F2=(97, 737), FL=(671, 644), FR=(265, 519))
p('GP_l', F=(541, 586), F2=(376, 683), FL=(767, 570), FR=(337, 544)); p('GP_r', F=(686, 583), F2=(670, 680), FL=(871, 530), FR=(450, 583))
p('PN_l', F=(543, 414), F2=(397, 347), FR=(336, 380), FL=(782, 410)); p('PN_r', F=(675, 420), F2=(634, 354), FR=(452, 405), FL=(872, 382))
p('S_gate', B=(665, 886), BL=(309, 732)); p('S_front', F=(632, 758), FR=(342, 735), FL=(893, 692))
p('HH_c', B=(741, 361), R=(761, 206)); p('WW_pm', F=(702, 277), R=(359, 202), FR=(481, 268)); p('WW_pp', R=(440, 207), FR=(541, 242))


def rodrigues(r):
    t = np.linalg.norm(r)
    if t < 1e-12:
        return np.eye(3)
    k = r / t
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def look(eye, target):
    f = np.array(target, float) - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    return np.array([r, np.cross(f, r), f])  # camera x right, y down, z forward


names = [n for n, o in P.items() if len(o) >= 2]
views = list(VIEWS)
az = {'F': -90, 'R': 0, 'B': 90, 'L': 180, 'BL': 135, 'FL': 225, 'FR': -45}
R0, C0 = {}, {}
START = {'C1': (6.5, 0, 6), 'C2': (1, 5.5, 6), 'C3': (1, -5.5, 6), 'F2': (0, -9, 3.5)}
for v in views:
    if v in START:
        C0[v] = np.array(START[v], float); R0[v] = look(C0[v], (0, 0, 1)); continue
    a = np.radians(az[v])
    C0[v] = np.array([13 * np.cos(a), 13 * np.sin(a), 8.0])
    R0[v] = look(C0[v], (0, 0, 1))

obs = [(names.index(n), views.index(v), *uv) for n in names for v, uv in P[n].items()]
oi = np.array([[o[0], o[1]] for o in obs]); ouv = np.array([[o[2], o[3]] for o in obs], float)
nv, nn = len(views), len(names)


def unpack(x):
    return x[0], x[1], x[2:2 + 6 * nv].reshape(nv, 6), x[2 + 6 * nv:].reshape(nn, 3)


def project(f, k, Rm, C, X):
    q = (X - C) @ Rm.T
    z = np.maximum(q[..., 2:], 0.5)
    a = q[..., :2] / z
    r2 = (a ** 2).sum(-1, keepdims=True)
    return a * (1 + k * r2) * f + [W / 2, H / 2]


X0 = {}
ZG = {'_t': 2.4, '_m': .4, '_b': 0}
guess = {'FR_A': (5, -4), 'FL_A': (-5, -4), 'BR_A': (5, 4), 'BL_A': (-3, 4), 'WH_l': (-5, 3), 'WH_r': (-5, 0)}


def triangulate(n, cams):
    A = np.zeros((3, 3)); b = np.zeros(3)
    for v, uv in P[n].items():
        Rm, C = cams[v]
        d = Rm.T @ np.array([(uv[0] - W / 2) / 833, (uv[1] - H / 2) / 833, 1]); d /= np.linalg.norm(d)
        M = np.eye(3) - np.outer(d, d); A += M; b += M @ C
    return np.linalg.solve(A + 1e-6 * np.eye(3), b)


cams = {v: (R0[v], C0[v]) for v in views}
Xi = np.array([triangulate(n, cams) for n in names])
x = np.concatenate([[833, 0.0], np.concatenate([np.r_[0, 0, 0, C0[v]] for v in views]), Xi.ravel()])


def resid(x):
    f, k, cam, X = unpack(x)
    out = np.empty((len(obs), 2))
    for i, v in enumerate(views):
        s = oi[:, 1] == i
        out[s] = project(f, k, rodrigues(cam[i, :3]) @ R0[v], cam[i, 3:], X[oi[s, 0]]) - ouv[s]
    # weak priors: focal length, distortion, gauge
    pri = [(f - 833) / 8, k / 0.01] + list((x[2:2 + 6 * nv] - x_start[2:2 + 6 * nv]) * 0.002)
    return out.ravel(), np.array(pri)


x_start = x.copy()


def cost(x, hub):
    r, pr = resid(x)
    n = np.linalg.norm(r.reshape(-1, 2), axis=1)
    w = np.where(n > hub, hub / np.maximum(n, 1e-9), 1)
    return np.where(n > hub, 2 * hub * n - hub ** 2, n ** 2).sum() + (pr ** 2).sum(), r, pr, w


lam = 1e-2
for hub in (80, 20, 6):
    for it in range(120):
        c, r, pr, w = cost(x, hub)
        full = np.concatenate([r * np.repeat(np.sqrt(w), 2), pr])
        J = np.empty((len(full), len(x)))
        for j in range(len(x)):
            h = 1e-5 * max(1, abs(x[j])); y = x.copy(); y[j] += h
            rr, pp = resid(y)
            J[:, j] = (np.concatenate([rr * np.repeat(np.sqrt(w), 2), pp]) - full) / h
        A = J.T @ J; g = J.T @ full
        ok = False
        for _ in range(10):
            d = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), -g)
            c2 = cost(x + d, hub)[0]
            if c2 < c:
                x = x + d; lam = max(lam / 4, 1e-9); ok = True; break
            lam *= 5
        if not ok or (c - c2) < 1e-6 * c:
            break
    print('huber', hub, 'iters', it, 'cost', round(c, 1))

f, k, cam, X = unpack(x)
# castle frame: z = normal of the base plane, x along the front
bases = [names.index(n) for n in names if n in ('FR_A_m', 'FL_A_m', 'BR_A_m', 'BR_B_m', 'BR_D_m')]  # bastion paint line is level
cen = X[bases].mean(0)
nrm = np.linalg.svd(X[bases] - cen)[2][2]
if nrm @ (np.mean([cam[i, 3:] for i in range(nv)], 0) - cen) < 0:
    nrm = -nrm
a, b = X[names.index('FL_A_t')], X[names.index('FR_A_t')]
ex = b - a; ex -= nrm * (ex @ nrm); s = 10 / np.linalg.norm(ex); ex /= np.linalg.norm(ex)
ey = np.cross(nrm, ex)
M = np.array([ex, ey, nrm])
org = (a + b) / 2; org = org - nrm * ((org - cen) @ nrm)
T = lambda q: (q - org) @ M.T * s
Xc = T(X)
for q in ('TFR_pm', 'TBR_pp'):
    print('vertical check', q, np.round(Xc[names.index(q)] - Xc[names.index(q + '_base')], 2))
r = resid(x)[0].reshape(-1, 2)
print('f', round(f, 1), 'k', round(k, 4), 'rms px', round(float(np.sqrt((r ** 2).sum(1).mean())), 2))
for n, q in zip(names, Xc):
    e = max(np.linalg.norm(r[i]) for i in range(len(obs)) if names[oi[i, 0]] == n)
    print(f'{n:9s} {q[0]:7.2f} {q[1]:7.2f} {q[2]:7.2f}   err {e:5.1f}')
out = {}
for i, v in enumerate(views):
    Rm = rodrigues(cam[i, :3]) @ R0[v] @ M.T
    out[v] = {'photo': VIEWS[v], 'R': Rm.tolist(), 'C': T(cam[i, 3:]).tolist(), 'f': f, 'k': k}
    print(v, np.round(out[v]['C'], 2))
json.dump(out, open(os.path.join(HERE, 'cameras.json'), 'w'), indent=1)
json.dump({n: q.tolist() for n, q in zip(names, Xc)}, open(os.path.join(HERE, 'points.json'), 'w'), indent=1)
