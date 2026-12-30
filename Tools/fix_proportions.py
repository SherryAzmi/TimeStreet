"""Fixes the squashed back / bent knees: Mixamo characters keep their own bone lengths."""
import unreal
sk = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father_Skeleton')
unreal.TSAnimTools.keep_body_proportions(sk)
print('saved', unreal.EditorAssetLibrary.save_loaded_asset(sk, False))
