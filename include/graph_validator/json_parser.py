from .data_structures import GraphData, MapData, Node, Edge, Zone, Point2D


def parse_graph(graph_json_data: dict) -> GraphData:
    graph_data = GraphData()
    if not graph_json_data:
        raise Exception("Empty graph data!")
    if "features" not in graph_json_data:
        raise Exception("No nodes and edges defined!")
    for idx, element in enumerate(graph_json_data["features"]):
        if "geometry" not in element:
            raise Exception(f"No geometry property defined. Idx: {idx}")
        if "type" not in element["geometry"]:
            raise Exception(f"No geometry type defined. Idx: {idx}")
        if element["geometry"]["type"] == "Point":
            node = Node()
            if "properties" not in element:
                raise Exception(f"No node properties defined. Idx: {idx}")
            if "id" not in element["properties"]:
                raise Exception(f"No node id defined. Idx: {idx}")
            node.id = int(element["properties"]["id"])
            if "coordinates" not in element["geometry"]:
                raise Exception(f"No node coordinates defined. Idx: {idx}")
            if len(element["geometry"]["coordinates"]) != 2:
                raise Exception(
                    f"Invalid node coordinates size. Idx: {idx}")
            node.position.x = float(element["geometry"]["coordinates"][0])
            node.position.y = float(element["geometry"]["coordinates"][1])
            if node.id in graph_data.nodes:
                raise Exception(f"Duplicate node id (node.id).")
            graph_data.nodes[node.id] = node
        elif element["geometry"]["type"] == "MultiLineString":
            edge = Edge()
            if "properties" not in element:
                raise Exception(f"No edge properties defined. Idx: {idx}")
            if "id" not in element["properties"]:
                raise Exception(f"No edge id defined. Idx: {idx}")
            edge.id = int(element["properties"]["id"])
            if "startid" not in element["properties"]:
                raise Exception(f"No edge startid defined. Idx: {idx}")
            start_node_id = int(
                element["properties"]["startid"])
            if start_node_id not in graph_data.nodes:
                raise Exception(
                    f"Start node id {start_node_id} does not exist. Idx: {idx}")
            edge.start_node = graph_data.nodes[start_node_id]
            if "endid" not in element["properties"]:
                raise Exception(f"No edge endid defined. Idx: {idx}")
            end_node_id = int(
                element["properties"]["endid"])
            if end_node_id not in graph_data.nodes:
                raise Exception(
                    f"End node id {end_node_id} does not exist. Idx: {idx}")
            edge.end_node = graph_data.nodes[end_node_id]
            if "originid" in element["properties"]:
                origin_node_id = int(
                    element["properties"]["originid"])
                if origin_node_id not in graph_data.nodes:
                    raise Exception(
                        f"Origin node id {origin_node_id} does not exist. Idx: {idx}")
                edge.origin_node = graph_data.nodes[origin_node_id]
            if edge.id in graph_data.edges:
                raise Exception(f"Duplicate edge id (edge.id).")
            graph_data.edges[edge.id] = edge
        else:
            raise Exception(
                f"Invalid geometry type {element['geometry']['type']}. Idx: {idx}")


def parse_map(map_json_data: dict) -> MapData:
    map_data = MapData()
    if "regions" not in map_json_data:
        return map_data
    for id, region_props in map_json_data["regions"].items():
        if "name" not in region_props:
            raise Exception(f"No name defined. Region {id}!")
        if region_props["name"] in map_data.zones:  # duplicated zones
            continue
        if "type" not in region_props:
            raise Exception(f"No type defined. Region {id}!")
        if region_props["type"] == "ROBOT_LIMIT":
            continue
        if "polygon" not in region_props:
            raise Exception(
                f"No polygon defined. Region {id}!")
        zone = Zone()
        for pt in region_props["polygon"]:
            zone.polygon.append(Point2D(pt[0], pt[1]))
            map_data.zones[region_props["name"]] = zone
    return map_data
