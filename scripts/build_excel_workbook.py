"""
Build a clean, 5-sheet, formula-driven Excel (.xlsx) workbook
(excel/RetailPulse_Sales_Growth_Analyzer.xlsx) using standard OpenXML (OOXML).

Sheets included:
  1. Executive_Summary        - Linked KPI Cards, Category Profit Summary, 4 Growth Recommendations
  2. Profit_Growth_Simulator  - Interactive What-If Growth Advisor (editable yellow input cells)
  3. Category_Region_Matrix   - Category, Region & 12-Month Sales/Profit/Margin Tables (live formulas)
  4. Discount_Return_Analysis - Discount Band Margin Collapse & Payment Mode Return Leakage
  5. Data_Cleaning_Log        - Raw vs Clean Filtering Reconciliation & Excluded-Row Audit
"""

from pathlib import Path
import json
import zipfile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT / "data" / "clean"
EXCEL_DIR = ROOT / "excel"
EXCEL_DIR.mkdir(parents=True, exist_ok=True)


def col_letter(col_idx: int) -> str:
    res = ""
    while col_idx > 0:
        col_idx, rem = divmod(col_idx - 1, 26)
        res = chr(65 + rem) + res
    return res


S_DEFAULT = 0
S_TITLE = 1
S_SUBTITLE = 2
S_SECTION = 3
S_HEADER = 4
S_TEXT = 5
S_TEXT_ALT = 6
S_TEXT_BOLD = 7
S_INT = 8
S_INT_ALT = 9
S_INT_BOLD = 10
S_CURR = 11
S_CURR_ALT = 12
S_CURR_BOLD = 13
S_CURR2 = 14
S_CURR2_ALT = 15
S_PCT = 16
S_PCT_ALT = 17
S_PCT_BOLD = 18
S_MULT = 19
S_MULT_ALT = 20
S_MULT_BOLD = 21
S_INPUT_PCT = 22
S_INPUT_CURR = 23
S_GOOD = 24
S_BAD = 25
S_WARN = 26
S_NOTE = 27
S_KPI_LBL = 28
S_KPI_VAL_CURR = 29
S_KPI_VAL_PCT = 30
S_KPI_VAL_INT = 31
S_BAD_PCT = 32
S_GOOD_PCT = 33


def build_styles_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="5">
    <numFmt numFmtId="164" formatCode="$#,##0;($#,##0);&quot;-&quot;"/>
    <numFmt numFmtId="165" formatCode="$#,##0.00;($#,##0.00);&quot;-&quot;"/>
    <numFmt numFmtId="166" formatCode="0.0%"/>
    <numFmt numFmtId="167" formatCode="0.00&quot;x&quot;"/>
    <numFmt numFmtId="168" formatCode="#,##0"/>
  </numFmts>
  <fonts count="11">
    <font><sz val="10"/><color rgb="FF1E293B"/><name val="Calibri"/></font>
    <font><b/><sz val="14"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><i/><sz val="10"/><color rgb="FFE2E8F0"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF0000CC"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF166534"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF991B1B"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF92400E"/><name val="Calibri"/></font>
    <font><b/><sz val="13"/><color rgb="FF0F172A"/><name val="Calibri"/></font>
  </fonts>
  <fills count="11">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF0F172A"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E3A5F"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFE2E8F0"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEF9C3"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFDCFCE7"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEE2E2"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEF3C7"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF1F5F9"/></patternFill></fill>
  </fills>
  <borders count="4">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
    <border>
      <left style="thin"><color rgb="FF94A3B8"/></left>
      <right style="thin"><color rgb="FF94A3B8"/></right>
      <top style="medium"><color rgb="FF0F172A"/></top>
      <bottom style="double"><color rgb="FF0F172A"/></bottom>
      <diagonal/>
    </border>
    <border>
      <left style="medium"><color rgb="FFD97706"/></left>
      <right style="medium"><color rgb="FFD97706"/></right>
      <top style="medium"><color rgb="FFD97706"/></top>
      <bottom style="medium"><color rgb="FFD97706"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="34">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="4" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="0" fontId="5" fillId="10" borderId="2" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
    <xf numFmtId="168" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="168" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="168" fontId="5" fillId="10" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="164" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="164" fontId="5" fillId="10" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="165" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="166" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="166" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="166" fontId="5" fillId="10" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="167" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="167" fontId="0" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="167" fontId="5" fillId="10" borderId="2" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="166" fontId="6" fillId="6" borderId="3" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="164" fontId="6" fillId="6" borderId="3" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="0" fontId="7" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="8" fillId="8" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="9" fillId="9" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="5" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="164" fontId="10" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="166" fontId="10" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="168" fontId="10" fillId="5" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
    <xf numFmtId="166" fontId="8" fillId="8" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
    <xf numFmtId="166" fontId="7" fillId="7" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
  </cellXfs>
  <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
  <dxfs count="0"/>
  <tableStyles count="0" defaultTableStyle="TableStyleMedium9" defaultPivotStyle="PivotStyleLight16"/>
