# only the words being spoken stay on screen; other words leave, and new ones wait for the voice to be free
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent / 'Source' / 'Shahrat'
def rep(f, old, new):
    p = R / f; s = p.read_text(encoding='utf8'); assert s.count(old) == 1, (f, old); p.write_text(s.replace(old, new), encoding='utf8')
p = R / 'TSWidgets.cpp'; s = p.read_text(encoding='utf8')
a = s.index('\t\t// the words on screen stay until'); b = s.index('\tif (!StepFade(F, Want, DT, In, Out)) return false;')
s = s[:a] + '''		// the words on screen stay until they have been said
		if (VoiceBusy() && !F.Shown.IsEmpty() && F.Shown == VoiceOwner) Want = F.Shown;
		// new words wait until the voice is free to say them (and after a crash, a moment more)
		else if (!Want.IsEmpty() && (VoiceBusy() || FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil)) Want.Empty();
	}
''' + s[b:]
p.write_text(s, encoding='utf8')
rep('TSWidgets.cpp', 'VoiceQueue.Add({ S, L });', '{ VoiceQueue.Add({ S, L }); VoiceOwner = Text; }')
rep('TSWidgets.h', '\tFString VoiceText;\n', '\tFString VoiceText, VoiceOwner;\n')
