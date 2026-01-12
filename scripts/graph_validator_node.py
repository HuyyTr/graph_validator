#!/usr/bin/env python3
import rospy
from graph_validator.graph_validator import GraphValidator

if __name__ == "__main__":
    rospy.init_node("graph_validator_node")
    GraphValidator()
    rospy.spin()
