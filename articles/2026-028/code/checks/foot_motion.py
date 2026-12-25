"""Section 6.7: splits the loss of the rigid base motion. The component is driven at its feet by (a) the full field foot
motion, (b) its best rigid six-axis fit, (c) the three translations of that fit, as in the study. Written for the independent check of the study. SIMULATED.
Run: DAMAGE_WORK=... python foot_motion.py MISSIONS

Copyright 2026 Kevin Cross. MIT license."""
import copy,os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','damage_study')); import build_box as bb, damage_lib as q; from damage_lib import np
from scipy.spatial import cKDTree; from scipy.sparse.linalg import splu; from hertzforge.core.element_shapes import element_shapes
def full(sh,nodes): return bb.at_nodes(sh,nodes)
g,model,sh,feet,fx,es=bb.solve('removable component'); st=q.Structure('barc')
G,fm,fs,ff,ffx,fes=bb.solve('BARC'); gap,ix=cKDTree(ffx).query(fx); print('foot nodes',len(fx),len(ffx),'gap',gap.max())
F=bb.at_nodes(fs,ff).reshape(len(ff),3,-1)[ix].reshape(3*len(fx),-1)          # field foot motion per field mode
origin=fx.mean(0); A=bb.rigid(fx,origin); base=np.linalg.lstsq(A,F,rcond=None)[0]
flex=st.field_fn>1; sg=np.sign((base*st.base).sum(0)); F=F*sg; base=base*sg; print('flexible modes, base against saved',np.abs(base-st.base)[:,flex].max()/np.abs(st.base).max())
F[:,~flex]=A@st.base[:,~flex]; base[:,~flex]=st.base[:,~flex]   # rigid modes: any basis; take the saved one, as the saved drive rows do
print('base against saved (largest rel diff)',np.abs(base-st.base).max()/np.abs(st.base).max())
rod=model.dof_strings(); nodes=np.array([int(d[:-2]) for d in rod[::6]]); M,K=model.sparse_matrices()
pick=np.concatenate([6*np.arange(len(nodes))[:,None]+k for k in range(3)],1).ravel(); M=M.tocsr(); K=K.tocsr()
from scipy import sparse
fdof=[f'{n}{a}+' for n in feet for a in 'XYZ']; Tr=model.constraint_transform(); Tr=Tr[0] if isinstance(Tr,tuple) else Tr; Tr=sparse.csc_matrix(Tr); print('constraint transform',Tr.shape)
where={d:j for j,d in enumerate(rod)}; fr=np.array([where[d] for d in fdof]); Kr=(Tr.T@K@Tr).tocsc()
keep=np.flatnonzero(np.asarray(abs(Kr).sum(0)).ravel()>0); Tr=Tr[:,keep]; Kr=Kr[keep][:,keep]
Bf=Tr[fr].tocsc(); bc=np.unique(Bf.nonzero()[1]); print('foot dofs',len(fr),'reduced columns they use',len(bc)); ic=np.setdiff1d(np.arange(Kr.shape[0]),bc); Bd=Bf[:,bc].toarray()
lu=splu(Kr[ic][:,ic].tocsc())
def static(foot):
    x=np.zeros((Kr.shape[0],foot.shape[1])); x[bc]=np.linalg.lstsq(Bd,foot,rcond=None)[0]; x[ic]=-lu.solve(np.asarray(Kr[ic][:,bc]@x[bc])); return np.asarray(Tr@x)[pick]
M=M[pick][:,pick]
phi=bb.at_nodes(sh,list(nodes)).reshape(len(nodes)*3,-1)
def stress_of(U):                       # stress at the study's 300 points of any displacement pattern
    c=copy.copy(sh); X=np.zeros((U.shape[1],len(rod))); X[:,pick]=U.T
    from hertzforge.core.shapes import ShapeSet
    c=ShapeSet(np.zeros(U.shape[1])+1.,X,coordinate=list(sh.coordinate),damping=np.zeros(U.shape[1])+.01) if False else c
    c.shape_matrix=X; c.frequency=np.ones(U.shape[1]); c.damping=np.full(U.shape[1],.01); c.modal_mass=np.ones(U.shape[1])
    e=element_shapes(g,c,groups=[int(r) for r in np.unique(g.elem_group) if len(g.elem_conn[np.flatnonzero(g.elem_group==r)[0]])==8])
    j=cKDTree(e.xyz).query(st.xyz)[1]; return e.stress[:,j].transpose(1,2,0).reshape(-1,U.shape[1])
