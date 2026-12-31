import dateutil.parser
import importlib.resources
import json
from pathlib import Path
import shutil
from typing import Any

import pandoc
import yaml

from . import anchor
from .model import Post
from .output import CopyOutput, Output, PandocOutput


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

    outputs: list[Output] = []
    posts: list[Post] = []

    for entry in meta.get("static", []):
        outputs += _get_outputs_for_path_spec(entry, source_dir, out_dir, 
                                              static=True)

    page_template = template_dir / "page.html"
    for entry in meta.get("pages", []):
        outputs += _get_outputs_for_path_spec(entry, source_dir, out_dir, 
                                              template_path=page_template,
                                              variables={
                                                  "sitetitle": site_title,
                                                  })

    post_template = template_dir / "post.html"
    with importlib.resources.path(anchor, "resources", "metadata_template.json"
                                  ) as metadata_template:
        for entry in meta.get("posts", []):
            post_outputs = _get_outputs_for_path_spec(entry, source_dir, out_dir, 
                                                      template_path=post_template,
                                                      variables={
                                                          "sitetitle": site_title,
                                                          })
            outputs += post_outputs
            for output in post_outputs:
                assert isinstance(output, PandocOutput)

                # Extract post metadata
                post = json.loads(
                        pandoc.write(
                            output.doc,
                            options=[f"--template={metadata_template}"]
                            ))
                authors = post.get("author", [])
                authors = authors if isinstance(authors, list) else [authors]
                posts.append(Post(
                    "",
                    title=post["title"],
                    authors=authors,
                    date=dateutil.parser.parse(post["date"]).date(),
                    keywords=post.get("keywords", []),
                    lang=post.get("lang")
                    ))

    for output in outputs:
        output.write()


def _get_outputs_for_path_spec(entry: str, source_dir: Path, out_dir: Path,
                               *args, **kwargs) -> list[Output]:
    from_path, to_path = _parse_path_spec(entry, source_dir, out_dir)
    return _get_outputs_for(from_path, to_path, *args, **kwargs)


def _parse_path_spec(entry: str, source_dir: Path, out_dir: Path) -> \
        tuple[Path, Path]:
    splits = entry.split(":", 1)
    from_name, to_name = splits if len(splits) == 2 else (entry, entry)
    return source_dir / from_name, out_dir / to_name


def _get_outputs_for(from_path: Path, to_path: Path, static: bool = False, 
                     template_path: Path | str = "", 
                     variables: dict[str, Any] = {}) -> \
        list[Output]:
    """Get all outputs for input directory

    # Parameters
    static
    : Whether to always copy files (not render using pandoc)

    variables
    : Variables to pass to pandoc
    """

    inputs = from_path.rglob("*") if from_path.is_dir() else [from_path]
    outputs = []
    for in_path in inputs:
        if in_path.is_dir():
            continue

        out_path = to_path / in_path.relative_to(from_path)
        if in_path.suffix == ".md" and not static:
            print("R", in_path)
            doc = pandoc.read(file=str(in_path))
            outputs.append(PandocOutput(
                out_path.with_suffix(".html"),
                Path(template_path),
                doc,
                variables
                ))
        else:
            outputs.append(CopyOutput(out_path, in_path))

    return outputs
