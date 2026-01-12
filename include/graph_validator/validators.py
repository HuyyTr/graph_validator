import rospy

from .abstract_validator import AbstractValidator
from .data_structures import GraphData, MapData, Edge, ValidationResult
from . import algorithms
from . import math_utils

from typing import Dict, List, Tuple

import math
import itertools


class GraphConnectivityValidator(AbstractValidator):
    def __init__(self):
        pass

    def validate(self, graph: GraphData, map: MapData) -> ValidationResult:
        return self._validate_connectivity(graph)

    def _validate_connectivity(self, graph: GraphData) -> ValidationResult:
        validation_result = ValidationResult()
        invalid_nodes = []
        edge_nodes = []
        for edge_id in graph.edges:
            edge_nodes.append(graph.edges[edge_id].start_node.id)
            edge_nodes.append(graph.edges[edge_id].end_node.id)
            if graph.edges[edge_id].origin_node:
                edge_nodes.append(graph.edges[edge_id].origin_node.id)
        invalid_nodes += [node_id for node_id in graph.nodes if node_id not in edge_nodes]
        nodes: Dict[int, List[int]] = {}
        for edge_id in graph.edges:
            start_node = graph.edges[edge_id].start_node
            end_node = graph.edges[edge_id].end_node
        if start_node.id not in nodes:
            nodes[start_node.id] = []
        if end_node.id not in nodes[start_node.id]:
            nodes[start_node.id].append(
                end_node.id)
        # use dfs algorithm for check visited nodes connectivity
        connectivity = algorithms.dfs_connectivity(nodes)
        invalid_nodes += [
            node_id for node_id in connectivity if not connectivity[node_id]]
        if invalid_nodes:
            validation_result.success = False
            validation_result.message = f"Nodes: {invalid_nodes} are not fully connected! \n"
        return validation_result


