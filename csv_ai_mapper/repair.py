# csv_ai_mapper/repair.py
import csv
import re
from io import StringIO

import pandas as pd


def read_csv_with_placeholders(raw_csv: str):
    """
    Robust CSV loader:
      - strips comment lines starting with '#'
      - detects 'no header' vs 'real header'
      - fills missing or blank headers with placeholders

    Returns:
      df  : pandas DataFrame (no header row inside)
      cols: list of column names
      placeholder_added: bool
    """
    # 1) Remove disclaimer/comment lines
    lines = raw_csv.splitlines()
    data_lines = [ln for ln in lines if not ln.lstrip().startswith("#")]
    if not data_lines:
        raise ValueError("CSV empty after removing comment lines")

    # 2) First non-comment line as potential header
    header_line = data_lines[0]
    header_cells = next(csv.reader([header_line]))

    # ---- Heuristic: does this first row look like data instead of headers? ----
    def looks_like_data(cells):
        score = 0
        for c in cells:
            c = c.strip()
            # numeric
            if re.match(r"^[0-9.\-]+$", c):
                score += 1
            # date-like
            elif re.match(r"^\d{1,2}/\d{1,2}/\d{2,4}$", c):
                score += 1
            # time-like
            elif re.match(r"^\d{1,2}:\d{2}(:\d{2})?$", c):
                score += 1
            # currency code
            elif c in ("GBP", "EUR", "USD"):
                score += 1

        return (score / max(len(cells), 1)) > 0.30

    header_is_data = looks_like_data(header_cells)

    # 3) Read full CSV with header=None so columns stay aligned
    df_all = pd.read_csv(StringIO("\n".join(data_lines)), header=None, engine="python")
    data_count = df_all.shape[1]
    placeholder_added = False

    # ---- CASE A: no real header (first row is data) ----
    if header_is_data:
        cols = [f"missing_header_{i}" for i in range(data_count)]
        df_all.columns = cols
        placeholder_added = True
        # keep ALL rows; there was never a header to drop
        return df_all, cols, placeholder_added

    # ---- CASE B: there *is* a header row; handle missing/short headers ----
    header_count = len(header_cells)

    if header_count == data_count:
        # header row and data rows have same width
        cols = []
        for i, col in enumerate(header_cells):
            col = (col or "").strip()
            if not col or col.lower().startswith("unnamed"):
                cols.append(f"missing_header_{i}")
                placeholder_added = True
            else:
                cols.append(col)

        # drop header row from data
        df = df_all.iloc[1:].reset_index(drop=True)
        df.columns = cols
        return df, cols, placeholder_added

    else:
        # header row shorter/longer than data row (e.g. deleted header cell)
        placeholder_added = True
        cols = []
        for i in range(data_count):
            if i < header_count:
                name = (header_cells[i] or "").strip()
                cols.append(name if name else f"missing_header_{i}")
            else:
                cols.append(f"missing_header_{i}")

        df_all.columns = cols
        # drop original header line, keep only real data rows
        df = df_all.iloc[1:].reset_index(drop=True)
        return df, cols, placeholder_added
