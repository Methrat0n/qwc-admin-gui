import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from controllers.resources_controller import ResourcesController

QWC2_CONFIG = {
    "plugins": {
        "common": [
            {"name": "Map", "cfg": {}},
            {"name": "TopBar", "cfg": {
                "menuItems": [
                    {"key": "LayerTree", "icon": "layers"},
                    {"key": "Tools", "icon": "tools", "subitems": [
                        {"key": "Measure", "icon": "measure_line", "mode": "LineString"},
                        {"key": "Measure", "icon": "measure_area", "mode": "Polygon"},
                        {"key": "Print", "icon": "print"}
                    ]},
                    {"key": "ExternalLink", "url": "https://example.com", "icon": "link"}
                ],
                "toolbarItems": [
                    {"key": "Measure", "mode": "LineString", "icon": "measure_line"}
                ]
            }},
            {"name": "TaskButton", "cfg": {"task": "Identify", "mode": "Region", "icon": "identify_region"}},
            {"name": "TaskButton", "cfg": {"task": "LayerTree"}},
            {"name": "Print", "cfg": {}}
        ],
        "mobile": [{"name": "Map", "cfg": {}}],
        "desktop": [{"name": "Measure"}, "not a plugin", {"cfg": {}}]
    }
}


class ViewerTaskNamesTestCase(unittest.TestCase):
    """Test the viewer task names offered as suggestions in the resource form"""

    def test_names_as_the_map_viewer_filters_them(self):
        self.assertEqual(ResourcesController.viewer_task_names_from_config(QWC2_CONFIG), [
            "ExternalLink", "IdentifyRegion", "LayerTree", "Map", "Measure", "MeasureLineString",
            "MeasurePolygon", "Print", "Tools", "TopBar"
        ])

    def test_empty_config(self):
        self.assertEqual(ResourcesController.viewer_task_names_from_config({}), [])
        self.assertEqual(ResourcesController.viewer_task_names_from_config({"plugins": {"common": None}}), [])

    def controller(self):
        controller = ResourcesController.__new__(ResourcesController)
        controller.handler = lambda: Mock(tenant="default")
        controller.logger = Mock()
        return controller

    def test_names_read_from_the_map_viewer_config_of_the_tenant(self):
        with tempfile.TemporaryDirectory() as config_path:
            os.mkdir(os.path.join(config_path, "default"))
            with open(os.path.join(config_path, "default", "mapViewerConfig.json"), "w") as fh:
                json.dump({"resources": {"qwc2_config": {"config": QWC2_CONFIG}}}, fh)
            with patch.dict(os.environ, {"CONFIG_PATH": config_path}):
                names = self.controller().viewer_task_names()
        self.assertIn("MeasureLineString", names)

    def test_no_map_viewer_config(self):
        with tempfile.TemporaryDirectory() as config_path, patch.dict(os.environ, {"CONFIG_PATH": config_path}):
            self.assertEqual(self.controller().viewer_task_names(), [])
