import cmd
import shlex

from colorama import Fore, Style, init

init()


def ansi_readline(code):
    return f"\001{code}\002"


def color(text: str):
    return (
        f"{ansi_readline(Fore.CYAN + Style.BRIGHT)}"
        f"{text.strip()} "
        f"{ansi_readline(Style.RESET_ALL)}"
    )


class OuranosShell(cmd.Cmd):

    intro  = "Welcome to Ouranos"
    prompt = "(ouranos) "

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
            self.stdout.write("Not implemented yet.")

    def do_exit(self, *args):
        return True

    def do_quit(self, *args):
        return True

    def do_EOF(self, *args):
        return self.do_quit(*args)

    def emptyline(self):
        pass
