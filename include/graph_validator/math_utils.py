from typing import Tuple
import math


def dot(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1]


def sub(a: Tuple[float, float], b: Tuple[float, float]) -> Tuple[float, float]:
    return (a[0] - b[0], a[1] - b[1])


def norm(a: Tuple[float, float]) -> float:
    return math.hypot(a[0], a[1])


def cross(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return a[0] * b[1] - a[1] * b[0]


def distance_point_to_segment(P: Tuple[float, float], A: Tuple[float, float], B: Tuple[float, float]) -> float:
    AB = sub(B, A)
    AP = sub(P, A)
    BP = sub(P, B)
    if dot(AP, AB) < 0:
        return norm(AP)
    if dot(BP, AB) < 0:
        return norm(BP)
    return abs(cross(AP, AB)) / norm(AB)


def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> float:
    return cross(sub(B, A), sub(C, A))


def segments_intersect(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float], D: Tuple[float, float]) -> bool:
    return (ccw(A, B, C) * ccw(A, B, D) <= 0 and ccw(C, D, A) * ccw(C, D, B) <= 0)


def distance_between_segments(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float], D: Tuple[float, float]) -> float:
    if segments_intersect(A, B, C, D):
        return 0
    return min(
        distance_point_to_segment(A, C, D),
        distance_point_to_segment(B, C, D),
        distance_point_to_segment(C, A, B),
        distance_point_to_segment(D, A, B))


def angle_betweensegments(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float], D: Tuple[float, float]) -> float:
    AB = sub(A, B)
    CD = sub(C, D)
    return math.acos(min(1.0, max(-1.0, dot(AB, CD)/(norm(AB) * norm(CD)))))
