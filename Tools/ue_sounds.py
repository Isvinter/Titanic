"""Editor script: imports Assets/snd/*.wav to /Game/Snd; *_lp become loops."""
import pathlib, unreal as X
R = pathlib.Path(X.Paths.convert_relative_path_to_full(X.Paths.project_dir())).parent; T = []
for f in sorted((R/'Assets/snd').glob('*.wav')):
    t = X.AssetImportTask(); t.filename = str(f); t.destination_path = '/Game/Snd'; t.automated = True; t.replace_existing = True; t.save = False; T.append(t)
X.AssetToolsHelpers.get_asset_tools().import_asset_tasks(T); n = 0
for f in sorted((R/'Assets/snd').glob('*.wav')):
    a = X.load_asset(f'/Game/Snd/{f.stem}')
    if a: a.set_editor_property('looping', f.stem.endswith('_lp')); X.EditorAssetLibrary.save_loaded_asset(a, False); n += 1
X.log(f'SOUNDS DONE {n}')
