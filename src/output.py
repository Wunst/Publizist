from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import shutil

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
        shutil.copy(self.in_path, self.out_path)

@dataclass
class PandocOutput(Output):
    """Renders page using pandoc"""

    template_path: Path
    doc: object

    def write(self) -> None:
        super().write()
        pandoc.write(
                self.doc, 
                str(self.out_path), 
                options=[
                    f"--template={self.template_path}",
                    # TODO: variables like site_title
                    ])
