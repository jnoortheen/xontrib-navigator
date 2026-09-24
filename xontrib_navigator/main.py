import subprocess

from prompt_toolkit.filters import Condition
from xonsh.built_ins import XSH
from xonsh.tools import uncapturable

from .dirhistory import _DirsHistory
from .utils import mk_temp_file

XSH_DIRS_HISTORY = _DirsHistory()


@XSH.builtins.events.on_chdir  # ty: ignore[unresolved-attribute]
def _add_to_history(olddir, newdir, **kwargs):
    XSH_DIRS_HISTORY.add(olddir, newdir)


def add_alias(func):
    XSH.aliases[func.__name__] = func
    return func


def _get_cmds(path: str):
    if "lf" in XSH.commands_cache:  # ty: ignore[unsupported-operator]
        return ("lf", "-last-dir-path", path)
    return ("broot", "--outcmd", path)


def _run_and_read(args, **kwargs):
    with mk_temp_file() as cmd_file:
        cmds = _get_cmds(cmd_file) + tuple(args)
        status_code: int = subprocess.call(cmds, **kwargs)
        if status_code != 0:
            return "", cmds, status_code
        with open(cmd_file) as fr:
            return fr.read(), cmds, status_code


@add_alias
def prevd():
    """Move to previous directory in the cd-history"""
    XSH_DIRS_HISTORY.prev()


@add_alias
def nextd():
    """Move to next directory in the cd-history"""
    XSH_DIRS_HISTORY.next()


@add_alias
def listd():
    """List directories in cd-history"""
    print(XSH_DIRS_HISTORY.history)


@uncapturable
def _dir_picker(args, stdin=None, stdout=None, stderr=None):
    content, cmds, status_code = _run_and_read(
        args, stdin=stdin, stdout=stdout, stderr=stderr
    )
    if not content:
        return

    if "broot" in cmds:
        XSH.builtins.evalx(content)  # ty: ignore[unresolved-attribute]

    else:
        XSH.builtins.evalx(f"cd {content}")  # ty: ignore[unresolved-attribute]

    return status_code


@Condition
def cmd_empty_prompt():
    app = XSH.shell.prompter.app  # ty: ignore[unresolved-attribute]
    return (
        not app.current_buffer.text and app.current_buffer.document.is_cursor_at_the_end
    )


def insert_text(event, text):
    from xonsh.shells.ptk_shell.key_bindings import carriage_return

    b = event.current_buffer
    b.insert_text(text)
    carriage_return(b, event.cli)


def custom_keybindings(bindings, **_):
    handler = bindings.add

    @handler("escape", "left", filter=cmd_empty_prompt)
    def bind_prevd(event):
        """Equivalent to typing `prevd<enter>`"""
        insert_text(event, "prevd")

    @handler("escape", "right", filter=cmd_empty_prompt)
    def bind_nextd(event):
        """Equivalent to typing `nextd<enter>`"""
        insert_text(event, "nextd")

    @handler("escape", "up", filter=cmd_empty_prompt)
    def execute_version(event):
        """cd to parent directory"""
        insert_text(event, "cd ..")

    key = XSH.env.get("XONSH_BROOT_KEY") or "c-n"  # ty: ignore[unresolved-attribute]

    @handler(key)
    def start_picker(event):
        _dir_picker([])


def _load_xontrib_(xsh, **_):
    XSH.builtins.events.on_ptk_create(custom_keybindings)  # ty: ignore[unresolved-attribute]
    XSH.aliases["lscd"] = _dir_picker
