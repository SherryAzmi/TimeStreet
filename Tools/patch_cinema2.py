p='C:/ohq/unreal/Shahrat/Source/Shahrat/TSEndingDirector.cpp'
t=open(p,'rb').read().decode('utf8'); a='	// keep the last camera view behind the result screen'
assert t.count(a)==1
nl='\r\n' if '\r\n' in t else '\n'
t=t.replace(a,a+nl+'	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))'+nl+'		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.f, FLinearColor::Black);')
open(p,'wb').write(t.encode('utf8'))