</styleSheet>
"""


class Sheet:
    def __init__(self, name: str, col_widths: dict, freeze_row: int = 0):
        self.name = name
        self.col_widths = col_widths
        self.freeze_row = freeze_row
        self.cells = {}
        self.merges = []
        self.row_heights = {}

    def set_str(self, r: int, c: int, val: str, style: int = S_TEXT):
        self.cells[(r, c)] = ("str", str(val), style, None)

    def set_num(self, r: int, c: int, val: float, style: int = S_INT):
        self.cells[(r, c)] = ("num", float(val), style, None)

    def set_formula(self, r: int, c: int, formula: str, cached_val, style: int = S_CURR):
        self.cells[(r, c)] = ("formula", formula, style, cached_val)

    def merge(self, r1: int, c1: int, r2: int, c2: int):
        self.merges.append(f"{col_letter(c1)}{r1}:{col_letter(c2)}{r2}")

    def banner(self, title: str, subtitle: str, max_col: int):
        self.row_heights[1] = 28
        self.row_heights[2] = 20
        for c in range(1, max_col + 1):
            self.set_str(1, c, title if c == 1 else "", S_TITLE)
            self.set_str(2, c, subtitle if c == 1 else "", S_SUBTITLE)
        self.merge(1, 1, 1, max_col)
        self.merge(2, 1, 2, max_col)

    def section(self, r: int, title: str, max_col: int):
        self.row_heights[r] = 22
        for c in range(1, max_col + 1):
            self.set_str(r, c, title if c == 1 else "", S_SECTION)
        self.merge(r, 1, r, max_col)

    def to_xml(self, is_first: bool = False) -> str:
        lines = [
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        ]
        if self.cells:
            max_r = max(r for r, _ in self.cells.keys())
            max_c = max(c for _, c in self.cells.keys())
            lines.append(f'<dimension ref="A1:{col_letter(max_c)}{max_r}"/>')

        tab_sel = ' tabSelected="1"' if is_first else ''
        if self.freeze_row > 0:
            top_cell = f"A{self.freeze_row + 1}"
            lines.append(
                f'<sheetViews><sheetView{tab_sel} workbookViewId="0">'
                f'<pane ySplit="{self.freeze_row}" topLeftCell="{top_cell}" activePane="bottomLeft" state="frozen"/>'
                f'<selection pane="bottomLeft" activeCell="{top_cell}" sqref="{top_cell}"/>'
                f'</sheetView></sheetViews>'
            )
        else:
            lines.append(f'<sheetViews><sheetView{tab_sel} workbookViewId="0"/></sheetViews>')

        lines.append('<sheetFormatPr defaultRowHeight="19"/>')
        if self.col_widths:
            lines.append("<cols>")
            for idx, width in sorted(self.col_widths.items()):
                lines.append(f'<col min="{idx}" max="{idx}" width="{width}" customWidth="1"/>')
            lines.append("</cols>")

        lines.append("<sheetData>")
        rows_map = {}
        for (r, c), payload in self.cells.items():
            rows_map.setdefault(r, []).append((c, payload))

        for r in sorted(rows_map.keys()):
            ht = f' ht="{self.row_heights[r]}" customHeight="1"' if r in self.row_heights else ""
            lines.append(f'<row r="{r}"{ht}>')
            for c, (kind, val, style, cached) in sorted(rows_map[r]):
                ref = f"{col_letter(c)}{r}"
                if kind == "str":
                    lines.append(f'<c r="{ref}" s="{style}" t="inlineStr"><is><t>{escape(val)}</t></is></c>')
                elif kind == "num":
                    lines.append(f'<c r="{ref}" s="{style}"><v>{val}</v></c>')
                elif kind == "formula":
                    f_esc = escape(val)
                    if isinstance(cached, str):
                        lines.append(f'<c r="{ref}" s="{style}" t="str"><f>{f_esc}</f><v>{escape(cached)}</v></c>')
                    else:
                        lines.append(f'<c r="{ref}" s="{style}"><f>{f_esc}</f><v>{cached}</v></c>')
            lines.append("</row>")
        lines.append("</sheetData>")

        if self.merges:
            lines.append(f'<mergeCells count="{len(self.merges)}">')
            for m in self.merges:
                lines.append(f'<mergeCell ref="{m}"/>')
            lines.append("</mergeCells>")

        lines.append("</worksheet>")
        return "\n".join(lines)


def write_xlsx(sheets: list, out_path: Path):
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for i in range(1, len(sheets) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for i, sh in enumerate(sheets, start=1):
        wb_sheets.append(f'<sheet name="{escape(sh.name)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
        )
    wb_rels.append(
        f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    )
    wb_rels.append("</Relationships>")

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView xWindow="0" yWindow="0" windowWidth="24000" windowHeight="14000"/></bookViews>'
        f'<sheets>{"".join(wb_sheets)}</sheets>'
        '<calcPr calcId="191029" fullCalcOnLoad="1"/>'
        '</workbook>'
    )

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        zf.writestr("xl/styles.xml", build_styles_xml())
        for i, sh in enumerate(sheets, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", sh.to_xml(is_first=(i == 1)))


def build_workbook():
    with open(CLEAN_DIR / "verified_summary.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    kpis = data["kpis"]
    cats = data["by_category"]
    regs = data["by_region"]
    mo = data["monthly_trend"]
    discs = data["by_discount_band"]
    pays = data["by_payment_mode"]
    pareto = data["pareto"]
    wi = data["whatif_defaults"]
    dq = data["dq_log"]

    # =========================================================================
    # SHEET 3: Category_Region_Matrix
    # =========================================================================
    sh_mat = Sheet(
        "Category_Region_Matrix",
        col_widths={1: 24, 2: 11, 3: 11, 4: 13, 5: 14, 6: 13, 7: 13, 8: 13, 9: 13, 10: 12},
        freeze_row=0,
    )
    sh_mat.banner(
        "FY 2025 CATEGORY, REGION & MONTHLY PROFITABILITY BREAKDOWN",
        "All Profit Margins, Return Rates & Totals Computed via Live Formulas",
        10,
    )

    # Section 1: Category (rows 5..11; total = 11)
    sh_mat.section(4, "1. CATEGORY PERFORMANCE (FY 2025)", 10)
    hdrs = ["Category", "Orders", "Returned", "Return Rate %", "Net Sales", "COGS", "Discounts", "Return Cost", "Net Profit", "Margin %"]
    sh_mat.row_heights[5] = 26
    for idx, h in enumerate(hdrs, start=1):
        sh_mat.set_str(5, idx, h, S_HEADER)

    for i, c in enumerate(cats):
        r = 6 + i
        alt = (i % 2 == 1)
        sh_mat.set_str(r, 1, c["category"], S_TEXT_ALT if alt else S_TEXT)
        sh_mat.set_num(r, 2, c["orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_num(r, 3, c["returned_orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_formula(r, 4, f"IFERROR(C{r}/B{r},0)", round(c["return_rate_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        sh_mat.set_num(r, 5, c["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 6, c["cogs"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 7, c["discount_given"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 8, c["return_cost_leakage"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 9, c["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_formula(r, 10, f"IFERROR(I{r}/E{r},0)", round(c["profit_margin_pct"] / 100.0, 4), S_BAD_PCT if c["profit_margin_pct"] < 12 else (S_GOOD_PCT if c["profit_margin_pct"] >= 28 else (S_PCT_ALT if alt else S_PCT)))

    tot_cat = 6 + len(cats)  # row 11
    sh_mat.set_str(tot_cat, 1, "TOTAL CATEGORIES", S_TEXT_BOLD)
    for col_i, st_b, val in [
        (2, S_INT_BOLD, kpis["orders"]),
        (3, S_INT_BOLD, kpis["returned_orders"]),
        (5, S_CURR_BOLD, kpis["net_sales"]),
        (6, S_CURR_BOLD, kpis["cogs"]),
        (7, S_CURR_BOLD, kpis["discount_given"]),
        (8, S_CURR_BOLD, kpis["return_cost_leakage"]),
        (9, S_CURR_BOLD, kpis["net_profit"]),
    ]:
        cl = col_letter(col_i)
        sh_mat.set_formula(tot_cat, col_i, f"SUM({cl}6:{cl}{tot_cat-1})", val, st_b)
    sh_mat.set_formula(tot_cat, 4, f"IFERROR(C{tot_cat}/B{tot_cat},0)", round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_mat.set_formula(tot_cat, 10, f"IFERROR(I{tot_cat}/E{tot_cat},0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)

    # Section 2: Region (rows 13..19; total = 19)
    sh_mat.section(13, "2. REGIONAL PERFORMANCE (FY 2025)", 10)
    sh_mat.row_heights[14] = 26
    for idx, h in enumerate(["Region"] + hdrs[1:], start=1):
        sh_mat.set_str(14, idx, h, S_HEADER)

    for i, rg in enumerate(regs):
        r = 15 + i
        alt = (i % 2 == 1)
        sh_mat.set_str(r, 1, rg["region"], S_TEXT_ALT if alt else S_TEXT)
        sh_mat.set_num(r, 2, rg["orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_num(r, 3, rg["returned_orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_formula(r, 4, f"IFERROR(C{r}/B{r},0)", round(rg["return_rate_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        sh_mat.set_num(r, 5, rg["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 6, rg["cogs"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 7, rg["discount_given"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 8, rg["return_cost_leakage"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 9, rg["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_formula(r, 10, f"IFERROR(I{r}/E{r},0)", round(rg["profit_margin_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)

    tot_reg = 15 + len(regs)  # row 19
    sh_mat.set_str(tot_reg, 1, "TOTAL REGIONS", S_TEXT_BOLD)
    for col_i, st_b, val in [
        (2, S_INT_BOLD, kpis["orders"]),
        (3, S_INT_BOLD, kpis["returned_orders"]),
        (5, S_CURR_BOLD, kpis["net_sales"]),
        (6, S_CURR_BOLD, kpis["cogs"]),
        (7, S_CURR_BOLD, kpis["discount_given"]),
        (8, S_CURR_BOLD, kpis["return_cost_leakage"]),
        (9, S_CURR_BOLD, kpis["net_profit"]),
    ]:
        cl = col_letter(col_i)
        sh_mat.set_formula(tot_reg, col_i, f"SUM({cl}15:{cl}{tot_reg-1})", val, st_b)
    sh_mat.set_formula(tot_reg, 4, f"IFERROR(C{tot_reg}/B{tot_reg},0)", round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_mat.set_formula(tot_reg, 10, f"IFERROR(I{tot_reg}/E{tot_reg},0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)

    # Section 3: Monthly Trend (rows 21..35; total = 35)
    sh_mat.section(21, "3. 12-MONTH SALES, PROFIT & RETURN TREND (FY 2025)", 10)
    sh_mat.row_heights[22] = 26
    for idx, h in enumerate(["Month"] + hdrs[1:], start=1):
        sh_mat.set_str(22, idx, h, S_HEADER)

    for i, m in enumerate(mo):
        r = 23 + i
        alt = (i % 2 == 1)
        sh_mat.set_str(r, 1, m["month_label"], S_TEXT_ALT if alt else S_TEXT)
        sh_mat.set_num(r, 2, m["orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_num(r, 3, m["returned_orders"], S_INT_ALT if alt else S_INT)
        sh_mat.set_formula(r, 4, f"IFERROR(C{r}/B{r},0)", round(m["return_rate_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        sh_mat.set_num(r, 5, m["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 6, m["cogs"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 7, m["discount_given"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 8, m["return_cost_leakage"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_num(r, 9, m["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_mat.set_formula(r, 10, f"IFERROR(I{r}/E{r},0)", round(m["profit_margin_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)

    tot_mo = 23 + len(mo)  # row 35
    sh_mat.set_str(tot_mo, 1, "FY 2025 TOTAL", S_TEXT_BOLD)
    for col_i, st_b, val in [
        (2, S_INT_BOLD, kpis["orders"]),
        (3, S_INT_BOLD, kpis["returned_orders"]),
        (5, S_CURR_BOLD, kpis["net_sales"]),
        (6, S_CURR_BOLD, kpis["cogs"]),
        (7, S_CURR_BOLD, kpis["discount_given"]),
        (8, S_CURR_BOLD, kpis["return_cost_leakage"]),
        (9, S_CURR_BOLD, kpis["net_profit"]),
    ]:
        cl = col_letter(col_i)
        sh_mat.set_formula(tot_mo, col_i, f"SUM({cl}23:{cl}{tot_mo-1})", val, st_b)
    sh_mat.set_formula(tot_mo, 4, f"IFERROR(C{tot_mo}/B{tot_mo},0)", round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_mat.set_formula(tot_mo, 10, f"IFERROR(I{tot_mo}/E{tot_mo},0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)

    # =========================================================================
    # SHEET 4: Discount_Return_Analysis
    # =========================================================================
    sh_dr = Sheet(
        "Discount_Return_Analysis",
        col_widths={1: 26, 2: 11, 3: 12, 4: 13, 5: 14, 6: 13, 7: 13, 8: 12, 9: 30},
        freeze_row=0,
    )
    sh_dr.banner(
        "THE DISCOUNT TRAP & COD RETURN-RATE LEAKAGE ANALYSIS",
        "Proving Why 31%+ Discounts Destroy Profit (-14.6% Margin) & COD Orders Drive 24.7% Returns",
        9,
    )
    sh_dr.section(4, "1. PROFITABILITY BY DISCOUNT BAND (SHOWING NEGATIVE MARGIN ON 31%+ ORDERS)", 9)
    sh_dr.row_heights[5] = 26
    for idx, h in enumerate(["Discount Band", "Orders", "Order Share %", "Net Sales", "Discounts", "Net Profit", "Profit Margin %", "Return Rate %", "Pricing Recommendation"], start=1):
        sh_dr.set_str(5, idx, h, S_HEADER)

    for i, d in enumerate(discs):
        r = 6 + i
        alt = (i % 2 == 1)
        sh_dr.set_str(r, 1, d["discount_band"], S_TEXT_ALT if alt else S_TEXT)
        sh_dr.set_num(r, 2, d["orders"], S_INT_ALT if alt else S_INT)
        sh_dr.set_formula(r, 3, f"IFERROR(B{r}/$B$11,0)", round(d["order_share_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        sh_dr.set_num(r, 4, d["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_num(r, 5, d["discount_given"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_num(r, 6, d["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_formula(r, 7, f"IFERROR(F{r}/D{r},0)", round(d["profit_margin_pct"] / 100.0, 4), S_BAD_PCT if d["profit_margin_pct"] < 0 else (S_GOOD_PCT if d["profit_margin_pct"] >= 25 else (S_PCT_ALT if alt else S_PCT)))
        sh_dr.set_num(r, 8, round(d["return_rate_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        advice = "CAP IMMEDIATELY (Losing Money)" if d["profit_margin_pct"] < 0 else ("Limit to Flash Clearance" if d["profit_margin_pct"] < 12 else "Healthy Profit Zone")
        sh_dr.set_str(r, 9, advice, S_BAD if d["profit_margin_pct"] < 0 else (S_WARN if d["profit_margin_pct"] < 12 else S_GOOD))

    sh_dr.set_str(11, 1, "TOTAL ORDERS", S_TEXT_BOLD)
    sh_dr.set_formula(11, 2, "SUM(B6:B10)", kpis["orders"], S_INT_BOLD)
    sh_dr.set_formula(11, 3, "SUM(C6:C10)", 1.0, S_PCT_BOLD)
    sh_dr.set_formula(11, 4, "SUM(D6:D10)", kpis["net_sales"], S_CURR_BOLD)
    sh_dr.set_formula(11, 5, "SUM(E6:E10)", kpis["discount_given"], S_CURR_BOLD)
    sh_dr.set_formula(11, 6, "SUM(F6:F10)", kpis["net_profit"], S_CURR_BOLD)
    sh_dr.set_formula(11, 7, "IFERROR(F11/D11,0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_dr.set_num(11, 8, round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_dr.set_str(11, 9, "Capping 31%+ Discounts Unlocks Profit", S_TEXT_BOLD)

    sh_dr.section(13, "2. PAYMENT MODE RETURN RATE & LOGISTICS COST LEAKAGE", 9)
    sh_dr.row_heights[14] = 26
    for idx, h in enumerate(["Payment Mode", "Orders", "Returned", "Return Rate %", "Net Sales", "Return Cost", "Net Profit", "Margin %", "Checkout Action"], start=1):
        sh_dr.set_str(14, idx, h, S_HEADER)

    for i, pm in enumerate(pays):
        r = 15 + i
        alt = (i % 2 == 1)
        sh_dr.set_str(r, 1, pm["payment_mode"], S_TEXT_ALT if alt else S_TEXT)
        sh_dr.set_num(r, 2, pm["orders"], S_INT_ALT if alt else S_INT)
        sh_dr.set_num(r, 3, pm["returned_orders"], S_INT_ALT if alt else S_INT)
        sh_dr.set_formula(r, 4, f"IFERROR(C{r}/B{r},0)", round(pm["return_rate_pct"] / 100.0, 4), S_BAD_PCT if pm["return_rate_pct"] > 18 else (S_GOOD_PCT if pm["return_rate_pct"] < 8 else (S_PCT_ALT if alt else S_PCT)))
        sh_dr.set_num(r, 5, pm["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_num(r, 6, pm["return_cost_leakage"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_num(r, 7, pm["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_dr.set_formula(r, 8, f"IFERROR(G{r}/E{r},0)", round(pm["profit_margin_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        act = "Add OTP Verify / UPI 3% Nudge" if pm["payment_mode"] == "COD" else "Promote at Checkout"
        sh_dr.set_str(r, 9, act, S_BAD if pm["payment_mode"] == "COD" else S_GOOD)

    sh_dr.set_str(19, 1, "TOTAL PAYMENT MODES", S_TEXT_BOLD)
    sh_dr.set_formula(19, 2, "SUM(B15:B18)", kpis["orders"], S_INT_BOLD)
    sh_dr.set_formula(19, 3, "SUM(C15:C18)", kpis["returned_orders"], S_INT_BOLD)
    sh_dr.set_formula(19, 4, "IFERROR(C19/B19,0)", round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_dr.set_formula(19, 5, "SUM(E15:E18)", kpis["net_sales"], S_CURR_BOLD)
    sh_dr.set_formula(19, 6, "SUM(F15:F18)", kpis["return_cost_leakage"], S_CURR_BOLD)
    sh_dr.set_formula(19, 7, "SUM(G15:G18)", kpis["net_profit"], S_CURR_BOLD)
    sh_dr.set_formula(19, 8, "IFERROR(G19/E19,0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_dr.set_str(19, 9, "COD Drives Over Half of Return Losses", S_TEXT_BOLD)

    # =========================================================================
    # SHEET 2: Profit_Growth_Simulator (Editable Yellow Input Simulator)
    # =========================================================================
    sh_sim = Sheet(
        "Profit_Growth_Simulator",
        col_widths={1: 38, 2: 18, 3: 18, 4: 22, 5: 38},
        freeze_row=0,
    )
    sh_sim.banner(
        "WHAT-IF PROFIT GROWTH ADVISOR (EDITABLE ASSUMPTIONS)",
        "Adjust YELLOW cells (Column B) to simulate Discount Capping, COD-to-Prepaid Shift & VIP Repeat Buyer Growth",
        5,
    )
    sh_sim.section(4, "1. GROWTH ADVISOR ASSUMPTIONS (YELLOW CELLS)", 5)
    for idx, h in enumerate(["Growth Lever Parameter", "Input Value", "Addressable Pool", "Pool Source", "Execution Strategy"], start=1):
        sh_sim.set_str(5, idx, h, S_HEADER)

    sim_inputs = [
        ("1. Cap >30% Discounts (Recovery Share)", wi["cap_disc_recovery"], wi["pool_disc_recovery"], "Heavy-Disc Swing Pool", "Cap promo codes at 20% in checkout (stops -14.6% bleed)", S_INPUT_PCT),
        ("2. Shift COD Orders -> UPI/Prepaid %", wi["cod_shift_pct"], kpis["cod_return_cost_leakage"], "COD Return Cost Pool", "Offer small instant UPI perk + COD fee above $100", S_INPUT_PCT),
        ("3. Prepaid Return-Cost Savings Factor", wi["cod_savings_factor"], 0.0, "Conservative Efficiency", "Prepaid returns ~7% vs COD 24.7% (~70% cost cut)", S_INPUT_PCT),
        ("4. VIP Top-20% Repeat Order Uplift %", wi["vip_uplift_pct"], pareto["top_20_profit"], "Top 20% VIP Profit", "Personalized bundle & loyalty emails to top 396 buyers", S_INPUT_PCT),
        ("5. Checkout & Loyalty Program Cost ($)", wi["program_cost"], 0.0, "Annual Program Cost", "UPI checkout incentive + email automation setup", S_INPUT_CURR),
    ]
    for i, (lbl, inp, pool, src, strat, st_inp) in enumerate(sim_inputs):
        r = 6 + i
        alt = (i % 2 == 1)
        sh_sim.set_str(r, 1, lbl, S_TEXT_ALT if alt else S_TEXT)
        sh_sim.set_num(r, 2, inp, st_inp)
        if i == 1:
            sh_sim.set_formula(r, 3, "Discount_Return_Analysis!F15", pool, S_CURR_ALT if alt else S_CURR)
        elif pool > 0:
            sh_sim.set_num(r, 3, pool, S_CURR_ALT if alt else S_CURR)
        else:
            sh_sim.set_str(r, 3, "-", S_TEXT_ALT if alt else S_TEXT)
        sh_sim.set_str(r, 4, src, S_TEXT_ALT if alt else S_TEXT)
        sh_sim.set_str(r, 5, strat, S_TEXT_ALT if alt else S_TEXT)

    sh_sim.section(12, "2. SIMULATED PROFIT LIFT & MARGIN EXPANSION", 5)
    for idx, h in enumerate(["Impact Line Item", "Baseline", "Projected Impact", "Formula Logic", "Executive Takeaway"], start=1):
        sh_sim.set_str(13, idx, h, S_HEADER)

    res_rows = [
        ("1. Discount Cap Margin Recovery", wi["pool_disc_recovery"], wi["lever1_profit"], "B6*C6", "Turns loss-making 31%+ orders profitable", S_CURR),
        ("2. COD-to-Prepaid Return Savings", kpis["cod_return_cost_leakage"], wi["lever2_profit"], "C7*B7*B8", "Reduces reverse-logistics shipping losses", S_CURR),
        ("3. VIP Loyalty Repeat Profit Lift", pareto["top_20_profit"], wi["lever3_profit"], "C9*B9", f"Top 20% ({pareto['top_20_pct_customers']} buyers) drive {pareto['top_20_profit_share_pct']}% of profit", S_CURR),
        ("TOTAL GROSS PROFIT LIFT", 0.0, wi["gross_lift"], "SUM(C14:C16)", "Combined 3-lever profit gain", S_CURR_BOLD),
        ("Less: Program Investment", 0.0, wi["program_cost"], "B10", "Checkout nudge & loyalty campaign cost", S_CURR),
        ("NET INCREMENTAL PROFIT LIFT", 0.0, wi["net_lift"], "C17-C18", "Bottom-line net profit improvement", S_CURR_BOLD),
        ("Program ROI Multiple", 1.0, wi["roi_multiple"], "IFERROR(C19/C18,0)", "Net return per $1 invested", S_MULT_BOLD),
        ("New Total Net Profit", kpis["net_profit"], wi["projected_net_profit"], "B21+C19", "Baseline + Net Profit Lift", S_CURR_BOLD),
        ("Projected Net Profit Margin %", round(kpis["profit_margin_pct"] / 100.0, 4), round(wi["projected_margin_pct"] / 100.0, 4), "IFERROR(C21/Category_Region_Matrix!E11,0)", f"Expands margin from {kpis['profit_margin_pct']}% -> {wi['projected_margin_pct']}%", S_PCT_BOLD),
    ]
    for i, (lbl, b_val, c_val, fml, note, st_c) in enumerate(res_rows):
        r = 14 + i
        is_bold = st_c in (S_CURR_BOLD, S_MULT_BOLD, S_PCT_BOLD)
        sh_sim.set_str(r, 1, lbl, S_TEXT_BOLD if is_bold else S_TEXT)
        if lbl == "New Total Net Profit":
            sh_sim.set_formula(r, 2, "Category_Region_Matrix!I11", b_val, S_CURR)
        elif lbl == "Projected Net Profit Margin %":
            sh_sim.set_formula(r, 2, "Category_Region_Matrix!J11", b_val, S_PCT)
        elif b_val > 0 and lbl != "Program ROI Multiple":
            sh_sim.set_num(r, 2, b_val, S_CURR)
        else:
            sh_sim.set_str(r, 2, "-", S_TEXT)
        sh_sim.set_formula(r, 3, fml, c_val, st_c)
        sh_sim.set_str(r, 4, f"={fml}", S_TEXT)
        sh_sim.set_str(r, 5, note, S_TEXT_BOLD if is_bold else S_TEXT)

    # =========================================================================
    # SHEET 5: Data_Cleaning_Log
    # =========================================================================
    sh_dq = Sheet(
        "Data_Cleaning_Log",
        col_widths={1: 24, 2: 14, 3: 14, 4: 16, 5: 14, 6: 64},
        freeze_row=5,
    )
    sh_dq.banner(
        "DATA FILTERING & CLEANING AUDIT LOG",
        "Automated Filtering of Duplicates, Cancelled/Failed Orders, QA Test Accounts & Negative-Qty Glitches",
        6,
    )
    sh_dq.row_heights[5] = 26
    for idx, h in enumerate(["Source CSV Table", "Raw Rows", "Clean Rows", "Filtered Out", "Clean Pass %", "Filtering & Standardization Summary"], start=1):
        sh_dq.set_str(5, idx, h, S_HEADER)

    for i, item in enumerate(dq):
        r = 6 + i
        alt = (i % 2 == 1)
        pr = round(item["clean_rows"] / item["raw_rows"], 4) if item["raw_rows"] else 1.0
        sh_dq.set_str(r, 1, item["source_table"], S_TEXT_ALT if alt else S_TEXT)
        sh_dq.set_num(r, 2, item["raw_rows"], S_INT_ALT if alt else S_INT)
        sh_dq.set_num(r, 3, item["clean_rows"], S_INT_ALT if alt else S_INT)
        sh_dq.set_formula(r, 4, f"B{r}-C{r}", item["filtered_out"], S_INT_ALT if alt else S_INT)
        sh_dq.set_formula(r, 5, f"IFERROR(C{r}/B{r},0)", pr, S_PCT_ALT if alt else S_PCT)
        sh_dq.set_str(r, 6, item["cleaning_summary"], S_TEXT_ALT if alt else S_TEXT)

    tot_dq = 6 + len(dq)  # row 9
    sh_dq.set_str(tot_dq, 1, "TOTAL PIPELINE", S_TEXT_BOLD)
    sh_dq.set_formula(tot_dq, 2, f"SUM(B6:B{tot_dq-1})", kpis["raw_total_rows"], S_INT_BOLD)
    sh_dq.set_formula(tot_dq, 3, f"SUM(C6:C{tot_dq-1})", kpis["clean_total_rows"], S_INT_BOLD)
    sh_dq.set_formula(tot_dq, 4, f"B{tot_dq}-C{tot_dq}", kpis["filtered_out_rows"], S_INT_BOLD)
    sh_dq.set_formula(tot_dq, 5, f"IFERROR(C{tot_dq}/B{tot_dq},0)", round(kpis["clean_total_rows"] / kpis["raw_total_rows"], 4), S_PCT_BOLD)
    sh_dq.set_str(tot_dq, 6, "100% Clean Referential Integrity Verified in SQLite", S_TEXT_BOLD)

    # =========================================================================
    # SHEET 1: Executive_Summary (First Tab)
    # =========================================================================
    sh_exec = Sheet(
        "Executive_Summary",
        col_widths={1: 24, 2: 11, 3: 12, 4: 14, 5: 13, 6: 13, 7: 13, 8: 12, 9: 12, 10: 14},
        freeze_row=0,
    )
    sh_exec.banner(
        "RETAILPULSE E-COMMERCE — SALES, DISCOUNT & PROFIT GROWTH ANALYZER",
        f"FY 2025 Audit ({kpis['raw_total_rows']:,} Raw Rows -> {kpis['orders']:,} Clean Orders) | SQL + Excel + Power BI + Python",
        10,
    )
    sh_exec.section(4, "1. EXECUTIVE HEADLINE KPIs (DYNAMICALLY LINKED)", 10)
    sh_exec.row_heights[5] = 22
    sh_exec.row_heights[6] = 28

    cards = [
        (1, 2, "Total Net Sales", "Category_Region_Matrix!E11", kpis["net_sales"], S_KPI_VAL_CURR),
        (3, 4, "Total Net Profit", "Category_Region_Matrix!I11", kpis["net_profit"], S_KPI_VAL_CURR),
        (5, 6, "Blended Profit Margin", "Category_Region_Matrix!J11", round(kpis["profit_margin_pct"] / 100.0, 4), S_KPI_VAL_PCT),
        (7, 8, "Order Return Rate", "Category_Region_Matrix!D11", round(kpis["return_rate_pct"] / 100.0, 4), S_KPI_VAL_PCT),
        (9, 10, "Simulated Profit Lift", "Profit_Growth_Simulator!C19", wi["net_lift"], S_KPI_VAL_CURR),
    ]
    for c1, c2, lbl, fml, val, st_v in cards:
        for c in range(c1, c2 + 1):
            sh_exec.set_str(5, c, lbl if c == c1 else "", S_KPI_LBL)
            if c == c1:
                sh_exec.set_formula(6, c, fml, val, st_v)
            else:
                sh_exec.set_str(6, c, "", st_v)
        sh_exec.merge(5, c1, 5, c2)
        sh_exec.merge(6, c1, 6, c2)

    sh_exec.section(8, "2. CATEGORY PROFITABILITY SUMMARY (LINKED TO CATEGORY_REGION_MATRIX)", 10)
    sh_exec.row_heights[9] = 26
    for idx, h in enumerate(["Category", "Orders", "Returned", "Return Rate %", "Net Sales", "Discounts", "Return Cost", "Net Profit", "Profit Margin %", "Action Tier"], start=1):
        sh_exec.set_str(9, idx, h, S_HEADER)

    for i, c in enumerate(cats):
        r = 10 + i
        src = 6 + i
        alt = (i % 2 == 1)
        sh_exec.set_formula(r, 1, f"Category_Region_Matrix!A{src}", c["category"], S_TEXT_ALT if alt else S_TEXT)
        sh_exec.set_formula(r, 2, f"Category_Region_Matrix!B{src}", c["orders"], S_INT_ALT if alt else S_INT)
        sh_exec.set_formula(r, 3, f"Category_Region_Matrix!C{src}", c["returned_orders"], S_INT_ALT if alt else S_INT)
        sh_exec.set_formula(r, 4, f"Category_Region_Matrix!D{src}", round(c["return_rate_pct"] / 100.0, 4), S_PCT_ALT if alt else S_PCT)
        sh_exec.set_formula(r, 5, f"Category_Region_Matrix!E{src}", c["net_sales"], S_CURR_ALT if alt else S_CURR)
        sh_exec.set_formula(r, 6, f"Category_Region_Matrix!G{src}", c["discount_given"], S_CURR_ALT if alt else S_CURR)
        sh_exec.set_formula(r, 7, f"Category_Region_Matrix!H{src}", c["return_cost_leakage"], S_CURR_ALT if alt else S_CURR)
        sh_exec.set_formula(r, 8, f"Category_Region_Matrix!I{src}", c["net_profit"], S_CURR_ALT if alt else S_CURR)
        sh_exec.set_formula(r, 9, f"Category_Region_Matrix!J{src}", round(c["profit_margin_pct"] / 100.0, 4), S_BAD_PCT if c["profit_margin_pct"] < 12 else (S_GOOD_PCT if c["profit_margin_pct"] >= 28 else (S_PCT_ALT if alt else S_PCT)))
        tier = "Fix Over-Discounting" if c["profit_margin_pct"] < 12 else ("Cut Apparel COD Returns" if c["return_rate_pct"] > 14 else "Scale Star Category")
        sh_exec.set_str(r, 10, tier, S_BAD if c["profit_margin_pct"] < 12 else (S_WARN if c["return_rate_pct"] > 14 else S_GOOD))

    sh_exec.set_str(15, 1, "TOTAL / BLENDED", S_TEXT_BOLD)
    for col_i, st_b, val in [(2, S_INT_BOLD, kpis["orders"]), (3, S_INT_BOLD, kpis["returned_orders"]), (5, S_CURR_BOLD, kpis["net_sales"]), (6, S_CURR_BOLD, kpis["discount_given"]), (7, S_CURR_BOLD, kpis["return_cost_leakage"]), (8, S_CURR_BOLD, kpis["net_profit"])]:
        cl = col_letter(col_i)
        sh_exec.set_formula(15, col_i, f"SUM({cl}10:{cl}14)", val, st_b)
    sh_exec.set_formula(15, 4, "IFERROR(C15/B15,0)", round(kpis["return_rate_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_exec.set_formula(15, 9, "IFERROR(H15/E15,0)", round(kpis["profit_margin_pct"] / 100.0, 4), S_PCT_BOLD)
    sh_exec.set_str(15, 10, "3 Growth Levers Identified", S_TEXT_BOLD)

    sh_exec.section(17, "3. TOP 4 GROWTH & PROFIT RECOMMENDATIONS FOR LEADERSHIP", 10)
    recs = [
        f"1. Stop the Discount Trap: {kpis['heavy_discount_orders']:,} orders with 31%+ discounts lost ${abs(kpis['heavy_discount_net_profit']):,.0f} net profit (-14.6% margin), heavily concentrated in Home & Furniture and Appliances. Cap promo codes at 20%.",
        f"2. Reduce COD Return Leakage: COD orders return at {pays[0]['return_rate_pct']}% (${kpis['cod_return_cost_leakage']:,.0f} wasted shipping cost) vs {pays[3]['return_rate_pct']}% for UPI. Add a small prepaid checkout incentive & OTP verification on COD.",
        f"3. Double Down on VIP Repeat Buyers: The top 20% ({pareto['top_20_pct_customers']} customers) drive {pareto['top_20_profit_share_pct']}% of total Net Profit (${pareto['top_20_profit']:,.0f}). Launch targeted Beauty & Electronics bundles.",
        f"4. Projected Financial Impact: Executing all 3 levers projects +${wi['net_lift']:,.0f} net profit lift ({wi['roi_multiple']}x ROI), expanding blended margin from {kpis['profit_margin_pct']}% -> {wi['projected_margin_pct']}%."
    ]
    for idx, rec in enumerate(recs):
        rr = 18 + idx
        sh_exec.row_heights[rr] = 22
        sh_exec.set_str(rr, 1, rec, S_NOTE)
        sh_exec.merge(rr, 1, rr, 10)

    sheets = [sh_exec, sh_sim, sh_mat, sh_dr, sh_dq]
    out_file = EXCEL_DIR / "RetailPulse_Sales_Growth_Analyzer.xlsx"
    write_xlsx(sheets, out_file)
    print(f"Created Excel workbook: {out_file} ({out_file.stat().st_size:,} bytes, {len(sheets)} sheets)")


if __name__ == "__main__":
    build_workbook()
