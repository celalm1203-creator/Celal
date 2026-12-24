import os,json,pathlib
SKILL=pathlib.Path(__file__).resolve().parent.parent
HOME=pathlib.Path(os.environ.get('ZR_HOME',pathlib.Path.home()/'.zeitrelikt'))
PRJ=pathlib.Path(os.environ.get('ZR_PROJECT',os.getcwd())).resolve()
CACHE=PRJ/'cache'
for d in('ph','words','maps','stills','chunks'): (CACHE/d).mkdir(parents=True,exist_ok=True)
CFG=json.loads((PRJ/'project.json').read_text()) if (PRJ/'project.json').exists() else {}
TITLE=CFG.get('title','');SUB=CFG.get('subtitle','');LANG=CFG.get('lang','de');UI=CFG.get('ui','tr');PARTS=CFG.get('parts',[])
def media(k,ext=('mp4','mov','webm','jpg','jpeg','png','webp')):
    for e in ext:
        for f in(PRJ/'media'/f'{k}.{e}',PRJ/'media'/f'{k}.{e.upper()}'):
            if f.exists(): return str(f)
    return None
