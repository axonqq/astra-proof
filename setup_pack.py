"""Install a local pack without changing home-directory settings."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import stat

BASE = Path(__file__).resolve().parent
RECEIPT = Path(".agents/astra-proof.json")


def files():
    for path in sorted((BASE / "skills").glob("proof-*/*")):
        if path.name == "SKILL.md":
            yield Path(".agents") / path.relative_to(BASE), path
        elif path.name == "scripts":
            for tool in sorted(path.glob("*.py")):
                yield Path(".agents") / tool.relative_to(BASE), tool
    for agent in sorted((BASE / "agents").glob("proof-*.toml")):
        yield Path(".codex") / agent.relative_to(BASE), agent


def inspect(root, item):
    current = root
    for part in item.parts:
        current /= part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return None
        if stat.S_ISLNK(mode) or getattr(current, "is_junction", lambda: False)():
            raise ValueError(f"Refusing a linked path: {current}")
        if current == root / item:
            if not stat.S_ISREG(mode):
                raise ValueError(f"Expected a regular file: {current}")
            return sha256(current.read_bytes()).hexdigest()
        if not stat.S_ISDIR(mode):
            raise ValueError(f"Expected a directory: {current}")


def create(path, content, undo):
    with path.open("xb") as file:
        undo.callback(path.unlink, missing_ok=True)
        file.write(content)


def remove_empty(path):
    try:
        path.rmdir()
    except OSError:
        pass


def manage(action, target, apply=False, agents=False, only=None):
    if target.is_symlink() or getattr(target, "is_junction", lambda: False)():
        raise ValueError("Choose the actual project directory, not a link.")
    root = target.resolve(strict=True)
    if not root.is_dir() or root in (Path.home().resolve(), Path(root.anchor)):
        raise ValueError("Select an existing project directory.")
    inventory = {key: src for key, src in files()}
    marker = root / RECEIPT
    installed = inspect(root, RECEIPT) is not None
    state = {}
    if installed:
        record = json.loads(marker.read_text(encoding="utf-8"))
        if not isinstance(record, dict) or record.get("format") != 1 or not isinstance(record.get("files"), dict):
            raise ValueError("Unrecognized install receipt. Review it manually.")
        state = record["files"]
        allowed = {key.as_posix() for key in inventory}
        if not state or set(state) - allowed:
            raise ValueError("Unknown paths in the receipt. Use the original release.")
        for name, digest in state.items():
            src = inventory[Path(name)]
            if digest != sha256(src.read_bytes()).hexdigest():
                raise ValueError(f"Different release or invalid receipt for {name}. Use the original release.")
            live = inspect(root, Path(name))
            if live is not None and live != digest:
                raise ValueError(f"Local edits in {name}. Save your edits first. Nothing changed.")

    todo = {}
    if action == "install":
        names = {p.parts[2] for p in inventory if p.parts[0] == ".agents"}
        if only and set(only) - names:
            raise ValueError("Unknown skill. Available names: " + ", ".join(sorted(names)))
        for key, src in inventory.items():
            if key.parts[0] == ".codex":
                if not agents:
                    continue
            elif only and key.parts[2] not in only:
                continue
            existing = inspect(root, key)
            if existing is not None:
                if key.as_posix() not in state:
                    raise ValueError(f"Already present outside this install: {key}. Nothing changed.")
                continue
            todo[key] = src.read_bytes()
    elif action == "remove":
        for name in state:
            path = Path(name)
            if inspect(root, path) is not None:
                todo[path] = (root / path).read_bytes()
    else:
        raise ValueError("Choose install or remove.")
    if not todo and (action == "install" or not installed):
        print("No changes.")
        return 0
    print(("Applying" if apply else "Preview only (use --apply to write)") + f" in {root}")
    for item in todo:
        print(("+" if action == "install" else "-") + " " + item.as_posix())
    print(("Update " if action == "install" else "Remove ") + RECEIPT.as_posix())
    if not apply:
        return 0

    with ExitStack() as undo:
        if action == "install":
            for key, content in todo.items():
                inspect(root, key)
                dest = root / key
                for folder in reversed(dest.relative_to(root).parents):
                    directory = root / folder
                    if not directory.exists():
                        directory.mkdir()
                        undo.callback(remove_empty, directory)
                create(dest, content, undo)
                state[key.as_posix()] = sha256(content).hexdigest()
            data = (json.dumps({"format": 1, "files": state}, indent=2, sort_keys=True) + "\n").encode()
            if installed:
                temp = marker.with_suffix(".pending")
                create(temp, data, undo)
                temp.replace(marker)
            else:
                create(marker, data, undo)
        else:
            for key, content in todo.items():
                if inspect(root, key) != state[key.as_posix()]:
                    raise ValueError(f"File changed during removal: {key}")
                dest = root / key
                dest.unlink()
                undo.callback(dest.write_bytes, content)
            marker.unlink()
        undo.pop_all()
    if action == "remove":
        # Never recursively delete directories or touch unrelated files.
        for key in sorted({p for item in todo for p in item.parents if len(p.parts) >= 3},
                          key=lambda p: len(p.parts), reverse=True):
            remove_empty(root / key)
    print(f"{action.capitalize()} complete. {len(todo)} package files.")
    return 0
