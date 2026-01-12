import rospy

from graph_validator.srv import ValidateGraph, ValidateGraphRequest, ValidateGraphResponse

from . abstract_validator import AbstractValidator
from . import validators
from . import json_parser

from typing import List
import json


class GraphValidator:
    def __init__(self):
        self._initialize()

    def _initialize(self):
        self._load_params()
        self._initialize_validators()
        self._initialize_communicator()


def _load_params(self):
    self.validators: List[AbstractValidator] = []


def _initialize_validators(self):
    self.validators.append(validators.GraphConnectivityValidator())
    self.validators.append(validators.GraphActivityValidator())


def _initialize_communicator(self):
    self.validate_graph_service_server = rospy.Service(
        "validate_graph", ValidateGraph, self._validate_graph_callback)


def _validate_graph_callback(self, req: ValidateGraphRequest) -> ValidateGraphResponse:
    rospy.loginfo("-----›Received validate graph request!")
    res = ValidateGraphResponse()


    try:
        graph = json_parser.parse_graph(
            json.loads(req.graph_data))
        map = json_parser.parse_map(
            json.loads(req.map_data))
    except Exception as e:
        res.success = False
        res.message = f"{e}"
        rospy.logwarn(f"--••-›Parse data failed. {e}!")
        return res
    
    is_graph_valid = True
    message = ""
    for i in range(len(self.validators)):
        validation_result = self.validators[i].validate(graph, map)
        is_graph_valid = is_graph_valid & validation_result.success
        if not validation_result.success:
            message += validation_result.message
    res.success = is_graph_valid
    res.message = message
    if res.success:
        rospy.loginfo(f"Graph is valid!")
    else:
        rospy.logwarn(f"Graph is not valid! \n(res.message)")
    return res
