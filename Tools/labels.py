"""Lettering on things: cells of the atlas drawn by gen_labels.py, laid on flat faces or draped over what lies beneath."""
import numpy as np
from meshlib import norm
A = np.asarray
NAMES = ['titanic', 'liverpool', 'wanted', 'notwanted', 'cabin', 'hotel1', 'hotel2', 'hotel3', 'royalmail', 'usmail', 'registered', 'mailtag', 'southampton', 'newyork', 'fragile', 'sideup', 'flour', 'coffee', 'tea', 'rice', 'sugar', 'potatoes', 'cotton', 'books_', 'initials1', 'initials2', 'initials3', 'number', 'burgee', 'wine', 'lace', 'machinery']
def uv(name, a, b, e=.01): i = NAMES.index(name); return ((i % 4+e+(1-2*e)*a)/4, (i//4+e+(1-2*e)*b)/8)      # a to the right, b downwards, 0..1
def axes(n, turn=0., up=(0, 0, 1)):                                    # right and up of a face as seen from outside
    n = norm(A(n, float)); up = A(up, float) if abs(n@A(up, float)) < .95 else A([-1., 0, 0]); r = norm(np.cross(n, up)); u = np.cross(r, n); c, s = np.cos(turn), np.sin(turn); return n, r*c+u*s, u*c-r*s
def stick(m, c, n, w, name, turn=0., h=None, up=(0, 0, 1), eps=.0016):    # flat label, width w, height w/2 unless given
    n, r, u = axes(n, turn, up); h = h or w/2; c = A(c, float)+n*eps; P = [c+r*w/2-u*h/2, c-r*w/2-u*h/2, c-r*w/2+u*h/2, c+r*w/2+u*h/2]; U = [uv(name, 1, 1), uv(name, 0, 1), uv(name, 0, 0), uv(name, 1, 0)]
    return m.quads([P], 'labels', N=[[n]*4], U=[U])
def drape(m, c, n, w, name, turn=0., up=(0, 0, 1), k=(11, 7), eps=.004, reach=.5):     # the same, following the surface of m below it
    n, r, u = axes(n, turn, up); c = A(c, float); T = m.arrays()[0]; T = T[((T.mean(1)-c)**2).sum(1) < (w+reach*.6)**2]; e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; pv = np.cross(-n, e2); det = (e1*pv).sum(1); ok = abs(det) > 1e-12; det = np.where(ok, det, 1); G = np.zeros((k[1], k[0], 3)); U = np.zeros((k[1], k[0], 2)); H = np.full((k[1], k[0]), np.nan)
    for i, b in enumerate(np.linspace(0, 1, k[1])):
        for j, a in enumerate(np.linspace(0, 1, k[0])):
            o = c+r*w*(a-.5)+u*w/2*(.5-b)+n*reach; t = o-T[:, 0]; x = (t*pv).sum(1)/det; q = np.cross(t, e1); y = (q@-n)/det; d = (e2*q).sum(1)/det; g = ok & (x >= 0) & (y >= 0) & (x+y <= 1) & (d > 0); G[i, j] = o; U[i, j] = uv(name, a, b); H[i, j] = d[g].min() if g.any() else np.nan
    if np.isnan(H).all(): return m
    H = np.where(np.isnan(H), np.nanmax(H), H); G = G-n*(H-eps)[..., None]; return m.grid(G, 'labels', U=U, flip=np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])@n < 0)