rows=stress_of(phi); print('stress reader check',np.abs(rows/st.lab_stress.reshape(rows.shape)-1).max() if 0 else np.linalg.norm(rows-st.lab_stress.reshape(rows.shape))/np.linalg.norm(rows))
w=2*np.pi*st.f; h=lambda fn,z:1/((2*np.pi*fn)[:,None]**2-w**2+2j*z[:,None]*(2*np.pi*fn)[:,None]*w)
HL=h(st.lab_fn,st.lab_zeta); HF=h(st.field_fn,st.field_zeta)
def model_of(foot):                     # stress per field modal displacement: (rows, field modes, lines) parts
    U=static(foot); return stress_of(U), phi.T@(M@U)
E6=A@base; B3=base.copy(); B3[3:]=0; kinds={'full foot motion':F,'rigid, six axes':E6,'rigid, three translations':A@B3}
parts={k:model_of(v) for k,v in kinds.items()}
comp=st.comps
def psd(k,qf):                          # qf (field modes, sources, lines)
    Sx,L=parts[k]; n,ns,nf=qf.shape; Q=qf.reshape(n,-1); eta=(L@Q).reshape(-1,ns,nf)*(w**2)*HL[:,None]    # eta'' = -L q''
    return (np.abs((Sx@Q+rows@eta.reshape(len(eta),-1)).reshape(-1,ns,nf))**2).sum(1)
def forces(st,rng):                     # keep the field modal response of the study's event
    keep={}; old=st.field
    def tap(dr,force): keep['q']=np.einsum('im,isf->msf',dr,force,optimize=True)*HF[:,None]; return old(dr,force)
    return keep,tap
res={k:{'mixed':[],'coherent':[]} for k in kinds}; own={'mixed':[],'coherent':[]}; share=[]
for fam in ('mixed','coherent'):
    for seed in range(int(sys.argv[1])):
        print(fam,seed,flush=True)
        qs=[]; old=q.Structure.field
        def tap(self,dr,force): qs.append(np.einsum('im,isf->msf',dr,force,optimize=True)*HF[:,None]); return old(self,dr,force)
        q.Structure.field=tap; m=(q.mission if fam=='mixed' else q.mission_coherent)(st,seed); q.Structure.field=old
        dmg=lambda P:q.rate_dirlik(q.moments(P,st.f,st.df)).reshape(-1,comp)
        D=dict.fromkeys(kinds,0.); fd=0; lab=0
        for e,(Q,T) in enumerate(zip(qs,m['T'])):
            Y=m['field'][e]; Y0=np.einsum('xm,msf->xsf',st.field_stress.reshape(-1,len(st.field_fn))[:,st.field_fn>1],Q[st.field_fn>1]); c2=(np.abs(Y)**2).sum()/(np.abs(Y0)**2).sum(); Q=Q*np.sqrt(c2)
            fd=fd+T*dmg((np.abs(Y)**2).sum(1)); lab=lab+T*q.damage(st,m['S'][e],1.0)
            foot=np.einsum('an,nsf->asf',F,Q*w**2); six=np.einsum('an,nsf->asf',E6,Q*w**2); share.append((np.abs(six)**2).sum()/(np.abs(foot)**2).sum())
            for k in kinds: D[k]=D[k]+T*dmg(psd(k,Q))
        for k in kinds: res[k][fam].append(q.level_db(D[k].max(1)/fd.max(1)))
        own[fam].append(q.level_db(lab.max(1)/fd.max(1)))
s=lambda v:(lambda a:'median of medians %.2f, median 90%% width %.2f, least %.2f, most %.2f'%(np.median(np.median(a,1)),np.median(np.percentile(a,95,1)-np.percentile(a,5,1)),a.min(),a.max()))(np.array(v))
for fam in own:
    print(fam,"the study's laboratory row (three axes, 1 percent damping):",s(own[fam]))
    for k in kinds: print('   ',k,s(res[k][fam]))
print('share of foot acceleration mean square kept by the rigid fit: median %.1f percent, range %.1f to %.1f'%tuple(100*np.array([np.median(share),min(share),max(share)])))
