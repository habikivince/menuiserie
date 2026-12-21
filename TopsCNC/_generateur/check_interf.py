import sys, itertools, numpy as np, trimesh, time
sys.path.insert(0, '.')
import asm_mesh as A, heavycnc_spec as S
P, items = A.assembly(with_row=False, exclude=("MDF",))
meshes = {i: (m, c) for i, mat, m, c in items}
ids = list(meshes)
bb = {i: meshes[i][0].bounds for i in ids}
res = []
t0 = time.time()
for a, b in itertools.combinations(ids, 2):
    A_, B_ = bb[a], bb[b]
    ov = np.minimum(A_[1], B_[1]) - np.maximum(A_[0], B_[0])
    if (ov > 0.05).all():
        ma, mb = meshes[a][0], meshes[b][0]
        try:
            inter = trimesh.boolean.intersection([ma, mb], engine="manifold")
            v = float(inter.volume) if len(inter.faces) else 0.0
        except Exception as e:
            v = -1.0
        if v > 20 or v < 0:
            res.append((v, a, b, np.round(ov, 1).tolist()))
res.sort(reverse=True)
print("pairs checked in %.1fs, %d with volume>20 mm3" % (time.time()-t0, len(res)))
for r in res[:80]:
    print("%10.0f  %-12s %-12s ov=%s" % r)
