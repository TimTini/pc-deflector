"""Chụp hướng gió nóng (deflector) đặt trên nóc PC, dựng native trong Fusion.

Dựa trên "pc deflector.f3d" của người dùng (snapshot: reference/pc-deflector-original.f3d,
sha256 E77DDD9282057D18F64992E8F8A2FAAB40FBC2C6688B730096A7CAB688EF039E), xem README.md.

Hình dạng: đường hầm chữ U úp ngược, hở đáy (úp lên lưới thoát gió của PC),
kín đầu Y = 0, hở đầu Y = length (cửa thổi gió nóng ra).

Khung tọa độ = tư thế sử dụng:
  - X ngang (tâm ở X = 0), Y dọc theo chiều gió: 0 (đầu kín) -> length (cửa ra), Z hướng lên.
  - Z = 0 là mép thành tựa lên nóc PC.

Hai thành dài có hàng khe nghiêng louver_angle: miệng ngoài nằm phía thượng nguồn,
miệng trong lệch về phía cửa ra, nên khí lạnh đi vào cùng chiều dòng khí nóng.
Mẫu được chia đôi tại Y = length / 2 để in; hai nửa móc vào nhau bằng chốt hình bình hành
trên mỗi thành dài (giữ kiểu ghép của bản gốc).

Mọi sketch được khóa hoàn toàn; đổi kích thước bằng Modify -> Change Parameters.
"""

import math
import traceback

import adsk.core
import adsk.fusion


# Tạo theo thứ tự: tham số dẫn xuất phải đứng sau tham số nó dùng.
USER_PARAMETERS = [
    # tên, biểu thức, đơn vị ("" = số đếm), mô tả
    ("length", "420 mm", "mm", "Chiều dài theo hướng gió (đầu kín -> cửa ra)"),
    ("width", "230 mm", "mm", "Bề rộng ngoài"),
    ("height", "30 mm", "mm", "Chiều cao ngoài"),
    ("wall_t", "4 mm", "mm", "Bề dày thành và mái"),
    ("corner_r", "10 mm", "mm", "Bo ngoài: hai cạnh mái dài, cạnh mái đầu kín và hai góc đứng đầu kín"),
    ("louver_angle", "45 deg", "deg", "Góc nghiêng khe so với pháp tuyến thành (0 = khoan thẳng)"),
    ("hole_w", "3 mm", "mm", "Bề rộng miệng khe đo dọc thành (theo Y)"),
    ("hole_h", "12 mm", "mm", "Chiều cao khe"),
    ("hole_z", "4 mm", "mm", "Đáy khe cách mép dưới thành"),
    ("hole_start", "25 mm", "mm", "Khe đầu tiên của mỗi nửa cách đầu nửa đó (theo Y)"),
    ("hole_pitch", "10 mm", "mm", "Bước giữa hai khe liền nhau"),
    ("hole_count", "16", "", "Số khe trên mỗi thành của mỗi nửa"),
    ("tab_len", "6 mm", "mm", "Chốt ghép: chiều dài nhô sang nửa hở"),
    ("tab_h", "12 mm", "mm", "Chốt ghép: chiều cao đo theo Z"),
    ("tab_z", "2 mm", "mm", "Chốt ghép: đáy tại đầu chốt"),
    ("tab_rise", "4 mm", "mm", "Chốt ghép: độ dốc, đáy tại mặt ghép cao hơn đầu chốt một khoảng này"),
    ("joint_clearance", "0.2 mm", "mm", "Khe lắp mỗi phía giữa chốt và lỗ chốt (bản gốc = 0)"),
    ("vane_angle", "45 deg", "deg", "Lá hướng gió ở cửa ra: góc lệch so với trục Y, -45..45 (dương = lệch về +X)"),
    ("vane_count", "5", "", "Số lá hướng gió, rải đều theo X"),
    ("vane_len", "40 mm", "mm", "Chiều dài lá (dây cung)"),
    ("vane_t", "2 mm", "mm", "Bề dày lá"),
    ("vane_margin", "40 mm", "mm", "Tâm lá ngoài cùng cách mặt ngoài thành dài"),
    ("vane_inset", "2 mm", "mm", "Mép sau của lá lùi vào so với cửa ra"),
    ("magnet_d", "6 mm", "mm", "Đường kính nam châm"),
    ("magnet_h", "3 mm", "mm", "Chiều cao nam châm"),
    ("magnet_clearance", "0.15 mm", "mm", "Khe lắp: nới bán kính lỗ và thêm vào chiều sâu lỗ"),
    ("magnet_rim", "1.2 mm", "mm", "Vật liệu tối thiểu quanh lỗ và phía trên lỗ"),
    ("magnet_inset", "15 mm", "mm", "Tâm nam châm cách đầu và cuối mỗi nửa (theo Y)"),
    ("magnet_pad_len", "magnet_d + 2 * magnet_clearance + 2 * magnet_rim + 2 mm", "mm",
     "Chiều dài đế nam châm theo Y, tự suy ra"),
]

TOL_CM = 1e-5
# Khe cắt lố ra ngoài hai mặt thành để không còn màng mỏng.
SLOT_OVERSHOOT = "1 mm"
SLOT_OVERSHOOT_MM = 1.0
HORIZONTAL = adsk.fusion.DimensionOrientations.HorizontalDimensionOrientation
VERTICAL = adsk.fusion.DimensionOrientations.VerticalDimensionOrientation
NEW_BODY = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation


# ---------------- Tiện ích chung ----------------
def cm(value_mm):
    """Fusion API dùng cm cho chiều dài."""
    return value_mm / 10.0


def point(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Point3D.create(cm(x_mm), cm(y_mm), cm(z_mm))


def value(expression):
    return adsk.core.ValueInput.createByString(expression)


def object_collection(items):
    collection = adsk.core.ObjectCollection.create()
    for item in items:
        collection.add(item)
    return collection


def require_healthy(feature, name):
    if feature is None:
        raise RuntimeError("Không tạo được feature: " + name)
    feature.name = name
    if feature.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
        raise RuntimeError("Feature lỗi: %s (%s)" % (name, feature.errorOrWarningMessage))
    return feature


def create_user_parameters(design, overrides):
    """overrides: {tên: biểu thức} thay giá trị mặc định."""
    for name, expression, unit, comment in USER_PARAMETERS:
        expression = overrides.get(name, expression)
        design.userParameters.add(name, value(expression), unit, comment)


def read_parameter_values(design):
    """Giá trị hiện tại của User Parameters: chiều dài theo mm, góc theo độ."""
    values = {}
    for name, _expression, unit, _comment in USER_PARAMETERS:
        raw = design.userParameters.itemByName(name).value
        if unit == "mm":
            values[name] = raw * 10.0
        elif unit == "deg":
            values[name] = math.degrees(raw)
        else:
            values[name] = raw
    return values


def check_parameters(v):
    """Chặn tổ hợp làm hỏng hình học, báo lỗi dễ hiểu thay vì để feature lỗi."""
    flat_wall_top = v["height"] - v["corner_r"]
    slant = (v["wall_t"] + 2 * SLOT_OVERSHOOT_MM) * math.tan(math.radians(v["louver_angle"]))
    last_hole_end = v["hole_start"] + (v["hole_count"] - 1) * v["hole_pitch"] + v["hole_w"] + slant
    tab_top = v["tab_z"] + v["tab_rise"] + v["tab_h"] + v["joint_clearance"]

    if v["corner_r"] <= v["wall_t"]:
        raise ValueError("corner_r phải lớn hơn wall_t để mặt bo trong vẫn còn")
    if flat_wall_top < 5:
        raise ValueError("height - corner_r phải >= 5 mm (phần thành thẳng để đặt khe và chốt)")
    if not 10 <= v["louver_angle"] <= 60:
        raise ValueError("louver_angle phải trong khoảng 10..60 độ")
    if v["hole_count"] < 1 or v["hole_count"] != int(v["hole_count"]):
        raise ValueError("hole_count phải là số nguyên >= 1")
    if v["hole_pitch"] - v["hole_w"] < 2:
        raise ValueError("hole_pitch - hole_w phải >= 2 mm để còn gân giữa hai khe")
    if v["hole_z"] < 1 or v["hole_z"] + v["hole_h"] > flat_wall_top - 1:
        raise ValueError("Khe phải nằm trong phần thành thẳng: 1 mm <= hole_z và hole_z + hole_h <= height - corner_r - 1 mm")
    if v["hole_start"] < v["corner_r"] + 2:
        raise ValueError("hole_start phải >= corner_r + 2 mm (tránh góc bo đầu kín)")
    if v["hole_start"] < v["tab_len"] + v["joint_clearance"] + 2:
        raise ValueError("hole_start phải >= tab_len + joint_clearance + 2 mm (tránh chốt ghép)")
    if last_hole_end > v["length"] / 2 - 2:
        raise ValueError("Hàng khe dài quá nửa thân: giảm hole_count/hole_pitch hoặc hole_start (khe cuối kết thúc ở %.1f mm, giới hạn %.1f mm)"
                         % (last_hole_end, v["length"] / 2 - 2))
    if v["tab_z"] <= v["joint_clearance"]:
        raise ValueError("tab_z phải lớn hơn joint_clearance")
    if tab_top > flat_wall_top - 1:
        raise ValueError("Chốt ghép phải nằm trong phần thành thẳng: tab_z + tab_rise + tab_h + joint_clearance <= height - corner_r - 1 mm")

    # Lá hướng gió: kiểm theo góc xấu nhất (45°) để sau này đổi vane_angle trong -45..45 vẫn hợp lệ.
    if not -45 <= v["vane_angle"] <= 45:
        raise ValueError("vane_angle phải trong khoảng -45..45 độ")
    if v["vane_count"] < 1 or v["vane_count"] != int(v["vane_count"]):
        raise ValueError("vane_count phải là số nguyên >= 1")
    if v["vane_t"] < 1 or v["vane_len"] < 5 * v["vane_t"]:
        raise ValueError("vane_t phải >= 1 mm và vane_len >= 5 * vane_t")
    vane_side_reach = v["vane_len"] / 2 * math.sin(math.radians(45)) + v["vane_t"] / 2
    if v["vane_margin"] < v["corner_r"] + 1 + vane_side_reach:
        raise ValueError("vane_margin phải >= corner_r + 1 mm + vane_len/2 * sin45 + vane_t/2 (= %.1f mm) để lá không chạm phần bo mái"
                         % (v["corner_r"] + 1 + vane_side_reach))
    if v["vane_margin"] > v["width"] / 2:
        raise ValueError("vane_margin phải <= width / 2")
    if v["vane_count"] > 1:
        vane_pitch = (v["width"] - 2 * v["vane_margin"]) / (v["vane_count"] - 1)
        if vane_pitch < v["vane_t"] + 2 * vane_side_reach + 2:
            raise ValueError("Lá quá dày đặc: giảm vane_count/vane_len hoặc giảm vane_margin (các lá chạm nhau khi nghiêng 45°)")
    if v["vane_inset"] < v["vane_t"] / 2:
        raise ValueError("vane_inset phải >= vane_t / 2 để lá không lòi ra ngoài cửa ra khi nghiêng")
    vane_rear_y = v["length"] - v["vane_inset"] - v["vane_len"] - v["vane_t"]
    if vane_rear_y < v["length"] / 2 + v["tab_len"] + 5:
        raise ValueError("Lá hướng gió phải nằm trọn trong nửa hở, cách chốt ghép >= 5 mm: giảm vane_len hoặc vane_inset")

    # Nam châm: lỗ mở ở mặt đáy thành, nằm trong đế đắp vào mặt trong thành.
    pocket_r = v["magnet_d"] / 2 + v["magnet_clearance"]
    magnet_block = 2 * pocket_r + 2 * v["magnet_rim"]
    pad_depth = magnet_block - v["wall_t"]
    pad_h = v["magnet_h"] + v["magnet_clearance"] + v["magnet_rim"]
    pad_half = v["magnet_pad_len"] / 2
    if pad_depth < 1:
        raise ValueError("Thành đã đủ dày cho nam châm; script cần đế nhô vào trong >= 1 mm (magnet_d + 2*magnet_clearance + 2*magnet_rim - wall_t >= 1 mm)")
    if pad_h + pad_depth + 1 > flat_wall_top - 1:
        raise ValueError("Đế nam châm cao quá phần thành thẳng: giảm magnet_h/magnet_d hoặc tăng height - corner_r")
    if v["magnet_inset"] - pocket_r < v["corner_r"]:
        raise ValueError("magnet_inset phải >= corner_r + bán kính lỗ để lỗ không lấn vào góc bo đầu kín")
    if v["magnet_inset"] - pad_half < v["tab_len"] + v["joint_clearance"] + 1:
        raise ValueError("Đế nam châm đầu nửa hở chạm lỗ chốt ghép: tăng magnet_inset")
    if v["magnet_inset"] + pad_half + 1 > v["hole_start"]:
        raise ValueError("Đế nam châm chắn khe đầu hàng: cần magnet_inset + magnet_pad_len/2 + 1 mm <= hole_start")
    if last_hole_end > v["length"] / 2 - v["magnet_inset"] - pad_half - 1:
        raise ValueError("Khe cuối hàng chạm đế nam châm cuối nửa: giảm hole_count/hole_pitch hoặc magnet_inset")
    if v["width"] / 2 - v["vane_margin"] + vane_side_reach + 1 > v["width"] / 2 - magnet_block:
        raise ValueError("Lá hướng gió ngoài cùng chạm đế nam châm: tăng vane_margin")


# ---------------- Tiện ích sketch có ràng buộc ----------------
def text_point_between(first, second):
    """Vị trí đặt chữ kích thước: giữa hai điểm, lệch ra một chút."""
    a, b = first.geometry, second.geometry
    return adsk.core.Point3D.create((a.x + b.x) / 2 + 0.3, (a.y + b.y) / 2 + 0.3, 0)


def dim_distance(sketch, first, second, orientation, expression):
    dimension = sketch.sketchDimensions.addDistanceDimension(
        first, second, orientation, text_point_between(first, second))
    dimension.parameter.expression = expression
    return dimension


def orientation_along(sketch, world_axis):
    """Kích thước ngang hay dọc của sketch trùng với trục thế giới 'x' / 'y' / 'z'."""
    x_direction = sketch.xDirection
    along = {"x": x_direction.x, "y": x_direction.y, "z": x_direction.z}[world_axis]
    if abs(along) > 0.5:
        return HORIZONTAL
    return VERTICAL


def constrain_along(sketch, line, world_axis):
    """Ép đoạn thẳng song song trục thế giới bằng ràng buộc ngang/dọc của sketch."""
    if orientation_along(sketch, world_axis) == HORIZONTAL:
        sketch.geometricConstraints.addHorizontal(line)
    else:
        sketch.geometricConstraints.addVertical(line)


def sketch_point(sketch, x_mm, y_mm, z_mm):
    """Điểm thế giới (mm) đổi sang tọa độ sketch."""
    return sketch.modelToSketchSpace(point(x_mm, y_mm, z_mm))


def closed_polygon(sketch, points):
    """Nối các điểm thành đa giác kín; trả danh sách đoạn theo thứ tự cạnh."""
    lines = sketch.sketchCurves.sketchLines
    edges = [lines.addByTwoPoints(points[0], points[1])]
    for next_point in points[2:]:
        edges.append(lines.addByTwoPoints(edges[-1].endSketchPoint, next_point))
    edges.append(lines.addByTwoPoints(edges[-1].endSketchPoint, edges[0].startSketchPoint))
    return edges


def only_profile(sketch):
    if sketch.profiles.count != 1:
        raise RuntimeError("Sketch %s cần đúng 1 profile, có %d" % (sketch.name, sketch.profiles.count))
    return sketch.profiles.item(0)


def new_sketch(component, plane, name):
    sketch = component.sketches.add(plane)
    sketch.name = name
    return sketch


def offset_plane(component, base_plane, expression, name):
    planes = component.constructionPlanes
    plane_input = planes.createInput()
    plane_input.setByOffset(base_plane, value(expression))
    plane = planes.add(plane_input)
    plane.name = name
    return plane


# ---------------- Tiện ích feature ----------------
def extrude(component, profiles, distance_expr, operation, name, start_offset_expr=None, participants=None):
    features = component.features.extrudeFeatures
    extrude_input = features.createInput(object_collection(profiles), operation)
    if start_offset_expr is not None:
        extrude_input.startExtent = adsk.fusion.OffsetStartDefinition.create(value(start_offset_expr))
    extrude_input.setOneSideExtent(
        adsk.fusion.DistanceExtentDefinition.create(value(distance_expr)),
        adsk.fusion.ExtentDirections.PositiveExtentDirection,
    )
    if participants is not None:
        extrude_input.participantBodies = participants
    return require_healthy(features.add(extrude_input), name)


def find_plane_face(body, axis, at_mm, normal_sign):
    """Mặt phẳng vuông góc trục axis ('x'/'y'/'z') tại tọa độ at_mm, pháp tuyến cùng dấu normal_sign."""
    for face in body.faces:
        if face.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType:
            continue
        ok, normal = face.evaluator.getNormalAtPoint(face.pointOnFace)
        normal_value = {"x": normal.x, "y": normal.y, "z": normal.z}[axis]
        position = {"x": face.pointOnFace.x, "y": face.pointOnFace.y, "z": face.pointOnFace.z}[axis]
        if ok and abs(normal_value - normal_sign) < 1e-6 and abs(position - cm(at_mm)) < TOL_CM:
            return face
    raise RuntimeError("Không có mặt phẳng %s = %s mm" % (axis, at_mm))


def same(a_cm, b_mm):
    return abs(a_cm - cm(b_mm)) < TOL_CM


# ---------------- Thân chụp ----------------
def build_block(component, v):
    """Khối hộp đặc: đáy XY, X đối xứng quanh 0, Y từ 0 tới length."""
    sketch = new_sketch(component, component.xYConstructionPlane, "Footprint")
    x_axis_line = sketch.project(component.xConstructionAxis).item(0)
    half = v["width"] / 2
    bottom, right, top, left = closed_polygon(sketch, [
        point(-half, 0), point(half, 0), point(half, v["length"]), point(-half, v["length"])])
    constraints = sketch.geometricConstraints
    constraints.addCollinear(bottom, x_axis_line)
    constraints.addHorizontal(top)
    constraints.addVertical(left)
    constraints.addVertical(right)
    origin = sketch.originPoint
    dim_distance(sketch, origin, bottom.startSketchPoint, HORIZONTAL, "width / 2")
    dim_distance(sketch, origin, bottom.endSketchPoint, HORIZONTAL, "width / 2")
    dim_distance(sketch, origin, top.startSketchPoint, VERTICAL, "length")
    return extrude(component, [only_profile(sketch)], "height", NEW_BODY, "Block").bodies.item(0)


def round_closed_end_and_roof(component, body, v):
    """Bo hai cạnh mái dài, cạnh mái đầu kín và hai góc đứng đầu kín (giống Fillet1 bản gốc)."""
    edges = []
    for edge in body.edges:
        box = edge.boundingBox
        low, high = box.minPoint, box.maxPoint
        on_roof = same(low.z, v["height"]) and same(high.z, v["height"])
        on_open_end = same(low.y, v["length"]) and same(high.y, v["length"])
        vertical_at_closed_end = (same(low.y, 0) and same(high.y, 0)
                                  and abs(low.x - high.x) < TOL_CM and abs(high.z - low.z) > TOL_CM)
        if on_roof and not on_open_end:
            edges.append(edge)
        elif vertical_at_closed_end:
            edges.append(edge)
    if len(edges) != 5:
        raise RuntimeError("Cần 5 cạnh để bo, tìm thấy %d" % len(edges))
    features = component.features.filletFeatures
    fillet_input = features.createInput()
    fillet_input.edgeSetInputs.addConstantRadiusEdgeSet(object_collection(edges), value("corner_r"), True)
    require_healthy(features.add(fillet_input), "Roof and closed end fillet")


def hollow_out(component, body, v):
    """Shell vào trong wall_t, bỏ mặt đáy (úp lên PC) và mặt cửa ra."""
    bottom = find_plane_face(body, "z", 0.0, -1)
    open_end = find_plane_face(body, "y", v["length"], +1)
    features = component.features.shellFeatures
    shell_input = features.createInput(object_collection([bottom, open_end]), False)
    shell_input.insideThickness = value("wall_t")
    require_healthy(features.add(shell_input), "Shell")


# ---------------- Khe nghiêng ----------------
def cut_first_louver(component, body, plane, v, y0, y0_expr, name):
    """Khe đầu hàng trên thành trái (X âm), tiết diện hình bình hành nhìn từ trên xuống.

    Miệng ngoài (X = -width/2) bắt đầu ở Y = y0 (phía thượng nguồn), miệng trong lệch về +Y
    một đoạn (bề dày cắt) * tan(louver_angle).
    """
    sketch = new_sketch(component, plane, name)
    outer_x = -v["width"] / 2 - SLOT_OVERSHOOT_MM
    inner_x = -v["width"] / 2 + v["wall_t"] + SLOT_OVERSHOOT_MM
    shift = (v["wall_t"] + 2 * SLOT_OVERSHOOT_MM) * math.tan(math.radians(v["louver_angle"]))
    z = v["hole_z"]
    outer, slant_top, inner, slant_bottom = closed_polygon(sketch, [
        sketch_point(sketch, outer_x, y0, z),
        sketch_point(sketch, outer_x, y0 + v["hole_w"], z),
        sketch_point(sketch, inner_x, y0 + v["hole_w"] + shift, z),
        sketch_point(sketch, inner_x, y0 + shift, z),
    ])
    constrain_along(sketch, outer, "y")
    constrain_along(sketch, inner, "y")
    sketch.geometricConstraints.addParallel(slant_top, slant_bottom)

    origin = sketch.originPoint
    along_x = orientation_along(sketch, "x")
    along_y = orientation_along(sketch, "y")
    outer_low = outer.startSketchPoint
    inner_low = inner.endSketchPoint
    dim_distance(sketch, origin, outer_low, along_x, "width / 2 + %s" % SLOT_OVERSHOOT)
    dim_distance(sketch, origin, inner_low, along_x, "width / 2 - wall_t - %s" % SLOT_OVERSHOOT)
    dim_distance(sketch, origin, outer_low, along_y, y0_expr)
    dim_distance(sketch, outer_low, outer.endSketchPoint, along_y, "hole_w")
    dim_distance(sketch, outer_low, inner_low, along_y, "(wall_t + 2 * %s) * tan(louver_angle)" % SLOT_OVERSHOOT)
    return extrude(component, [only_profile(sketch)], "hole_h", CUT, name, participants=[body])


def louver_row(component, first_cut, name):
    """Nhân khe đầu hàng theo +Y: hole_count khe, cách nhau hole_pitch."""
    patterns = component.features.rectangularPatternFeatures
    row_input = patterns.createInput(object_collection([first_cut]), component.yConstructionAxis,
                                     value("hole_count"), value("hole_pitch"),
                                     adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    return require_healthy(patterns.add(row_input), name)


def cut_louvers(component, body, v):
    """Một hàng khe cho mỗi nửa trên thành trái, rồi đối xứng sang thành phải.

    Mỗi nửa có khe đầu riêng vì Fusion không nhân được một pattern
    (PATTERN_FEATURES_NO_PASTE_INT_EDGES trên build 2706.1.14).
    """
    plane = offset_plane(component, component.xYConstructionPlane, "hole_z", "Louver bottom plane")
    closed_cut = cut_first_louver(component, body, plane, v, v["hole_start"], "hole_start",
                                  "Louver slot closed half")
    closed_row = louver_row(component, closed_cut, "Louver row closed half")
    open_cut = cut_first_louver(component, body, plane, v, v["length"] / 2 + v["hole_start"],
                                "length / 2 + hole_start", "Louver slot open half")
    open_row = louver_row(component, open_cut, "Louver row open half")

    # Mirror qua mặt YZ giữ Y, nên miệng trong thành phải cũng lệch về phía cửa ra.
    mirrors = component.features.mirrorFeatures
    mirror_input = mirrors.createInput(object_collection([closed_cut, closed_row, open_cut, open_row]),
                                       component.yZConstructionPlane)
    require_healthy(mirrors.add(mirror_input), "Louvers right wall")


# ---------------- Nam châm ----------------
MAGNET_BLOCK_EXPR = "(magnet_d + 2 * magnet_clearance + 2 * magnet_rim)"
MAGNET_PAD_H_EXPR = "(magnet_h + magnet_clearance + magnet_rim)"


def sketch_magnet_pad(component, v):
    """Tiết diện đế trên mặt XZ (thành phải): chữ nhật đáy, mặt trên vát 45° về phía thành.

    Lấn 1 mm vào thành để Join chắc chắn. Vát 45° để khi in lật mái xuống không cần support.
    """
    sketch = new_sketch(component, component.xZConstructionPlane, "Magnet pad section")
    x_axis_line = sketch.project(component.xConstructionAxis).item(0)
    pocket_r = v["magnet_d"] / 2 + v["magnet_clearance"]
    block = 2 * pocket_r + 2 * v["magnet_rim"]
    pad_h = v["magnet_h"] + v["magnet_clearance"] + v["magnet_rim"]
    inner_face_x = v["width"] / 2 - v["wall_t"]
    pad_depth = block - v["wall_t"]
    in_wall_x = inner_face_x + 1
    pad_x = v["width"] / 2 - block

    bottom, pad_side, slope, wall_side = closed_polygon(sketch, [
        sketch_point(sketch, in_wall_x, 0, 0),
        sketch_point(sketch, pad_x, 0, 0),
        sketch_point(sketch, pad_x, 0, pad_h),
        sketch_point(sketch, in_wall_x, 0, pad_h + pad_depth + 1),
    ])
    sketch.geometricConstraints.addCollinear(bottom, x_axis_line)
    constrain_along(sketch, pad_side, "z")
    constrain_along(sketch, wall_side, "z")

    origin = sketch.originPoint
    along_x = orientation_along(sketch, "x")
    along_z = orientation_along(sketch, "z")
    dim_distance(sketch, origin, bottom.startSketchPoint, along_x, "width / 2 - wall_t + 1 mm")
    dim_distance(sketch, origin, bottom.endSketchPoint, along_x, "width / 2 - " + MAGNET_BLOCK_EXPR)
    dim_distance(sketch, bottom.endSketchPoint, pad_side.endSketchPoint, along_z, MAGNET_PAD_H_EXPR)
    # Đỉnh vát cao hơn đỉnh đế đúng bằng bề ngang vát (độ nhô + 1 mm lấn thành) -> 45°.
    dim_distance(sketch, bottom.startSketchPoint, wall_side.startSketchPoint, along_z,
                 "%s + %s - wall_t + 1 mm" % (MAGNET_PAD_H_EXPR, MAGNET_BLOCK_EXPR))
    return only_profile(sketch)


def cut_magnet_pockets(component, body, v):
    """Hai lỗ trụ mở ở mặt đáy thành phải, tâm cách mặt ngoài magnet_rim + bán kính lỗ."""
    sketch = new_sketch(component, component.xYConstructionPlane, "Magnet pockets")
    circles = sketch.sketchCurves.sketchCircles
    pocket_r = v["magnet_d"] / 2 + v["magnet_clearance"]
    center_x = v["width"] / 2 - v["magnet_rim"] - pocket_r
    near_start = circles.addByCenterRadius(point(center_x, v["magnet_inset"]), cm(pocket_r))
    near_split = circles.addByCenterRadius(point(center_x, v["length"] / 2 - v["magnet_inset"]), cm(pocket_r))
    # Hai tâm cùng X: khóa bằng đường dựng thẳng đứng. Gán kích thước ngang lần hai từ gốc
    # cho điểm cùng X bị Fusion 2706.1.17 báo VCS_SKETCH_OVER_CONSTRAINTS.
    link = sketch.sketchCurves.sketchLines.addByTwoPoints(near_start.centerSketchPoint,
                                                          near_split.centerSketchPoint)
    link.isConstruction = True
    sketch.geometricConstraints.addVertical(link)
    sketch.geometricConstraints.addEqual(near_start, near_split)

    origin = sketch.originPoint
    start_center = near_start.centerSketchPoint
    dim_distance(sketch, origin, start_center, HORIZONTAL,
                 "width / 2 - magnet_rim - (magnet_d / 2 + magnet_clearance)")
    dim_distance(sketch, origin, start_center, VERTICAL, "magnet_inset")
    dim_distance(sketch, start_center, near_split.centerSketchPoint, VERTICAL, "length / 2 - 2 * magnet_inset")
    diameter = sketch.sketchDimensions.addDiameterDimension(
        near_start, adsk.core.Point3D.create(start_center.geometry.x + 0.7, start_center.geometry.y + 0.7, 0))
    diameter.parameter.expression = "magnet_d + 2 * magnet_clearance"
    if sketch.profiles.count != 2:
        raise RuntimeError("Sketch lỗ nam châm cần 2 profile, có %d" % sketch.profiles.count)
    profiles = [sketch.profiles.item(0), sketch.profiles.item(1)]
    return extrude(component, profiles, "magnet_h + magnet_clearance", CUT, "Magnet pockets",
                   participants=[body])


def add_magnet_mounts(component, body, mid_plane, v):
    """8 chỗ nam châm: mỗi thành dài, mỗi nửa có 2 chỗ cách đầu và cuối nửa magnet_inset.

    Dựng 2 chỗ trên thành phải của nửa kín, mirror qua mặt chia (Y = length/2) sang nửa hở,
    rồi mirror qua mặt YZ sang thành trái. Làm trước khi chia đôi nên chỉ có một thân.
    """
    section = sketch_magnet_pad(component, v)
    pad_start = extrude(component, [section], "magnet_pad_len", JOIN, "Magnet pad near start",
                        start_offset_expr="magnet_inset - magnet_pad_len / 2", participants=[body])
    pad_end = extrude(component, [section], "magnet_pad_len", JOIN, "Magnet pad near split",
                      start_offset_expr="length / 2 - magnet_inset - magnet_pad_len / 2", participants=[body])
    pockets = cut_magnet_pockets(component, body, v)

    mirrors = component.features.mirrorFeatures
    to_open_half = require_healthy(mirrors.add(mirrors.createInput(
        object_collection([pad_start, pad_end, pockets]), mid_plane)), "Magnets open half")
    require_healthy(mirrors.add(mirrors.createInput(
        object_collection([pad_start, pad_end, pockets, to_open_half]), component.yZConstructionPlane)),
        "Magnets left wall")


# ---------------- Chia đôi và chốt ghép ----------------
def create_mid_plane(component, v):
    plane = offset_plane(component, component.xZConstructionPlane, "length / 2", "Split plane")
    if not same(plane.geometry.origin.y, v["length"] / 2):
        raise RuntimeError("Mặt chia không nằm tại Y = length / 2")
    return plane


def split_halves(component, body, plane, v):
    features = component.features.splitBodyFeatures
    require_healthy(features.add(features.createInput(body, plane, True)), "Split at length / 2")
    closed_half, open_half = None, None
    for candidate in component.bRepBodies:
        if candidate.physicalProperties.centerOfMass.y < cm(v["length"] / 2):
            closed_half = candidate
        else:
            open_half = candidate
    if closed_half is None or open_half is None or component.bRepBodies.count != 2:
        raise RuntimeError("Chia đôi không ra đúng 2 nửa")
    closed_half.name = "Closed half"
    open_half.name = "Open half"
    return closed_half, open_half


def sketch_hook(component, v, name, grow_mm, grow_expr):
    """Hình bình hành trên mặt YZ: cạnh gốc tại Y = length/2, đầu chốt ở Y = length/2 + tab_len.

    Đáy dốc lên phía mặt ghép nên kéo nửa hở theo +Y bị chặn; tháo bằng cách nâng nửa hở
    lên theo độ dốc. grow_mm / grow_expr nới mỗi phía (0 cho chốt, joint_clearance cho lỗ chốt).
    """
    sketch = new_sketch(component, component.yZConstructionPlane, name)
    g = grow_mm
    root_y = v["length"] / 2
    tip_y = root_y + v["tab_len"] + g
    root_low_z = v["tab_z"] + v["tab_rise"] - g
    tip_low_z = v["tab_z"] - g
    height = v["tab_h"] + 2 * g
    root_low, root_high, tip_high, tip_low = (
        sketch_point(sketch, 0, root_y, root_low_z),
        sketch_point(sketch, 0, root_y, root_low_z + height),
        sketch_point(sketch, 0, tip_y, tip_low_z + height),
        sketch_point(sketch, 0, tip_y, tip_low_z),
    )
    root, slant_top, tip, slant_bottom = closed_polygon(sketch, [root_low, root_high, tip_high, tip_low])
    constrain_along(sketch, root, "z")
    constrain_along(sketch, tip, "z")
    sketch.geometricConstraints.addParallel(slant_top, slant_bottom)

    origin = sketch.originPoint
    along_y = orientation_along(sketch, "y")
    along_z = orientation_along(sketch, "z")
    root_low_point = root.startSketchPoint
    tip_low_point = tip.endSketchPoint
    dim_distance(sketch, origin, root_low_point, along_y, "length / 2")
    dim_distance(sketch, origin, root_low_point, along_z, "tab_z + tab_rise - %s" % grow_expr)
    dim_distance(sketch, root_low_point, root.endSketchPoint, along_z, "tab_h + 2 * %s" % grow_expr)
    dim_distance(sketch, origin, tip_low_point, along_y, "length / 2 + tab_len + %s" % grow_expr)
    dim_distance(sketch, origin, tip_low_point, along_z, "tab_z - %s" % grow_expr)
    return only_profile(sketch)


def add_hook_joint(component, closed_half, open_half, v):
    """Chốt trên nửa kín nhô sang nửa hở, ở cả hai thành dài; khoét lỗ chốt tương ứng ở nửa hở.

    Hai extrude bắt đầu ở width/2 - wall_t và -width/2 theo pháp tuyến mặt YZ,
    nên bao đúng hai thành dù pháp tuyến mặt YZ là +X hay -X.
    """
    tab = sketch_hook(component, v, "Hook tab", 0.0, "0 mm")
    extrude(component, [tab], "wall_t", JOIN, "Hook tab wall A",
            start_offset_expr="width / 2 - wall_t", participants=[closed_half])
    extrude(component, [tab], "wall_t", JOIN, "Hook tab wall B",
            start_offset_expr="-width / 2", participants=[closed_half])

    socket = sketch_hook(component, v, "Hook socket", v["joint_clearance"], "joint_clearance")
    extrude(component, [socket], "wall_t + 2 mm", CUT, "Hook socket wall A",
            start_offset_expr="width / 2 - wall_t - 1 mm", participants=[open_half])
    extrude(component, [socket], "wall_t + 2 mm", CUT, "Hook socket wall B",
            start_offset_expr="-width / 2 - 1 mm", participants=[open_half])


# ---------------- Lá hướng gió ở cửa ra ----------------
def sketch_vane(component, v):
    """Một lá phẳng (hình chữ nhật mỏng) đứng, tâm ở X = -(width/2 - vane_margin), sát cửa ra.

    Trục lá có hướng (sin a, cos a) với a = vane_angle. Góc khóa bằng kích thước góc
    giữa trục X và trục lá = 90° - vane_angle (luôn trong 45..135°, không bao giờ bằng 0).
    """
    sketch = new_sketch(component, component.xYConstructionPlane, "Outlet vane")
    lines = sketch.sketchCurves.sketchLines
    constraints = sketch.geometricConstraints
    x_axis_line = sketch.project(component.xConstructionAxis).item(0)

    a = math.radians(v["vane_angle"])
    along = (math.sin(a), math.cos(a))
    across = (math.cos(a), -math.sin(a))
    center_x = -(v["width"] / 2 - v["vane_margin"])
    center_y = v["length"] - v["vane_inset"] - v["vane_len"] / 2
    half_len = v["vane_len"] / 2
    half_t = v["vane_t"] / 2

    def at(along_mm, across_mm):
        return point(center_x + along[0] * along_mm + across[0] * across_mm,
                     center_y + along[1] * along_mm + across[1] * across_mm)

    # Trục lá: đường dựng từ đuôi (phía trong) tới mép ra (phía cửa ra).
    axis = lines.addByTwoPoints(at(-half_len, 0), at(half_len, 0))
    axis.isConstruction = True
    center = sketch.sketchPoints.add(at(0, 0))
    constraints.addMidPoint(center, axis)

    side_a, front, side_b, back = closed_polygon(sketch, [
        at(-half_len, half_t), at(half_len, half_t), at(half_len, -half_t), at(-half_len, -half_t)])
    constraints.addParallel(side_a, axis)
    constraints.addParallel(side_b, axis)
    constraints.addPerpendicular(front, axis)
    constraints.addPerpendicular(back, axis)
    constraints.addMidPoint(axis.startSketchPoint, back)
    constraints.addCoincident(axis.endSketchPoint, front)

    origin = sketch.originPoint
    dim_distance(sketch, origin, center, HORIZONTAL, "width / 2 - vane_margin")
    dim_distance(sketch, origin, center, VERTICAL, "length - vane_inset - vane_len / 2")
    dim_distance(sketch, axis.startSketchPoint, axis.endSketchPoint,
                 adsk.fusion.DimensionOrientations.AlignedDimensionOrientation, "vane_len")
    offset = sketch.sketchDimensions.addOffsetDimension(side_a, side_b, at(0, half_t + 3))
    offset.parameter.expression = "vane_t"

    # Chữ kích thước góc đặt trong góc giữa tia +X và trục lá (tính từ giao điểm với trục X),
    # để Fusion đo đúng góc 90° - vane_angle chứ không phải góc bù.
    to_x_axis = center_y / along[1]
    corner_x = center_x - along[0] * to_x_axis
    half_angle = (math.pi / 2 - a) / 2
    text = adsk.core.Point3D.create(cm(corner_x) + 3 * math.cos(half_angle), 3 * math.sin(half_angle), 0)
    angle = sketch.sketchDimensions.addAngularDimension(x_axis_line, axis, text)
    angle.parameter.expression = "90 deg - vane_angle"
    return only_profile(sketch)


def add_outlet_vanes(component, open_half, v):
    """Lá đứng từ mép dưới lên lồng nửa bề dày mái, nhân đều theo X trong khoảng width - 2*vane_margin."""
    vane = extrude(component, [sketch_vane(component, v)], "height - wall_t / 2", JOIN,
                   "Outlet vane", participants=[open_half])
    patterns = component.features.rectangularPatternFeatures
    row_input = patterns.createInput(object_collection([vane]), component.xConstructionAxis,
                                     value("vane_count"), value("width - 2 * vane_margin"),
                                     adsk.fusion.PatternDistanceType.ExtentPatternDistanceType)
    require_healthy(patterns.add(row_input), "Outlet vane row")


# ---------------- Entry ----------------
def unconstrained_sketches(design):
    names = []
    for component in design.allComponents:
        for sketch in component.sketches:
            if not sketch.isFullyConstrained:
                names.append(component.name + "/" + sketch.name)
    return names


def body_report(body):
    box = body.boundingBox
    return {
        "solid": body.isSolid,
        "volume_mm3": round(body.physicalProperties.volume * 1000.0, 1),
        "min_mm": [round(box.minPoint.x * 10, 3), round(box.minPoint.y * 10, 3), round(box.minPoint.z * 10, 3)],
        "max_mm": [round(box.maxPoint.x * 10, 3), round(box.maxPoint.y * 10, 3), round(box.maxPoint.z * 10, 3)],
    }


def build(app, overrides=None, document_name="PC deflector"):
    """Tạo document mới, dựng chụp hai nửa, trả thông tin build."""
    if overrides is None:
        overrides = {}
    for name in overrides:
        if name not in [row[0] for row in USER_PARAMETERS]:
            raise ValueError("Không có tham số tên: " + name)
    document = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    document.name = document_name
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    create_user_parameters(design, overrides)
    v = read_parameter_values(design)
    check_parameters(v)

    component = design.rootComponent
    body = build_block(component, v)
    round_closed_end_and_roof(component, body, v)
    hollow_out(component, body, v)
    cut_louvers(component, body, v)
    mid_plane = create_mid_plane(component, v)
    add_magnet_mounts(component, body, mid_plane, v)
    closed_half, open_half = split_halves(component, body, mid_plane, v)
    add_hook_joint(component, closed_half, open_half, v)
    add_outlet_vanes(component, open_half, v)

    return {
        "document": document.name,
        "unconstrained_sketches": unconstrained_sketches(design),
        "parts": {b.name: body_report(b) for b in component.bRepBodies},
    }


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        report = build(app)
        message = "\n".join("%s: %s mm3" % (name, info["volume_mm3"]) for name, info in report["parts"].items())
        if report["unconstrained_sketches"]:
            message += "\n\nSketch chưa khóa hết: " + ", ".join(report["unconstrained_sketches"])
        ui.messageBox("Đã dựng xong:\n" + message)
    except Exception:
        ui.messageBox("Lỗi khi dựng:\n" + traceback.format_exc())
