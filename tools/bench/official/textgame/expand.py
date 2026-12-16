"""Expands a plan into a script, playing it in the oracle.

    expand.py <start save> <mission>... < plan > script

A plan is a script where a line

    until TEXT: CMD; CMD...

repeats the commands until the game prints a line that starts with TEXT
(at most 200 times). Where an offer comes depends on the random numbers
of the game, and so on the seed and on where the plan reloads.
"""
import subprocess
import sys
import os

RUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'run.sh')


def play(args, lines):
    p = subprocess.run([RUN] + args, input=''.join(l + '\n' for l in lines),
                       capture_output=True, text=True)
    return p.stdout


def main():
    args = sys.argv[1:]
    script = []
    for line in sys.stdin.read().splitlines():
        if not line.startswith('until '):
            script.append(line)
            continue
        text, cmds = line[len('until '):].split(':', 1)
        cmds = [c.strip() for c in cmds.split(';')]
        for _ in range(200):
            script += cmds
            out = play(args, script)
            if '==> ERROR' in out:
                sys.exit('expand: ' + out.splitlines()[-1] + ' at: ' + ' / '.join(script[-3:]))
            last = out.split('\n> ')[-len(cmds):]
            if any(l.startswith(text) for b in last for l in b.splitlines()):
                break
        else:
            sys.exit('expand: no "%s" after 200 times' % text)
    print('\n'.join(script))


main()
