from pathlib import Path as P
s=P('input/v5graph.cpp').read_text()
s=s[s.index('struct Node'):s.index('double radical')]
s=s.replace('return (mode==1||mode==3)?','return mode==4?0.:(mode==1||mode==3)?')
s=s[:s.index('#ifdef CHECK')]+'saved=path;\n   '+s[s.index('P last{1,0}'): ]
assert 'saved=path;' in s and 'mode==4?' in s
P('grid.hpp').write_text(s)
