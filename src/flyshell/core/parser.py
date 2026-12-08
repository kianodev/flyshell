# src/flyshell/core/parser.py

# TODO: Merge this parser with dispatcher's one
from flyshell import get_ctx
from flyshell.descriptors import stderr


def parse_commands(raw_cmd: str) -> list:
    chain = []
    current = []
    in_single_quote = False
    in_double_quote = False
    escape = False
    i = 0
    n = len(raw_cmd)
    pending_op = None
    is_windows = get_ctx().host_os == "Windows"
    while i < n:
        char = raw_cmd[i]
        if escape:
            current.append(char)
            escape = False
            i += 1
            continue
        if char == "\\":
            if not is_windows:
                escape = True
                i += 1
                continue
            else:
                if i + 1 < n and raw_cmd[i + 1] in ('"', "'"):
                    escape = True
                    i += 1
                    continue
                current.append(char)
                i += 1
                continue
        if char == "'" and not in_double_quote:
            in_single_quote = not in_single_quote
            current.append(char)
            i += 1
            continue
        if char == '"' and not in_single_quote:
            in_double_quote = not in_double_quote
            current.append(char)
            i += 1
            continue
        if not in_single_quote and not in_double_quote:
            if raw_cmd[i : i + 2] in ("&&", "||"):
                op = raw_cmd[i : i + 2]
                cmd_str = "".join(current).strip()
                if cmd_str:
                    chain.append((pending_op, cmd_str))
                pending_op = op
                current = []
                i += 2
                continue
            if char == ";":
                cmd_str = "".join(current).strip()
                if cmd_str:
                    chain.append((pending_op, cmd_str))
                pending_op = ";"
                current = []
                i += 1
                continue
        current.append(char)
        i += 1
    if in_single_quote or in_double_quote:
        quote_char = "'" if in_single_quote else '"'
        stderr.err(f"Unclosed {quote_char} quote detected.\n")
        return []
    if escape:
        stderr.err("Dangling '\\' escape character at end of command.\n")
        return []
    final_cmd = "".join(current).strip()
    if final_cmd:
        chain.append((pending_op, final_cmd))
    return chain
