import os
import time
import json
import sys
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VFS_FILE = os.path.join(BASE_DIR, "vfs.json")
USERS_FILE = os.path.join(BASE_DIR, "users.json")


def clean_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def draw_progress(percent, width=30):
    percent = max(0, min(100, percent))
    filled = int(width * percent / 100)
    bar = "#" * filled + "-" * (width - filled)
    sys.stdout.write(f"\r[{bar}] {percent:3d}%")
    sys.stdout.flush()


def run_progress():
    for i in range(101):
        draw_progress(i)
        time.sleep(0.02)
    print()


def load_fs():
    if os.path.exists(VFS_FILE):
        try:
            with open(VFS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            print("vfs.json 损坏，使用默认文件系统")

    return {
        "home": {
            "bbsj": {
                "readme.txt": "欢迎来到 shb os"
            }
        }
    }


def save_fs():
    with open(VFS_FILE, "w", encoding="utf-8") as f:
        json.dump(fs, f, ensure_ascii=False, indent=4)


def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and data:
                    return data
        except Exception:
            print("users.json 损坏，使用默认 root 用户")

    default_users = {
        "root": {"password": "", "role": "root"}
    }
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(default_users, f, ensure_ascii=False, indent=4)
    return default_users


def save_users():
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)


def get_current():
    node = fs
    for name in cwd:
        node = node[name]
    return node


def get_prompt():
    path = "/" + "/".join(cwd)
    return f"{current_user}@shbos:{path}> "


def login():
    global current_user

    print("\n=== shb os 登录 ===")

    while True:
        name = input("用户名: ").strip()

        if not name:
            continue

        if name not in users:
            print("用户不存在")
            continue

        pwd = users[name].get("password", "")

        if pwd:
            entered = input("密码: ").strip()
            if entered != pwd:
                print("密码错误")
                continue

        current_user = name
        print(f"登录成功：{name}")
        return


users = load_users()
current_user = "root"
power_off = False

print("[ OK ] Loading kernel...")
run_progress()

print("[ OK ] Mounting virtual filesystem...")
run_progress()

print("[ OK ] Starting shell...")
run_progress()

fs = load_fs()

if "home" not in fs:
    fs["home"] = {}
if "bbsj" not in fs["home"]:
    fs["home"]["bbsj"] = {}
save_fs()

cwd = ["home", "bbsj"]

clean_screen()

logo = [
    r"  ____  _   _ ____     ___  ____  ",
    r" / ___|| | | | __ )   / _ \/ ___| ",
    r" \___ \| |_| |  _ \  | | | \___ \ ",
    r"  ___) |  _  | |_) | | |_| |___) |",
    r" |____/|_| |_|____/   \___/|____/ ",
]

for line in logo:
    print(line)

print("欢迎使用 SHB OS！")
print("输入 help 查看命令\n")

user_help = [
    "所有命令:",
    "sysinfo:系统属性",
    "echo …:打印",
    "shutdown:关机",
    "clear:清屏",
    "help:帮助",
    "pwd:所在目录",
    "ls:目录内文件",
    "mkdir 文件夹名:创建文件夹",
    "cd 文件夹名:打开文件夹",
    "write 文件名 内容:在当前目录创建文件并写入内容",
    "cat 文件名:打开文件",
    "rm 文件夹/文件:删除文件夹/文件",
    "calc:计算器",
    "guess:猜数字游戏（内置游戏）",
    "whoami:查看当前用户",
    "users:列出所有用户",
    "passwd 新密码:修改当前用户密码",
    "useradd 用户名 [密码]:创建用户",
    "usermod 旧名 新名:重命名用户",
    "su 用户名:切换用户",
    "logout:注销当前用户",
]

if users.get("root", {}).get("password", "") != "":
    current_user = ""
