"""Utilitário de comparação de HTML — diff estilo git."""
from __future__ import annotations

import difflib
import re

_CONTEXT_LINES = 5  # linhas de contexto ao redor de cada mudança


def compute_diff(old_html: str, new_html: str) -> str:
    """Gera unified diff entre dois HTMLs."""
    old_lines = old_html.splitlines(keepends=True)
    new_lines = new_html.splitlines(keepends=True)
    diff = difflib.unified_diff(
        old_lines,
        new_lines,
        fromfile="anterior",
        tofile="atual",
        lineterm="",
    )
    return "".join(diff)


def split_diff(old_html: str, new_html: str) -> list[dict]:
    """
    Gera diff side-by-side com contexto colapsado para visualização
    estilo GitHub/GitLab.

    Cada item retornado é um dict com:
        type: 'equal' | 'delete' | 'insert' | 'replace' | 'separator'
        left_no:  número da linha no HTML antigo (None se não aplicável)
        right_no: número da linha no HTML novo (None se não aplicável)
        left:     conteúdo da linha no HTML antigo (None se não aplicável)
        right:    conteúdo da linha no HTML novo (None se não aplicável)
        hidden:   (apenas separator) quantidade de linhas ocultadas
    """
    old_lines = old_html.splitlines()
    new_lines = new_html.splitlines()

    matcher = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    raw: list[dict] = []

    left_no = 0
    right_no = 0

    for opcode, a0, a1, b0, b1 in matcher.get_opcodes():
        if opcode == "equal":
            for old, new in zip(old_lines[a0:a1], new_lines[b0:b1]):
                left_no += 1
                right_no += 1
                raw.append({
                    "type": "equal",
                    "left_no": left_no,
                    "right_no": right_no,
                    "left": old,
                    "right": new,
                })

        elif opcode == "replace":
            old_chunk = old_lines[a0:a1]
            new_chunk = new_lines[b0:b1]
            max_len = max(len(old_chunk), len(new_chunk))
            for i in range(max_len):
                l_no = r_no = None
                l = r = None
                if i < len(old_chunk):
                    left_no += 1
                    l_no = left_no
                    l = old_chunk[i]
                if i < len(new_chunk):
                    right_no += 1
                    r_no = right_no
                    r = new_chunk[i]
                raw.append({"type": "replace", "left_no": l_no, "right_no": r_no, "left": l, "right": r})

        elif opcode == "delete":
            for old in old_lines[a0:a1]:
                left_no += 1
                raw.append({"type": "delete", "left_no": left_no, "right_no": None, "left": old, "right": None})

        elif opcode == "insert":
            for new in new_lines[b0:b1]:
                right_no += 1
                raw.append({"type": "insert", "left_no": None, "right_no": right_no, "left": None, "right": new})

    return _collapse_context(raw)


def _collapse_context(rows: list[dict]) -> list[dict]:
    """
    Colapsa blocos de linhas 'equal' maiores que 2*CONTEXT_LINES,
    substituindo o bloco do meio por uma linha 'separator'.
    """
    if not rows:
        return rows

    # Identifica índices das linhas 'changed' (não-equal)
    changed_indices: set[int] = {
        i for i, r in enumerate(rows)
        if r["type"] != "equal"
    }

    if not changed_indices:
        # Sem mudanças — exibe apenas o separador
        return [{"type": "separator", "hidden": len(rows)}]

    # Marca quais linhas 'equal' ficam visíveis (próximas de mudanças)
    visible: set[int] = set()
    for ci in changed_indices:
        for offset in range(-_CONTEXT_LINES, _CONTEXT_LINES + 1):
            idx = ci + offset
            if 0 <= idx < len(rows):
                visible.add(idx)

    result: list[dict] = []
    hidden_count = 0

    for i, row in enumerate(rows):
        if i in visible or row["type"] != "equal":
            if hidden_count > 0:
                result.append({"type": "separator", "hidden": hidden_count})
                hidden_count = 0
            result.append(row)
        else:
            hidden_count += 1

    if hidden_count > 0:
        result.append({"type": "separator", "hidden": hidden_count})

    return result


def htmls_are_equal(old_html: str, new_html: str) -> bool:
    """Compara dois HTMLs ignorando diferenças de whitespace insignificante."""
    def normalize(html: str) -> str:
        return re.sub(r"\s+", " ", html).strip()

    return normalize(old_html) == normalize(new_html)


def diff_stats(diff_text: str) -> dict[str, int]:
    """Extrai estatísticas do diff: linhas adicionadas e removidas."""
    added = sum(
        1 for line in diff_text.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    )
    removed = sum(
        1 for line in diff_text.splitlines()
        if line.startswith("-") and not line.startswith("---")
    )
    return {"added": added, "removed": removed}
