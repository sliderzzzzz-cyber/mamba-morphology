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
from unittest.mock import DEFAULT, Mock, call, patch

from PIL import Image

import mamba
import mambaDisplay
from mambaDisplay import extra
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


def _viewer_without_tk(size, zoom):
    viewer = Display2D.__new__(Display2D)
    viewer.osize = size
    viewer.zoom = zoom
    viewer.dsize = [int(side * zoom) for side in size]
    viewer.csize = (256, 256)
    viewer.canvas = Mock()
    viewer.canvas_hb = Mock()
    viewer.canvas_vb = Mock()
    viewer.popup = Mock()
    viewer.title = Mock()
    viewer.frozen = False
    viewer.imid = None
    viewer.im_ref = lambda: SimpleNamespace(getName=lambda: "test", getDepth=lambda: 8)
    viewer.pilImage = Mock(wraps=Image.new("L", size))
    return viewer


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

    def test_interactive_dialogs_initial_zoom(self):
        # Requested size, actual Mamba size, initial zoom and rendered size.
        cases = (
            ((63, 255), (64, 256), 2.0, (128, 512)),
            ((255, 63), (256, 64), 2.0, (512, 128)),
            ((256, 7), (256, 8), 2.0, (512, 16)),
            ((127, 127), (128, 128), 2.0, (256, 256)),
            ((256, 256), (256, 256), 1.0, (256, 256)),
            ((512, 512), (512, 512), 1.0, (512, 512)),
            ((127, 257), (128, 258), 1.0, (128, 258)),
            ((255, 513), (256, 514), 0.5, (128, 257)),
            ((127, 1025), (128, 1026), 0.25, (32, 256)),
            ((32768, 64), (32768, 64), 1 / 64, (512, 1)),
            ((63, 32767), (64, 32768), 1 / 64, (1, 512)),
            ((2048, 1), (2048, 2), 0.5, (1024, 1)),
        )

        def init_toplevel(window, master):
            window.tk = Mock()
            window._w = ".dialog"

        # Run the dialog constructors and render through Pillow with only Tk
        # widgets and PhotoImage replaced.
        with patch.object(extra.tk.Toplevel, "__init__", init_toplevel), patch.multiple(
                extra.tk.Toplevel, bind=DEFAULT, columnconfigure=DEFAULT, focus_set=DEFAULT,
                grab_set=DEFAULT, protocol=DEFAULT, rowconfigure=DEFAULT, title=DEFAULT,
                update=DEFAULT, wait_window=DEFAULT), patch.multiple(
                extra.tk, Canvas=DEFAULT, StringVar=DEFAULT) as widgets, patch.multiple(
                extra.ttk, Button=DEFAULT, Frame=DEFAULT, Label=DEFAULT, Scrollbar=DEFAULT), \
                patch.object(extra.ImageTk, "PhotoImage") as photo:
            widgets["Canvas"].side_effect = lambda *args, **kwargs: Mock()
            for requested, aligned, zoom, displayed in cases:
                image = mamba.imageMb(*requested, 8)
                out = mamba.imageMb(image, 32)
                other = mamba.imageMb(image, 8)
                self.assertEqual(image.getSize(), aligned)
                for window_type, args in (
                        (_imageThreshold, (image.mbIm,)),
                        (_imageSegment, (image, out)),
                        (_imageSuperpose, (image, other))):
                    with self.subTest(window=window_type.__name__, size=aligned):
                        photo.reset_mock()
                        window = window_type(*args)
                        self.assertEqual(tuple(window.osize), aligned)
                        self.assertEqual(window.zoom, zoom)
                        self.assertEqual(tuple(window.csize), displayed)
                        self.assertEqual(tuple(window.dsize), displayed)
                        self.assertIsNot(window.csize, window.dsize)
                        width, height = displayed
                        window.canvas.config.assert_called_once_with(
                            width=width, height=height, scrollregion=(0, 0, width - 1, height - 1))
                        self.assertEqual(photo.call_count, 2)
                        icon, frame = [entry.args[0] for entry in photo.call_args_list]
                        self.assertGreaterEqual(min(icon.size), 1)
                        self.assertEqual(frame.size, displayed)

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

    def test_standard_viewer_zoom_out_limit(self):
        controls = (
            ("keyboardEvent", SimpleNamespace(char="a"), SimpleNamespace(char="z")),
            ("mouseEvent", SimpleNamespace(type="38", delta=-120),
             SimpleNamespace(type="38", delta=120)),
            ("mouseEvent", SimpleNamespace(type="4", num=5),
             SimpleNamespace(type="4", num=4)),
        )
        cases = (
            ((256, 8), 0.25, 0.125, (32, 1), (64, 2)),
            ((64, 256), 1 / 32, 1 / 64, (1, 4), (2, 8)),
            ((256, 256), 1 / 128, 1 / 256, (1, 1), (2, 2)),
            ((256, 2), 0.75, 0.5, (128, 1), (192, 1)),
        )
        for handler, smaller, larger in controls:
            for size, start, minimum, minimum_size, restored_size in cases:
                with self.subTest(control=smaller, size=size):
                    viewer = _viewer_without_tk(size, start)
                    handle = getattr(viewer, handler)
                    with patch("mambaDisplay.display2D.ImageTk.PhotoImage") as photo:
                        handle(smaller)
                        self.assertEqual((viewer.zoom, tuple(viewer.dsize)),
                                         (minimum, minimum_size))
                        self.assertEqual(photo.call_args.args[0].size, minimum_size)
                        viewer.popup.warn.assert_not_called()
                        viewer.pilImage.resize.reset_mock()
                        viewer.canvas.reset_mock()
                        viewer.title.reset_mock()

                        handle(smaller)
                        handle(smaller)
                        self.assertEqual((viewer.zoom, tuple(viewer.dsize)),
                                         (minimum, minimum_size))
                        viewer.pilImage.resize.assert_not_called()
                        self.assertEqual(viewer.canvas.mock_calls, [])
                        viewer.title.assert_not_called()
                        self.assertEqual(viewer.popup.warn.call_args_list,
                                         [call("Cannot zoom out limit reached")] * 2)

                        handle(larger)
                        self.assertEqual((viewer.zoom, tuple(viewer.dsize)),
                                         (start, restored_size))
                        self.assertEqual(photo.call_args.args[0].size, restored_size)
                        self.assertEqual(photo.call_count, 2)

    def test_standard_viewer_zoom_menu(self):
        viewer = _viewer_without_tk((256, 8), 0.25)
        with patch("mambaDisplay.display2D.tk.Menu") as menu, patch(
                "mambaDisplay.display2D.ImageTk.PhotoImage") as photo:
            viewer.createContextMenu()
            commands = {
                entry.kwargs["label"]: entry.kwargs["command"]
                for entry in menu.return_value.add_command.call_args_list
                if "command" in entry.kwargs
            }

            # One Windows event can carry several wheel notches.
            viewer.mouseEvent(SimpleNamespace(type="38", delta=-360))
            self.assertEqual((viewer.zoom, tuple(viewer.dsize)), (0.125, (32, 1)))
            self.assertEqual(viewer.pilImage.resize.call_count, 1)
            self.assertEqual(viewer.popup.warn.call_count, 2)

            for label, zoom, size in (("100%", 1.0, (256, 8)),
                                      ("200%", 2.0, (512, 16)),
                                      ("100%", 1.0, (256, 8))):
                with self.subTest(label=label, start=viewer.zoom):
                    commands[label]()
                    self.assertEqual((viewer.zoom, tuple(viewer.dsize)), (zoom, size))
                    self.assertEqual(photo.call_args.args[0].size, size)
            self.assertEqual(viewer.popup.warn.call_count, 2)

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
