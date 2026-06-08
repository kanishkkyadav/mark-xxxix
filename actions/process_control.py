import psutil
import subprocess
import time


APP_ALIASES = {
    "chrome": ["chrome", "google chrome"],
    "brave": ["brave", "brave browser"],
    "edge": ["edge", "microsoft edge"],
    "firefox": ["firefox"],
    "opera": ["opera"],
    "discord": ["discord"],
    "spotify": ["spotify"],
    "notepad": ["notepad"],
    "calculator": ["calculator", "calc"],
    "settings": ["settings"],
    "explorer": ["explorer", "file explorer"],
    "vscode": ["vscode", "visual studio code", "code"],
    "steam": ["steam"],
    "telegram": ["telegram"],
    "whatsapp": ["whatsapp"],
}


WINDOWS_PATHS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "brave": r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "discord": "Discord.exe",
    "spotify": "Spotify.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "settings": "ms-settings:",
    "explorer": "explorer.exe",
    "steam": "steam.exe",
    "telegram": "Telegram.exe",
    "whatsapp": "WhatsApp.exe",
    "vscode": "code.cmd",
}


def _normalize(name: str) -> str:
    name = name.lower().strip()

    for canonical, aliases in APP_ALIASES.items():
        if name == canonical:
            return canonical

        if name in aliases:
            return canonical

    return name


def is_running(app_name: str) -> bool:
    app_name = _normalize(app_name)

    for proc in psutil.process_iter(["name"]):
        try:
            proc_name = (proc.info["name"] or "").lower()

            if app_name in proc_name:
                return True

        except Exception:
            pass

    return False


def open_app(app_name: str):
    app_name = _normalize(app_name)

    if is_running(app_name):
        return f"{app_name} is already running."

    try:
        path = WINDOWS_PATHS.get(app_name)

        if not path:
            return f"Unknown application: {app_name}"

        subprocess.Popen(path, shell=True)

        return f"Opened {app_name}"

    except Exception as e:
        return f"Failed to open {app_name}: {e}"


def close_app(app_name: str):
    app_name = _normalize(app_name)

    terminated = []
    force_killed = []

    for proc in psutil.process_iter(["pid", "name"]):
        try:
            proc_name = (proc.info["name"] or "").lower()

            if app_name in proc_name:

                try:
                    proc.terminate()

                    try:
                        proc.wait(timeout=3)
                        terminated.append(proc.pid)

                    except psutil.TimeoutExpired:
                        proc.kill()
                        force_killed.append(proc.pid)

                except Exception:
                    pass

        except Exception:
            pass

    total = len(terminated) + len(force_killed)

    if total == 0:
        return f"No running process found for {app_name}"

    return (
        f"Closed {total} process(es) for {app_name}. "
        f"Terminated: {len(terminated)}, "
        f"Force killed: {len(force_killed)}"
    )


def restart_app(app_name: str):
    close_app(app_name)
    time.sleep(1)
    return open_app(app_name)


def list_running_apps(limit: int = 100):
    apps = set()

    for proc in psutil.process_iter(["name"]):
        try:
            name = proc.info["name"]

            if name:
                apps.add(name)

        except Exception:
            pass

    return sorted(apps)[:limit]


def get_process_info(app_name: str):
    app_name = _normalize(app_name)

    result = []

    for proc in psutil.process_iter(
        ["pid", "name", "memory_info", "cpu_percent"]
    ):
        try:
            name = (proc.info["name"] or "").lower()

            if app_name in name:
                result.append({
                    "pid": proc.pid,
                    "name": proc.info["name"],
                    "memory_mb": round(
                        proc.info["memory_info"].rss / 1024 / 1024,
                        2
                    ),
                    "cpu": proc.cpu_percent()
                })

        except Exception:
            pass

    return result


if __name__ == "__main__":
    print(open_app("chrome"))
    time.sleep(5)
    print(close_app("chrome"))