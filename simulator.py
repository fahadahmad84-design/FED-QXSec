"""Small NumPy educational statevector simulator, no device connectivity."""
import numpy as np
def circuit_distribution(q,depth,angle,noise,shots,seed):
    rng=np.random.default_rng(seed); s=np.zeros(2**q,complex);s[0]=1
    def gate(g,k):
        for i in range(2**q):
            if i&(1<<k):continue
            j=i|(1<<k);s[[i,j]]=g@s[[i,j]]
    def ry(t):return np.array([[np.cos(t/2),-np.sin(t/2)],[np.sin(t/2),np.cos(t/2)]])
    def rz(t):return np.diag([np.exp(-1j*t/2),np.exp(1j*t/2)])
    for k in range(q):gate(ry(angle*(k+1)/q),k)
    for _ in range(depth):
        for k in range(q):gate(ry(rng.uniform(-np.pi,np.pi)),k);gate(rz(rng.uniform(-np.pi,np.pi)),k)
        for k in range(q):
            t=(k+1)%q
            for i in range(2**q):
                if i&(1<<k) and not i&(1<<t):j=i|(1<<t);s[i],s[j]=s[j],s[i]
    p=abs(s)**2;p/=p.sum();mix=(1-noise)*p+noise/len(p)
    return p,rng.multinomial(shots,mix)/shots
