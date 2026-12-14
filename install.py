"""Build the custom frontend from a local copy of T3 Code for macOS."""

import argparse
import hashlib
import json
import os
import struct
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEME = ROOT / "two-line-sidebar.json"
APP = Path("/Applications/T3 Code (Beta).app")

# The hooks below refer to local names in T3 Code Beta 0.1.16.
PICKER = "assets/ProviderModelPicker-DA0fdJXG.js"
CHAT = "assets/ChatView-CJEK4jYa.js"
BINDINGS = "assets/collapsible-W_gtMjcM.js"
NOTICES = "assets/main-C8BplcH2.js"
EXPECTED = {
    PICKER: "9475d2fe97f7ace5bf90c32e25dc0387f177e725c252ab962a0fb3667d202f07",
    CHAT: "b1c8a85b0adf424f0bd97b51c267435889fa8730a349e4e29760538581856e77",
    BINDINGS: "32ad8f899ad580816c51f36170f56b9e15e42688851e10cb34fa83eb0c115526",
    NOTICES: "698f518c3b5e77d2b5ed8c286182eeb3758298e88fb5e8ec88dc7c72616b04b2",
}


def customize(name, data):
    if hashlib.sha256(data).hexdigest() != EXPECTED[name]:
        raise ValueError(f"Unsupported T3 Code build ({name} changed).")
    code = data.decode()

    def replace(old, new):
        nonlocal code
        if code.count(old) != 1:
            raise ValueError(f"Expected one match in {name} for {old!r}")
        code = code.replace(old, new)

    if name == PICKER:
        code += "\n" + (ROOT / "favorites.js").read_text()
        replace("let re=H,U=e.keybindings?", "useFavoriteKeys(e,x,s);let re=H,U=e.keybindings?")
    elif name == CHAT:
        code += "\n" + (ROOT / "keys.js").read_text()
        replace("import{a as L6,c as R6,i as z6",
                "import{chooseFavorite as chooseComposerFavorite,a as L6,c as R6,i as z6")
        replace("p=(e,t)=>{i(null),a(e,t)}", "p=(e,t,opts)=>{i(null),a(e,t,opts)}")
        replace("toggleModelPicker:()=>{_a?",
                "chooseFavorite:index=>chooseComposerFavorite(La.current,index),toggleModelPicker:()=>{_a?")
        replace("if(!a&&q_(t)){", "if(!a&&favoriteShortcut(t,e))return;if(!a&&q_(t)){")
        replace("||!KS(t.target))return;let a=ap",
                "||!KS(t.target))return;if(favoriteShortcut(t,e))return;let a=ap")
    elif name == BINDINGS:
        # Suppress both the thread jump and the shortcut hints in the sidebar.
        code += """
function replacedThreadJump(binding, platform) {
  const s = binding.shortcut;
  return Vs(platform) && binding.command.startsWith('thread.jump.') &&
    /^[1-9]$/.test(s.key) && (s.modKey || s.metaKey) && !s.altKey && !s.shiftKey && !s.ctrlKey;
}
"""
        replace("if(!a)continue;let u=a.shortcut.key;",
                "if(!a||replacedThreadJump(a,o))continue;let u=a.shortcut.key;")
        replace("function KI(e,t,n,r,i){let{keys:a,matches:o}=wl(e,NI(n),",
                "function KI(e,t,n,r,i){const shortcutPlatform=NI(n);let{keys:a,matches:o}=wl(e,shortcutPlatform,")
        replace("if(!n||!p(n))continue;let r=g();",
                "if(!n||!p(n)||replacedThreadJump(n,shortcutPlatform))continue;let r=g();")
    elif name == NOTICES:
        replace("function GD(e,t,n){return p(t.pressure).filter(r=>!e.some(",
                "function GD(e,t,n){return p(t.pressure).filter(r=>r!==`cpu`&&r!==`io`&&!e.some(")
    return code.encode()


def entries(tree, prefix=""):
    for name, entry in tree["files"].items():
        if name in ("", ".", "..") or "/" in name or "\\" in name:
            raise ValueError("Invalid archive path")
        if "files" in entry:
            yield from entries(entry, prefix + name + "/")
        else:
            yield prefix + name, entry


def build(archive, output):
    with archive.open("rb") as source:
        # ASAR stores file offsets relative to the end of its packed JSON header.
        _, header_size, _, json_size = struct.unpack("<IIII", source.read(16))
        tree = json.loads(source.read(json_size))
        for part in ("apps", "server", "dist", "client"):
            tree = tree["files"][part]
        files = dict(entries(tree))
        if not set(EXPECTED).union({"index.html"}).issubset(files):
            raise ValueError("Unsupported T3 Code build. Expected Beta 0.1.16.")
        for name, entry in files.items():
            if entry.get("unpacked"):
                assets = archive.with_name("app.asar.unpacked") / "apps/server/dist/client"
                data = (assets / name).read_bytes()
            else:
                source.seek(8 + header_size + int(entry["offset"]))
                data = source.read(entry["size"])
            if len(data) != entry["size"]:
                raise ValueError(f"Incomplete archive entry for {name}")
            if name in EXPECTED:
                data = customize(name, data)
            dest = output / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=APP, help="Path to the T3 Code app")
    parser.add_argument("--theme-only", action="store_true", help="Skip the custom frontend")
    args = parser.parse_args()
    home = Path(os.environ.get("T3CODE_HOME") or Path.home() / ".t3").expanduser().resolve()
    theme = home / "userdata" / "themes" / THEME.name
    output = home / "frontends" / "codex-two-line"
    try:
        content = THEME.read_bytes()
        if theme.exists() and theme.read_bytes() != content:
            raise ValueError(f"Refusing to overwrite your existing theme at {theme}")
        if not args.theme_only:
            archive = args.app.expanduser() / "Contents/Resources/app.asar"
            if not archive.is_file():
                raise ValueError(f"Can't find {archive}. Use --app to specify the app path.")
            output.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
                staged = Path(tmp) / "frontend"
                build(archive, staged)
                if output.exists() or output.is_symlink():
                    raise ValueError(f"Move the existing folder before rebuilding: {output}")
                staged.rename(output)
            print(f"View → Use Custom Frontend…\n{output}")
        if not theme.exists():
            theme.parent.mkdir(parents=True, exist_ok=True)
            with theme.open("xb") as f:
                f.write(content)
        print("Settings → Appearance → Codex two-line")
    except (OSError, KeyError, ValueError, struct.error) as error:
        parser.exit(1, f"Install failed: {error}\n")


if __name__ == "__main__":
    main()
