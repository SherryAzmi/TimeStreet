"""A soft, clean car hum (no random noise, whole cycles so the loop never clicks) in place of the rough buzz."""
import math, shutil, os, struct, wave
A = r'C:\ohq\unreal\Shahrat\ImportFiles\Audio'
os.makedirs(r'C:\ohq\unreal\Shahrat\Backup\audio', exist_ok=True)
old = r'C:\ohq\unreal\Shahrat\Backup\audio\SW_CarEngine_old.wav'
if not os.path.exists(old): shutil.copy(A + r'\SW_CarEngine.wav', old)
SR, SEC = 22050, 2.0
d = []
for i in range(int(SR * SEC)):
    t = i / SR
    v = math.sin(2 * math.pi * 55 * t) + 0.45 * math.sin(2 * math.pi * 110 * t + 1) + 0.15 * math.sin(2 * math.pi * 165 * t + 2)
    d.append(v * (0.94 + 0.06 * math.sin(2 * math.pi * 6 * t)))
g = 0.35 / max(abs(x) for x in d)
with wave.open(A + r'\SW_CarEngine.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(x * g * 32767)) for x in d))
print('written')
