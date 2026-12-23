import sys
import argparse

import pandas as pd

from matplotlib.backends.backend_qtagg import FigureCanvas
from matplotlib.backends.backend_qtagg import (
    NavigationToolbar2QT as NavigationToolbar
)
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.widgets import RectangleSelector

from PyQt6 import QtCore, QtWidgets
from PyQt6.QtWidgets import QGridLayout, QComboBox, QSlider, QLabel


class ApplicationWindow(QtWidgets.QMainWindow):

    def __init__(
        self,
        df,
        x_attr1,
        y_attr1,
        size_attr1,
        color_attr1,
        x_attr2,
        y_attr2,
        size_attr2,
        color_attr2
    ):

        super().__init__()

        self.df = df

        self.numeric_columns = self.df.select_dtypes(
            include="number"
        ).columns.tolist()

        self.country_column = self.find_country_column()

        self.x_attr1 = x_attr1
        self.y_attr1 = y_attr1
        self.size_attr1 = size_attr1
        self.color_attr1 = color_attr1

        self.x_attr2 = x_attr2
        self.y_attr2 = y_attr2
        self.size_attr2 = size_attr2
        self.color_attr2 = color_attr2

        self.s_min = 20
        self.s_max = 500

        self.size_scale1 = 5
        self.size_scale2 = 5

        self.colorbar1 = None
        self.colorbar2 = None

        self.selected_indices = set()
        self.hovered_index = None

        self.scatter1_unselected = None
        self.scatter1_selected = None
        self.scatter1_hovered = None

        self.scatter2_unselected = None
        self.scatter2_selected = None
        self.scatter2_hovered = None

        self.scatter1_unselected_indices = []
        self.scatter1_selected_indices = []
        self.scatter1_hovered_indices = []

        self.scatter2_unselected_indices = []
        self.scatter2_selected_indices = []
        self.scatter2_hovered_indices = []

        self.annot1 = None
        self.annot2 = None

        self.main_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.main_widget)

        self.mpl_canvas = FigureCanvas(
            Figure(figsize=(14, 6))
        )

        self.mpl_canvas.setFixedWidth(1400)
        self.mpl_canvas.setFixedHeight(650)

        self.x_dropdown1 = QComboBox(self.main_widget)
        self.y_dropdown1 = QComboBox(self.main_widget)
        self.size_dropdown1 = QComboBox(self.main_widget)
        self.color_dropdown1 = QComboBox(self.main_widget)

        for column in self.numeric_columns:
            self.x_dropdown1.addItem(column)
            self.y_dropdown1.addItem(column)
            self.size_dropdown1.addItem(column)
            self.color_dropdown1.addItem(column)

        self.x_dropdown1.setCurrentText(self.x_attr1)
        self.y_dropdown1.setCurrentText(self.y_attr1)
        self.size_dropdown1.setCurrentText(self.size_attr1)
        self.color_dropdown1.setCurrentText(self.color_attr1)

        self.slider1 = QSlider(self.main_widget)
        self.slider1.setOrientation(
            QtCore.Qt.Orientation.Horizontal
        )
        self.slider1.setMinimum(1)
        self.slider1.setMaximum(10)
        self.slider1.setValue(self.size_scale1)

        self.x_dropdown2 = QComboBox(self.main_widget)
        self.y_dropdown2 = QComboBox(self.main_widget)
        self.size_dropdown2 = QComboBox(self.main_widget)
        self.color_dropdown2 = QComboBox(self.main_widget)

        for column in self.numeric_columns:
            self.x_dropdown2.addItem(column)
            self.y_dropdown2.addItem(column)
            self.size_dropdown2.addItem(column)
            self.color_dropdown2.addItem(column)

        self.x_dropdown2.setCurrentText(self.x_attr2)
        self.y_dropdown2.setCurrentText(self.y_attr2)
        self.size_dropdown2.setCurrentText(self.size_attr2)
        self.color_dropdown2.setCurrentText(self.color_attr2)

        self.slider2 = QSlider(self.main_widget)
        self.slider2.setOrientation(
            QtCore.Qt.Orientation.Horizontal
        )
        self.slider2.setMinimum(1)
        self.slider2.setMaximum(10)
        self.slider2.setValue(self.size_scale2)

        layout = QGridLayout(self.main_widget)

        layout.addWidget(
            NavigationToolbar(self.mpl_canvas, self),
            0, 0, 1, 12
        )

        layout.addWidget(
            self.mpl_canvas,
            1, 0, 8, 12
        )

        layout.addWidget(
            QLabel("Chart 1 X"),
            9, 0, 1, 1
        )

        layout.addWidget(
            self.x_dropdown1,
            9, 1, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 1 Y"),
            10, 0, 1, 1
        )

        layout.addWidget(
            self.y_dropdown1,
            10, 1, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 1 Size"),
            11, 0, 1, 1
        )

        layout.addWidget(
            self.size_dropdown1,
            11, 1, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 1 Color"),
            12, 0, 1, 1
        )

        layout.addWidget(
            self.color_dropdown1,
            12, 1, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 1 Bubble Size"),
            13, 0, 1, 1
        )

        layout.addWidget(
            self.slider1,
            13, 1, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 2 X"),
            9, 6, 1, 1
        )

        layout.addWidget(
            self.x_dropdown2,
            9, 7, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 2 Y"),
            10, 6, 1, 1
        )

        layout.addWidget(
            self.y_dropdown2,
            10, 7, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 2 Size"),
            11, 6, 1, 1
        )

        layout.addWidget(
            self.size_dropdown2,
            11, 7, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 2 Color"),
            12, 6, 1, 1
        )

        layout.addWidget(
            self.color_dropdown2,
            12, 7, 1, 2
        )

        layout.addWidget(
            QLabel("Chart 2 Bubble Size"),
            13, 6, 1, 1
        )

        layout.addWidget(
            self.slider2,
            13, 7, 1, 2
        )

        self.ax1 = self.mpl_canvas.figure.add_subplot(
            1, 2, 1
        )

        self.ax2 = self.mpl_canvas.figure.add_subplot(
            1, 2, 2
        )

        self.create_plot1()
        self.create_plot2()
        self.create_selectors()

        self.mpl_canvas.mpl_connect(
            "motion_notify_event",
            self.on_hover
        )

        self.mpl_canvas.mpl_connect(
            "figure_leave_event",
            self.on_figure_leave
        )

        self.x_dropdown1.currentIndexChanged.connect(
            self.update_data1
        )

        self.y_dropdown1.currentIndexChanged.connect(
            self.update_data1
        )

        self.size_dropdown1.currentIndexChanged.connect(
            self.update_data1
        )

        self.color_dropdown1.currentIndexChanged.connect(
            self.update_data1
        )

        self.x_dropdown2.currentIndexChanged.connect(
            self.update_data2
        )

        self.y_dropdown2.currentIndexChanged.connect(
            self.update_data2
        )

        self.size_dropdown2.currentIndexChanged.connect(
            self.update_data2
        )

        self.color_dropdown2.currentIndexChanged.connect(
            self.update_data2
        )

        self.slider1.valueChanged.connect(
            self.update_size1
        )

        self.slider2.valueChanged.connect(
            self.update_size2
        )

        self.mpl_canvas.draw_idle()

    def find_country_column(self):

        candidate_columns = [
            "country",
            "Country",
            "country_name",
            "Country Name",
            "Country_Name",
            "name",
            "Name"
        ]

        for column in candidate_columns:
            if column in self.df.columns:
                return column

        return None

    def calculate_bubble_sizes(self, size_values, scale):

        v_min = size_values.min()
        v_max = size_values.max()

        if pd.isna(v_min) or pd.isna(v_max):
            return pd.Series(
                self.s_min * (scale / 5),
                index=self.df.index
            )

        if v_max == v_min:
            return pd.Series(
                self.s_min * (scale / 5),
                index=self.df.index
            )

        normalized_values = (
            (size_values - v_min) / (v_max - v_min)
        )

        base_size = (
            (1 - normalized_values) * self.s_min
            + normalized_values * self.s_max
        )

        return base_size * (scale / 5)

    def create_size_legend_handles(
        self,
        size_values,
        scale
    ):

        v_min = size_values.min()
        v_max = size_values.max()

        legend_values = [
            size_values.min(),
            size_values.median(),
            size_values.max()
        ]

        size_handles = []

        for value in legend_values:

            if pd.isna(v_min) or pd.isna(v_max) or v_max == v_min:
                marker_area = self.s_min * (scale / 5)
            else:
                normalized_value = (
                    (value - v_min) / (v_max - v_min)
                )

                marker_area = (
                    (1 - normalized_value) * self.s_min
                    + normalized_value * self.s_max
                )

                marker_area *= scale / 5

            size_handles.append(
                Line2D(
                    [],
                    [],
                    marker="o",
                    linestyle="",
                    markersize=marker_area ** 0.5,
                    markerfacecolor="white",
                    markeredgecolor="black",
                    label=f"{value:,.0f}"
                )
            )

        return size_handles

    def create_plot1(self):

        x = self.df[self.x_attr1]
        y = self.df[self.y_attr1]
        size = self.df[self.size_attr1]
        color = self.df[self.color_attr1]

        bubble_size = self.calculate_bubble_sizes(
            size,
            self.size_scale1
        )

        selected_mask = self.df.index.isin(
            self.selected_indices
        )

        hovered_mask = self.df.index == self.hovered_index

        normal_mask = ~selected_mask & ~hovered_mask
        brushed_mask = selected_mask & ~hovered_mask

        self.scatter1_unselected_indices = (
            self.df.index[normal_mask].tolist()
        )

        self.scatter1_selected_indices = (
            self.df.index[brushed_mask].tolist()
        )

        self.scatter1_hovered_indices = (
            self.df.index[hovered_mask].tolist()
        )

        self.scatter1_unselected = self.ax1.scatter(
            x[normal_mask],
            y[normal_mask],
            c=color[normal_mask],
            s=bubble_size[normal_mask],
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=0.15
        )

        self.scatter1_selected = self.ax1.scatter(
            x[brushed_mask],
            y[brushed_mask],
            c=color[brushed_mask],
            s=bubble_size[brushed_mask],
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=1.0,
            edgecolors="black",
            linewidths=2
        )

        self.scatter1_hovered = self.ax1.scatter(
            x[hovered_mask],
            y[hovered_mask],
            c=color[hovered_mask],
            s=bubble_size[hovered_mask] * 1.25,
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=1.0,
            edgecolors="red",
            linewidths=3,
            zorder=10
        )

        self.ax1.set_xlabel(self.x_attr1)
        self.ax1.set_ylabel(self.y_attr1)

        self.ax1.set_title(
            f"{self.y_attr1} vs. {self.x_attr1}\n"
            f"(Color: {self.color_attr1}, "
            f"Size: {self.size_attr1})"
        )

        self.colorbar1 = self.mpl_canvas.figure.colorbar(
            self.scatter1_unselected,
            ax=self.ax1
        )

        self.colorbar1.set_label(
            self.color_attr1
        )

        size_handles = self.create_size_legend_handles(
            size,
            self.size_scale1
        )

        self.ax1.legend(
            handles=size_handles,
            title=self.size_attr1,
            loc="best"
        )

        self.annot1 = self.ax1.annotate(
            "",
            xy=(0, 0),
            xytext=(15, 15),
            textcoords="offset points",
            bbox=dict(
                boxstyle="round,pad=0.5",
                fc="white",
                ec="black",
                alpha=0.95
            ),
            arrowprops=dict(
                arrowstyle="->",
                color="black"
            ),
            zorder=20
        )

        self.annot1.set_visible(False)

    def create_plot2(self):

        x = self.df[self.x_attr2]
        y = self.df[self.y_attr2]
        size = self.df[self.size_attr2]
        color = self.df[self.color_attr2]

        bubble_size = self.calculate_bubble_sizes(
            size,
            self.size_scale2
        )

        selected_mask = self.df.index.isin(
            self.selected_indices
        )

        hovered_mask = self.df.index == self.hovered_index

        normal_mask = ~selected_mask & ~hovered_mask
        brushed_mask = selected_mask & ~hovered_mask

        self.scatter2_unselected_indices = (
            self.df.index[normal_mask].tolist()
        )

        self.scatter2_selected_indices = (
            self.df.index[brushed_mask].tolist()
        )

        self.scatter2_hovered_indices = (
            self.df.index[hovered_mask].tolist()
        )

        self.scatter2_unselected = self.ax2.scatter(
            x[normal_mask],
            y[normal_mask],
            c=color[normal_mask],
            s=bubble_size[normal_mask],
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=0.15
        )

        self.scatter2_selected = self.ax2.scatter(
            x[brushed_mask],
            y[brushed_mask],
            c=color[brushed_mask],
            s=bubble_size[brushed_mask],
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=1.0,
            edgecolors="black",
            linewidths=2
        )

        self.scatter2_hovered = self.ax2.scatter(
            x[hovered_mask],
            y[hovered_mask],
            c=color[hovered_mask],
            s=bubble_size[hovered_mask] * 1.25,
            cmap="viridis",
            vmin=color.min(),
            vmax=color.max(),
            alpha=1.0,
            edgecolors="red",
            linewidths=3,
            zorder=10
        )

        self.ax2.set_xlabel(self.x_attr2)
        self.ax2.set_ylabel(self.y_attr2)

        self.ax2.set_title(
            f"{self.y_attr2} vs. {self.x_attr2}\n"
            f"(Color: {self.color_attr2}, "
            f"Size: {self.size_attr2})"
        )

        self.colorbar2 = self.mpl_canvas.figure.colorbar(
            self.scatter2_unselected,
            ax=self.ax2
        )

        self.colorbar2.set_label(
            self.color_attr2
        )

        size_handles = self.create_size_legend_handles(
            size,
            self.size_scale2
        )

        self.ax2.legend(
            handles=size_handles,
            title=self.size_attr2,
            loc="best"
        )

        self.annot2 = self.ax2.annotate(
            "",
            xy=(0, 0),
            xytext=(15, 15),
            textcoords="offset points",
            bbox=dict(
                boxstyle="round,pad=0.5",
                fc="white",
                ec="black",
                alpha=0.95
            ),
            arrowprops=dict(
                arrowstyle="->",
                color="black"
            ),
            zorder=20
        )

        self.annot2.set_visible(False)

    def create_selectors(self):

        self.selector1 = RectangleSelector(
            self.ax1,
            self.on_select1,
            useblit=True,
            button=[1],
            minspanx=5,
            minspany=5,
            spancoords="pixels",
            interactive=False
        )

        self.selector2 = RectangleSelector(
            self.ax2,
            self.on_select2,
            useblit=True,
            button=[1],
            minspanx=5,
            minspany=5,
            spancoords="pixels",
            interactive=False
        )

    def format_value(self, value):

        if pd.isna(value):
            return "N/A"

        if isinstance(value, int):
            return f"{value:,}"

        if isinstance(value, float):
            return f"{value:,.4g}"

        return str(value)

    def format_tooltip(self, row_index):

        row = self.df.loc[row_index]

        if self.country_column is None:
            country_name = f"Row {row_index}"
        else:
            country_name = str(
                row[self.country_column]
            )

        tooltip_attributes = []

        for attribute in [
            self.x_attr1,
            self.y_attr1,
            self.size_attr1,
            self.color_attr1,
            self.x_attr2,
            self.y_attr2,
            self.size_attr2,
            self.color_attr2
        ]:
            if attribute not in tooltip_attributes:
                tooltip_attributes.append(attribute)

        lines = [country_name]

        for attribute in tooltip_attributes:
            value = row[attribute]

            lines.append(
                f"{attribute}: {self.format_value(value)}"
            )

        return "\n".join(lines)

    def show_tooltip(
        self,
        annotation,
        row_index,
        x_attribute,
        y_attribute
    ):

        x_value = self.df.loc[row_index, x_attribute]
        y_value = self.df.loc[row_index, y_attribute]

        annotation.xy = (
            x_value,
            y_value
        )

        annotation.set_text(
            self.format_tooltip(row_index)
        )

        annotation.set_visible(True)

    def hide_tooltips(self):

        changed = False

        if (
            self.annot1 is not None
            and self.annot1.get_visible()
        ):
            self.annot1.set_visible(False)
            changed = True

        if (
            self.annot2 is not None
            and self.annot2.get_visible()
        ):
            self.annot2.set_visible(False)
            changed = True

        return changed

    def find_hovered_index(
        self,
        event,
        scatter_groups
    ):

        for scatter, dataframe_indices in scatter_groups:

            if scatter is None:
                continue

            if len(dataframe_indices) == 0:
                continue

            contains, details = scatter.contains(event)

            if contains and len(details["ind"]) > 0:
                local_index = details["ind"][0]

                return dataframe_indices[local_index]

        return None

    def on_hover(self, event):

        if event.inaxes == self.ax1:

            row_index = self.find_hovered_index(
                event,
                [
                    (
                        self.scatter1_hovered,
                        self.scatter1_hovered_indices
                    ),
                    (
                        self.scatter1_selected,
                        self.scatter1_selected_indices
                    ),
                    (
                        self.scatter1_unselected,
                        self.scatter1_unselected_indices
                    )
                ]
            )

            if row_index is not None:

                if row_index != self.hovered_index:
                    self.hovered_index = row_index
                    self.update_both_charts()

                self.show_tooltip(
                    self.annot1,
                    row_index,
                    self.x_attr1,
                    self.y_attr1
                )

                if self.annot2 is not None:
                    self.annot2.set_visible(False)

                self.mpl_canvas.draw_idle()
                return

        elif event.inaxes == self.ax2:

            row_index = self.find_hovered_index(
                event,
                [
                    (
                        self.scatter2_hovered,
                        self.scatter2_hovered_indices
                    ),
                    (
                        self.scatter2_selected,
                        self.scatter2_selected_indices
                    ),
                    (
                        self.scatter2_unselected,
                        self.scatter2_unselected_indices
                    )
                ]
            )

            if row_index is not None:

                if row_index != self.hovered_index:
                    self.hovered_index = row_index
                    self.update_both_charts()

                self.show_tooltip(
                    self.annot2,
                    row_index,
                    self.x_attr2,
                    self.y_attr2
                )

                if self.annot1 is not None:
                    self.annot1.set_visible(False)

                self.mpl_canvas.draw_idle()
                return

        if self.hovered_index is not None:
            self.hovered_index = None
            self.update_both_charts()

        elif self.hide_tooltips():
            self.mpl_canvas.draw_idle()

    def on_figure_leave(self, event):

        if self.hovered_index is not None:
            self.hovered_index = None
            self.update_both_charts()

        elif self.hide_tooltips():
            self.mpl_canvas.draw_idle()

    def on_select1(self, eclick, erelease):

        if (
            eclick.xdata is None
            or eclick.ydata is None
            or erelease.xdata is None
            or erelease.ydata is None
        ):
            return

        xmin = min(
            eclick.xdata,
            erelease.xdata
        )

        xmax = max(
            eclick.xdata,
            erelease.xdata
        )

        ymin = min(
            eclick.ydata,
            erelease.ydata
        )

        ymax = max(
            eclick.ydata,
            erelease.ydata
        )

        x = self.df[self.x_attr1]
        y = self.df[self.y_attr1]

        selected = self.df.index[
            (x >= xmin)
            & (x <= xmax)
            & (y >= ymin)
            & (y <= ymax)
        ]

        self.selected_indices = set(selected)
        self.hovered_index = None

        self.update_both_charts()

    def on_select2(self, eclick, erelease):

        if (
            eclick.xdata is None
            or eclick.ydata is None
            or erelease.xdata is None
            or erelease.ydata is None
        ):
            return

        xmin = min(
            eclick.xdata,
            erelease.xdata
        )

        xmax = max(
            eclick.xdata,
            erelease.xdata
        )

        ymin = min(
            eclick.ydata,
            erelease.ydata
        )

        ymax = max(
            eclick.ydata,
            erelease.ydata
        )

        x = self.df[self.x_attr2]
        y = self.df[self.y_attr2]

        selected = self.df.index[
            (x >= xmin)
            & (x <= xmax)
            & (y >= ymin)
            & (y <= ymax)
        ]

        self.selected_indices = set(selected)
        self.hovered_index = None

        self.update_both_charts()

    def update_both_charts(self):

        if self.colorbar1 is not None:
            self.colorbar1.remove()
            self.colorbar1 = None

        if self.colorbar2 is not None:
            self.colorbar2.remove()
            self.colorbar2 = None

        self.ax1.clear()
        self.ax2.clear()

        self.create_plot1()
        self.create_plot2()

        self.create_selectors()

        self.mpl_canvas.draw_idle()

    def update_data1(self, index=None):

        self.x_attr1 = self.x_dropdown1.currentText()
        self.y_attr1 = self.y_dropdown1.currentText()
        self.size_attr1 = self.size_dropdown1.currentText()
        self.color_attr1 = self.color_dropdown1.currentText()

        self.hovered_index = None

        self.update_both_charts()

    def update_data2(self, index=None):

        self.x_attr2 = self.x_dropdown2.currentText()
        self.y_attr2 = self.y_dropdown2.currentText()
        self.size_attr2 = self.size_dropdown2.currentText()
        self.color_attr2 = self.color_dropdown2.currentText()

        self.hovered_index = None

        self.update_both_charts()

    def update_size1(self, value):

        self.size_scale1 = value

        self.update_both_charts()

    def update_size2(self, value):

        self.size_scale2 = value

        self.update_both_charts()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i",
        required=True,
        help="Input CSV data file"
    )

    parser.add_argument(
        "-x1",
        default="GDP_per_capita",
        help="Chart 1 attribute for x-axis"
    )

    parser.add_argument(
        "-y1",
        default="military_expenditures",
        help="Chart 1 attribute for y-axis"
    )

    parser.add_argument(
        "-s1",
        default="population",
        help="Chart 1 attribute for circle size"
    )

    parser.add_argument(
        "-c1",
        default="life_expectancy",
        help="Chart 1 attribute for color"
    )

    parser.add_argument(
        "-x2",
        default="inflation",
        help="Chart 2 attribute for x-axis"
    )

    parser.add_argument(
        "-y2",
        default="maternal_mortality_ratio",
        help="Chart 2 attribute for y-axis"
    )

    parser.add_argument(
        "-s2",
        default="airports",
        help="Chart 2 attribute for circle size"
    )

    parser.add_argument(
        "-c2",
        default="population",
        help="Chart 2 attribute for color"
    )

    args = parser.parse_args()

    df = pd.read_csv(args.i)

    for column in [
        "airports",
        "inflation",
        "maternal_mortality_ratio"
    ]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column]
                .astype(str)
                .str.replace(
                    ",",
                    "",
                    regex=False
                ),
                errors="coerce"
            )

    attributes = [
        args.x1,
        args.y1,
        args.s1,
        args.c1,
        args.x2,
        args.y2,
        args.s2,
        args.c2
    ]

    for attribute in attributes:

        if attribute not in df.columns:

            print(
                f"Error: '{attribute}' "
                f"is not a column in the dataset."
            )

            sys.exit(1)

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for attribute in attributes:

        if attribute not in numeric_columns:

            print(
                f"Error: '{attribute}' "
                f"is not a quantitative attribute."
            )

            sys.exit(1)

    qapp = QtWidgets.QApplication.instance()

    if not qapp:
        qapp = QtWidgets.QApplication(sys.argv)

    app = ApplicationWindow(
        df,
        args.x1,
        args.y1,
        args.s1,
        args.c1,
        args.x2,
        args.y2,
        args.s2,
        args.c2
    )

    app.setWindowTitle(
        "Linked Brushing Bubble Charts with Tooltips"
    )

    app.show()

    app.activateWindow()
    app.raise_()

    qapp.exec()
