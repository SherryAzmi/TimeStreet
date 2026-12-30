import unreal
D='/Game/TimeGame/Audio'; E=unreal.EditorAssetLibrary; l=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
amb=unreal.load_asset(D+'/SC_Ambient'); mus=unreal.load_asset(D+'/SC_Music')
def mixa(n,adj,fin,dur,fout):
    m=unreal.load_asset(D+'/'+n) if E.does_asset_exist(D+'/'+n) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(n,D,unreal.SoundMix,unreal.SoundMixFactory()); L=[]
    for c,v in adj:
        a=unreal.SoundClassAdjuster(); a.set_editor_property('sound_class_object',c); a.set_editor_property('volume_adjuster',v); L.append(a)
    m.set_editor_property('sound_class_effects',L); m.set_editor_property('fade_in_time',fin); m.set_editor_property('duration',dur); m.set_editor_property('fade_out_time',fout); E.save_loaded_asset(m)
mixa('SM_Shock',[(amb,.28)],.35,3.0,4.); mixa('SM_Duck',[(mus,.7),(amb,.85)],.7,-1.,2.8); mixa('SM_Out',[(amb,.001),(mus,.001)],.85,1.4,2.)
n=0
B=unreal.SoundWaveLoadingBehavior
for q in list(E.list_assets(D+'/Sounds'))+list(E.list_assets(D+'/Voice')):
    w=unreal.load_asset(q); s=w.get_name(); big=s.startswith('SW_Music') or s.startswith('SW_Amb')
    w.set_editor_property('loading_behavior',B.PRIME_ON_LOAD if big else B.RETAIN_ON_LOAD); w.set_editor_property('priority',20. if s.startswith(('V_','SW_Music')) else 10. if s.startswith(('SW_Amb','SW_Impact')) else 1.); E.save_loaded_asset(w); n+=1
print('ok',n)
