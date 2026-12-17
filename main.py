import os
import sys
from pathlib import Path
from urllib.request import urlretrieve

from PyQt5.QtCore import (
    QLibraryInfo,
    QObject,
    Qt,
    QThread,
    QTimer,
    QUrl,
    pyqtSignal,
    pyqtSlot,
)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtWebEngineWidgets import QWebEngineView

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None


class MapFrame(QFrame):
    def __init__(self):
        super().__init__()
        self.latitude = 28.6139
        self.longitude = 77.2090

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("  LIVE DISASTER ZONE")
        title.setObjectName("panelTitle")
        title.setFixedHeight(42)
        layout.addWidget(title)

        self.web = QWebEngineView()
        self.web.setHtml(self._leaflet_html(), QUrl("https://drishyam.local/"))
        layout.addWidget(self.web)

    def _leaflet_html(self):
        return """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>
    html, body, #map { height: 100%; width: 100%; margin: 0; background: #0d1512; }
    .leaflet-control-layers { border: 1px solid #4f7565 !important; border-radius: 8px; background: rgba(16,27,23,.95); color: #d8e8df; }
    .leaflet-control-zoom a { background: #17251f; color: #d8e8df; border-bottom-color: #4f7565; }
    .leaflet-bar { border: 1px solid #4f7565; }
  </style>
</head>
<body>
  <div id="map"></div>
  <script>
    const map = L.map('map', { zoomControl: true }).setView([28.6139, 77.2090], 13);
    const osm = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap'
    }).addTo(map);
    const satellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
      attribution: 'Tiles &copy; Esri'
    });
    const terrain = L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
      attribution: 'Map data &copy; OpenTopoMap'
    });
    L.control.layers({
      'OpenStreetMap': osm,
      'Satellite': satellite,
      'Terrain': terrain
    }).addTo(map);

    const safeArea = L.circle([28.6139, 77.2090], {
      radius: 680, color: '#65d89a', weight: 1.5, fillColor: '#65d89a', fillOpacity: 0.08, dashArray: '6 7'
    }).addTo(map);
    window.robotMarker = L.marker([28.6139, 77.2090], {
      icon: L.divIcon({
        className: '',
        html: '<div style="width:18px;height:18px;border-radius:50%;background:#72f2a7;border:3px solid #ecfff4;box-shadow:0 0 18px #72f2a7"></div>',
        iconSize: [18,18], iconAnchor: [9,9]
      })
    }).addTo(map).bindPopup('<b>DRISHYAM-01</b><br>Mission active');
  </script>
</body>
</html>
"""

    def move_robot(self, direction):
        step = 0.00018
        if direction == "up":
            self.latitude += step
        elif direction == "down":
            self.latitude -= step
        elif direction == "left":
            self.longitude -= step
        elif direction == "right":
            self.longitude += step
        lat, lon = self.latitude, self.longitude
        self.web.page().runJavaScript(
            f"map.setView([{lat:.6f}, {lon:.6f}], map.getZoom(), {{animate: true}}); "
            f"robotMarker.setLatLng([{lat:.6f}, {lon:.6f}]);"
        )


