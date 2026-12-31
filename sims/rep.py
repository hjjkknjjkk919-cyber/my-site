"""Точная замена в файле кода: каждый кусок должен встретиться ровно один раз, и замена не должна закрыть комментарием хвост строки.
Второе — после трёх одинаковых промахов (наблюдение 0038): в длинной строке через «;» комментарий, вставленный в середину, молча выключает всё, что за ним.
from rep import rep; rep("файл.py", [(было, стало), …]) — пишет файл, только если прошли все куски и он компилируется."""
import ast, io, tokenize


def comment_in(line):
    """Есть ли в строке комментарий (решётка внутри кавычек не считается)."""
    try: return any(t.type == tokenize.COMMENT for t in tokenize.generate_tokens(io.StringIO(line.strip() + "\n").readline))
    except (tokenize.TokenError, IndentationError, SyntaxError): return "#" in line


def steps(s): return sum(isinstance(n, ast.stmt) for n in ast.walk(ast.parse(s)))


def rep(path, pairs, fewer=False):
    """fewer=True — правка нарочно убирает строки кода."""
    s = old = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, "встретилось раз:", s.count(a), a[:80]); i = s.index(a) + len(a); tail = s[i:(s.find("\n", i) if s.find("\n", i) >= 0 else len(s))]
        if path.endswith(".py") and tail.strip() and not tail.strip().startswith("#") and comment_in(b.rsplit("\n", 1)[-1]): raise AssertionError((path, "комментарий закрывает хвост строки:", tail[:80]))
        s = s.replace(a, b)
    if path.endswith(".py"):
        compile(s, path, "exec"); a, b = steps(old), steps(s)
        if b < a and not fewer: raise AssertionError((path, f"шагов кода было {a}, стало {b}: правка что-то выключила"))
    open(path, "w").write(s)


def dead(path):
    """Строки, где за комментарием спрятан код: [(номер, кусок)]. Комментарий после кода читается по частям через «;»: часть, которая сама компилируется и что-то делает (присваивание, вызов, цикл), — выключенный хвост строки."""
    src = open(path).read(); out = []
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type != tokenize.COMMENT or not t.line[: t.start[1]].strip(): continue
        for q in t.string.lstrip("# ").split("; ")[1:]:
            try: b = ast.parse(q.strip()).body
            except SyntaxError: continue
            if any(isinstance(n, (ast.Assign, ast.AugAssign, ast.For, ast.Return)) or isinstance(n, ast.Expr) and isinstance(n.value, (ast.Call, ast.ListComp)) for n in b): out.append((t.start[0], q.strip()[:90])); break
    return out


if __name__ == "__main__":
    import sys
    bad = [(p, *d) for p in sys.argv[1:] for d in dead(p)]; [print(f"{p}:{n}: за комментарием спрятан код: {q}") for p, n, q in bad]; print("выключенных хвостов:", len(bad) or "нет"); sys.exit(bool(bad))
