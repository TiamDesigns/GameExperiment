from assets_nature import ALL as A
try: from assets_town import ALL as B
except ModuleNotFoundError: B = {}
ALL = {**A, **B}
from assets_faith import NEW, DECO, wrap
from assets_wild import ALL as WILD
for _n, _f in DECO.items(): ALL[_n] = (wrap(ALL[_n][0], _f), ALL[_n][1])
ALL.update(NEW); ALL.update(WILD)

# Bright glow means "you can use this". Decoration gets a dim version, so it stays in the background.
def _dim(fn):
    def f():
        r = fn(); k = r[0] if isinstance(r, tuple) else r; k.paint = [{'glowteal': 'glowdim', 'glowviolet': 'glowdimviolet'}.get(p, p) for p in k.paint]; return r
    return f
for _n in ('Plant_Bush', 'Plant_VioletShrub', 'Plant_GlowShrooms', 'Tree_FallenBranch', 'Tree_HollowStump', 'Tree_Sapwood', 'Tree_Dead', 'Tree_GlowMushroom', 'Rock_MossyFern', 'Rock_RuneStone', 'Rock_FossilWheel', 'Rock_Crystals', 'Town_Banner', 'Town_Fountain', 'Rail_TownGate', 'Rail_WaterTower', 'Ruin_RuneBlock', 'Ruin_GuardianHead', 'Ruin_CrystalPillar', 'Ruin_SunkenEngine'): ALL[_n] = (_dim(ALL[_n][0]), ALL[_n][1])
