import sys, time, os
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.6\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re
src = sys.argv[1]
out = os.path.splitext(src)[0] + ".out.txt"
r = re.RemoteExecution(); r.start()
t = time.time(); node = None
while time.time() - t < 15 and not node:
    time.sleep(0.5)
    if r.remote_nodes: node = r.remote_nodes[0]
if not node:
    open(out, "w").write("NO NODE"); r.stop(); sys.exit(1)
r.open_command_connection(node)
code = open(src, encoding="utf8").read()
res = r.run_command(code, unattended=True, exec_mode=re.MODE_EXEC_FILE)
txt = "\n".join(o.get("output", "") for o in res.get("output", [])) + ("\nRESULT:" + str(res.get("result")) if not res.get("success") else "")
open(out, "w", encoding="utf8").write(txt)
print(txt[:3000])
r.close_command_connection(); r.stop()
