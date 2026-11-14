"""Editable MVP part taxonomy and English prompts for CLIP.

Each photo should contain one dominant part. Prompts describe the visual object,
not a material certificate or a physical measurement.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PartCategory:
    key: str
    label_zh: str
    prompts: tuple[str, ...]


CATEGORIES: tuple[PartCategory, ...] = (
    PartCategory("busbar", "铜排 / 母排", (
        "A close-up product photo of a metal electrical busbar with bolt holes.",
        "An electrical power distribution busbar component photographed on a plain background.",
    )),
    PartCategory("pcb", "PCB 电路板", (
        "A photograph of a printed circuit board with electronic components.",
        "A bare or assembled green electronics PCB board on a plain background.",
    )),
    PartCategory("connector", "电气连接器", (
        "A photograph of an automotive electrical connector with plastic shell and pins.",
        "A close-up of an industrial electrical plug connector or socket part.",
    )),
    PartCategory("wire_harness", "线束 / 电缆", (
        "A photograph of a wiring harness with insulated wires and connectors.",
        "A group of electrical cables or a bundled wire harness component.",
    )),
    PartCategory("cooler", "散热器 / 冷板", (
        "An aluminum heat sink with cooling fins for power electronics.",
        "A liquid cooling cold plate or heat exchanger for an electronic module.",
    )),
    PartCategory("housing", "壳体 / 外壳", (
        "A mechanical equipment enclosure housing with walls and mounting features.",
        "An automotive electronic control unit casing or cast housing part.",
    )),
    PartCategory("cover", "盖板 / 面板", (
        "A flat removable cover panel of a mechanical device.",
        "An enclosure lid or metal cover plate with mounting holes.",
    )),
    PartCategory("bracket", "安装支架", (
        "A stamped or bent mounting bracket with screw mounting holes.",
        "A plastic or metal support bracket mechanical part.",
    )),
    PartCategory("sheet_metal", "冲压板件 / 平板件", (
        "A thin stamped sheet metal mechanical component with cutouts.",
        "A flat metal plate with punched holes and slots.",
    )),
    PartCategory("screw_bolt", "螺钉 / 螺栓", (
        "A single threaded metal screw fastener.",
        "A metal hex head bolt with external threads on a plain background.",
    )),
    PartCategory("nut_washer", "螺母 / 垫圈", (
        "A metal hexagonal threaded nut fastener.",
        "A small round flat metal washer fastener with central hole.",
    )),
    PartCategory("gasket_seal", "密封圈 / 垫片", (
        "A rubber o-ring or sealing gasket mechanical component.",
        "A soft elastomer mechanical seal or flat gasket.",
    )),
    PartCategory("bearing", "轴承", (
        "A metallic ball bearing ring for a rotating shaft.",
        "A rolling element mechanical bearing part close-up.",
    )),
    PartCategory("shaft_gear", "轴 / 齿轮", (
        "A machined metal shaft for a rotating mechanical assembly.",
        "A steel mechanical gear wheel with teeth on a plain background.",
    )),
    PartCategory("plastic_clip", "塑料卡扣 / 固定夹", (
        "A small plastic retaining clip for automotive wiring or panels.",
        "A black molded plastic snap fit fastening clip component.",
    )),
)

CATEGORY_BY_KEY = {item.key: item for item in CATEGORIES}

# Not a CLIP category: a human may select this to reject all 15 candidates.
UNKNOWN_KEY = "other_unknown"
UNKNOWN_LABEL_ZH = "其他 / 无法识别"
