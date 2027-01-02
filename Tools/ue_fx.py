"""Editor script: only sea, sky and room water of ue_materials_fx.py, for quick trials. Run through Tools/ue.sh py Tools/ue_fx.py"""
import pathlib
_p = pathlib.Path(__file__).resolve().parent/'ue_materials.py'; _s = _p.read_text(); _i = _s.index('def inst('); exec(_s[:_s.index('# ---- base surface')]+_s[_i:_s.index('# name: set,')]+(_p.parent/'ue_materials_fx.py').read_text()); print('MATERIALS DONE')
