#!/usr/bin/env python3
import os, subprocess, datetime

LOG_FILE = "logs/system.log"

def log(msg, lvl="INFO"):
    entry = f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [{lvl}] {msg}"
    print(entry)
    with open(LOG_FILE, "a") as f: f.write(entry + "\n")

def run(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except: return 1, "", "Erro"

def check_disk():
    c, o, _ = run("df -h / | awk 'NR==2 {print $5}'")
    if c == 0:
        u = int(o.replace('%',''))
        if u > 90:
            log(f"Disco em {u}%. Limpando...", "WARN")
            run("sudo apt-get clean && sudo apt-get autoremove -y")
            log("Limpeza concluída.", "ACT")
        else: log(f"Disco: {u}% OK")

def check_pkgs():
    c, _, _ = run("sudo dpkg --configure -a")
    if c != 0:
        log("Corrigindo pacotes...", "ACT")
        run("sudo apt-get install -f -y")
    else: log("Pacotes OK")

def check_sec():
    c, o, _ = run("apt list --upgradable 2>/dev/null | grep -c security")
    if c == 0 and int(o) > 0: log(f"{o} atualizações de seg. pendentes.", "ALERT")
    else: log("Segurança atualizada")

def main():
    log("=== Início ===")
    check_disk(); check_pkgs(); check_sec()
    log("=== Fim ===")

if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    main()
