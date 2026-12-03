import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication
from PIL import Image, ImageDraw
from PIL.ImageQt import ImageQt

from ai_benchmarking.qt_app import MainWindow


def test_native_ui_has_recognition_and_measurement_tabs():
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    assert window.tabs.count() == 2
    assert "Part Type" in window.tabs.tabText(0)
    assert "2D Measure" in window.tabs.tabText(1)
    assert window.reference_length.value() == 50.0
    assert "Automatic contour" in window.auto_contour_button.text()
    assert window.auto_measurement_result.isReadOnly()
    window.run_auto_contour()
    assert "load a measurement image first" in window.auto_measurement_result.toPlainText()
    window.close()


def test_auto_contour_reports_dual_dimensions_after_two_point_calibration(tmp_path):
    app = QApplication.instance() or QApplication([])
    image_path = tmp_path / "synthetic_part.png"
    image = Image.new("RGB", (300, 200), "white")
    ImageDraw.Draw(image).rectangle((80, 60, 199, 119), fill="black")
    image.save(image_path)

    window = MainWindow()
    assert window.measurement_canvas.load_image(image_path)
    # Keep same-size Pillow buffers alive to exercise reuse of the temporary pixels.
    _replacement_buffers = [ImageQt(Image.new("RGB", image.size, "black")) for _ in range(8)]
    displayed_image = window.measurement_canvas._pixmap.toImage()
    assert displayed_image.pixelColor(10, 10).name() == "#ffffff"
    assert displayed_image.pixelColor(100, 80).name() == "#000000"
    window.measurement_canvas.points.extend(((20.0, 170.0), (120.0, 170.0)))
    window.run_auto_contour()

    output = window.auto_measurement_result.toPlainText()
    assert "Horizontal box" in output
    assert "Rotated box" in output
    assert "Long-side angle" in output
    assert "0.50000 mm/px" in output
    assert window.measurement_canvas.auto_measurement is not None

    window.reference_length.setValue(100.0)
    assert window.measurement_canvas.auto_measurement is None
    assert "Reference length changed" in window.auto_measurement_result.toPlainText()
    window.close()
