"""Quick look at the top-view pose, from straight above and from the front corner."""
import sys
sys.path.insert(0, 'build')
from look import *
from pose import ABOVE, apply, solve
from PIL import Image
scene(apply(build(), *solve(**ABOVE))); workbench()
c = cam('t', 0, 89.99, (0, 0, 0), 4.0); shot('/tmp/pt.png'); cam('p', 35, 25, (0, 0, .9), 4.8); shot('/tmp/pp.png')
W = Image.new('RGB', (1400, 700)); W.paste(Image.open('/tmp/pt.png').convert('RGB'), (0, 0)); W.paste(Image.open('/tmp/pp.png').convert('RGB'), (700, 0)); W.save(sys.argv[1])
