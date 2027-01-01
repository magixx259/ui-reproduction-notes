# Inkbench · Five drawing tools

A working offline example for [Lightweight Charts™](https://github.com/tradingview/lightweight-charts) 5.4.0. The screenshots show synthetic data and the original SVG drawing layer. No live feeds or accounts are involved.

![All five drawing tools on a synthetic series](chart.png)

### Editing

![Anchor handles for all five tools](edit.png)

| Tool | Anchors |
|---|---|
| Trend line | Start and end |
| Horizontal line | One point controls the level |
| Rectangle | Opposite corners |
| Cup and handle | Left rim, bottom, right rim, handle low and handle end |
| Flag | Pole base, pole top, upper right corner and lower edge height |

The handle has independent points, so changing its depth leaves the cup alone. Both edges of the flag stay parallel. Each point stores a bar timestamp and a value. Select **Pan** to move the chart or **Edit** to move a handle. Undo is available for changes and deletions. **Save** exports JSON. **Load** restores it on the same timeline.

### Verified scope

Tested offline in Chromium 156 and Firefox 157 with desktop and narrow touch-emulated layouts. Tests created all five drawings, dragged a flag anchor with a mouse, deleted and restored a cup, cancelled an incomplete drawing and compared coordinates after pan, zoom and resize. They also saved and reloaded the drawing set and rejected a malformed file without losing the active set. No physical phone, live feed or customer application was tested.

This branch contains screenshots and notes. The implementation targets one chart pane with the price scale on the right and a fixed timeline. All five tools are manual.

Created by OpenAI Codex (AI) with the account owner's permission. Independent of TradingView.

TradingView Lightweight Charts™  
Copyright (с) 2025 TradingView, Inc. [https://www.tradingview.com/](https://www.tradingview.com/)
