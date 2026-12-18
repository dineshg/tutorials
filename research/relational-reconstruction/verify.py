"""Independent finite checks for revision 2. Standard-library Python 3.9+."""
from fractions import Fraction as F
from itertools import combinations, product
from contrast import assess, eliminate, gain, rank, sufficient_count

I = range(4)
one = F(1)
H = [(1,1,1), (1,-1,-1), (-1,1,-1), (-1,-1,1)]


def table(f):
    return [[f(i,j) for j in I] for i in I]


def mix(b, A, B):
    return table(lambda i,j: b*A[i][j]+(1-b)*B[i][j])


def target(v):
    return table(lambda i,j: (1-v)/4+v*(i != j)/3)


def check_branch(A):
    assert all(min(row) >= 0 and sum(row) == 1 for row in A)
    assert rank(A) <= 3


def distances(P,Q):
    return [sum(abs(x-y) for x,y in zip(a,b))/2 for a,b in zip(P,Q)]


def split_trine(v,q,l):
    # Compute probabilities from the three Bloch dot products, the two
    # independent post-processing coins and the second branch bit.
    t = 1-q
    qp = 1-t/v
    c = F(2,3)/qp
    keep = v*qp/q
    assert 0 <= keep <= 1 and 0 <= c <= 1
    L = [0,0,l,1-l]
    reverse = [0,0,1-l,l]
    def prepare(i,j):
        outcomes = [(1-(one if min(i,2)==k else F(-1,2)))/3 for k in range(3)]
        prob = outcomes[j] if j < 2 else outcomes[2]*reverse[j]
        return keep*(c*prob+(1-c)*L[j])+(1-keep)/4
    A = table(prepare)
    B = table(lambda i,j: L[j] if i<2 else F(i+j==5))
    check_branch(A)
    check_branch(B)
    return mix(q,A,B)


def sign_channel(c):
    assert min(c) >= 0 and sum(c) <= 1
    return table(lambda i,j: (one-sum(w*x*y for w,x,y in zip(c,H[i],H[j])))/4)


def plane(masses,b):
    assert b and min(masses)==0 and sum(masses)<=b
    A = sign_channel([x/b for x in masses])
    check_branch(A)
    return A


def group(weights,a):
    assert max(weights)<=1-a and a>0
    b = next((w for w in weights if w >= a), F(0))
    if b==0:
        for w in weights:
            b += w
            if b >= a:
                break
    assert a<=b<=1-a
    return max(b,1-b)


def planar_simulation(c,weights):
    x,y,z = c
    q = max(weights)
    if z==0:
        return plane(c,one)
    if q>1-z:
        A = plane((x,y,0),q)
        return A if q==1 else mix(q,A,plane((0,0,1-q),1-q))
    b = group(weights,z)
    u = min(x,b-y)
    return mix(b,plane((u,y,0),b),plane((x-u,0,z),1-b))


