"""Tiny s-expression reader/writer for KiCad text files."""
import re

_TOK = re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', re.S)


class Q(str):
    """A quoted string (so it is written back with quotes)."""


def parse(text):
    stack, cur = [], []
    for m in _TOK.finditer(text):
        if m.group(2) == '(':
            stack.append(cur)
            cur = []
        elif m.group(2) == ')':
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(m.group(3))
        else:
            cur.append(Q(m.group(1).replace('\\"', '"').replace('\\\\', '\\')))
    if stack:
        raise ValueError('unbalanced brackets')
    return cur[0]


def dump(node, ind=0):
    if isinstance(node, Q):
        return '"' + node.replace('\\', '\\\\').replace('"', '\\"') + '"'
    if not isinstance(node, list):
        return str(node)
    if all(not isinstance(x, list) for x in node):
        return '(' + ' '.join(dump(x) for x in node) + ')'
    pad = '\t' * (ind + 1)
    head = [dump(x) for x in node if not isinstance(x, list)]
    out = '(' + ' '.join(head)
    # keep order: atoms first is how KiCad writes every node we use
    for x in node:
        if isinstance(x, list):
            out += '\n' + pad + dump(x, ind + 1)
    return out + '\n' + '\t' * ind + ')'


def kids(node, name):
    return [x for x in node if isinstance(x, list) and x and x[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None
