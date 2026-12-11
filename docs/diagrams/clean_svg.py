"""Make the exported SVG leak-check clean: drop the embedded base64 font, add fallbacks, round numbers."""
import re, sys
p = sys.argv[1]; s = open(p).read()
s = re.sub(r'@font-face\s*\{[^}]*\}', '', s)
s = s.replace('font-family="Nunito,', 'font-family="Nunito, Helvetica, Arial, sans-serif,')
s = re.sub(r'-?\d+\.\d{3,}', lambda m: ('%.2f' % float(m.group())).rstrip('0').rstrip('.'), s)
open(p, 'w').write(s)
