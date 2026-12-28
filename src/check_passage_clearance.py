"""Blender 4.5 · 对过闸演示文件逐帧核验。仅读取文件，不保存场景。

blender -b model.blend --python-exit-code 1 -P src/check_passage_clearance.py -- report.json

检测模型中船体、桅杆等的保守包络，不适用于实船通航或工程验算。
按帧检查活动物体。静态物体用三段全扫掠包络和面片包围盒检查。
包围盒相交为需要复核的候选，不能据此断言实体相交。
"""
from pathlib import Path
import sys
import json
import bpy
import numpy as np

sys.dont_write_bytecode=True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from passage_timing import END, FPS, TIMES, frame

GATES = ("up_left", "up_right", "down_left", "down_right")
BEAMS = ("上闸首 · 双排箱梁与轨道", "下闸首 · 双排箱梁与轨道", "双线船闸 · 2×75 m T 型刚构")
BED = ("上游门槛", "下游门槛", "四区段出水孔与消能盖板")
WATER = ("上游引航道 62.", "下游引航道 35.", "闸首水面 · ", "闸槽水面 · ")


def transform(vertices, matrix):
    m = np.asarray(matrix)
    return vertices @ m[:3, :3].T + m[:3, 3]


def coordinates(obj, matrix):
    a = np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertices.foreach_get("co", a)
    return transform(a.reshape(-1, 3), matrix)


def hull_prism(vertices):
    """XY 凸包及最高最低点。绕 Z 旋转时给出与全顶点相同的世界坐标范围。"""
    def chain(p):
        edge = []
        for x, y in p:
            while len(edge) >= 2:
                a, b = edge[-2]
                c, d = edge[-1]
                if (c-a)*(y-b) > (d-b)*(x-a):
                    break
                edge.pop()
            edge.append((x, y))
        return edge[:-1]
    xy = np.unique(vertices[:, :2], axis=0).tolist()
    hull = chain(xy) + chain(reversed(xy))
    return np.array([(x, y, z) for z in (vertices[:, 2].min(), vertices[:, 2].max())
                     for x, y in hull])


def bounds(vertices, matrix):
    p = transform(vertices, matrix)
    return np.stack((p.min(0), p.max(0)))


