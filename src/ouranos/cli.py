import cmd
import shlex


class OuranosShell(cmd.Cmd):

    intro  = "Welcome to Ouranos"
    prompt = f"(ouranos) "

    def __init__(self, c):
        super().__init__()
        
        self._c = c

    def do_exit(self, *args):
        return True

    def do_quit(self, *args):
        return True

    def do_EOF(self, *args):
        return self.do_quit(*args)

    def emptyline(self):
        pass
