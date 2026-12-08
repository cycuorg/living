import cadquery as cq

# ==========================================
# Panasonic NN-ST557 爐門頂桿 (F82565Q00AP)
# 單位: mm (依據多視角正交照片比例重建)
# ==========================================

# 1. 主中空盒體 (含階梯底部與內部加強肋)
body_length = 55.0
body_width = 26.0
body_height = 24.0
wall = 2.0

main_box = (
    cq.Workplane("XY")
    .box(body_length, body_width, body_height, centered=(False, False, False))
)

# 挖空內部形成盒狀結構 (開口朝 -Y 方向，即內部機構側)
cavity = (
    cq.Workplane("XY")
    .workplane(offset=wall)
    .center(wall, -1.0)
    .rect(body_length - 2 * wall, body_width - wall + 1.0, centered=False)
    .extrude(body_height - 2 * wall)
)
part = main_box.cut(cavity)

# 內部兩道橫向加強肋
rib1 = (
    cq.Workplane("XY")
    .center(10.0, 0.0)
    .box(1.8, body_width - wall, body_height, centered=(False, False, False))
)
rib2 = (
    cq.Workplane("XY")
    .center(45.0, 0.0)
    .box(1.8, body_width - wall, body_height, centered=(False, False, False))
)
part = part.union(rib1).union(rib2)

# 前端按壓面階梯凸塊 (咬花面)
front_pad = (
    cq.Workplane("XY")
    .center(12.0, body_width)
    .box(33.0, 4.5, 19.0, centered=(False, False, False))
)
part = part.union(front_pad)

# 2. 雙側樞軸耳片與轉軸銷 (Pivot Lugs & Pins)
lug_positions_x = [-4.0, body_length]
for idx, lx in enumerate(lug_positions_x):
    lug = (
        cq.Workplane("XY")
        .center(lx, 0.0)
        .box(4.0, 8.0, 10.0, centered=(False, False, False))
    )
    part = part.union(lug)

# 兩側向外凸出的圓柱轉軸銷
pin_left = (
    cq.Workplane("YZ")
    .workplane(offset=-4.0)
    .center(4.0, 5.0)
    .circle(2.0)
    .extrude(-3.8)
)
pin_right = (
    cq.Workplane("YZ")
    .workplane(offset=body_length + 4.0)
    .center(4.0, 5.0)
    .circle(2.0)
    .extrude(3.8)
)
part = part.union(pin_left).union(pin_right)

# 3. 推桿延伸臂 (Actuator Arm) 與加強肋
arm_base = (
    cq.Workplane("XY")
    .center(body_length - 6.0, 14.0)
    .box(19.0, 6.0, 14.0, centered=(False, False, False))
)
# 三角形加強肋
gusset = (
    cq.Workplane("XZ")
    .workplane(offset=-14.0)
    .moveTo(body_length - 2.0, 14.0)
    .lineTo(body_length + 13.0, 14.0)
    .lineTo(body_length - 2.0, 23.5)
    .close()
    .extrude(-2.5)
)
part = part.union(arm_base).union(gusset)

# 4. 末端頂針柱 (Plunger Tip)
tip = (
    cq.Workplane("YZ")
    .workplane(offset=body_length + 13.0)
    .center(17.0, 8.5)
    .circle(2.6)
    .extrude(11.5)
)
part = part.union(tip)

# 5. 匯出為標準 STEP 格式
cq.exporters.export(part, "F82565Q00AP.step")
print("已成功匯出 F82565Q00AP.step")