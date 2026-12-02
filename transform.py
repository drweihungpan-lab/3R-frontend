"""Turn the backend's JSON into something to draw. Pure functions, no I/O."""


def first_table(body: object) -> list | None:
    """Return the first list of records in the body, if there is one."""
    if isinstance(body, list) and body and all(isinstance(row, dict) for row in body):
        return body
    if isinstance(body, dict):
        for value in body.values():
            table = first_table(value)
            if table is not None:
                return table
    return None


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def chart_columns(rows: list) -> tuple[str, str] | None:
    """Return (label column, value column) for a barplot, or None.

    The label column is the first column whose values are all text; the
    value column is the first whose values are all numbers.
    """
    columns = list(rows[0]) if rows else []
    label = next((c for c in columns if all(isinstance(r.get(c), str) for r in rows)), None)
    value = next((c for c in columns if all(_is_number(r.get(c)) for r in rows)), None)
    if label is None or value is None:
        return None
    return label, value
