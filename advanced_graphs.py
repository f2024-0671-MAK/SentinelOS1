import time
import pyqtgraph as pg

from collections import deque
from PyQt6.QtGui import QColor


class AdvancedGraphs:

    def __init__(self, dashboard):

        self.dashboard = dashboard

        self.timestamps = deque(maxlen=30)

        self.setup_graphs()

    def setup_graphs(self):

        cpu_graph = self.dashboard.cpu_graph
        ram_graph = self.dashboard.ram_graph

        for graph in [cpu_graph, ram_graph]:

            graph.setBackground("#1E293B")

            graph.showGrid(
                x=True,
                y=True,
                alpha=0.15
            )

            graph.setMouseEnabled(
                x=False,
                y=False
            )

            graph.setMenuEnabled(False)
            graph.hideButtons()

            graph.setLabel(
                "bottom",
                "Seconds",
                color="#94A3B8"
            )

            graph.setLabel(
                "left",
                "Usage (%)",
                color="#94A3B8"
            )

            graph.getAxis("bottom").setTextPen(
                "#94A3B8"
            )

            graph.getAxis("left").setTextPen(
                "#94A3B8"
            )

            graph.setXRange(
                -60, 0, padding=0
            )

        # CPU graph styling
        self.dashboard.cpu_curve.setPen(
            pg.mkPen("#38BDF8", width=3)
        )

        self.dashboard.cpu_curve.setFillLevel(0)

        self.dashboard.cpu_curve.setBrush(
            pg.mkBrush(QColor(56, 189, 248, 55))
        )

        # RAM graph styling
        self.dashboard.ram_curve.setPen(
            pg.mkPen("#22C55E", width=3)
        )

        self.dashboard.ram_curve.setFillLevel(0)

        self.dashboard.ram_curve.setBrush(
            pg.mkBrush(QColor(34, 197, 94, 55))
        )

    def update(self):

        current_time = time.monotonic()

        self.timestamps.append(current_time)

        count = min(
            len(self.timestamps),
            len(self.dashboard.cpu_history),
            len(self.dashboard.ram_history)
        )

        if count == 0:
            return

        x_values = [
            t - current_time
            for t in list(self.timestamps)[-count:]
        ]

        cpu_values = self.dashboard.cpu_history[-count:]
        ram_values = self.dashboard.ram_history[-count:]

        # Update CPU graph
        self.dashboard.cpu_curve.setData(
            x_values,
            cpu_values
        )

        # Update RAM graph
        self.dashboard.ram_curve.setData(
            x_values,
            ram_values
        )

        cpu_peak = max(cpu_values)
        ram_peak = max(ram_values)

        cpu_current = cpu_values[-1]
        ram_current = ram_values[-1]

        # Automatically adjust graph scale
        cpu_scale = min(
            100,
            max(5, cpu_peak * 1.3)
        )

        ram_scale = min(
            100,
            max(15, ram_peak * 1.3)
        )

        self.dashboard.cpu_graph.setYRange(
            0, cpu_scale, padding=0
        )

        self.dashboard.ram_graph.setYRange(
            0, ram_scale, padding=0
        )

        # Live CPU statistics
        self.dashboard.cpu_graph.setTitle(
            f"CPU Activity | Current: {cpu_current:.1f}%"
            f" | Peak: {cpu_peak:.1f}%",
            color="#38BDF8",
            size="12pt"
        )

        # Live RAM statistics
        self.dashboard.ram_graph.setTitle(
            f"Memory Activity | Current: {ram_current:.1f}%"
            f" | Peak: {ram_peak:.1f}%",
            color="#22C55E",
            size="12pt"
        )
