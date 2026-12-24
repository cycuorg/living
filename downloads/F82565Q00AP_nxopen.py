# F82565Q00AP door lever - NXOpen Python journal (units: mm)
# Run inside NX: Alt+F8 (Journal > Play). Uses the work part if it is empty,
# otherwise creates a new part. Geometry is derived from the SCAD model,
# NOT from a manufacturer drawing.
import os
import tempfile
import time

import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities

PARAMS = [
    ("w_tip", "18"), ("w_neck", "13.5"), ("w_ear_left", "2"), ("w_crank", "12.25"),
    ("w_body_blade", "39.25"), ("w_body", "8.5"), ("w_ear_right", "3.5"),
    ("pin_d", "4.98"), ("pin_x", "53.78"), ("pin_z", "31.97"),
    ("pin_len_left", "5.97"), ("pin_len_right", "5.27"), ("eps", "0.01"),
    ("y_tip", "0"), ("y_neck", "y_tip+w_tip"), ("y_ear_left", "y_neck+w_neck"),
    ("y_crank", "y_ear_left+w_ear_left"), ("y_body_blade", "y_crank+w_crank"),
    ("y_body", "y_body_blade+w_body_blade"), ("y_ear_right", "y_body+w_body"),
    ("y_end", "y_ear_right+w_ear_right"),
]

# Profiles as (x, z) pairs on the X-Z plane
PROFILES = {
    "tip": [[17.22, 21.54], [14.71, 16.07], [0.64, 22.55], [0.03, 24.78], [0.22, 25.18], [5.18, 27.04]],
    "neck": [[20.05, 11.67], [14.01, 14.46], [13.07, 12.43], [3.09, 17.05], [7.23, 26.12], [17.24, 21.55], [16.39, 19.68], [22.46, 16.88]],
    "ear_left": [[38.23, 27.34], [40.67, 32.65], [49.8, 37.34], [53.89, 38.07], [59.09, 36.01], [60.02, 30.95], [57.42, 27.73], [57.26, 26.68], [57.58, 25.73], [58.72, 24.69], [64.53, 22.36], [62.36, 16.85]],
    "ear_left1": [[23.33, 10.16], [14.01, 14.46], [13.07, 12.43], [3.1, 17.05], [7.24, 26.12], [17.25, 21.55], [16.39, 19.68], [25.74, 15.38]],
    "crank": [[4.8, 14.05], [27.33, 3.65], [36.52, 0.04], [57.21, 3.73], [63.46, 19.65], [39.08, 29.13], [32.39, 14.59], [9.79, 24.96]],
    "body_blade": [[86.54, 4.27], [74.98, 8.89], [75.11, 9.05], [61.56, 14.07], [63.62, 19.58], [63.48, 19.66], [39.1, 29.14], [27.38, 3.66], [36.54, 0.06], [69.89, 6.01], [84.86, 0.06]],
    "body": [[63.52, 19.67], [57.28, 3.76], [36.55, 0.07], [27.39, 3.67], [39.13, 29.15]],
    "ear_right": [[27.39, 3.68], [36.55, 0.07], [57.3, 3.76], [64.61, 22.39], [58.79, 24.72], [57.81, 25.52], [57.49, 26.09], [57.35, 27.11], [57.63, 28.08], [60.06, 30.98], [59.17, 36.04], [53.97, 38.11], [49.86, 37.38], [40.74, 32.68]],
}

# (profile, width/position key). Order matters: each body must overlap
# the bodies already united, so ear_left comes after crank.
SLABS = [
    ("tip", "tip"), ("neck", "neck"), ("ear_left1", "ear_left"),
    ("crank", "crank"), ("ear_left", "ear_left"),
    ("body_blade", "body_blade"), ("body", "body"), ("ear_right", "ear_right"),
]

UPDATE = NXOpen.SmartObject.UpdateOption.WithinModeling
BOOL = NXOpen.GeometricUtilities.BooleanOperation.BooleanType


def get_part(session):
    part = session.Parts.Work
    if part is None or len(list(part.Bodies)) > 0:
        name = "F82565Q00AP_%d.prt" % int(time.time())
        session.Parts.NewDisplay(os.path.join(tempfile.gettempdir(), name),
                                 NXOpen.Part.Units.Millimeters)
        part = session.Parts.Work
    session.ApplicationSwitchImmediate("UG_APP_MODELING")
    return part


def set_boolean(builder, target):
    if target is None:
        builder.BooleanOperation.Type = BOOL.Create
        builder.BooleanOperation.SetTargetBodies([NXOpen.Body.Null])
    else:
        builder.BooleanOperation.Type = BOOL.Unite
        builder.BooleanOperation.SetTargetBodies([target])


