from pathlib import Path
import shutil
from typing import Any
import yaml

def run(source_dir: Path | str, out_dir: Path | str = "site") -> None:
    """Run the static site generation"""

    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {source_dir}")

    out_dir = Path(out_dir)
    out_dir.mkdir(exist_ok=True)

    # Parse the site meta
    meta: dict[str, Any]
    meta_file = source_dir / "site.yaml"
    with open(meta_file, "r") as meta_file:
        meta = yaml.safe_load(meta_file)

    site_title = meta.get("site_title", "")
    print("site title:", site_title)

    # FIXME: path traversal `..` possible here
    # TODO: Better error messages for invalid 
    # YAML, e.g. a number or dict where a string 
    # would be expected
    template_dir: Path = source_dir / meta.get("templates", "templates")
    print("template dir:", template_dir)
    if not template_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {template_dir}")

    # Copy static files
    for entry in meta.get("static", []):
        from_path, to_path = _parse_path_spec(entry, source_dir, out_dir)
        print("static:", from_path, "->", to_path)
        if from_path.is_dir():
            shutil.copytree(from_path, to_path, dirs_exist_ok=True)
        else:
            shutil.copy(from_path, to_path)

    raise NotImplementedError

def _parse_path_spec(entry: str, source_dir: Path, 
                     out_dir: Path) -> tuple[Path, Path]:
    splits = entry.split(":", 1)
    from_name, to_name = splits if len(splits) == 2 else (entry, entry)
    return source_dir / from_name, out_dir / to_name
