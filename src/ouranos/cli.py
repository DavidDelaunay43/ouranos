import cmd
import readline
from dataclasses import fields

from colorama import Fore, Style, init

from .utils import config
from .worker import model as w_model

__all__ = ["OuranosShell"]

init()


def _color(text: str, style: str = Fore.CYAN + Style.BRIGHT) -> str:

    def _ansi_readline(code: str) -> str:
        end = "\001" if readline.backend == "editline" else "\002"
        return f"\001{code}{end}"

    return f"{_ansi_readline(style)}{text.strip()}{_ansi_readline(Style.RESET_ALL)} "


class OuranosShell(cmd.Cmd):
    intro = "Welcome to Ouranos"
    prompt = _color("(ouranos)")

    def __init__(self, coordinator, stdout=None):
        super().__init__(stdout=stdout)

        self._coordinator = coordinator

    def parseline(self, line):
        cmd, arg, line = super().parseline(line)
        if cmd:
            cmd = cmd.replace("-", "_")
        return cmd, arg, line

    def do_ls(self, arg: str):

        if arg == "workers":
            headers = [f.name for f in fields(w_model.Worker)]
            rows = [
                [
                    str(w.id),
                    w.name,
                    w.hostname,
                    w.status.value,
                    _cell(w.current_job_id),
                    f"{w.started_at:%Y-%m-%d %H:%M}",
                ]
                for w in self._coordinator.workers()
            ]
            self.stdout.write(_table(headers, rows))

        elif arg == "jobs":
            self.stdout.write("Not implemented yet.\n")

        else:
            self.stdout.write("usage: ls workers|jobs\n")

    def do_launch(self, arg: str):

        if arg == "workers":
            self._coordinator.launch_workers()
        elif arg.startswith("worker"):
            worker_name = arg.split(" ")[-1]
            if worker_name in config.WORKERS:
                self._coordinator.launch_worker(worker_name)
            else:
                self._error(f"Worker: {worker_name} does not exist.")
        else:
            self.stdout.write("usage: launch workers|worker <name>\n")

    def do_stop(self, arg: str):

        if arg == "workers":
            self._coordinator.stop_workers()
        elif arg.startswith("worker "):
            worker_name = arg.split(" ")[-1]
            if worker_name in config.WORKERS:
                self._coordinator.stop_worker(worker_name)
            else:
                self._error(f"Worker: {worker_name} does not exist.")
        else:
            self.stdout.write("usage: stop workers|worker <name>\n")

    def do_exit(self, *args):
        return True

    def do_quit(self, *args):
        return True

    def do_EOF(self, *args):
        return self.do_quit(*args)

    def emptyline(self):
        pass

    def _warn(self, msg):
        self.stdout.write(f"{_color('[warning]' + msg, Fore.YELLOW + Style.BRIGHT)}\n")

    def _error(self, msg):
        self.stdout.write(f"{_color('[error] ' + msg, Fore.RED)}\n")


def _cell(value):
    return "-" if value is None else str(value)


def _table(headers: list[str], rows: list[list[str]]) -> str:
    headers = [h.upper() for h in headers]
    widths = [max([len(h), *(len(r[i]) for r in rows)]) for i, h in enumerate(headers)]

    def line(cells):
        return "  ".join(f"{c:<{w}}" for c, w in zip(cells, widths)).rstrip()

    sep = "  ".join("-" * w for w in widths)
    return "\n".join([line(headers), sep, *map(line, rows)]) + "\n"
