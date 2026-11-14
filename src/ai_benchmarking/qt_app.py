"""Native PyQt6 desktop UI for local part recognition and 2D measurement."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageOps
from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QImageReader, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QPlainTextEdit, QTabWidget, QVBoxLayout, QWidget,
)

from .classifier import CLIPPartClassifier
from .measurement import measure_mm
from .records import image_sha256, save_confirmation
from .taxonomy import CATEGORIES, UNKNOWN_KEY, UNKNOWN_LABEL_ZH


@lru_cache(maxsize=1)
def get_classifier() -> CLIPPartClassifier:
    return CLIPPartClassifier()


class MeasurementCanvas(QWidget):
    """Image widget collecting two calibration and two target endpoints."""

    points_changed = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self._pixmap = QPixmap()
        self.points: list[tuple[float, float]] = []
        self.setMinimumSize(560, 420)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def load_image(self, path: Path) -> bool:
        reader = QImageReader(str(path))
        reader.setAutoTransform(True)
        image = reader.read()
        if image.isNull():
            return False
        self._pixmap = QPixmap.fromImage(image)
        self.clear_points()
        self.update()
        return True

    def clear_points(self) -> None:
        self.points.clear()
        self.points_changed.emit()
        self.update()

    def _display_rect(self) -> QRectF:
        if self._pixmap.isNull():
            return QRectF()
        size = self._pixmap.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
        return QRectF((self.width() - size.width()) / 2, (self.height() - size.height()) / 2,
                      size.width(), size.height())

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt naming convention
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#F8FAFC"))
        if self._pixmap.isNull():
            painter.setPen(QColor("#475569"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                             "Load one image, then click two blue reference points and two red target points.")
            return
        rect = self._display_rect()
        painter.drawPixmap(rect.toRect(), self._pixmap)
        sx = rect.width() / self._pixmap.width()
        sy = rect.height() / self._pixmap.height()
        for index, (x, y) in enumerate(self.points):
            color = QColor("#2563EB") if index < 2 else QColor("#DC2626")
            point = QPointF(rect.left() + x * sx, rect.top() + y * sy)
            painter.setPen(QPen(color, 3))
            painter.setBrush(color)
            painter.drawEllipse(point, 5, 5)
            painter.drawText(point + QPointF(8, -8), str(index + 1))
        for start, end, color in ((0, 1, QColor("#2563EB")), (2, 3, QColor("#DC2626"))):
            if len(self.points) > end:
                a, b = self.points[start], self.points[end]
                painter.setPen(QPen(color, 2))
                painter.drawLine(QPointF(rect.left() + a[0] * sx, rect.top() + a[1] * sy),
                                 QPointF(rect.left() + b[0] * sx, rect.top() + b[1] * sy))

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt naming convention
        if event.button() != Qt.MouseButton.LeftButton or self._pixmap.isNull() or len(self.points) >= 4:
            return
        rect = self._display_rect()
        position = event.position()
        if not rect.contains(position):
            return
        self.points.append(((position.x() - rect.left()) * self._pixmap.width() / rect.width(),
                            (position.y() - rect.top()) * self._pixmap.height() / rect.height()))
        self.points_changed.emit()
        self.update()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("AI Benchmarking · Part Recognition & 2D Measurement")
        self.resize(1120, 760)
        self._recognition_image: Image.Image | None = None
        self._recognition_record: dict = {}
        self.tabs = QTabWidget()
        self.tabs.addTab(self._recognition_tab(), "Part Type / 零件类型")
        self.tabs.addTab(self._measurement_tab(), "2D Measure / 二维尺寸")
        self.setCentralWidget(self.tabs)

    def _recognition_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        note = QLabel("Local-only CLIP suggestion. Confirm the category manually; scores are rankings, not calibrated accuracy.")
        note.setWordWrap(True)
        layout.addWidget(note)
        controls = QHBoxLayout()
        load = QPushButton("Load image / 打开图片")
        load.clicked.connect(self.load_recognition_image)
        analyze = QPushButton("Recognize part type / 识别零件类型")
        analyze.clicked.connect(self.run_recognition)
        controls.addWidget(load)
        controls.addWidget(analyze)
        controls.addStretch()
        layout.addLayout(controls)
        self.recognition_preview = QLabel("No image loaded")
        self.recognition_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.recognition_preview.setMinimumHeight(300)
        self.recognition_preview.setStyleSheet("background:#F8FAFC; border:1px solid #CBD5E1;")
        layout.addWidget(self.recognition_preview, 1)
        self.recognition_result = QPlainTextEdit()
        self.recognition_result.setReadOnly(True)
        self.recognition_result.setMaximumHeight(150)
        layout.addWidget(self.recognition_result)
        form = QFormLayout()
        self.confirmed_key = QComboBox()
        self.confirmed_key.addItems([item.key for item in CATEGORIES] + [UNKNOWN_KEY])
        self.notes = QLineEdit()
        save = QPushButton("Confirm and save locally / 确认并本地保存")
        save.clicked.connect(self.save_recognition)
        form.addRow("Confirmed category / 确认类别", self.confirmed_key)
        form.addRow("Notes / 备注", self.notes)
        form.addRow("", save)
        layout.addLayout(form)
        return tab

    def load_recognition_image(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, "Select part image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if not filename:
            return
        try:
            with Image.open(filename) as photo:
                self._recognition_image = ImageOps.exif_transpose(photo).convert("RGB").copy()
            pixmap = QPixmap(filename).scaled(720, 420, Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation)
            self.recognition_preview.setPixmap(pixmap)
            self.recognition_result.setPlainText(f"Loaded locally: {Path(filename).name}")
            self._recognition_record = {}
        except OSError as exc:
            QMessageBox.warning(self, "Image error", str(exc))

    def run_recognition(self) -> None:
        if self._recognition_image is None:
            QMessageBox.information(self, "Image required", "Load one part image first.")
            return
        try:
            result = get_classifier().predict(self._recognition_image)
        except Exception as exc:
            self.recognition_result.setPlainText(f"Recognition failed: {type(exc).__name__}: {exc}")
            return
        self._recognition_record = {"image_sha256": image_sha256(self._recognition_image),
                                    "image_size_px": list(self._recognition_image.size),
                                    "recognition": result.as_dict()}
        self.confirmed_key.setCurrentText(result.key)
        candidates = "\n".join(f"{entry['label_zh']}: {float(entry['score']):.1%}" for entry in result.candidates)
        self.recognition_result.setPlainText(f"Suggested: {result.label}\n\n{candidates}\n\nManual confirmation required.")

    def save_recognition(self) -> None:
        try:
            path = save_confirmation(self._recognition_record, self.confirmed_key.currentText(), self.notes.text())
        except ValueError as exc:
            QMessageBox.warning(self, "Cannot save", str(exc))
            return
        QMessageBox.information(self, "Saved locally", str(path))

    def _measurement_tab(self) -> QWidget:
        tab = QWidget()
        layout = QHBoxLayout(tab)
        self.measurement_canvas = MeasurementCanvas()
        self.measurement_canvas.points_changed.connect(self.update_measurement)
        layout.addWidget(self.measurement_canvas, 1)
        side = QVBoxLayout()
        side.addWidget(QLabel("1. Load a photo with a same-plane reference.\n2. Click its two endpoints (blue).\n3. Click target endpoints (red)."))
        load = QPushButton("Load measurement image / 打开测量图片")
        load.clicked.connect(self.load_measurement_image)
        clear = QPushButton("Clear four points / 清除四个点")
        clear.clicked.connect(self.measurement_canvas.clear_points)
        self.reference_length = QDoubleSpinBox()
        self.reference_length.setRange(0.1, 10000)
        self.reference_length.setValue(50.0)
        self.reference_length.setSuffix(" mm")
        self.reference_length.valueChanged.connect(self.update_measurement)
        form = QFormLayout()
        form.addRow("Reference length / 标定长度", self.reference_length)
        side.addWidget(load)
        side.addWidget(clear)
        side.addLayout(form)
        self.measurement_result = QPlainTextEdit()
        self.measurement_result.setReadOnly(True)
        self.measurement_result.setPlainText("Need 4 clicks. This is a same-plane 2D measurement, not 3D metrology.")
        side.addWidget(self.measurement_result)
        side.addStretch()
        layout.addLayout(side)
        return tab

    def load_measurement_image(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, "Select measurement image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if filename and not self.measurement_canvas.load_image(Path(filename)):
            QMessageBox.warning(self, "Image error", "Unable to load this image.")

    def update_measurement(self) -> None:
        points = self.measurement_canvas.points
        if len(points) < 4:
            self.measurement_result.setPlainText(f"{len(points)}/4 points selected. Blue 1–2: reference; red 3–4: target.")
            return
        try:
            result = measure_mm(*points, self.reference_length.value())
        except ValueError as exc:
            self.measurement_result.setPlainText(f"Measurement error: {exc}")
            return
        self.measurement_result.setPlainText(
            f"Reference: {result['reference_pixels']:.2f} px = {self.reference_length.value():.2f} mm\n"
            f"Scale: {result['millimetres_per_pixel']:.5f} mm/px\n"
            f"Target: {result['target_pixels']:.2f} px = {result['target_mm']:.2f} mm\n\n"
            "Keep the part and reference in the same plane; perspective and lens distortion are not compensated."
        )


def main() -> None:
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
