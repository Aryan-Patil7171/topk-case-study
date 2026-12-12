"""Record the machine/software setup used for benchmarking."""
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path


def collect():
    info = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "implementation": platform.python_implementation(),
        "os": platform.platform(),
        "machine": platform.machine(),
        "logical_cpus": os.cpu_count(),
    }
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                info["cpu_model"] = line.split(":", 1)[1].strip()
                break
    except OSError:
        info["cpu_model"] = platform.processor() or "unknown"
    try:
        import psutil
        info["ram_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
    except ImportError:
        pass
    for mod in ("matplotlib", "pandas", "hypothesis", "pytest"):
        try:
            info[mod] = __import__(mod).__version__
        except ImportError:
            pass
    return info


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "results" / "environment.json"
    out.write_text(json.dumps(collect(), indent=2))
    print(out.read_text())