def measured(scene, report):
    def require(ok, msg):
        if not ok:
            report["failures"].append(msg)

    def tagged(tag):
        obj, = [o for o in scene.objects if o.get(tag)]
        return obj

    if (scene.frame_start, scene.frame_end, scene.frame_step, scene.render.fps) != (1, END, 1, FPS):
        raise ValueError("时间轴范围或帧率与分镜设置不符")
    scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ship = tagged("passage_ship")
    datum = tagged("passage_level")
    water = tagged("passage_chamber")
    carts = tagged("passage_bollards")
    wells = tagged("passage_pockets")
    gates = {o["passage_leaf"]: o for o in scene.objects if "passage_leaf" in o}
    rams = [o for o in scene.objects if "passage_ram" in o]
    if sorted(gates) != sorted(GATES) or len(rams) != 8:
        raise ValueError("需有四扇门叶和四对液压缸与活塞杆")
    skip = {ship, water, carts, wells, *rams}
    rigid = {}
    for key, obj in {"ship": ship, **gates}.items():
        inverse = obj.evaluated_get(dg).matrix_world.inverted()
        parts = [x for x in obj.children_recursive if x.type == "MESH"
                 and x not in rams and not x.hide_render]
        skip.update(parts)
        v = np.vstack([coordinates(x, inverse @ x.matrix_world)
                       for x in (o.evaluated_get(dg) for o in parts)])
        rigid[key] = (obj, hull_prism(v))
    for o in [*rams, carts, wells, water]:
        rigid[o.name] = (o, np.asarray(o.evaluated_get(dg).bound_box))
    boxes = {k: np.empty((END, 2, 3)) for k in rigid}
    xyz = np.empty((END, 3))
    station, heading = np.empty(END), np.empty(END)
    rotations = {k: np.empty(END) for k in gates}
    for i in range(END):
        scene.frame_set(i + 1)
        ship_mat = ship.evaluated_get(dg).matrix_world
        xyz[i] = ship_mat.translation
        heading[i] = ship_mat[0][1]
        station[i] = datum.evaluated_get(dg).matrix_world.translation.z
        for k, leaf in gates.items():
            rotations[k][i] = leaf.evaluated_get(dg).rotation_euler.z
        for k, (o, v) in rigid.items():
            boxes[k][i] = bounds(v, o.evaluated_get(dg).matrix_world)
    report["frames_checked"] = END
    boat = boxes["ship"]
    report["ship_m"] = {
        "dimensions": (boat[0, 1] - boat[0, 0]).round(4).tolist(),
        "start": xyz[0].round(4).tolist(), "end": xyz[-1].round(4).tolist(),
        "draft": round(float(station[0] - boat[0, 0, 2]), 4),
        "air_draft": round(float(boat[0, 1, 2] - station[0]), 4),
    }
    require(np.all(np.diff(xyz[:, 0]) >= -1e-4) and heading.min() > .9999, "船舶倒退或艏向不符")
    require(abs(xyz[0, 0]+515) < .1 and xyz[-1, 0] > 625 and
            np.max(np.abs(xyz[:, 1]-37.)) < .001, "船首尾点或航道中心偏差")
    require(np.max(np.abs(xyz[frame(35)-1:frame(55), 0])) < .001, "降水时未停在闸室中心")
    require(abs(station[0]-62.1) < .001 and abs(station[-1]-35.) < .001
            and np.all(np.diff(station) <= .0001), "水位范围或变化方向偏差")
    sync = {"ship": xyz[:, 2], "chamber": boxes[water.name][:, 1, 2],
            "wells": boxes[wells.name][:, 1, 2], "bollards": boxes[carts.name][:, 1, 2]-3.02}
    offsets = {k: round(float(np.max(np.abs(z-station))), 6) for k, z in sync.items()}
    require(max(offsets.values()) < .001, "船、浮筒、井水或闸室水面未与水位同步")
    report["max_water_sync_error_m"] = offsets

    def gaps(key):
        q = boxes[key]
        d = np.maximum(q[:, 0]-boat[:, 1], boat[:, 0]-q[:, 1])
        gap = np.linalg.norm(np.maximum(d, 0), axis=1)
        j = int(gap.argmin())
        require(gap[j] > .0001, f"船与 {key} 包围盒相交或接触，帧 {j+1}")
        return d, {"distance_m": round(float(gap[j]), 4), "frame": j+1}

    report["moving_clearances"] = {}
    for k in (*GATES, *(o.name for o in rams)):
        d, result = gaps(k)
        if k in gates:
            head = k.split("_")[0]
            start, opened = TIMES[head + "_open"]
            closing, closed = TIMES[head + "_close"]
            angle = np.abs(rotations[k])
            require(angle[:start].max() < .001 and angle[closed-1:].max() < .001 and
                    angle[opened-1:closing].min() > 1., f"{k} 全开或关闭区间异常")
            mismatch = np.abs(station - (35. if head == "down" else 62.1))
            require(not np.any((angle > .001) & (mismatch > .001)), f"{k} 闸门两侧水位不等时开启")
            crossing = np.where((d[:, 0] <= 0) & (d[:, 2] <= 0))[0]
            if len(crossing):
                start_f, end_f = int(crossing[0])+1, int(crossing[-1])+1
                result.update(crossing_frames=[start_f, end_f],
                              side_gap_m=round(float(d[crossing, 1].min()), 4))
                require(opened <= start_f <= end_f <= closing, f"{k} 未全开时经过门叶")
            else:
                require(False, f"{k} 未检测到船舶驶过")
        report["moving_clearances"][k] = result
    # A single box around the two rows of bollards would falsely block the centre.
    # Split the actual geometry by bank, then check lateral separation.
    y = coordinates(carts, carts.evaluated_get(dg).matrix_world)[:, 1]
    cart_margin = min(y[y > 37].min()-boat[:, 1, 1].max(), boat[:, 0, 1].min()-y[y < 37].max())
    report["bollard_side_margin_m"] = round(float(cart_margin), 4)
    require(cart_margin > 0, "系船柱伸入通航包络")

    # The swept boxes include every intermediate frame in each phase.
    zones = {}
    for name, idx in (("up", slice(0, frame(35))), ("drop", slice(frame(35)-1, frame(55))),
                      ("down", slice(frame(55)-1, END))):
        zones[name] = boat[idx, 0].min(0), boat[idx, 1].max(0)
    scene.frame_set(1)
    skip.update(o for o in scene.objects if "passage_slot_water" in o
                or "passage_water_index" in o or o.name.startswith(WATER))
    static(scene, skip, zones, report)