while not power_off:
    if not current_user:
        login()

    running = True

    while running:
        try:
            user_input = input(get_prompt()).strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[!] 检测到中断，关机。")
            power_off = True
            break

        if not user_input:
            continue

        part = user_input.split(maxsplit=1)
        cmd = part[0]

        if cmd == "sysinfo":
            print("系统名：shb os")
            print(f"本机操作系统: {os.name}")
            print(f"当前用户: {current_user}")

        elif cmd == "echo":
            print(part[1] if len(part) > 1 else "")

        elif cmd == "shutdown":
            print("[ OK ] 正在关机")
            run_progress()
            power_off = True
            running = False
            break

        elif cmd == "clear":
            clean_screen()

        elif cmd == "help":
            for hlp in user_help:
                print(hlp)

        elif cmd == "pwd":
            print("/" + "/".join(cwd))

        elif cmd == "ls":
            cur = get_current()
            if not cur:
                print("（空目录）")
            else:
                for name, value in cur.items():
                    if isinstance(value, dict):
                        print(name + "/")
                    else:
                        print(name)

        elif cmd == "mkdir":
            if len(part) < 2:
                print("用法：mkdir 目录名")
                continue

            name = part[1].strip()
            cur = get_current()
            if name in cur:
                print("错误：文件或目录已存在")
            else:
                cur[name] = {}
                save_fs()
                print("恭喜，文件创建完成")

        elif cmd == "cd":
            if len(part) < 2:
                print("用法：cd 目录名 / cd .. / cd /")
                continue

            target = part[1].strip()
            temp = [] if target.startswith("/") else cwd[:]
            ok = True

            for seg in target.split("/"):
                if seg == "" or seg == ".":
                    continue
                if seg == "..":
                    if temp:
                        temp.pop()
                    continue

                node = fs
                for name in temp:
                    node = node[name]

                if seg in node and isinstance(node[seg], dict):
                    temp.append(seg)
                else:
                    print("错误：目录不存在或不是文件夹")
                    ok = False
                    break

            if ok:
                cwd = temp

        elif cmd == "write":
            sub = user_input.split(maxsplit=2)
            if len(sub) < 3:
                print("用法：write 文件名 内容")
                continue

            name = sub[1].strip()
            content = sub[2]

            cur = get_current()
            if name in cur and isinstance(cur[name], dict):
                print("错误：文件夹不能覆盖成文件")
                continue

            if name in cur and not isinstance(cur[name], dict):
                print(f"注意：正在覆盖已有文件 {name}")

                        cur[name] = content
            save_fs()
            print("写入成功")

        elif cmd == "cat":
            if len(part) < 2:
                print("用法：cat 文件名")
                continue

            name = part[1].strip()
            cur = get_current()

            if name in cur and isinstance(cur[name], str):
                print(cur[name])
            else:
                print("错误：文件不存在")

        elif cmd == "rm":
            if len(part) < 2:
                print("用法：rm 文件名/空目录名")
                continue

            name = part[1].strip()
            cur = get_current()

            if name in ("", "/", ".", ".."):
                print("错误：禁止删除根目录或特殊路径")
                continue

            if cwd and name == cwd[-1]:
                print("错误：不能删除当前所在目录")
                continue

            if name not in cur:
                print("错误：文件或目录不存在")
                continue

            if isinstance(cur[name], dict):
                if cur[name]:
                    print("错误：目录不为空，不能直接删")
                    continue

                del cur[name]
                save_fs()
                print("目录已删除")
            else:
                del cur[name]
                save_fs()
                print("文件已删除")

        elif cmd == "calc":
            print("进入计算器，支持 + - * / 和括号，输入 q 退出")
            while True:
                expr = input("calc> ").strip()
                if expr == "q":
                    break
                if not expr:
                    continue
                try:
                    print(eval(expr))
                except Exception:
                    print("算式错误")

        elif cmd == "guess":
            print("=== 猜数字游戏 (1-100) ===")
            print("你只有 5 次机会，输入 q 退出")

            target = random.randint(1, 100)
            hp = 5

            while True:
                guess_str = input("guess> ").strip()

                if guess_str.lower() == "q":
                    print("已退出猜数字")
                    break

                if not guess_str.isdigit():
                    print("请输入数字，或输入 q 退出")
                    continue

                guess = int(guess_str)

                if guess > target:
                    hp -= 1
                    print(f"大了！剩余生命：{hp}")
                elif guess < target:
                    hp -= 1
                    print(f"小了！剩余生命：{hp}")
                else:
                    print(f"恭喜猜对了！答案是 {target}")
                    break

                if hp <= 0:
                    print(f"血量归零，你输了！答案是 {target}")
                    break

            print("退出")

        elif cmd == "whoami":
            print(current_user)

        elif cmd == "users":
            for name, info in users.items():
                print(f"{name}  ({info.get('role', 'user')})")

        elif cmd == "passwd":
            if len(part) < 2:
                print("用法：passwd 新密码")
                continue
            users[current_user]["password"] = part[1].strip()
            save_users()
            print("密码已修改")

        elif cmd == "useradd":
            if users[current_user].get("role") != "root":
                print("权限不足，只有 root 能创建用户")
                continue

            sub = user_input.split(maxsplit=2)
            if len(sub) < 2:
                print("用法：useradd 用户名 [密码]")
                continue

            name = sub[1].strip()
            pwd = sub[2].strip() if len(sub) > 2 else ""

            if name in users:
                print("用户已存在")
                continue

            users[name] = {"password": pwd, "role": "user"}
            save_users()
            print(f"用户 {name} 创建成功")

        
        elif cmd == "usermod":
            if users[current_user].get("role") != "root":
                print("权限不足，只有 root 能重命名用户")
                continue

            sub = user_input.split(maxsplit=2)
            if len(sub) < 3:
                print("用法：usermod 旧用户名 新用户名")
                continue

            old_name = sub[1].strip()
            new_name = sub[2].strip()

            if old_name not in users:
                print("旧用户不存在")
                continue
            if new_name in users:
                print("新用户名已存在")
                continue

            users[new_name] = users.pop(old_name)
            if current_user == old_name:
                current_user = new_name
            save_users()
            print(f"{old_name} 已重命名为 {new_name}")

        elif cmd == "su":
            if len(part) < 2:
                print("用法：su 用户名")
                continue

            target = part[1].strip()
            if target not in users:
                print("用户不存在")
                continue

            pwd = users[target].get("password", "")
            if pwd:
                entered = input("密码: ").strip()
                if entered != pwd:
                    print("密码错误")
                    continue

            current_user = target
            print(f"已切换到 {target}")

        elif cmd == "logout":
            print(f"{current_user} 已注销")
            current_user = ""
            running = False
            break

        else:
            print("未找到命令")
