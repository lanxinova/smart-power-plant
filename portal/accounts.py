"""Local accounts for the isolated demonstration. Passwords never enter command lines."""
from hashlib import scrypt
from secrets import token_hex, compare_digest
from getpass import getpass
import json
import re
from pathlib import Path

from .catalog import MODULES


def derive(password, salt):
    return scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32).hex()


def account(name, password, modules, role="viewer"):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", name) or not 12 <= len(password) <= 128:
        raise ValueError("账号限英文、数字、下划线和短横线，密码长度 12 到 128")
    if not modules or set(modules) - MODULES.keys() or role not in {"viewer", "operator"}:
        raise ValueError("invalid scope")
    salt = token_hex(16)
    return {"salt": salt, "hash": derive(password, salt), "modules": list(modules), "role": role}


def verify(users, name, password):
    user = users.get(name)
    sample = user or next(iter(users.values()))
    ok = compare_digest(derive(password, sample["salt"]), sample["hash"])
    return bool(user and ok)


if __name__ == "__main__":
    file = Path("portal.local.json")
    name = input("门户账号 > ")
    password = getpass("门户密码（至少 12 位）> ")
    if password != getpass("确认密码 > "):
        raise SystemExit("两次输入不一致")
    data = {"users": {name: account(name, password, MODULES, "operator")}, "services": {}}
    with file.open("x", encoding="utf8") as handle:
        json.dump(data, handle, indent=2)
    print("已创建 portal.local.json，请按 README 配置业务服务。")