def extrude_slab(part, name, pts, key, target):
    p3 = [NXOpen.Point3d(float(x), 0.0, float(z)) for x, z in pts]
    lines = [part.Curves.CreateLine(a, b) for a, b in zip(p3, p3[1:] + p3[:1])]

    builder = part.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
    section = part.Sections.CreateSection(0.00095, 0.001, 0.5)
    rule = part.ScRuleFactory.CreateRuleCurveDumb(lines)
    section.AddToSection([rule], lines[0], NXOpen.NXObject.Null,
                         NXOpen.NXObject.Null, p3[0], NXOpen.Section.Mode.Create, False)
    builder.Section = section
    builder.Direction = part.Directions.CreateDirection(
        NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Vector3d(0.0, 1.0, 0.0), UPDATE)

    # Profiles lie on Y = 0, so the limits are absolute Y positions
    builder.Limits.StartExtend.Value.RightHandSide = "y_%s-eps" % key
    builder.Limits.EndExtend.Value.RightHandSide = "y_%s+w_%s+eps" % (key, key)
    set_boolean(builder, target)

    feature = builder.CommitFeature()
    builder.Destroy()
    feature.SetName("Slab_" + name)
    return target if target is not None else feature.GetBodies()[0]


def smart_point(part, x, y, z):
    scalars = []
    for text in (x, y, z):
        unit = part.UnitCollection.FindObject("MilliMeter")
        exp = part.Expressions.CreateSystemExpressionWithUnits(text, unit)
        scalars.append(part.Scalars.CreateScalarExpression(
            exp, NXOpen.Scalar.DimensionalityType.Length, UPDATE))
    return part.Points.CreatePoint(scalars[0], scalars[1], scalars[2], UPDATE)


def add_pin(part, name, y_expr, len_expr, target):
    builder = part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    builder.Type = NXOpen.Features.CylinderBuilder.Types.AxisDiameterAndHeight
    builder.Axis.Point = smart_point(part, "pin_x", y_expr, "pin_z")
    builder.Axis.Direction = part.Directions.CreateDirection(
        NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Vector3d(0.0, 1.0, 0.0), UPDATE)
    builder.Diameter.RightHandSide = "pin_d"
    builder.Height.RightHandSide = len_expr
    set_boolean(builder, target)
    feature = builder.CommitFeature()
    builder.Destroy()
    feature.SetName(name)


def add_datums(part):
    # Reference datums (fixed: they do not follow the expressions)
    # A: pivot axis;  B: right shoulder Y = 97;  C: plane through axis A and the tip
    part.Datums.CreateFixedDatumAxis(NXOpen.Point3d(53.78, 0.0, 31.97),
                                     NXOpen.Point3d(53.78, 110.0, 31.97))
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 0.0, 0.0, 1.0
    m.Yx, m.Yy, m.Yz = 1.0, 0.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 1.0, 0.0
    part.Datums.CreateFixedDatumPlane(NXOpen.Point3d(53.78, 97.0, 31.97), m)

    dx, dz = 0.03 - 53.78, 24.78 - 31.97
    n = (dx * dx + dz * dz) ** 0.5
    ux, uz = dx / n, dz / n
    c = NXOpen.Matrix3x3()
    c.Xx, c.Xy, c.Xz = ux, 0.0, uz
    c.Yx, c.Yy, c.Yz = 0.0, 1.0, 0.0
    c.Zx, c.Zy, c.Zz = -uz, 0.0, ux
    part.Datums.CreateFixedDatumPlane(NXOpen.Point3d(53.78, 51.0, 31.97), c)


def main():
    session = NXOpen.Session.GetSession()
    part = get_part(session)
    log = session.ListingWindow
    log.Open()

    mm = part.UnitCollection.FindObject("MilliMeter")
    for name, value in PARAMS:
        part.Expressions.CreateWithUnits("%s=%s" % (name, value), mm)

    mark = session.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "F82565Q00AP")
    body = None
    for name, key in SLABS:
        log.WriteLine("Extrude " + name)
        body = extrude_slab(part, name, PROFILES[name], key, body)

    add_pin(part, "Pin_left", "y_crank-eps", "pin_len_left", body)
    add_pin(part, "Pin_right", "y_end-eps", "pin_len_right", body)
    add_datums(part)
    session.UpdateManager.DoUpdate(mark)

    log.WriteLine("Done. Solid bodies: %d (expected 1)" % len(list(part.Bodies)))


if __name__ == "__main__":
    main()