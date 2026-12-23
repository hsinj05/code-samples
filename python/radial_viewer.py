import argparse
import json
import math
from dataclasses import dataclass, field

import matplotlib.pyplot as plt
from matplotlib.backend_bases import MouseButton
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D


@dataclass(eq=False)
class Node:
    name: str
    children: list = field(default_factory=list)
    folded: bool = False

    def is_leaf(self):
        return not self.children


def load_node(obj, depth=0, levels=3):
    if not isinstance(obj, dict) or 'name' not in obj:
        raise ValueError("Each node must be an object with a 'name' field.")
    children = obj.get('children', [])
    if children is None:
        children = []
    if not isinstance(children, list):
        raise ValueError("The 'children' field must be a list.")
    return Node(str(obj['name']),
                [load_node(child, depth + 1, levels) for child in children],
                bool(children) and depth >= levels - 1)


class RadialViewer:
    INTERNAL = '#2878B5'
    FOLDED = '#E68A2E'
    LEAF = '#39945B'

    def __init__(self, root):
        self.root = root
        self.fig, self.ax = plt.subplots(figsize=(12, 10))
        self.fig.subplots_adjust(left=.05, right=.95, bottom=.07, top=.87)
        self.fig.suptitle('Radial node-link tree', fontsize=13)
        self.fig.text(.5, .025,
                      'Click a node to fold/unfold | Scroll to zoom | F to fit | Toolbar to pan',
                      ha='center', fontsize=9)
        self.nodes = []
        self.points = None
        self.labels = []
        self.busy = False
        self.fig.canvas.mpl_connect('pick_event', self.on_pick)
        self.fig.canvas.mpl_connect('scroll_event', self.on_scroll)
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        self.fig.canvas.mpl_connect('draw_event', self.on_draw)
        self.redraw()

    def layout(self):
        self.nodes, self.positions, self.angles, self.depths = [], {}, {}, {}
        weights = {}

        def measure(node):
            children = [] if node.folded else node.children
            weights[node] = sum(measure(c) for c in children) if children else 1
            return weights[node]

        def place(node, depth, start, end):
            angle = (start + end) / 2
            self.nodes.append(node)
            self.angles[node], self.depths[node] = angle, depth
            self.positions[node] = (depth * math.cos(angle), depth * math.sin(angle))
            if node.folded:
                return
            cursor = start
            for child in node.children:
                span = (end - start) * weights[child] / weights[node]
                place(child, depth + 1, cursor, cursor + span)
                cursor += span

        measure(self.root)
        place(self.root, 0, -math.pi / 2, 3 * math.pi / 2)

    def color(self, node):
        if node.folded:
            return self.FOLDED
        return self.LEAF if node.is_leaf() else self.INTERNAL

    def redraw(self):
        self.busy = True
        try:
            self.layout()
            self.ax.clear()
            self.ax.set_axis_off()
            self.ax.set_aspect('equal', adjustable='box')
            edges = [(self.positions[n], self.positions[c])
                     for n in self.nodes if not n.folded for c in n.children]
            if edges:
                self.ax.add_collection(LineCollection(edges, colors='#B8BEC5',
                                                      linewidths=1.1, zorder=1))
            self.points = self.ax.scatter(
                [self.positions[n][0] for n in self.nodes],
                [self.positions[n][1] for n in self.nodes],
                s=55, c=[self.color(n) for n in self.nodes],
                edgecolors='white', linewidths=.8, zorder=3,
                picker=True, pickradius=6)
            self.labels = []
            for node in self.nodes:
                angle = self.angles[node]
                degrees = math.degrees(angle) % 360
                left = 90 < degrees < 270
                rotation = degrees - 180 if left else degrees
                rotation = (rotation + 180) % 360 - 180
                if node is self.root:
                    angle, rotation, left = math.pi / 2, 0, False
                annotation = self.ax.annotate(
                    node.name, self.positions[node], xytext=(0, 0),
                    textcoords='offset points', ha='right' if left else 'left',
                    va='center', rotation=rotation, rotation_mode='anchor',
                    fontsize=10, annotation_clip=True, parse_math=False,
                    bbox=dict(facecolor='white', edgecolor='none', pad=.5, alpha=.9),
                    arrowprops=dict(arrowstyle='-', color='#969DA5', lw=.65),
                    zorder=4)
                self.labels.append((node, annotation, angle))
            handles = [Line2D([], [], marker='o', linestyle='', color=color, label=label)
                       for color, label in [(self.INTERNAL, 'Expanded internal node'),
                                            (self.FOLDED, 'Folded internal node'),
                                            (self.LEAF, 'Leaf')]]
            self.ax.legend(handles=handles, loc='upper center',
                           bbox_to_anchor=(.5, 1.11), ncol=3, frameon=False, fontsize=9)
            self.fit()
        finally:
            self.busy = False
        self.fig.canvas.draw_idle()

    def fit(self):
        radius = max(self.depths.values(), default=0)
        limit = max(1.5, radius + 1.0)
        self.ax.set_xlim(-limit, limit)
        self.ax.set_ylim(-limit, limit)

    def arrange_labels(self, renderer):

        occupied = []
        axes_box = self.ax.get_window_extent(renderer)
        for node, annotation, angle in self.labels:
            screen = self.ax.transData.transform(self.positions[node])
            if not axes_box.contains(*screen):
                annotation.set_visible(False)
                continue
            annotation.set_visible(True)
            dx, dy = math.cos(angle), math.sin(angle)
            chosen = None

            for ring in range(100):
                distance = 10 + 7 * ring
                for tangent in (0, 12, -12, 24, -24, 48, -48):
                    offset = (distance * dx - tangent * dy,
                              distance * dy + tangent * dx)
                    annotation.set_position(offset)
                    annotation.update_positions(renderer)
                    box = annotation.get_bbox_patch().get_window_extent(renderer)
                    box = box.expanded(1.03, 1.12)
                    if not any(box.overlaps(other) for other in occupied):
                        chosen = box
                        break
                if chosen is not None:
                    break
            if chosen is None:
                chosen = box
            occupied.append(chosen)
            annotation.arrow_patch.set_visible(distance > 17 or tangent != 0)

    def on_draw(self, event):
        if self.busy or not self.labels:
            return
        self.busy = True
        try:
            before = [(a.get_position(), a.get_visible()) for _, a, _ in self.labels]
            self.arrange_labels(event.renderer)
            after = [(a.get_position(), a.get_visible()) for _, a, _ in self.labels]
            if before != after:
                self.fig.canvas.draw_idle()
        finally:
            self.busy = False

    def on_pick(self, event):
        if event.artist is not self.points or event.mouseevent.button != MouseButton.LEFT:
            return
        toolbar = getattr(self.fig.canvas.manager, 'toolbar', None)
        if toolbar is not None and toolbar.mode:
            return
        if not len(event.ind):
            return
        mouse = event.mouseevent
        index = min(event.ind, key=lambda i: sum(
            (a - b) ** 2 for a, b in zip(
                self.ax.transData.transform(self.positions[self.nodes[i]]),
                (mouse.x, mouse.y))))
        node = self.nodes[index]
        if not node.is_leaf():
            node.folded = not node.folded
            self.redraw()

    def on_scroll(self, event):
        if event.inaxes is not self.ax or event.xdata is None or event.ydata is None:
            return
        scale = .8 if event.button == 'up' else 1.25
        x, y = event.xdata, event.ydata
        self.ax.set_xlim([x + (v - x) * scale for v in self.ax.get_xlim()])
        self.ax.set_ylim([y + (v - y) * scale for v in self.ax.get_ylim()])
        self.fig.canvas.draw_idle()

    def on_key(self, event):
        if event.key == 'f':
            self.fit()
            self.fig.canvas.draw_idle()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-i', '--input', required=True, help='Input hierarchy JSON')
    parser.add_argument('--levels', type=int, choices=(2, 3), default=3,
                        help='Initially visible levels, including root (default: 3)')
    args = parser.parse_args()
    try:
        with open(args.input, encoding='utf-8') as source:
            root = load_node(json.load(source), levels=args.levels)
        viewer = RadialViewer(root)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f'Error: {exc}\n')
    plt.show()
    return viewer


if __name__ == '__main__':
    main()
