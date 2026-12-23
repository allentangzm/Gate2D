from pathlib import Path as P
gen=P('input/generator.py').read_text().replace('20270121','20270127').replace('range(20)','range(40)').replace("scenes.txt","input/new.txt")
exec(gen)
assert len(set(P('input/new.txt').read_text().splitlines()))==720
for j in ['scenes','historical']:
 assert not set(P(f'input/{j}.txt').read_text().splitlines()).intersection(P('input/new.txt').read_text().splitlines())
src=P('input/oracle.cpp').read_text().replace('for(int n=hist?1024:80;n<=1280;n*=4)for(int b=0;b<(hist?1:5);b++)','for(int n:{160,320,1280})for(int b=0;b<1;b++)')
assert 'n:{160,320,1280}' in src
P('full_scan.cpp').write_text(src)
