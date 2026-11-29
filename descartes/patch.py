"""Paths and patches"""

from matplotlib.patches import PathPatch
from matplotlib.path import Path
from numpy import asarray, concatenate, ones


class Polygon(object):
    # Adapt Shapely or GeoJSON/geo_interface polygons to a common interface
    def __init__(self, context):
        if hasattr(context, 'interiors'):
            self.context = context
        else:
            self.context = getattr(context, '__geo_interface__', context)

    @property
    def geom_type(self):
        return (getattr(self.context, 'geom_type', None)
                or self.context['type'])

    @property
    def exterior(self):
        return (getattr(self.context, 'exterior', None) 
                or self.context['coordinates'][0])

    @property
    def interiors(self):
        value = getattr(self.context, 'interiors', None)
        if value is None:
            value = self.context['coordinates'][1:]
        return value


def PolygonPath(polygon):
    """Constructs a compound matplotlib path from a Shapely or GeoJSON-like
    geometric object (Polygon, MultiPolygon, or list)"""
    if hasattr(polygon, 'geom_type') and polygon.geom_type == 'MultiPolygon':
        polys = list(polygon.geoms)
    elif isinstance(polygon, (list, tuple)):
        polys = polygon
    elif hasattr(polygon, '__geo_interface__') and polygon.__geo_interface__.get('type') == 'MultiPolygon':
        coords_list = polygon.__geo_interface__.get('coordinates', [])
        all_verts = []
        all_codes = []
        for poly_coords in coords_list:
            for ring_coords in poly_coords:
                arr = asarray(ring_coords)
                all_verts.append(arr)
                c = ones(len(arr), dtype=Path.code_type) * Path.LINETO
                c[0] = Path.MOVETO
                all_codes.append(c)
        if all_verts:
            return Path(concatenate(all_verts), concatenate(all_codes))
        return Path(asarray([[0.0, 0.0]]), asarray([Path.MOVETO]))
    else:
        polys = [polygon]

    def coords_of(ob):
        return getattr(ob, 'coords', ob)

    def coding(ob):
        n = len(getattr(ob, 'coords', None) or ob)
        vals = ones(n, dtype=Path.code_type) * Path.LINETO
        vals[0] = Path.MOVETO
        return vals

    all_verts = []
    all_codes = []

    for p in polys:
        if p is None or (hasattr(p, 'is_empty') and p.is_empty):
            continue
        this = Polygon(p)
        if this.geom_type != 'Polygon':
            continue
        all_verts.append(asarray(coords_of(this.exterior)))
        all_codes.append(coding(this.exterior))
        for r in this.interiors:
            all_verts.append(asarray(coords_of(r)))
            all_codes.append(coding(r))

    if all_verts:
        return Path(concatenate(all_verts), concatenate(all_codes))
    return Path(asarray([[0.0, 0.0]]), asarray([Path.MOVETO]))


def PolygonPatch(polygon, **kwargs):
    """Constructs a matplotlib patch from a geometric object
    
    The `polygon` may be a Shapely or GeoJSON-like object with or without holes.
    The `kwargs` are those supported by the matplotlib.patches.Polygon class
    constructor. Returns an instance of matplotlib.patches.PathPatch.

    Example (using Shapely Point and a matplotlib axes):

      >>> b = Point(0, 0).buffer(1.0)
      >>> patch = PolygonPatch(b, fc='blue', ec='blue', alpha=0.5)
      >>> axis.add_patch(patch)

    """
    return PathPatch(PolygonPath(polygon), **kwargs)
