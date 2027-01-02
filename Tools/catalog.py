"""Every kind of fitting in one table: name -> (builder, mass, volume, footprint, collides). A new module only has to be listed here; run as a script it prints the modules for all.sh."""
MODULES = ('props', 'exterior', 'details', 'details2', 'details3', 'details4', 'details5', 'details6', 'seating', 'cabinet', 'smalls', 'fittings', 'workplaces', 'wares', 'stores', 'deckgear', 'topside', 'cargo', 'boilers', 'parlour', 'rigging', 'upperworks', 'household', 'garments', 'apparatus', 'belongings', 'recreation', 'plant', 'oddments', 'servery', 'heavy', 'spares', 'machines', 'covers', 'scuttles', 'halls', 'gangway', 'foyer', 'passages', 'service', 'topgear', 'pipework')
if __name__ == '__main__': print(*MODULES)
else:
    LIB = {}
    for k in MODULES:
        L = __import__(k).LIB; twice = LIB.keys() & L.keys(); assert not twice, f'{k}: defined twice {twice}'
        LIB.update(L)
