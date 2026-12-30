import unreal
X=unreal.AnimPoseExtensions; O=unreal.AnimPoseEvaluationOptions(); W=unreal.AnimPoseSpaces.WORLD
M='/Game/TimeGame/Characters/Mixamo/Anims/AS_'
def go(p,l,r):
    a=unreal.load_asset(p); L=a.get_play_length(); n=40; H={l:[],r:[]}
    for i in range(n):
        q=X.get_anim_pose_at_time(a,L*i/n,O)
        for b in(l,r): H[b].append(X.get_bone_pose(q,b,W).translation)
    out=[]
    for b in(l,r):
        z=[v.z for v in H[b]]; lo=min(z); hi=max(z); t=lo+.18*(hi-lo)
        c=[i/n for i in range(n) if z[i]<=t<z[i-1]]; out.append((['%.2f'%x for x in c],'z %.0f-%.0f'%(lo,hi)))
    print(p.split('/')[-1],round(L,2),out)
for n in('Walk','Run','RunReach','PhoneWalkTalk'): go(M+n,'LeftToeBase','RightToeBase')
for n in('Walk','Run'): go('/Game/TimeGame/Characters/Kid/AS_Kid_'+n,'ball_l','ball_r')
v=[p for p in unreal.EditorAssetLibrary.list_assets('/Game/TimeGame/Audio/Voice')][:2]
for p in v: s=unreal.load_asset(p); print(p.split('.')[-1],s.get_editor_property('sound_class_object'),s.get_editor_property('volume'))
for n in('SC_Master','SC_Music','SC_Effects'):
    c=unreal.load_asset('/Game/TimeGame/Audio/'+n); print(n,[x.get_name() for x in c.get_editor_property('child_classes') if x])
