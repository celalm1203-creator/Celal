from relief import *;import pickle
MP=dict(ruhr=Map(7.2,51.52,2.05),east=Map(13.6,51.6,21.),west=Map(5.2,50.6,9.6),euro=Map(17,50.4,50.),moehne=Map(7.985,51.475,.42),south=Map(20.5,45.2,46.),asia=Map(64,28,165.))
EX=dict(ruhr=26,east=14,west=16,euro=9,moehne=5.5,south=9,asia=5)
if __name__=='__main__':
    for k in sys.argv[1:]: render(MP[k],EX[k],((0,4 if k in('ruhr','west') else 3),),f'm_{k}.png');print(k,flush=True)
