import json
import sys
from pathlib import Path
from types import SimpleNamespace
from itertools import product
from fractions import Fraction as F

import numpy as np
from scipy.sparse.linalg import eigsh
from search import grid, materials, forms

sys.path.insert(0,'official/tools')
from geometric_order import nested_order


def propose(case, core, side, layers, cut, low, high, shift, output):
    knots, coords, octants, phases = grid(core,side,layers,cut)
    half = len(knots)-1
    count = 2*half+1
    full = np.indices((count,)*3).reshape(3,-1).T-half
    axis = [str((1-value)/2) for value in knots[:0:-1]]+[str((1+value)/2) for value in knots]
    vertices = np.array(axis)[full+half].tolist()
    points = np.array(list(map(lambda value:float(F(value)),axis)))[full+half]
    cells = np.concatenate([((coords*sign+half) @ np.array([count**2,count,1]))[octants] for sign in product((-1,1),repeat=3)])
    edges = points[cells[:,1:]]-points[cells[:,:1]]
    flip = np.linalg.det(edges)<0
    cells[flip,:2] = cells[flip,:2][:,::-1]
    labels = np.tile(phases,8)
    data = dict(lattice=np.eye(3,dtype=int).tolist(),vertices=vertices,tetrahedra=np.column_stack([cells,labels]).tolist())
    mats = materials('official/instances/'+case+'.json')
    stiffness,mass,_,correction = forms(points,cells,labels,mats,False)
    keep = np.flatnonzero(np.repeat(abs(full).max(axis=1)<half,3))
    small, weight = [matrix[keep,:][:,keep] for matrix in (stiffness,mass)]
    roots, modes = eigsh(small,k=8,M=weight,sigma=0,v0=np.random.default_rng(17).normal(size=len(keep)))
    print(output,'unverified Dirichlet',np.sqrt(roots),correction,flush=True)
    assert roots[5]<float(F(low))**2
    fields = np.zeros((6,len(points)*3))
    fields[:,keep] = modes[:,:6].T
    fields = [[[format(value,'.8f') if value else 0 for value in row] for row in mode] for mode in fields.reshape(6,-1,3)]
    order = nested_order(SimpleNamespace(vertices=full.tolist(),tets=[(ids,None,None,None) for ids in cells.tolist()]))
    cert = dict(method='cell-bracket',band_count=6,omega_lower=low,omega_upper=high,dirichlet_fields=fields,free_cr=dict(shear=1,backend='backward',order=order,shift=shift))
    path = Path(output)
    path.mkdir(exist_ok=True)
    for name,payload in [('certificate',cert),('structure',data)]:
        (path/(name+'.json')).write_text(json.dumps(payload,separators=(',',':'))+'\n')


if __name__ == '__main__':
    propose(sys.argv[1],*map(int,sys.argv[2:6]),*sys.argv[6:])
