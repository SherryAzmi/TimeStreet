"""Step 1: import everything in ImportFiles/Mixamo into the project, then swap the people in the level.
Safe to run again after adding more files."""
exec(open(r'C:\ohq\unreal\Shahrat\Tools\mixamo_lib.py', encoding='utf8').read())

files = sorted(f for f in os.listdir(SRC) if f.lower().endswith('.fbx')) if os.path.isdir(SRC) else []
chars = [f[:-4] for f in files if not f.startswith('Anim_')]
anim_files = {f[5:-4]: f for f in files if f.startswith('Anim_')}
print('character files:', chars)
print('animation files:', sorted(anim_files))
if not chars:
    raise SystemExit('No character files found in ' + SRC)

# ---- the first character creates the shared skeleton, every other Mixamo character reuses it
skeleton = None
for c0 in ('Father', 'Passerby') + tuple(chars):
    m0 = load(DST + '/' + c0 + '/' + c0)
    if m0: skeleton = m0.get_editor_property('skeleton'); break
if skeleton is None:
    first = 'Father' if 'Father' in chars else chars[0]
    import_fbx(SRC + '/' + first + '.fbx', DST + '/' + first, first, fbx_options())
    mesh = load(DST + '/' + first + '/' + first)
    skeleton = mesh.get_editor_property('skeleton')
    print('skeleton from', first, '->', skeleton.get_path_name())
for c in chars:
    if load(DST + '/' + c + '/' + c) is None:
        import_fbx(SRC + '/' + c + '.fbx', DST + '/' + c, c, fbx_options(skeleton=skeleton))
        print('imported character', c)

# ---- animations (download them once; they fit every Mixamo character)
anims = {}
for name, f in anim_files.items():
    p = DST + '/Anims/AS_' + name
    if load(p) is None:
        import_fbx(SRC + '/' + f, DST + '/Anims', 'AS_' + name, fbx_options(skeleton=skeleton, animation=True))
    a = load(p)
    if a: anims[name] = a
print('animations ready:', sorted(anims))

# ---- swap the people in the level
actors = level_actors()
spare = [c for c in chars if c.startswith('Crowd')]
done = []
for i, role in enumerate(ROLES):
    actor = actors.get(role)
    if not actor: continue
    stem = role if role in chars else (spare.pop(0) if spare else None)
    if stem is None: continue
    mesh = load(DST + '/' + stem + '/' + stem)
    if mesh is None: continue
    use = dict(anims)
    if role.startswith('Waiting') and 'Idle2' in anims and i % 2:      # waiting people alternate between two idles
        use['Idle'] = anims['Idle2']
    # (the Talk animation looked too theatrical for the mother, so she keeps the calm idle)
    assign(actor, mesh, use)
    done.append('%s <- %s' % (role, stem))
print('swapped in:', done)
missing = [r for r in ('Idle', 'Walk', 'Run', 'Fall') if r not in anims]
if missing: print('WARNING: missing animations', missing)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print('level saved')
