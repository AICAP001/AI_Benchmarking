import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from ai_benchmarking.qt_app import MainWindow


def test_native_ui_has_recognition_and_measurement_tabs():
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    assert window.tabs.count() == 2
    assert "Part Type" in window.tabs.tabText(0)
    assert "2D Measure" in window.tabs.tabText(1)
    assert window.reference_length.value() == 50.0
