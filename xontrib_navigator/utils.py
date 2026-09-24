import os
import tempfile
from contextlib import contextmanager


def is_truthy(s: str) -> bool:
    from configparser import ConfigParser

    return ConfigParser.BOOLEAN_STATES.get(s.lower(), False)


@contextmanager
def mk_temp_file():
    fd, file_name = tempfile.mkstemp()
    os.close(fd)
    yield file_name
    os.remove(file_name)
