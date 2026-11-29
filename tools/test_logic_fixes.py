import os
import sys
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ezdxf
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from appParsers.ParseDXF import (
    dxfsolid2shapely,
    dxftrace2shapely,
    dxfpolyline2shapely,
    dxflwpolyline2shapely,
    get_geo_from_insert,
)
from appParsers.ParseSVG import svgparselength, svgparse_viewbox, svgrect2shapely

def test_all():
    print('--- Testing DXF SOLID/TRACE ---')
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    solid = msp.add_solid([(0, 0), (10, 0), (0, 10), (10, 10)])
    poly = dxfsolid2shapely(solid)
    assert isinstance(poly, Polygon), f'Expected Polygon, got {type(poly)}'
    assert round(poly.area, 2) == 100.0, f'Expected area 100, got {poly.area}'
    print('DXF SOLID: PASS, area =', poly.area)

    trace = msp.add_trace([(0, 0), (10, 0), (0, 5), (10, 5)])
    poly_trace = dxftrace2shapely(trace)
    assert isinstance(poly_trace, Polygon)
    assert round(poly_trace.area, 2) == 50.0
    print('DXF TRACE: PASS, area =', poly_trace.area)

    print('--- Testing DXF Polyline empty / 1 pt guard ---')
    assert dxfpolyline2shapely(msp.add_polyline2d([])) is None
    print('DXF Polyline empty: PASS')

    print('--- Testing DXF INSERT array & transform ---')
    blk = doc.blocks.new(name='TEST_BLK')
    blk.add_line((0, 0), (5, 0))
    ins = msp.add_blockref(
        'TEST_BLK',
        insert=(10, 20),
        dxfattribs={
            'rotation': 90,
            'xscale': 2,
            'yscale': 1,
            'row_count': 2,
            'column_count': 2,
            'row_spacing': 5,
            'column_spacing': 10,
        },
    )
    geos = get_geo_from_insert(doc, ins)
    assert len(geos) == 4, f'Expected 4 array instances, got {len(geos)}'
    print('DXF INSERT array: PASS, instances =', len(geos))

    print('--- Testing SVG parselength & viewbox ---')
    assert svgparselength(None) == (0.0, None)
    assert svgparselength('invalid') == (0.0, None)
    assert svgparselength('100.5mm') == (100.5, 'mm')
    print('SVG parselength: PASS')

    root_space = ET.fromstring('<svg viewBox="0 0 100 200" width="50"></svg>')
    root_comma = ET.fromstring('<svg viewBox="0,0,100,200" width="50"></svg>')
    assert svgparse_viewbox(root_space) == 0.5
    assert svgparse_viewbox(root_comma) == 0.5
    print('SVG viewbox comma and space: PASS')

    rect_rx_only = ET.fromstring('<rect x="0" y="0" width="10" height="10" rx="2"/>')
    poly_rect = svgrect2shapely(rect_rx_only)
    assert isinstance(poly_rect, Polygon)
    assert poly_rect.is_valid
    print('SVG rect rx fallback: PASS, area =', round(poly_rect.area, 2))

    print('--- Testing GeometryObject DXF export ---')
    from collections import defaultdict
    from unittest.mock import MagicMock
    from appObjects.FlatCAMGeometry import GeometryObject
    from shapely.geometry import box

    app_mock = MagicMock()
    app_mock.defaults = defaultdict(lambda: 0, {'units': 'MM', 'geometry_circle_steps': 64, 'global_tolerance': 0.01})
    app_mock.decimals = 4
    GeometryObject.app = app_mock

    geo = GeometryObject('test_geo')
    geo.solid_geometry = [box(0, 0, 10, 10), Point(5, 5), LineString([(0, 0), (1, 1)])]
    dwg = geo.export_dxf()
    assert dwg is not None, 'export_dxf returned None'
    types = [e.dxftype() for e in dwg.modelspace()]
    assert 'LWPOLYLINE' in types
    assert 'HATCH' in types
    assert 'POINT' in types
    print('GeometryObject export_dxf: PASS')

    print('--- Testing descartes PolygonPatch on Shapely 2.0 ---')
    from descartes.patch import PolygonPatch
    test_poly = Point(0, 0).buffer(5.0)
    patch = PolygonPatch(test_poly)
    assert patch is not None
    print('PolygonPatch: PASS')

    print('--- Testing Geometry plot of Shapely 2 MultiPolygon ---')
    from appObjects.FlatCAMGeometry import GeometryObject

    class PlotProbe:
        options = {'plot': True}

        def __init__(self):
            self.shapes = []

        def add_shape(self, **kwargs):
            self.shapes.append(kwargs['shape'])

        def plot_element(self, element, color=None, visible=None):
            return GeometryObject.plot_element(self, element, color=color, visible=visible)

    probe = PlotProbe()
    GeometryObject.plot_element(
        probe,
        MultiPolygon([box(0, 0, 1, 1), box(2, 0, 3, 1)]),
    )
    assert len(probe.shapes) == 2, f'Expected 2 drawable polygons, got {len(probe.shapes)}'
    print('Geometry MultiPolygon plot: PASS, shapes =', len(probe.shapes))

    print('--- Testing Excellon open drill path plotting ---')
    from camlib import CNCjob

    class ShapeProbe:
        def __init__(self):
            self.annotations_dict = {}
            self.shapes = []

        def add_shape(self, **kwargs):
            self.shapes.append(kwargs['shape'])

    plot_app = SimpleNamespace(defaults={
        'cncjob_travel_fill': '#000000',
        'cncjob_travel_line': '#000000',
        'cncjob_plot_fill': '#000000',
        'cncjob_plot_line': '#000000',
        'cncjob_coords_type': 'G90',
    })
    plot_job = SimpleNamespace(
        app=plot_app,
        origin_kind='excellon',
        tooldia=0.8,
        steps_per_circle=32,
        coordinates_type='G90',
    )
    plot_target = ShapeProbe()
    CNCjob.plot2(
        plot_job,
        tooldia=0.8,
        obj=plot_target,
        visible=True,
        gcode_parsed=[{'geom': LineString([(0, 0), (5, 5)]), 'kind': ['C', 'F']}],
        kind='cut',
    )
    assert len(plot_target.shapes) == 1
    assert plot_target.shapes[0].area > 0
    print('Excellon open path plot: PASS, shapes =', len(plot_target.shapes))

    print('--- Testing OR-Tools Excellon drill ordering ---')
    optimizer = object.__new__(CNCjob)
    drill_locations = [(float(i % 8), float(i // 8)) for i in range(47)]
    ordered_nodes = CNCjob.optimized_ortools_basic(optimizer, drill_locations)
    assert ordered_nodes and len(ordered_nodes) == len(drill_locations)
    assert all(isinstance(node, int) for node in ordered_nodes)
    print('OR-Tools drill ordering: PASS, points =', len(ordered_nodes))

    print('--- Testing NCC MultiPolygon distance calculation ---')
    from appTools.ToolNCC import NonCopperClear
    ncc_storage = {
        10: {
            'geometry': [
                {'solid': box(0, 0, 1, 1)},
                {'solid': box(3, 0, 4, 1)},
            ]
        }
    }
    ncc_msg, ncc_distance = NonCopperClear.find_optim_mp(ncc_storage, 4)
    assert ncc_msg == 'ok'
    assert ncc_distance == 2.0
    print('NCC MultiPolygon distance: PASS, distance =', ncc_distance)

    print('--- Testing NCC seed/line clearing with multipart intersections ---')
    from camlib import Geometry
    clear_app = SimpleNamespace(abort_flag=False)
    clear_probe = SimpleNamespace(app=clear_app)
    polygon_with_hole = Polygon(
        [(0, 0), (10, 0), (10, 10), (0, 10)],
        holes=[[(3, 3), (7, 3), (7, 7), (3, 7)]]
    )
    seed_paths = Geometry.clear_polygon2(
        clear_probe, polygon_with_hole, 0.8, 16, overlap=0.15,
        connect=False, contour=False
    )
    line_paths = Geometry.clear_polygon3(
        clear_probe, polygon_with_hole, 0.8, 16, overlap=0.15,
        connect=False, contour=False
    )
    assert seed_paths is not None and len(list(seed_paths.get_objects())) > 0
    assert line_paths is not None and len(list(line_paths.get_objects())) > 0
    print('NCC multipart clearing: PASS')

    print('--- Testing NCC empty-area subtraction with MultiPolygon target ---')
    from appTools.ToolNCC import NonCopperClear
    empty_area_probe = NonCopperClear.__new__(NonCopperClear)
    empty_area_probe.app = clear_app
    target = MultiPolygon([
        Polygon([(1, 1), (2, 1), (2, 2), (1, 2)]),
        Polygon([(4, 1), (5, 1), (5, 2), (4, 2)])
    ])
    boundary = Polygon(
        [(0, 0), (6, 0), (6, 3), (0, 3)]
    )
    for copper in (target, [target]):
        empty_area = empty_area_probe.get_ncc_empty_area(copper, boundary=boundary)
        assert empty_area.equals(boundary.difference(target))
    print('NCC empty-area MultiPolygon: PASS')

    print('ALL TESTS PASSED SUCCESSFULLY!')

if __name__ == '__main__':
    test_all()
