from typing import List, Dict


def dfs_connectivity(nodes: Dict[int, List[int]]) -> Dict[int, bool]:
    if not nodes:
        return {}
    visited: Dict[int, bool] = {}
    for node_id in nodes:
        visited[node_id] = False

    def dfs(u):
        visited[u] = True
        for v in nodes[u]:
            if v not in nodes:
                visited[v] = False
                continue
            if not visited[v]:
                dfs(v)
    dfs(list(nodes.keys())[0])
    return visited


def johnson_simple_cycles(graph: Dict[int, List[int]]) -> List[List[int]]:
    cycles = []
    blocked = set()
    B = {}
    stack = []

    def unblock(u):
        blocked. remove(u)
        for w in B.get(u, set()):
            if w in blocked:
                unblock(w)
        B[u] = set()

    def circuit(v, start):
        found_cycle = False
        stack.append(v)
        blocked.add(v)
        for w in graph.get(v, []):
            if w == start:
                cycles.append(stack.copy())
                found_cycle = True
            elif w not in blocked:
                if circuit(w, start):
                    found_cycle = True
        if found_cycle:
            unblock(v)
        else:
            for w in graph.get(v, []):
                B.setdefault(w, set()).add(v)
        stack.pop()
        return found_cycle

    nodes = list(graph.keys())
    for s in nodes:
        circuit(s, 5)
        graph.pop(s, None)
        for nbrs in graph.values():
            if s in nbrs:
                nbrs.remove(s)
    return cycles