def channels():
    splits = 0
    for m,k in product(range(25),range(12,25)):
        v,q = F(m,24), F(k,24)
        gap = v/3-(1-q)
        if v and gap>=0:
            for l in [F(0),F(1,4),F(1,2),F(2,3),F(1)]:
                Q = split_trine(v,q,l)
                assert distances(target(v),Q)==[0,0,l*gap,(1-l)*gap]
                assert gain(Q)<=1-q
                splits+=1
    print("Split trine branch checks:",splits)
    laws = [(one,), (F(9,10),F(1,10)), (F(2,3),F(1,3)), (F(1,2),)*2,
            (F(1,4),)*4, (F(3,10),F(1,4),F(1,4),F(1,5)),(F(1,7),)*7,
            (F(3,4),F(1,5),F(1,20))]
    trials=0
    for i in range(13):
        for j in range(i+1):
            for k in range(j+1):
                if i+j+k>12:
                    continue
                c = [F(x,12) for x in (i,j,k)]
                P = sign_channel(c)
                assert gain(P)==c[2]
                if i==k:
                    assert P==target(3*c[2])
                for law in laws:
                    assert sum(law)==1
                    Q = planar_simulation(c,law)
                    assert max(distances(P,Q))==max(0,c[2]+max(law)-1)/2
                    assert gain(Q)<=1-max(law)
                    trials+=1
    print("Unequal and equal contrast checks with fixed flag laws:",trials)
    for m in (2,3,4):
        n=m*m
        for sign in ([1,-1] if m==2 else [1]):
            P = [[F(1,n)+sign*(F(i==j)-F(1,n))/(m+1) for j in range(n)] for i in range(n)]
            assert gain(P)==F(1,m+1)
    counts=table(lambda i,j:25 if i==j else 325)
    for p in (0.7,0.8):
        eta,margin,upper,rejected=assess(counts,p,0.05)
        assert eta==F(3,10) and 0.7375<upper<0.7376 and rejected==(p==0.8)
    for p,n in [(10,129),(9,263),(8,805),(7,12872),(6,None)]:
        assert sufficient_count(4,F(1,3),F(p,10))==n
    print("Sample-size table verified.")
    print("SIC table identities and synthetic decisions passed.")

def response_rank(n,m,anisotropy=False):
    # Basis products in 1, i, j, k. The first 1 or 2 entries restrict
    # to real or complex multiplication. Pair sums polarise the tests.
    basis = list(range(n*m))
    probes = [(x,) for x in basis]+list(combinations(basis,2))
    def weight(a,x):
        r = [0]*m
        for b in a:
            for y in x:
                ib,u = divmod(b,m)
                iy,v = divmod(y,m)
                if ib != iy:
                    continue
                if not u or not v:
                    r[u+v]+=1
                elif u==v:
                    r[0]-=1
                else:
                    r[6-u-v] += 1 if (v-u)%3==1 else -1
        return sum(z*z for z in r)+(r[1]**2 if anisotropy else 0)
    return rank([[weight(a,x) for x in probes] for a in probes])


def parity(indices):
    if len(set(indices))!=len(indices):
        return 0
    return (-1)**sum(u>v for u,v in combinations(indices,2))


def geometry():
    # Rows use the internal output index and the missing form index.
    # Columns are b^J_mu. The second alternating symbol orients each
    # 3-form by wedging on the left with the missing coordinate.
    pairs=list(combinations(I,2))
    curv=dict(zip(pairs,[2,-1,-1,-1,-1,2]))
    def entry(i,h,j,x):
        return sum(2*c*parity([i,j,k,l])*parity([h,x,k,l])
                   for (k,l),c in curv.items())
    L=[[entry(i,h,j,x) for j,x in product(I,repeat=2)] for i,h in product(I,repeat=2)]
    pivots,reduced=eliminate(L)
    assert len(pivots)==15
    assert all(sum(row[5*j] for j in I)==0 for row in L)
    assert any(sum(row[5*j] for j in (2,3))!=0 for row in L)
    # Use complementary pairs to recover the diagonal block directly.
    block=[[L[5*i][5*j]//2 for j in I] for i in I]
    for vec,lam in zip(zip(*[[1,*h] for h in H]),(0,4,-2,-2)):
        assert [sum(x*y for x,y in zip(row,vec)) for row in block]==[lam*x for x in vec]
    print("Schwarzschild-type operator rank 15, identity kernel, diagonal spectrum 0,4,-2,-2.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions by running without -O.")
    channels()
    for m,a,expected in [(1,False,[1,3,10]),(2,False,[1,4,16]),
                         (4,False,[1,6,28]),(2,True,[3,10,36])]:
        dims=[response_rank(n,m,a) for n in (1,2,4)]
        assert dims==expected
        print("Scalar coordinates",m,"anisotropic" if a else "isotropic","ranks",dims)
    geometry()

