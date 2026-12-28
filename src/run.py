from pathlib import Path
from typing import Any
import yaml

def run(source_dir: Path | str, out_dir: Path | str = "site") -> None:
    """Run the static site generation"""

    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {source_dir}")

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

    raise NotImplementedError
