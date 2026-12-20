# Charts

Use charts for change over time and comparisons the reader should see at a glance. `scripts/analyze.py --chart` draws a simple line chart; for more, write matplotlib code (install with `pip install matplotlib`) and follow these rules.

**Form**
- Change over time: line chart, years on the x-axis at their real spacing. Comparing a few values: horizontal bar chart. Before/after for many items: a dumbbell chart (two dots joined by a line), changed items first.
- One y-axis per chart. Never two scales on one chart. To compare series with different units or sizes, index them (e.g. 2022 = 100) or draw two charts side by side.
- One message per chart, said in the title: "增城在园幼儿 2022 年后连降三年" rather than "在园幼儿数".

**Missing years and definition changes**
- Do not draw a solid line across years with no data. Use a dashed connector and a light grey band labelled 未公开 / not published, and say so in the notes.
- Mark a definition break (e.g. 全年出生人口 → 户籍出生人口) on the chart and in the limitations.
- Back-calculated or transcribed values are labelled as such.

**Colour and labels**
- Colour-blind-safe pair for two series: blue `#257de0` and orange `#f47230`; add grey `#8a8a8a` for a reference series. Text in near-black `#191919` and grey `#666666`, never in the series colour.
- Label lines directly at their ends; add a legend only when there are two or more series that direct labels cannot name clearly. No legend for a single series.
- Label only the values that matter (first, last, peak), not every point. Light grid, thin 2 px lines, markers at least 8 px.

**Chinese text**
- Set a CJK font before drawing: Microsoft YaHei on Windows, PingFang SC or Hiragino Sans GB on macOS, Noto Sans CJK SC on Linux. Set `axes.unicode_minus = False` so minus signs render.
- Save PNG at 200 dpi or more.

**Source line**
- Every chart carries a source line under it: `来源：[S13]–[S16] 增城区统计公报` and the same in the caption of the report, with each `[S#]` linked.

**Check**
- Open the PNG and look at it: overlapping labels, legend covering data, cut-off text, wrong years.
- Every plotted number is in the tidy CSV with its source ID.