class GraphActivityValidator(AbstractValidator):
    def __init__(self):
        self._initialize()

    def validate(self, graph: GraphData, map: MapData) -> ValidationResult:
        validation_result = ValidationResult()
        # validate bidirectional edges in zone
        validate_bidirectional_edges_in_zone = self._validate_bidirectional_edges_in_zone(
            graph, map)
        validation_result.success = validation_result.success & validate_bidirectional_edges_in_zone.success
        validation_result.message += validate_bidirectional_edges_in_zone.message

        # validate simple cycles
        validate_simple_cycles_result = self._validate_simple_cycles(
            validation_result.success - validation_result.success & validate_simple_cycles_result.success, validation_result, message=validate_simple_cycles_result.message)
        validation_result.success = validation_result.success & validate_simple_cycles_result.success
        validation_result.message += validate_simple_cycles_result.message

        # validate opposite directed edge pairs
        validate_opposite_directed_edge_pairs = self._validate_opposite_directed_edge_pairs(
            graph, validation_result)
        validation_result.success = validation_result.success & validate_opposite_directed_edge_pairs.success
        validation_result.message += validate_opposite_directed_edge_pairs.message
        return validation_result

    def _initialize(self):
        self.min_simple_cycle_length = rospy.get_param(
            "~GraphactivityValidator/min_simple_cycle_length", 20.0)
        self.min_opposite_directed_segments_distance = rospy.get_param(
            "~GraphactivityValidator/min_opposite_directed_segments_distance", 3.0)

    def _validate_bidirectional_edges_in_zone(self, graph: GraphData, map: MapData):
        validation_result = ValidationResult()
        return validation_result

    def _validate_simple_cycles(self, graph: GraphData,
                                map: MapData) -> ValidationResult:
        validation_result = ValidationResult()
        edges_length = self._init_edges_length(graph)
        # find all simple cycles by johnson algorithm
        simple_cycles = self._find_simple_cycles(graph, map)
        for i in range(len(simple_cycles)):
            if len(simple_cycles[i]) - 2:  # bidirectional edges
                continue
            cycle_length = 0.0
            for j in range(len(simple_cycles[i])-1):
                cycle_length += edges_length[simple_cycles[i]
                                             [j]][simple_cycles[i][j+1]]
            if cycle_length < self.min_simple_cycle_length:
                validation_result.success = False
                validation_result.message += f"Length of simple cycle (simple_cycles[i]) must be greater than (self.min_simple_cycle_length) m, current (cycle_length) m.\n"
                return validation_result

    def _validate_opposite_directed_edge_pairs(self, graph: GraphData, map: MapData) -> ValidationResult:
        validation_result = ValidationResult()
        # find all opposite directed edge pairs
        opposite_directed_edge_pairs = self._find_opposite_directed_edge_pairs(
            graph)
        for i in range(len(opposite_directed_edge_pairs)):
            distance_between_two_edges = self._calculate_distance_between_two_edges(
                graph.edges[opposite_directed_edge_pairs[i][0]], graph.edges[opposite_directed_edge_pairs[i][1]])
            if distance_between_two_edges < self.min_opposite_directed_segments_distance:
                validation_result.success = False
        validation_result.message += f"Distance between two edges{opposite_directed_edge_pairs[i][0]} - {opposite_directed_edge_pairs[i][1]} must be greater than {self.min_opposite_directed_segments_distance}"
        return validation_result

    def _init_edges_length(self, graph: GraphData) -> Dict[int, Dict[int, float]]:
        edges_length: Dict[int, Dict[int, float]] = {}
        for edge_id in graph.edges:
            start_node = graph.edges[edge_id].start_node
            end_node = graph.edges[edge_id].end_node
            if start_node.id not in edges_length:
                edges_length[start_node.id] = {}
            if end_node.id not in edges_length[start_node.id]:
                edges_length[start_node.id][end_node.id] = graph.edges[edge_id].length()
            else:
                edges_length[start_node.id][end_node.id] = min(
                    edges_length[start_node.id][end_node.id], graph.edges[edge_id].length())
        return edges_length

    def _find_simple_cycles(self, graph: GraphData, map: MapData) -> List[List[int]]:
        nodes: Dict[int, List[int]] = {}
        for edge_id in graph.edges:
            start_node = graph.edges[edge_id].start_node
            end_node = graph.edges[edge_id].end_node
            if start_node.id not in nodes:
                nodes[start_node.id] = []
            if end_node.id not in nodes[start_node.id]:
                nodes[start_node.id].append(end_node.id)
        return algorithms.johnson_simple_cycles(nodes)

    def _find_opposite_directed_edge_pairs(self, graph: GraphData) -> List[Tuple[int, int]]:
        opposite_directed_edge_pairs: List[Tuple[int, int]] = []
        edge_ids = list(graph.edges.keys())
        for i, j in itertools.combinations(range(len(edge_ids)), 2):
            angle_between_two_edges = self._calculate_angle_between_two_edges(
                graph.edges[edge_ids[i]], graph.edges[edge_ids[j]])
            if angle_between_two_edges > math.pi/2:
                opposite_directed_edge_pairs.append((edge_ids[i], edge_ids[j]))
        return opposite_directed_edge_pairs

    def _calculate_angle_between_two_edges(self, el: Edge, e2: Edge) -> float:
        return math_utils.angle_between_segments((el.start_node.position.x, el.start_node.position.y), (el.end_node.position.x, el.end_node.position.y), (e2.start_node.position.x, e2.start_node.position.y), (e2.end_node.position.x, e2.end_node.position.y))

    def _calculate_distance_between_two_edges(self, el: Edge, e2: Edge) -> float:
        return math_utils.distance_between_segments((el.start_node.position.x, el.start_node.position.y), (el.end_node.position.x, el.end_node.position.y), (e2.start_node.position.x, e2.start_node.position.y), (e2.end_node.position.x, e2.end_node.position.y))
