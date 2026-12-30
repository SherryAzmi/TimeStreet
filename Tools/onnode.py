import sys, time
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.6\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
prefix, path = sys.argv[1], sys.argv[2]
code = open(path, encoding='utf8').read()
r = rex.RemoteExecution(); r.start()
t = time.time()
while time.time() - t < 10 and not any(n['node_id'].startswith(prefix) for n in r.remote_nodes): time.sleep(0.5)
for n in r.remote_nodes:
    if n['node_id'].startswith(prefix):
        r.open_command_connection(n)
        res = r.run_command(code, unattended=True, exec_mode=rex.MODE_EXEC_FILE)
        print("\n".join(o.get('output', '') for o in res.get('output', [])))
        if not res.get('success'): print('ERR', str(res.get('result'))[:400])
        try: r.close_command_connection()
        except Exception: pass
r.stop()
