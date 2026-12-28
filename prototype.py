"""A deliberately narrow LDraw experiment. No network or external libraries."""
from collections import Counter
from pathlib import Path

LONG_X = "1 0 0 0 1 0 0 0 1"
LONG_Z = "0 0 1 0 1 0 -1 0 0"


def tower():
    lines = ["0 Cross-bond tower", "0 Name: tower.ldr", "0 Author: lego-image-to-set"]
    for layer in range(10):
        if layer:
            lines.append("0 STEP")
        for offset in (-20, 20):
            x, z, rotation = (offset, 0, LONG_Z) if layer % 2 else (0, offset, LONG_X)
            color = 15 if layer in (2, 6) else 4
            lines.append(f"1 {color} {x} {-24*layer} {z} {rotation} 3001.dat")
    return "\r\n".join(lines) + "\r\n"


def inspect(model):
    """Accept only the fixture dialect, one complete horizontal course per step."""
    occupied, graph, counts = {}, [], Counter()
    layer = in_step = 0
    for line in model.splitlines():
        if line == "0 STEP":
            if not in_step:
                raise ValueError("empty step")
            layer += 1
            in_step = 0
            continue
        if line in ("0 Cross-bond tower", "0 Name: tower.ldr", "0 Author: lego-image-to-set"):
            continue
        fields = line.split()
        if len(fields) != 15 or fields[0] != "1" or fields[-1] != "3001.dat" or fields[1] not in ("4", "15"):
            raise ValueError("unsupported record")
        width, depth = {LONG_X: (4, 2), LONG_Z: (2, 4)}.get(" ".join(fields[5:14]), (0, 0))
        x, y, z = map(int, fields[2:5])
        if not width or x % 20 or z % 20 or y != -24 * layer:
            raise ValueError("invalid pose or step")
        cells = [(x // 20 + i - width // 2, z // 20 + j - depth // 2)
                 for i in range(width) for j in range(depth)]
        if any((layer, c) in occupied for c in cells):
            raise ValueError("collision")
        below = set()
        if layer:
            for c in cells:
                if (layer - 1, c) not in occupied:
                    raise ValueError("incomplete support")
                below.add(occupied[layer - 1, c])
        index = len(graph)
        graph.append(below)
        for neighbor in below:
            graph[neighbor].add(index)
        for c in cells:
            occupied[layer, c] = index
        counts[fields[-1], int(fields[1])] += 1
        in_step += 1
    if not in_step:
        raise ValueError("empty step")
    seen, pending = set(), [0]
    while pending:
        current = pending.pop()
        if current not in seen:
            seen.add(current)
            pending.extend(graph[current] - seen)
    if len(seen) != len(graph):
        raise ValueError("disconnected")
    return counts


if __name__ == "__main__":
    model = tower()
    inventory = inspect(model)
    out = Path(__file__).parent / "build"
    out.mkdir(exist_ok=True)
    (out / "tower.ldr").write_bytes(model.encode("ascii"))
    csv = "ldraw_file,ldraw_color,quantity\n" + "".join(
        f"{part},{color},{qty}\n" for (part, color), qty in sorted(inventory.items()))
    (out / "inventory.csv").write_bytes(csv.encode("ascii"))
    print(csv, end="")
