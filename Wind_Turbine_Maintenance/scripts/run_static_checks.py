"""Static checks of model/Wind_Turbine_Maintenance.alp (NOT an AnyLogic build).

1. XML parses; Ids unique; every internal reference resolves.
2. Every Java snippet in the model is compiled with javac against stub classes that imitate
   the AnyLogic API (tools/check_alp.py). Needs Python 3.8+, lxml and a JDK (javac) on PATH.

Writes build/static_check_report.txt and build/surrogate_java/Surrogate.java.
"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'check_alp.py'), str(ROOT / 'model' / 'Wind_Turbine_Maintenance.alp'),
                    '--keep-java', str(ROOT / 'build' / 'surrogate_java')], capture_output=True, text=True)
report = r.stdout + ''.join(l + '\n' for l in r.stderr.splitlines() if not l.startswith('Picked up'))
(ROOT / 'build').mkdir(exist_ok=True)
(ROOT / 'build' / 'static_check_report.txt').write_text(report, encoding='utf-8')
print(report)
sys.exit(r.returncode)