def static(scene, skip, zones, report):
    dg = bpy.context.evaluated_depsgraph_get()
    solids, checked = 0, 0
    minimum = {key: {} for key in zones}
    named = {}
    lo = np.min(list(zones.values()), axis=(0, 1)) - [0, 12, 35]
    hi = np.max(list(zones.values()), axis=(0, 1)) + [0, 12, 35]
    for original in scene.objects:
        if original in skip or original.type != "MESH" or original.hide_render or "count" in original:
            continue
        o = original.evaluated_get(dg)
        bmin, bmax = bounds(np.asarray(o.bound_box), o.matrix_world)
        if (bmin > hi).any() or (bmax < lo).any():
            continue
        m = o.data
        m.calc_loop_triangles()
        count = len(m.loop_triangles)
        if not count:
            continue
        solids += 1
        checked += count
        tri = np.empty(count * 3, np.int32)
        m.loop_triangles.foreach_get("vertices", tri)
        pts = coordinates(o, o.matrix_world)[tri.reshape(-1, 3)]
        low, high = pts.min(1), pts.max(1)
        for zone, (a, b) in zones.items():
            d = np.maximum(a-high, low-b)
            hit = (d <= 0).all(axis=1)
            if hit.any():
                report["failures"].append(f"{zone} 可能相交 {o.name} 面数 {int(hit.sum())}")
            overlap = d[:, 0] <= 0
            side = overlap & (d[:, 2] <= 0)
            along = overlap & (d[:, 1] <= 0)
            for kind, mask, distances in (("left", side, low[:, 1]-b[1]),
                                          ("right", side, a[1]-high[:, 1]),
                                          ("below", along, a[2]-high[:, 2]),
                                          ("above", along, low[:, 2]-b[2])):
                valid = mask & (distances > 0)
                if not valid.any():
                    continue
                gap = round(float(distances[valid].min()), 4)
                if gap < minimum[zone].get(kind, {}).get("m", np.inf):
                    minimum[zone][kind] = {"m": gap, "object": o.name}
                for key in (BEAMS if kind == "above" else BED if kind == "below" else ()):
                    if o.name.startswith(key):
                        named[key] = min(named.get(key, np.inf), gap)
    for k in (*BEAMS, *BED):
        if k not in named:
            report["failures"].append("未找到通航范围内的 " + k)
    report.update(static_objects=solids, static_triangles=checked,
                  static_clearances=minimum, reference_clearances_m=named)


def main():
    path = Path(sys.argv[sys.argv.index("--")+1]).resolve()
    report = {
        "blend": Path(bpy.data.filepath).name,
        "method": "逐帧船、门叶与液压装置包络，按高水位、降水、低水位三段对静态结构面片进行保守核验。"
                  "不含植被实例、水体、材质位移、帧间运动模糊，供动画检查，不能用于实船通航。",
        "passed": False, "failures": [],
    }
    try:
        scene, = [s for s in bpy.data.scenes if s.name.startswith("04 ")]
        bpy.context.window.scene = scene
        report["scene"] = scene.name
        measured(scene, report)
        report["passed"] = not report["failures"]
    except Exception as error:
        report["failures"].append(repr(error))
        raise
    finally:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if not report["passed"]:
        raise RuntimeError(report["failures"])
    print("PASSAGE CLEARANCE OK", report["frames_checked"], "frames", path, flush=True)


if __name__ == "__main__":
    main()