class SensorCard(QFrame):
    def __init__(self, name, unit, accent="#78dba2"):
        super().__init__()
        self.unit = unit
        self.setObjectName("sensorCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)

        label_text = f"{name.upper()} ({unit})" if unit else name.upper()
        label = QLabel(label_text)
        label.setObjectName("sensorName")
        self.value = QLabel("--")
        self.value.setObjectName("sensorValue")
        self.value.setStyleSheet(f"color: {accent};")
        layout.addWidget(label)
        layout.addWidget(self.value)
        layout.addStretch()

    def set_value(self, value):
        self.value.setText(value)


class SensorFrame(QFrame):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("  FLIGHT TELEMETRY")
        title.setObjectName("panelTitle")
        title.setFixedHeight(42)
        layout.addWidget(title)

        body = QWidget()
        grid = QGridLayout(body)
        grid.setContentsMargins(10, 10, 10, 10)
        grid.setSpacing(8)

        self.thermal = SensorCard("Thermal", "°C", "#ff9b73")
        self.rgb = SensorCard("Detections", "count", "#78dba2")
        self.gas = SensorCard("Gas CO/CO2", "ppm", "#70b7e8")
        self.radar = SensorCard("UWB Radar", "m", "#c59cf7")
        self.battery = SensorCard("Battery", "%", "#e5c76a")
        self.altitude = SensorCard("Altitude", "m", "#78dba2")

        grid.addWidget(self.thermal, 0, 0)
        grid.addWidget(self.rgb, 0, 1)
        grid.addWidget(self.gas, 1, 0)
        grid.addWidget(self.radar, 1, 1)
        grid.addWidget(self.battery, 2, 0)
        grid.addWidget(self.altitude, 2, 1)
        layout.addWidget(body)

        source = QLabel("  WAITING FOR DRONE TELEMETRY")
        source.setObjectName("sourceLabel")
        source.setFixedHeight(30)
        layout.addWidget(source)


class VisionPanel(QFrame):
    def __init__(self, title, mode):
        super().__init__()
        self.setObjectName("visionPanel")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.title = QLabel(f"  {title}")
        self.title.setObjectName(f"visionTitle_{mode}")
        self.title.setFixedHeight(34)
        layout.addWidget(self.title)

        self.image = QLabel("NO SIGNAL")
        self.image.setObjectName("visionImage")
        self.image.setAlignment(Qt.AlignCenter)
        self.image.setMinimumSize(250, 140)
        self.image.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.image, 1)

        self.info = QLabel("WAITING FOR INPUT")
        self.info.setObjectName("visionInfo")
        self.info.setFixedHeight(24)
        layout.addWidget(self.info)

    def show_frame(self, frame, detail):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width, channels = rgb.shape
        image = QImage(
            rgb.data, width, height, channels * width, QImage.Format_RGB888
        ).copy()
        pixmap = QPixmap.fromImage(image)
        self.image.setPixmap(
            pixmap.scaled(
                self.image.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )
        self.info.setText(detail)


class YoloWorker(QObject):
    ready = pyqtSignal(str)
    failed = pyqtSignal(str)
    detections_ready = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.model = None
        configured_path = os.getenv("DRISHYAM_YOLO_MODEL")
        self.model_path = (
            Path(configured_path).expanduser()
            if configured_path
            else Path.home() / ".cache" / "drishyam" / "yolov8n-seg.pt"
        )

    @pyqtSlot()
    def load_model(self):
        try:
            from ultralytics import YOLO

            if not self.model_path.exists():
                if os.getenv("DRISHYAM_YOLO_MODEL"):
                    raise FileNotFoundError(f"YOLO model not found: {self.model_path}")
                self.model_path.parent.mkdir(parents=True, exist_ok=True)
                urlretrieve(
                    "https://github.com/ultralytics/assets/releases/download/"
                    "v8.4.0/yolov8n-seg.pt",
                    self.model_path,
                )
            self.model = YOLO(str(self.model_path))
            self.ready.emit(self.model_path.name)
        except Exception as exc:
            self.failed.emit(f"YOLO model unavailable: {exc}")

    @pyqtSlot(object)
    def detect(self, frame):
        if self.model is None:
            return
        try:
            result = self.model.predict(
                source=frame, imgsz=640, conf=0.25, device="cpu", verbose=False
            )[0]
            boxes = result.boxes
            masks = result.masks
            detections = []
            if boxes is not None:
                coordinates = boxes.xyxy.cpu().numpy()
                class_ids = boxes.cls.cpu().numpy().astype(int)
                confidences = boxes.conf.cpu().numpy()
                mask_data = masks.data.cpu().numpy() if masks is not None else []
                frame_height, frame_width = frame.shape[:2]

                for index, (coords, class_id, confidence) in enumerate(
                    zip(coordinates, class_ids, confidences)
                ):
                    mask = None
                    if index < len(mask_data):
                        mask = cv2.resize(
                            mask_data[index],
                            (frame_width, frame_height),
                            interpolation=cv2.INTER_NEAREST,
                        ) > 0.5
                    name = result.names.get(int(class_id), str(class_id))
                    detections.append(
                        (
                            tuple(int(value) for value in coords),
                            float(confidence),
                            name,
                            mask,
                        )
                    )
            self.detections_ready.emit(detections)
        except Exception as exc:
            self.failed.emit(f"YOLO inference failed: {exc}")


class VisionDashboard(QWidget):
    request_inference = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(6)

        self.rgb_panel = VisionPanel("VISIBLE LIGHT · YOLOv8 SEGMENTATION", "rgb")
        self.thermal_panel = VisionPanel("THERMAL IMAGING", "thermal")
        self.night_panel = VisionPanel("NIGHT VISION", "night")
        self.lidar_panel = VisionPanel("3D LIDAR POINT CLOUD", "lidar")
        grid.addWidget(self.rgb_panel, 0, 0)
        grid.addWidget(self.thermal_panel, 0, 1)
        grid.addWidget(self.lidar_panel, 1, 0)
        grid.addWidget(self.night_panel, 1, 1)
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        self.rgb_capture = self._open_capture("DRISHYAM_RGB_SOURCE")
        self.ir_capture = self._open_capture("DRISHYAM_IR_SOURCE")
        self.lidar_preview = self._lidar_preview()
        self.no_signal_rendered = False
        self.last_detections = []
        self.inference_pending = False
        self.model_ready = False
        self.model_state = "LOADING YOLOv8 SEGMENTATION MODEL"

        self.worker_thread = QThread(self)
        self.worker = YoloWorker()
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.started.connect(self.worker.load_model)
        self.request_inference.connect(self.worker.detect, Qt.QueuedConnection)
        self.worker.ready.connect(self._model_ready)
        self.worker.failed.connect(self._model_failed)
        self.worker.detections_ready.connect(self._detections_ready)
        self.worker_thread.start()

        self.frame_timer = QTimer(self)
        self.frame_timer.timeout.connect(self.refresh_frames)
        self.frame_timer.start(80)
        self.refresh_frames()

    @staticmethod
    def _open_capture(environment_name):
        if cv2 is None:
            return None
        source = os.getenv(environment_name)
        if not source:
            return None
        capture_source = int(source) if source.isdigit() else source
        capture = cv2.VideoCapture(capture_source)
        if not capture.isOpened():
            capture.release()
            return None
        return capture

    def _model_ready(self, name):
        self.model_ready = True
        self.model_state = f"YOLOv8 SEG: {name}"
        if self.rgb_capture is None:
            self.rgb_panel.info.setText(self.model_state)

    def _model_failed(self, message):
        self.model_ready = False
        self.model_state = message
        self.inference_pending = False
        self.rgb_panel.info.setText(message)

    def _detections_ready(self, detections):
        self.last_detections = detections
        self.inference_pending = False

    def _placeholder(self, label):
        frame = np.zeros((360, 640, 3), dtype=np.uint8)
        cv2.putText(
            frame, label, (30, 170), cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (125, 160, 143), 2, cv2.LINE_AA
        )
        return frame

    def _draw_detections(self, frame, detections):
        output = frame.copy()
        for (x1, y1, x2, y2), confidence, name, mask in detections:
            color = (72, 220, 150)
            if mask is not None:
                overlay = output.copy()
                overlay[mask] = color
                output = cv2.addWeighted(output, 0.72, overlay, 0.28, 0)
                contours, _ = cv2.findContours(
                    mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
                )
                cv2.drawContours(output, contours, -1, color, 1)
            cv2.rectangle(output, (x1, y1), (x2, y2), color, 2)
            label = f"{name} {confidence:.2f}"
            text_y = max(y1 - 8, 18)
            cv2.putText(
                output, label, (x1, text_y), cv2.FONT_HERSHEY_SIMPLEX,
                0.55, color, 2, cv2.LINE_AA
            )
        return output

    def _night_vision(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
        return cv2.merge((enhanced // 4, enhanced, enhanced // 2))

    def _thermal_view(self, rgb_frame, ir_frame):
        if ir_frame is None:
            gray = cv2.cvtColor(rgb_frame, cv2.COLOR_BGR2GRAY)
            source = "PSEUDO-COLOR FROM RGB"
        else:
            if len(ir_frame.shape) == 3:
                gray = cv2.cvtColor(ir_frame, cv2.COLOR_BGR2GRAY)
            else:
                gray = ir_frame
            gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
            gray = gray.astype(np.uint8)
            source = "LIVE IR INPUT"
        return cv2.applyColorMap(gray, cv2.COLORMAP_INFERNO), source

    def _lidar_preview(self):
        width, height = 640, 360
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        frame[:] = (7, 15, 13)
        horizon = 150
        for offset in range(0, width, 40):
            cv2.line(frame, (width // 2, horizon), (offset, height), (17, 58, 39), 1)
        for y in range(horizon, height, 24):
            cv2.line(frame, (0, y), (width, y), (17, 58, 39), 1)
        rng = np.random.default_rng(17)
        xs = rng.integers(0, width, 1500)
        ys = rng.integers(horizon, height, 1500)
        for x, y in zip(xs, ys):
            depth = min(255, int((y - horizon) * 1.8))
            cv2.circle(frame, (int(x), int(y)), 1, (40, depth, 90), -1)
        cv2.putText(
            frame, "SIMULATED POINT CLOUD - NO LIDAR INPUT", (20, 32),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (67, 211, 135), 1, cv2.LINE_AA
        )
        return frame

    def refresh_frames(self):
        if cv2 is None:
            self.rgb_panel.info.setText("OpenCV is required for camera processing")
            return

        rgb_ok, rgb_frame = (
            self.rgb_capture.read() if self.rgb_capture is not None else (False, None)
        )
        if not rgb_ok:
            if not self.no_signal_rendered:
                self.last_detections = []
                self.rgb_panel.show_frame(
                    self._placeholder("NO RGB INPUT - SET DRISHYAM_RGB_SOURCE"),
                    self.model_state,
                )
                self.night_panel.show_frame(
                    self._placeholder("WAITING FOR RGB INPUT"), "NO CAMERA SIGNAL"
                )
                self.thermal_panel.show_frame(
                    self._placeholder("NO THERMAL INPUT"), "NO IR CAMERA SIGNAL"
                )
                self.lidar_panel.show_frame(
                    self.lidar_preview, "SIMULATION - CONNECT LIDAR FOR LIVE DATA"
                )
                self.no_signal_rendered = True
            return

        self.no_signal_rendered = False
        rgb_frame = cv2.resize(rgb_frame, (640, 360))
        if not self.inference_pending and self.model_ready:
            self.inference_pending = True
            self.request_inference.emit(rgb_frame.copy())

        detected_rgb = self._draw_detections(rgb_frame, self.last_detections)
        detection_count = len(self.last_detections)
        self.rgb_panel.show_frame(
            detected_rgb,
            f"LIVE RGB  |  YOLOv8  |  {detection_count} OBJECTS",
        )

        ir_ok, ir_frame = (
            self.ir_capture.read() if self.ir_capture is not None else (False, None)
        )
        if not ir_ok:
            ir_frame = None
        thermal, thermal_source = self._thermal_view(rgb_frame, ir_frame)
        if ir_frame is None:
            thermal = self._draw_detections(thermal, self.last_detections)
        self.thermal_panel.show_frame(thermal, thermal_source)

        night = self._draw_detections(
            self._night_vision(rgb_frame), self.last_detections
        )
        self.night_panel.show_frame(night, "LOW-LIGHT ENHANCEMENT FROM RGB")
        self.lidar_panel.show_frame(
            self.lidar_preview, "SIMULATION - CONNECT LIDAR FOR LIVE DATA"
        )

    def shutdown(self):
        self.frame_timer.stop()
        if self.rgb_capture is not None:
            self.rgb_capture.release()
        if self.ir_capture is not None:
            self.ir_capture.release()
        self.worker_thread.quit()
        self.worker_thread.wait()
        super().close()


class ControlPanel(QFrame):
    def __init__(self, move_callback):
        super().__init__()
        self.move_callback = move_callback
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)

        title = QLabel("FLIGHT CONTROL")
        title.setObjectName("controlTitle")
        layout.addWidget(title)
        layout.addStretch()

        grid = QGridLayout()
        grid.setSpacing(5)
        grid.addWidget(self._btn("▲", "up"), 0, 1)
        grid.addWidget(self._btn("◀", "left"), 1, 0)
        grid.addWidget(self._btn("▶", "right"), 1, 2)
        grid.addWidget(self._btn("▼", "down"), 2, 1)
        layout.addLayout(grid)

        layout.addSpacing(18)
        layout.addWidget(self._action_btn("RTH", "RTH"))
        layout.addWidget(self._action_btn("HOVER", "HOVER"))
        layout.addWidget(self._action_btn("LAND", "LAND"))
        layout.addStretch()

    def _btn(self, text, action):
        btn = QPushButton(text)
        btn.setObjectName("flightBtn")
        btn.setFixedSize(38, 38)
        btn.clicked.connect(lambda: self.move_callback(action))
        return btn

    def _action_btn(self, text, action):
        btn = QPushButton(text)
        btn.setObjectName("actionBtn")
        btn.clicked.connect(lambda: self.move_callback(action))
        return btn


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Drishyam — Geospatial Intelligence Command")
        self.resize(1500, 920)
        self.setMinimumSize(1120, 700)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 10, 14, 10)
        main_layout.setSpacing(8)

        header = QHBoxLayout()
        brand = QLabel("DRISHYAM")
        brand.setObjectName("brand")
        subtitle = QLabel("GEOSPATIAL INTELLIGENCE COMMAND")
        subtitle.setObjectName("subtitle")
        header.addWidget(brand)
        header.addWidget(subtitle)
        header.addStretch()
        mission = QLabel("MISSION 01")
        mission.setObjectName("mission")
        status = QLabel("● READY")
        status.setObjectName("online")
        header.addWidget(mission)
        header.addWidget(status)
        main_layout.addLayout(header)

        center = QHBoxLayout()
        center.setSpacing(8)
        left_column = QVBoxLayout()
        left_column.setSpacing(8)
        self.map_frame = MapFrame()
        self.map_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left_column.addWidget(self.map_frame, 7)
        self.sensor_frame = SensorFrame()
        left_column.addWidget(self.sensor_frame, 2)
        self.control_panel = ControlPanel(self.handle_control)
        self.control_panel.setFixedHeight(104)
        left_column.addWidget(self.control_panel)
        left_container = QWidget()
        left_container.setLayout(left_column)
        center.addWidget(left_container, 42)

        self.vision_dashboard = VisionDashboard()
        center.addWidget(self.vision_dashboard, 58)
        main_layout.addLayout(center, 1)

    def handle_control(self, action):
        if action in ("up", "down", "left", "right"):
            self.map_frame.move_robot(action)
        else:
            print(f"Flight control: {action}")

    def closeEvent(self, event):
        self.vision_dashboard.shutdown()
        super().closeEvent(event)


def main():
    if "cv2/qt/plugins" in os.environ.get("QT_QPA_PLATFORM_PLUGIN_PATH", ""):
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = QLibraryInfo.location(
            QLibraryInfo.PluginsPath
        )
    app = QApplication(sys.argv)
    app.setApplicationName("Drishyam")
    app.setStyleSheet("""
        QWidget {
            background-color: #101713;
            color: #dce9e1;
            font-family: "SF Pro Display", "Segoe UI", Arial, sans-serif;
        }
        QFrame {
            background-color: #17221d;
            border: 1px solid #2a4136;
            border-radius: 10px;
        }
        #panelTitle {
            background: #1b2a23;
            border: none;
            border-bottom: 1px solid #2a4136;
            border-radius: 10px 10px 0 0;
            color: #9dcab0;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
        }
        #brand {
            background: transparent;
            border: none;
            color: #78dba2;
            font-size: 30px;
            font-weight: 800;
            letter-spacing: 5px;
        }
        #subtitle {
            background: transparent;
            border: none;
            color: #aabeb2;
            font-size: 12px;
            letter-spacing: 2px;
            margin-top: 6px;
        }
        #mission {
            background: #1b2a23;
            border: 1px solid #31493d;
            border-radius: 7px;
            color: #bdcfc4;
            font-size: 11px;
            font-weight: 700;
            padding: 7px 10px;
        }
        #online {
            background: transparent;
            border: none;
            color: #78dba2;
            font-size: 12px;
            font-weight: 700;
        }
        #sensorCard {
            background: #1a2922;
            border: 1px solid #2b4337;
            border-radius: 8px;
        }
        #sensorName {
            background: transparent;
            border: none;
            color: #91a99c;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1px;
        }
        #sensorValue {
            background: transparent;
            border: none;
            font-size: 19px;
            font-weight: 700;
        }
        #sourceLabel {
            background: #131d18;
            border: none;
            border-top: 1px solid #2a4136;
            border-radius: 0 0 10px 10px;
            color: #72877b;
            font-size: 8px;
            letter-spacing: 1px;
        }
        #visionPanel {
            background: #07100e;
            border: 1px solid #174c3e;
            border-radius: 7px;
        }
        #visionImage {
            background: #050a09;
            border: none;
            color: #75a18c;
            font-size: 11px;
        }
        #visionInfo {
            background: #091411;
            border: none;
            border-top: 1px solid #173b30;
            color: #91b9a2;
            font-size: 9px;
            padding-left: 8px;
        }
        #visionTitle_rgb, #visionTitle_thermal,
        #visionTitle_night, #visionTitle_lidar {
            background: #0a1713;
            border: none;
            border-bottom: 1px solid #174c3e;
            border-radius: 7px 7px 0 0;
            color: #b6daca;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1px;
        }
        #controlTitle {
            background: transparent;
            border: none;
            color: #9aafa1;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 2px;
        }
        QPushButton {
            background-color: #23372d;
            color: #d8e7dd;
            border: 1px solid #3a5948;
            border-radius: 7px;
        }
        QPushButton:hover {
            background-color: #2c4a3b;
            border-color: #78dba2;
        }
        QPushButton:pressed {
            background-color: #173124;
        }
        #flightBtn {
            font-size: 16px;
            font-weight: 700;
        }
        #actionBtn {
            min-width: 72px;
            min-height: 42px;
            margin-left: 5px;
            font-size: 10px;
            font-weight: 700;
        }
    """)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
