import json
import sys
from itertools import product, permutations
import numpy as np
import torch
from search import materials, forms


def screen(case, size=5):
    mats = materials('official/instances/'+case+'.json')
    reference = np.eye(3,dtype=int)
    lattices = {'sc':reference,'fcc':1-reference,'bcc':1-2*reference}
    grid = np.indices((size+1,)*3).reshape(3,-1).T
    starts = np.indices((size,)*3).reshape(3,-1).T
    paths = np.array([np.vstack([np.zeros(3,int),reference[list(perm)].cumsum(axis=0)]) for perm in permutations(range(3))])
    cells = ((starts[:,None,None,:]+paths) @ np.array([(size+1)**2,size+1,1])).reshape(-1,4)
    waves = np.array(list(product((0,.25,.5),repeat=3)))
    phase = np.exp(2j*np.pi*waves@(grid//size).T).repeat(3,axis=1)
    indices = (3*((grid%size)@np.array([size**2,size,1]))[:,None]+np.arange(3)).ravel()
    lift = torch.zeros((len(waves),len(indices),3*size**3),device='cuda',dtype=torch.complex128)
    lift[:,np.arange(len(indices)),indices] = torch.as_tensor(phase,device='cuda')
    for name, lattice in lattices.items():
        vertices = grid@lattice/size
        centers = grid[cells].mean(axis=1)/size-.5
        images = (centers[:,None,:]+np.array(list(product(range(-1,2),repeat=3))))@lattice
        offsets = images[np.arange(len(cells)),np.linalg.norm(images,axis=2).argmin(axis=1)]
        radius = np.linalg.norm(offsets,axis=1)
        absolute = abs(offsets)
        outer = absolute.max(axis=1)
        total = absolute.sum(axis=1)
        ordered = np.sort(absolute,axis=1)
        scores = dict(ball=radius,cube=outer,octahedron=total,truncated=np.maximum(outer,total/1.5),
                      frame=-ordered[:,1],truss=ordered[:,2]-ordered[:,0],shell=abs(radius-np.median(radius)),
                      chiral=radius+.8*np.prod(np.sin(2*np.pi*centers),axis=1)*radius)
        for shape,score in scores.items():
            for fraction in (.25,.4,.55):
                labels = (score<=np.quantile(score,fraction)).astype(int)
                stiffness,mass,_,_ = forms(vertices,cells,labels,mats,False)
                reduced = [lift.mH @ (torch.as_tensor(matrix.toarray(),dtype=lift.dtype,device='cuda') @ lift) for matrix in (stiffness,mass)]
                identity = torch.eye(lift.size(2),dtype=lift.dtype,device='cuda')
                inverse = torch.linalg.solve_triangular(torch.linalg.cholesky(reduced[1]),identity.expand(len(waves),-1,-1),upper=False)
                values = torch.linalg.eigvalsh(inverse @ reduced[0] @ inverse.mH)[:,:19].clamp_min(0).sqrt().cpu().numpy()
                ratio = values.min(axis=0)[1:]/values.max(axis=0)[:-1]
                print(json.dumps(dict(unverified=True,case=case,lattice=name,shape=shape,fraction=labels.mean(),band=int(ratio.argmax()+1),merit=float(ratio.max()))),flush=True)


if __name__ == '__main__':
    for case in sys.argv[1:]:
        screen(case)
