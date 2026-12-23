from pathlib import Path
s=Path('archivecheck/extra.cpp').read_text()
s=s.replace('G,B[8]','G,B[24]')
Path('adapted.hpp').write_text(s[:s.index('int main()')])
