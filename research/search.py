import json
import sys
import time
from fractions import Fraction as F
from pathlib import Path
from multiprocessing import Pool

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh


def materials(path):
    rows = []
    for phase in json.loads(Path(path).read_text())['materials']:
        density, young, nu = (F(phase[key]) for key in ('density_kg_m3','young_GPa','poisson'))
        shear = young/(2*(1+nu))
        rows.append([2*shear*nu/(1-2*nu), shear, density])
    return np.array(rows, float)/np.array([rows[0][1],rows[0][1],rows[0][2]],float)


def grid(core, side, layers=1, cut=0, parity=0):
    width = F(side, 100)
    knots = [width*step/core for step in range(core)] + [width+(1-width)*step/layers for step in range(layers+1)]
    count = len(knots)
    coords = np.indices((count,)*3).reshape(3,-1).T
    corners = np.indices((2,)*3).reshape(3,-1).T
    cells = np.indices((count-1,)*3).reshape(3,-1).T
    templates = []
    for color in range(2):
        even = np.where(corners.sum(axis=1)%2 == color)[0]
        templates.append([even.tolist()]+[[idx,idx^1,idx^2,idx^4] for idx in range(8) if idx not in even])
    indices = cells[:,None,None,:]+corners[np.array(templates)[(cells.sum(axis=1)+parity)%2]]
    tets = (indices @ np.array([count**2,count,1])).reshape(-1,4)
    points = coords[tets]
    hard = (points.max(axis=(1,2))<=core) & (np.sort(points,axis=2)[:,:,1:].sum(axis=2).max(axis=1)<=2*core-cut)
    return knots, coords, tets, hard.astype(int)


def forms(vertices, tets, labels, mats, cr):
    positions = vertices[tets]
    edges = positions[:,1:]-positions[:,:1]
    volume = abs(np.linalg.det(edges))/6
    grad = np.linalg.inv(edges).transpose(0,2,1)
    grad = np.concatenate([-grad.sum(axis=1,keepdims=True),grad],axis=1)
    if cr:
        faces, nodes = np.unique(np.sort(tets[:,np.where(~np.eye(4,dtype=bool))[1].reshape(4,3)],axis=2).reshape(-1,3),axis=0,return_inverse=True)
        nodes = nodes.reshape(-1,4)
        centers = vertices[faces].mean(axis=1)
        grad *= -3
    else:
        centers, nodes = vertices, tets
    lam, mu, rho = mats[labels].T
    shear = min(mats[:,1]) if cr else 0
    eye = np.eye(3)
    local = np.einsum('t,tia,tja,bc->tibjc',mu*volume,grad,grad,eye)
    local += np.einsum('t,tib,tjc->tibjc',(lam+shear)*volume,grad,grad)
    local += np.einsum('t,tic,tjb->tibjc',(mu-shear)*volume,grad,grad)
    moments = (9*np.eye(4)-1 if cr else np.eye(4)+1)/20
    mass = np.einsum('t,ij,bc->tibjc',rho*volume,moments,eye)
    dofs = (3*nodes[:,:,None]+np.arange(3)).reshape(-1,12)
    pattern = (np.repeat(dofs,12,axis=1).ravel(), np.tile(dofs,(1,12)).ravel())
    matrices = [coo_matrix((array.ravel(),pattern),shape=(3*len(centers),)*2).tocsc() for array in (local,mass)]
    for matrix in matrices:
        matrix.eliminate_zeros()
    diameter2 = ((positions[:,:,None]-positions[:,None])**2).sum(axis=3).max(axis=(1,2))
    return matrices[0], matrices[1], centers, .11*max(rho*diameter2)/min(mats[:,1])


def screen(args):
    case, *params = args
    start = time.monotonic()
    mats = materials('official/instances/'+case+'.json')
    knots, coords, tets, labels = grid(*params)
    vertices = np.array(knots,float)[coords]/2
    spectra = []
    for cr in (False, True):
        stiffness, mass, centers, correction = forms(vertices,tets,labels,mats,cr)
        values = []
        for odd, multiplicity in enumerate((1,3,3,1)):
            anti = (np.arange(3)<odd) ^ np.eye(3,dtype=bool)
            keep = ~((centers[:,None,:]==0)&anti).any(axis=2)
            if not cr:
                keep[centers.max(axis=1)==.5] = False
            subset = np.flatnonzero(keep)
            small, weight = [matrix[subset,:][:,subset] for matrix in (stiffness,mass)]
            roots = eigsh(small,k=4,M=weight,sigma=-.01,tol=1e-7,v0=np.random.default_rng(71).normal(size=len(subset)),return_eigenvectors=False)
            values.extend(roots.tolist()*multiplicity)
        spectrum = np.maximum(0,np.sort(values))
        spectra.append(np.sqrt(spectrum/(1+correction*spectrum) if cr else spectrum))
    upper, lower = spectra
    ratio = lower[1:10]/upper[:9]
    print(json.dumps(dict(unverified=args,objective=round(float(2*(ratio[5]-1)/(1+ratio[5])),5),dirichlet=upper[[2,5]].tolist(),cr=lower[[3,6]].tolist(),c2=correction,seconds=round(time.monotonic()-start,2))),flush=True)


if __name__ == '__main__':
    with Pool(12) as pool:
        pool.map(screen,[(case,core,side,layers,cut,0) for case in sys.argv[1:] for core in (5,6,7) for side in range(60,85,4) for layers in (1,2) for cut in (0,1)],chunksize=1)
