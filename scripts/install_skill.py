"""Copy the reviewed skill and its offline runtime into a selected project."""
import argparse
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
SLUG="versko-video-workflow"
FILES={
    f"skills/{SLUG}/SKILL.md":"SKILL.md",
    "LICENSE":"LICENSE",
    "guides/production.md":"guides/production.md",
    "guides/format.md":"guides/format.md",
    "guides/integrations.md":"guides/integrations.md",
    "scripts/workflow.py":"scripts/workflow.py",
    "examples/lantern/scene.py":"examples/lantern/scene.py",
    "examples/lantern/plan.json":"examples/lantern/plan.json",
    "examples/last-train/scene.py":"examples/last-train/scene.py",
    "examples/last-train/plan.json":"examples/last-train/plan.json",
}


def install(project, host):
    project=project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError("project path must be an existing directory")
    base=project/(".agents" if host=="codex" else ".claude")
    top=base/"skills"
    dest=top/SLUG
    for path in (base,top,dest):
        if path.is_symlink():
            raise ValueError(f"refusing a symlink: {path}")
    if dest.exists():
        raise FileExistsError(f"not overwriting existing skill: {dest}")
    for n in FILES:
        if not (ROOT/n).is_file():
            raise FileNotFoundError(n)
    dest.mkdir(parents=True)
    try:
        for src,target in FILES.items():
            p=dest/target
            p.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(ROOT/src,p)
    except Exception:
        shutil.rmtree(dest)
        raise
    return dest


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("host", choices=["codex","claude"])
    ap.add_argument("--project",type=Path,required=True)
    ns=ap.parse_args()
    try:
        print(f"Installed {install(ns.project,ns.host)}")
    except (ValueError,OSError) as e:
        ap.exit(2,f"install: {e}\n")


if __name__=="__main__":
    main()
