from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
import shutil
from typing import Any

import pandoc


@dataclass
class Output(ABC):
    out_path: Path

    @abstractmethod
    def write(self) -> None:
        """Write output to path"""

        self.out_path.parent.mkdir(parents=True, exist_ok=True)
        ...

@dataclass
class CopyOutput(Output):
    """Copies file from input unchanged"""

    in_path: Path

    def write(self) -> None:
        super().write()
        out_path = shutil.copy(self.in_path, self.out_path)
        print("W", out_path)

@dataclass
class PandocOutput(Output):
    """Renders page using pandoc"""

    template_path: Path
    doc: object
    variables: dict[str, Any] = field(default_factory=dict)

    def write(self) -> None:
        super().write()
        print("W", self.out_path)
        pandoc.write(
                self.doc, 
                str(self.out_path), 
                options=[
                    f"--wrap=preserve", # For example, do not break in link URL
                                        # generated from template
                    f"--template={self.template_path}",
                    ] + [
                        f"-V{name}:{value}" for name, value in self.variables.items()
                        ])
