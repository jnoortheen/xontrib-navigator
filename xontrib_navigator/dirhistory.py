from xonsh.built_ins import XSH

from .utils import is_truthy


class _DirsHistory:
    def __init__(self):
        self.history = []
        self.cursor = -1
        self.moved = False

    def _append(self, item: str):
        if self.history and item == self.history[-1]:
            return  # do not add same item twice in the stack
        self.history.append(item)

    @property
    def cursor_left(self):
        return max(self.cursor - 1, 0)

    @property
    def cursor_right(self):
        return min(self.cursor + 1, len(self.history) - 1)

    def add(self, old: str, new: str):
        if not self.moved:
            if not self.history:
                self._append(old)
            else:
                if new == self.history[self.cursor_left]:
                    return self.prev()
                if new == self.history[self.cursor_right]:
                    return self.next()

                should_truncate = XSH.env.get("XONTRIB_HIST_NAVIGATOR_TRUNCATE", "0")
                if is_truthy(should_truncate):
                    self.history = self.history[: self.cursor + 1]
            self._append(new)
            self.cursor = len(self.history) - 1

    def prev(self):
        self.cursor = self.cursor_left
        self._move()

    def next(self):
        self.cursor = self.cursor_right
        self._move()

    def _move(self):
        if self.history:
            self.moved = True
            item = self.history[self.cursor]
            XSH.subproc_captured_stdout(["cd", item])
            self.moved = False

    def __repr__(self):
        if self.history:
            return "<Dirs:{}-{}>".format(
                self.history[: self.cursor + 1], self.history[self.cursor + 1 :]
            )
        return "<Dirs: >"
