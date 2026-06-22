def cd(current_dir: str, destination: str) -> str:
    stack = [part for part in current_dir.split("/") if part]

    for part in destination.split("/"):
        if part == "" or part == ".":
            continue
        elif part == "..":
            if stack:
                stack.pop()
        else:
            stack.append(part)

    return "/" + "/".join(stack) if stack else "/"


def cd2(current_dir: str, destination: str, home_dir: str) -> str:
    if destination == "~" or destination.startswith("~/"):
        destination = home_dir + destination[1:]

    if destination.startswith("/"):
        stack = []
    else:
        stack = [p for p in current_dir.split("/") if p]

    for part in destination.split("/"):
        if part == "" or part == ".":
            continue
        elif part == "..":
            if stack:
                stack.pop()
        else:
            stack.append(part)

    return "/" + "/".join(stack) if stack else "/"



def cd3(
    current_dir: str,
    destination: str,
    home_dir: str,
    symlinks: dict[str, str],
) -> str:
    # Expand ~
    if destination == "~" or destination.startswith("~/"):
        destination = home_dir + destination[1:]

    # Build initial absolute path
    if destination.startswith("/"):
        path = destination
    else:
        path = current_dir.rstrip("/") + "/" + destination

    def resolve(path: str, active_links: set[str]) -> str:
        stack = []

        for part in path.split("/"):
            if part == "" or part == ".":
                continue

            if part == "..":
                if stack:
                    stack.pop()
                continue

            stack.append(part)
            current_path = "/" + "/".join(stack)

            # Resolve symlink as soon as current prefix becomes one
            if current_path in symlinks:
                if current_path in active_links:
                    raise ValueError("Symlink cycle detected")

                active_links.add(current_path)

                target = symlinks[current_path]

                # If target is relative, resolve it relative to symlink's parent
                if not target.startswith("/"):
                    parent = "/" + "/".join(stack[:-1])
                    target = parent.rstrip("/") + "/" + target

                resolved_target = resolve(target, active_links)
                active_links.remove(current_path)

                # Replace current stack with resolved symlink target
                stack = [p for p in resolved_target.split("/") if p]

        return "/" + "/".join(stack) if stack else "/"

    return resolve(path, set())