"""Generate a local-only Compose bundle. All paths in the bundle are relative to .plant/."""
import json
from pathlib import Path
import secrets
import subprocess
from getpass import getpass
import os
import argparse

from portal.accounts import account
from portal.catalog import MODULES

SOURCES = {
    "quality": ("coal-quality-monitor", "a45941cb4ab601a9a7eeefc6ee0dff4ad70931cb"),
    "transport": ("coal-transport-monitor", "edeb51d69003436a19a7f70ed21ec9f73580bfcd"),
    "efficiency": ("coal-unit-efficiency", "dee339fde5e0df6bb92d3400ac1a6089dc5094d0"),
    "yard": ("coal-yard-management", "b30829f82484a7b7aadf1dac17da59398805c7ab"),
    "emission": ("emission-monitoring", "dc267f1c1e555883979d70b3f5fe545634c4b5d4"),
    "equipment": ("equipment-inspection", "847be67104478cf79e58f12a0dfa98071346f9b5"),
    "procurement": ("fuel-procurement", "ef6ac1e2a19209a28bdf1e757d24ac649b7eb929"),
    "metering": ("gas-fuel-metering", "67bd5ace6777308eff8828d0795b8a196a8cf172"),
    "turbine": ("gas-turbine-performance", "dbda7391ad91b24a88456c41a1e4c4375cc02538"),
    "safety": ("plant-safety", "08a34543f87a86651e898c315749df59c6ee3e8e"),
}
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".plant"


def run(*args):
    subprocess.run(args, check=True)


def sources():
    for repo, sha in SOURCES.values():
        path = OUT / repo
        if not path.exists():
            run("git", "init", "-q", path)
        git = ["git", "-C", str(path)]
        if subprocess.call([*git, "cat-file", "-e", sha], stderr=subprocess.DEVNULL):
            url = "https://github.com/lanxinova/" + repo + ".git"
            run(*git, "fetch", "--depth=1", url, sha)
        run(*git, "checkout", "-q", "--detach", sha)
        if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != sha:
            raise ValueError("Unexpected revision")
        if subprocess.check_output([*git, "status", "--porcelain", "--ignored", "backend"]):
            raise ValueError(f"Unexpected changes in {path}/backend")


def secret():
    return secrets.token_hex(24)


def generate(password):
    settings = OUT / "portal.json"
    if settings.exists():
        data = json.loads(settings.read_text("utf8"))
    else:
        data = {"users": {"operator": account("operator", password, MODULES, "operator")},
                "secure": False, "services": {}}
    data["demo_flows"] = True
    stack = {"name": "plant-demo", "services": {}, "volumes": {},
             "networks": {"modules": {"internal": True}}}
    for key in MODULES:
        basic = key in {"water", "chemistry"}
        source = "../projects/" + ("chemistry-supervision" if key == "chemistry"
                                    else "water-treatment-management") if basic else "./" + SOURCES[key][0]
        service = data["services"].setdefault(key, {
            "username": "viewer" if basic else "plant_reader", "password": secret(),
            "url": f"http://{key}:8000"})
        db = "sqlite:////state/demo.db"
        env = {"MODULE": key, "DATABASE_URL": db, "CUE_DATABASE_URL": db,
               "SECRET_KEY": secret(), "CUE_SECRET_KEY": secret(), "JWT_SECRET": secret(),
               "INTEGRATION_SECRET": secret(), "DEFAULT_ADMIN_PASSWORD": secret(),
               "READER_PASSWORD": service["password"], "CUE_ENABLE_SCHEDULER": "false",
               "APP_MODE": "demo", "SCHEDULER_ENABLED": "false", "ENABLE_SCHEDULER": "false",
               "PYTHONPATH": "/srv:/srv/backend:/gateway"}
        if key in {"quality", "efficiency"}:
            env["FLOW_PASSWORD"] = service.setdefault("flow_password", secret())
        if key == "quality":
            env["QUALITY_SOURCE_INSTANCE"] = "demo-lab"
        if key == "yard":
            env["YARD_SOURCE_INSTANCE"] = "demo-yard"
        if basic:
            env["CHEM_VIEWER_PASSWORD" if key == "chemistry" else "WATER_VIEWER_PASSWORD"] = service["password"]
        stack["volumes"][key] = {}
        stack["services"][key] = {
            "image": "pp-demo:lean", "environment": env, "networks": ["modules"],
            "volumes": [source + "/backend:/srv/backend:ro", "../portal/deploy:/gateway:ro", key + ":/state"],
            "command": ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000"],
            "healthcheck": {"test": ["CMD", "python", "-c",
                                      "import socket; socket.create_connection(('127.0.0.1',8000),2).close()"],
                            "interval": "15s", "timeout": "4s", "retries": 5, "start_period": "45s"}}
    stack["volumes"]["portal_state"] = {}
    stack["services"]["portal"] = {
        "image": "pp-demo:lean", "ports": ["127.0.0.1:18860:8000"],
        "networks": ["default", "modules"],
        "healthcheck": {"test": ["CMD", "python", "-c",
                                  "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/',timeout=2)"],
                        "interval": "10s", "timeout": "4s", "retries": 6},
        "environment": {"PYTHONPATH": "/suite", "PLANT_CONFIG": "/config.json"},
        "volumes": ["portal_state:/state", "../portal:/suite/portal:ro", "./portal.json:/config.json:ro"],
        "command": ["uvicorn", "portal.app:load", "--factory", "--host", "0.0.0.0", "--port", "8000"]}
    for path, obj in [(settings, data), (OUT / "compose.json", stack)]:
        path.write_text(json.dumps(obj, indent=2), encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description="Local simulation only")
    parser.add_argument("--wsl", help="Windows: use a WSL distribution with a running Docker daemon")
    parser.add_argument("--base", default="alpine:3.22")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--down", action="store_true", help="Keep all data volumes")
    parser.add_argument("--host-build", action="store_true", help="Use host networking during build only")
    args = parser.parse_args()
    os.chdir(ROOT)
    docker = ["wsl", "-d", args.wsl, "-u", "root", "--", "docker"] if args.wsl else ["docker"]
    compose = [*docker, "compose", "-f", ".plant/compose.json"]
    if args.down:
        run(*compose, "down")
        return
    if not args.prepare_only:
        run(*docker, "version", "--format", "{{.Server.Version}}")
    OUT.mkdir(exist_ok=True, mode=0o700)
    settings = OUT / "portal.json"
    password = None
    if not settings.exists():
        password = getpass("设置 operator 密码（至少 12 位）> ")
        if password != getpass("再次输入 > "):
            raise SystemExit("两次输入不一致")
        account("operator", password, MODULES)
    sources()
    generate(password)
    if args.prepare_only:
        return
    network = ["--network", "host"] if args.host_build else []
    run(*docker, "build", *network, "--build-arg", "BASE=" + args.base, "-f",
        "portal/deploy/Dockerfile", "-t", "pp-demo:lean", "portal")
    run(*compose, "up", "-d", "--pull", "never", "--force-recreate", "--wait", "--wait-timeout", "180")
    run(*compose, "exec", "-T", "portal", "python", "-m", "portal.deploy.check")
    print("http://127.0.0.1:18860  operator")


if __name__ == "__main__":
    main()
