import cmd
import readline
import shlex

from colorama import Fore, Style, init

__all__ = [
    "OuranosShell"
]

init()


def _ansi_readline(code: str) -> str:
    end = "\001" if readline.backend == "editline" else "\002"
    return f"\001{code}{end}"


def _color(text: str) -> str:
    return (
        f"{_ansi_readline(Fore.CYAN + Style.BRIGHT)}"
        f"{text.strip()}"
        f"{_ansi_readline(Style.RESET_ALL)} "
    )


class OuranosShell(cmd.Cmd):

    intro  = "Welcome to Ouranos"
    prompt = _color("(ouranos)")

    def __init__(self, c):
        super().__init__()

        self._c = c

    def do_ls(self, arg: str):

        if arg == "workers":
            for w in self._c.workers():
                self.stdout.write(
                    f"{w.name:<10}"
                    f"{w.hostname:<10}"
                    f"{w.status.value:<10}"
                    # f"{w.current_job_id:<10}"
                    f"{w.started_at:<10}"
                    "\n"
                )
        elif arg == "jobs":
            self.stdout.write("Not implemented yet.\n")

    def do_exit(self, *args):
        return True

    def do_quit(self, *args):
        return True

    def do_EOF(self, *args):
        return self.do_quit(*args)

    def emptyline(self):
        pass
