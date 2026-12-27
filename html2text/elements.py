from typing import Dict, List, Optional


class AnchorElement:
    __slots__ = ["attrs", "count", "outcount"]

    def __init__(self, attrs: Dict[str, Optional[str]], count: int, outcount: int):
        self.attrs = attrs
        self.count = count
        self.outcount = outcount


class ListElement:
    __slots__ = ["name", "num"]

    def __init__(self, name: str, num: int):
        self.name = name
        self.num = num


class MathElement:
    """Collect a single formula without emitting its alternative representations."""

    def __init__(self, attrs: Dict[str, Optional[str]]):
        self.alttext = (attrs.get("alttext") or "").strip()
        self.display = (attrs.get("display") or "").lower()
        self.depth = 1
        self.text: List[str] = []
        self.tex = ""
        self._annotation: Optional[List[str]] = None
        self._hidden = 0

    def handle_tag(
        self, tag: str, attrs: Dict[str, Optional[str]], start: bool
    ) -> None:
        if tag == "math":
            self.depth += 1 if start else -1
        elif tag in ("annotation", "annotation-xml", "script", "style"):
            if start:
                encoding = (attrs.get("encoding") or "").strip().lower()
                if (
                    self.depth == 1
                    and not self._hidden
                    and not self.tex
                    and tag == "annotation"
                    and encoding in ("application/x-tex", "application/x-latex")
                ):
                    self._annotation = []
                self._hidden += 1
            elif self._hidden:
                self._hidden -= 1
                if not self._hidden and self._annotation is not None:
                    self.tex = "".join(self._annotation).strip()
                    self._annotation = None

    def handle_data(self, data: str) -> None:
        if not self._hidden:
            self.text.append(data)
        elif self._hidden == 1 and self._annotation is not None:
            self._annotation.append(data)

    @property
    def block(self) -> bool:
        # Wikipedia also emits display-style TeX without a display attribute.
        return self.display == "block" or (
            not self.display
            and (self.tex or self.alttext).lstrip("{ ").startswith(r"\displaystyle")
        )
