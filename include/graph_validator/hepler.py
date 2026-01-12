from .data_structures import Point2D, Edge
from shapely.geometry import Point, Polygon
from typing import List


def is_point_in_polygon(point: Point2D, polygon: List[Point2D]) -> bool:
    sg_polygon = Polygon([(pt.x, pt.y) for pt in polygon])
    return sg_polygon.contains(Point(point.x, point.y))


def is_edge_in_polygon(edge: Edge, polygon: List[Point2D]) -> bool:
    sg_polygon = Polygon([(pt.x, pt.y) for pt in polygon])
    if not edge.origin_node:
        return sg_polygon.contains(Point(edge.start_node.position.x, edge.start_node.position.y)) and sg_polygon.contains(Point(edge.end_node.position.x, edge.end_node.position.y))
    else:
        return sg_polygon.contains(Point(edge.start_node.position.x, edge.start_node.position.y)) and sg_polygon.contains(Point(edge.end_node.position.x, edge.end_node.position.y)) and sg_polygon.contains(Point(edge.origin_node.position.x, edge.origin_node.position.y))
