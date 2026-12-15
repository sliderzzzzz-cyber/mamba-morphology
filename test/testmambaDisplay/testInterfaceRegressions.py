"""Regression tests for interface handlers without a Tk window."""

from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import mamba
import mambaDisplay
from mambaDisplay.display2D import Display2D
from mambaDisplay.extra import _imageSegment, _imageSuperpose, _imageThreshold


def _import_shell_without_displays():
    # The startup script normally creates and shows images during import.
    with patch.dict(sys.modules), patch.object(mamba, "imageMb"), patch.object(
        mambaDisplay, "tidyDisplays"
    ), redirect_stdout(StringIO()):
        sys.modules.pop("mambaShell", None)
        sys.modules.pop("mambaShell.demo", None)
        return import_module("mambaShell")


class TestInterfaceRegressions(unittest.TestCase):

    def test_save_menu_reports_png_overflow(self):
        image = mamba.imageMb(64, 2, 32)
        image.setPixel(2**32 - 1, (0, 0))
        window = SimpleNamespace(im_ref=lambda: image, popup=Mock())
        with TemporaryDirectory() as folder:
            target = Path(folder) / "labels.png"
            with patch("mambaDisplay.display2D.filedialog.asksaveasfilename",
                       return_value=str(target)):
                Display2D.saveImage(window)
            self.assertFalse(target.exists())
            window.popup.err.assert_called_once()
            self.assertIn(".tif/.tiff", window.popup.err.call_args.args[0])

    def test_windows_mouse_wheel_zoom(self):
        for window_type in (_imageThreshold, _imageSegment, _imageSuperpose):
            for delta, expected in ((120, (1.25,)), (-120, (0.75,)), (240, (1.25, 1.5))):
                with self.subTest(window=window_type.__name__, delta=delta):
                    window = SimpleNamespace(zoom=1.0, osize=(256, 256))
                    window.setZoom = Mock(side_effect=lambda zoom: setattr(window, "zoom", zoom))

                    window_type.mouseEvent(window, SimpleNamespace(type="38", delta=delta))

                    self.assertEqual(window.setZoom.call_args_list, [call(zoom) for zoom in expected])
                    self.assertEqual(window.zoom, expected[-1])

    def test_zoom_out_stops_before_a_dimension_would_vanish(self):
        windows = (_imageThreshold, _imageSegment, _imageSuperpose)
        controls = (
            ("keyboard", "keyboardEvent",
             SimpleNamespace(char="a", keysym="a", keycode=65),
             SimpleNamespace(char="z", keysym="z", keycode=90)),
            ("Windows wheel", "mouseEvent",
             SimpleNamespace(type="38", delta=-120), SimpleNamespace(type="38", delta=120)),
            ("Linux wheel", "mouseEvent",
             SimpleNamespace(type="4", num=5), SimpleNamespace(type="4", num=4)),
        )
        for window_type in windows:
            for control, handler_name, smaller, larger in controls:
                for size, start, minimum in (
                    ((256, 8), 0.25, 1 / 8),
                    ((64, 256), 1 / 32, 1 / 64),
                    ((256, 256), 1 / 128, 1 / 256),
                ):
                    with self.subTest(window=window_type.__name__, control=control, size=size):
                        window = SimpleNamespace(zoom=start, osize=size, currentIm=0, updateim=Mock())
                        window.setZoom = Mock(side_effect=lambda zoom: setattr(window, "zoom", zoom))
                        handle = getattr(window_type, handler_name)

                        handle(window, smaller)
                        handle(window, smaller)
                        handle(window, smaller)
                        handle(window, larger)

                        self.assertEqual(window.setZoom.call_args_list, [call(minimum), call(start)])
                        self.assertEqual(window.zoom, start)
                        window.updateim.assert_not_called()

    def test_superpose_space_switches_image_on_windows(self):
        window = SimpleNamespace(currentIm=0, updateim=Mock())
        space = SimpleNamespace(char=" ", keysym="space", keycode=32)

        _imageSuperpose.keyboardEvent(window, space)

        self.assertEqual(window.currentIm, 1)
        window.updateim.assert_called_once_with()

    def test_show_scrolls_using_both_dimensions(self):
        for size, expected_y in (((200, 100), 0.5), ((200, 200), 0.25)):
            with self.subTest(size=size):
                canvas = Mock(spec=["xview_moveto", "yview_moveto"])
                display = SimpleNamespace(osize=size, canvas=canvas, state=lambda: "normal")

                Display2D.show(display, at=(50, 50))

                canvas.xview_moveto.assert_called_once_with(0.25)
                canvas.yview_moveto.assert_called_once_with(expected_y)

    def test_shell_demo_pause(self):
        shell = _import_shell_without_displays()

        demo = ">>> record('before')\nPause here\n>>> record('after')"
        prompt = "#> Press enter to continue (or q then enter to quit)"
        for response, expected in (("", [call("before"), call("after")]), ("q", [call("before")])):
            with self.subTest(response=response):
                shell.record = Mock(return_value=None)
                with patch("builtins.input", return_value=response) as read, redirect_stdout(StringIO()):
                    shell._runDemo(demo, askGo=True)

                read.assert_called_once_with(prompt)
                self.assertEqual(shell.record.call_args_list, expected)

    def test_shell_demo_loads_bitmap_from_windows_path(self):
        shell = _import_shell_without_displays()
        package_dir = r"C:\Users\tester\folder\viewer\mambaShell"
        shell.im1.load.return_value = None

        with patch.object(shell, "getInitFile", return_value=os.path.join(package_dir, "__init__.py")), \
                patch("builtins.input", side_effect=["", "q"]) as read, redirect_stdout(StringIO()):
            shell.Demo1()

        shell.im1.load.assert_called_once_with(package_dir + "/demo.bmp")
        self.assertEqual(read.call_count, 2)
        shell.im1.getSize.assert_not_called()
