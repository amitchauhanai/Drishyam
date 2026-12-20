# Project Drishyam

**AI-Powered 3D Geospatial Intelligence & Multi-Sensor Digital Twin System**

Drone-Based RGB-LiDAR All-Class 3D Geospatial Footprint Mapping and Disaster Management

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/PyQt5-5.15.9-41CD52?style=for-the-badge&logo=qt&logoColor=white"/>
  <img src="https://img.shields.io/badge/Ultralytics-YOLOv8%20Segmentation-00C853?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/OpenCV-4.11-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white"/>
  <img src="https://img.shields.io/badge/Leaflet-1.9.4-199900?style=for-the-badge&logo=leaflet&logoColor=white"/>
  <img src="https://img.shields.io/badge/Docker-Native%20Architecture-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
</p>

Project Drishyam is proposed as a low-cost, multi-sensor UAV platform for urban geospatial intelligence and disaster response. The proposed system combines RGB, LiDAR, night-vision, and thermal modalities in a split-compute architecture to create reusable 2D/3D geospatial footprints and support search-and-rescue operations.

> **Prototype status:** this repository currently contains a desktop monitoring dashboard and ESP32-CAM firmware. RGB/infrared camera views, YOLOv8 segmentation, map visualization, and simulated telemetry/controls are implemented or scaffolded locally; the proposal's UAV avionics, calibrated multi-sensor fusion, live LiDAR, thermal hardware, and AWS GIS Digital Twin are not yet integrated.

## Proposal Summary

The proposed Drishyam architecture separates safety-critical flight control from higher-level autonomy:

- **Mission computer:** NVIDIA Jetson Orin Nano (8 GB) for perception, AI inference, sensor fusion, and mapping.
- **Flight controller:** Holybro Pixhawk 6C for stabilization and real-time flight control.
- **Perception suite:** RGB and night-vision cameras, Livox Mid-360 LiDAR, and FLIR Vue Pro R 640 thermal camera.
- **Cloud services:** Amazon S3, RDS/PostGIS, EC2, and IoT Core for data synchronization and an interactive GIS Digital Twin.

The intended split-compute topology allows mission and perception processes to run independently of safety-critical control loops.

## Goals and Proposed Capabilities

- Generate georeferenced 2D/3D building, road, waterbody, parcel, vegetation, and infrastructure footprints.
- Extract 14+ classes from a single survey for reuse across government and strategic applications.
- Detect and spatially localize thermal anomalies and fuse them with LiDAR data for search-and-rescue.
- Maintain mapping and reconnaissance capability in low-light and zero-light conditions.
- Compare periodic 3D surveys to identify structural or urban changes over time.
- Provide a cloud GIS Digital Twin for multi-departmental visualization.

## AI and Geospatial Services

| Domain | Proposed outputs |
|---|---|
| Buildings and urban infrastructure | Building footprints, built-up analysis, temporal change and encroachment detection |
| Roads | Five-level road hierarchy, potholes, missing dividers, lane/asset inventory |
| Rivers and waterbodies | Boundaries, flood zones, encroachment and water accumulation |
| Land parcels | Plot boundaries and municipal/revenue zoning footprints |
| Agriculture | Field/crop zones and vegetation-health analysis |
| Forest and tree cover | Green areas, canopy, deforestation and degradation |
| Disaster/flood response | Affected roads, collapsed structures, water accumulation, and SAR targets |
| Garbage and sanitation | Garbage piles, loose litter, dustbins and accumulation hotspots |
| Solar infrastructure | Rooftop and ground-mounted solar-panel footprints |
| Vehicles | Vehicle detection/classification for traffic, parking and defense use |

## System Concept

```mermaid
graph LR
    S["RGB + Night Vision\nThermal + LiDAR"] --> E["Jetson Orin Nano\nEdge AI & Sensor Fusion"]
    E --> P["YOLO/Segmentation\nFootprints & Thermal Overlay"]
    E --> F["LiDAR/RGB Mapping\nLocal Mission Outputs"]
    P --> C["AWS Cloud\nS3 / RDS PostGIS / EC2 / IoT Core"]
    F --> C
    C --> G["2D/3D GIS Digital Twin"]

    FC["Pixhawk 6C\nFlight Control"] <-->|MAVLink| E
```

RGB-LiDAR fusion projects LiDAR points into the camera frame using camera intrinsics and LiDAR-to-camera extrinsics. The proposal applies AI 2D masks or detections to corresponding 3D points to produce georeferenced points, polygons, footprints, objects, and attributes. Thermal detections can similarly be associated with LiDAR points to estimate precise 3D locations for rescue operations.

## Desktop Dashboard

The current repository provides a PyQt5 desktop dashboard for:

- Leaflet map visualization with OSM, satellite, and terrain layers.
- RGB frames with YOLOv8 instance-segmentation annotations.
- Optional infrared input and a pseudo-color thermal view.
- A contrast-enhanced night-vision view derived from RGB.
- A generated/simulated 3D LiDAR preview.
- Sensor and flight-control display concepts.

Flight controls and LiDAR telemetry in the dashboard are demonstrations only. They do not command a drone or receive live hardware telemetry unless separately integrated.

## Detection and Segmentation

The dashboard loads `yolov8n-seg.pt` and runs CPU inference. Detected objects are displayed with class names, confidence scores, boxes, and instance masks.

- Default model cache: `~/.cache/drishyam/yolov8n-seg.pt`
- Default inference size: `640`
- Default confidence threshold: `0.25`
- Set `DRISHYAM_YOLO_MODEL` to use an existing local segmentation checkpoint.

On first launch, the default checkpoint is downloaded from the Ultralytics assets repository. Internet access is required for that download.

## Requirements

- macOS or Linux
- Conda or Miniforge (recommended, especially on Apple Silicon)
- Python 3.12 and the packages in [`environment.yml`](./environment.yml)
- A camera source for live RGB input; an infrared source is optional
- Internet access for map tiles and the first-time model download

Docker Desktop for macOS cannot pass the Mac's built-in or USB camera directly to a container. Use a network camera stream for the Docker deployment.

## Setup and Run

Create the Conda environment from the project root:

```sh
conda env create --name drishyam --file environment.yml
conda activate drishyam
python main.py
```

Update an existing environment with:

```sh
conda env update --name drishyam --file environment.yml
conda activate drishyam
python main.py
```

`requirements.txt` is also provided for pip-based installations where compatible PyQt5 and PyQtWebEngine packages are available.

### Configure camera sources

Each source can be a camera index, video file, or stream URL:

```sh
DRISHYAM_RGB_SOURCE=0 DRISHYAM_IR_SOURCE=1 python main.py
```

For network cameras:

```sh
DRISHYAM_RGB_SOURCE=rtsp://camera-host/rgb \
DRISHYAM_IR_SOURCE=rtsp://camera-host/infrared \
python main.py
```

To select a custom model checkpoint:

```sh
DRISHYAM_YOLO_MODEL=/path/to/segmentation-model.pt python main.py
```

## Docker

Build and start the dashboard:

```sh
docker compose up --build
```

Open the noVNC desktop at <http://localhost:6080/vnc.html?autoconnect=1&resize=scale>. YOLO weights are stored in the persistent `drishyam-models` volume.

Stop the container with `Ctrl+C`, or run:

```sh
docker compose down
```

Docker builds for the host's native architecture. Apple Silicon uses `linux/arm64` rather than forcing an emulated `linux/amd64` image. The container uses CPU inference.

Pass network camera sources through Compose environment variables:

```sh
DRISHYAM_RGB_SOURCE=rtsp://camera-host/rgb \
DRISHYAM_IR_SOURCE=rtsp://camera-host/infrared \
docker compose up --build
```

The noVNC port is bound to localhost and has no password. Do not expose port `6080` to an untrusted network.

## Project Structure

```text
Drishyam/
├── main.py                  # PyQt5 dashboard, map, cameras, and YOLO and other models
├── requirements.txt         # pip dependencies
├── environment.yml          # Conda dependencies for native platforms
├── Dockerfile               # Multi-architecture desktop container
├── docker-compose.yml       # Local container and persistent model volume
├── docker-entrypoint.sh     # Virtual display, VNC, and noVNC startup
└── ESP32-CAM_MJPEG2SD/      # ESP32-CAM firmware project
```

## Planned Hardware and Validation

The proposal identifies a multi-sensor UAV bill of materials including Jetson Orin Nano, Pixhawk 6C, RGB global-shutter camera, Livox Mid-360, thermal camera, night-vision module, motors/ESC, battery, chassis, PDB, and telemetry. Intended validation includes:

- 14+ class geospatial segmentation.
- RGB-LiDAR georeferenced 2D/3D object and footprint generation.
- Road and pothole assessment.
- Temporal 3D building-comparison analysis.
- Thermal-LiDAR SAR validation in disaster simulations.
- AWS-hosted GIS Digital Twin.

## Safety and Deployment Considerations

- Obtain required aviation, airspace, privacy, and data-processing approvals.
- Treat thermal and debris imagery as sensitive operational data.
- Use redundant localization and controlled landing/return-to-home behavior for real flights.
- Validate sensor synchronization and fail safely when camera, thermal, or LiDAR streams degrade.
- Do not rely on this prototype for emergency decisions or life-critical extraction routing.

## Team

- **Team Leader:** Amit Chauhan — Department of Computer Science & Engineering, University of Lucknow
- **Team Mentor:** Dr. Ravi Krishan Pandey — Department of Computer Science & Engineering, University of Lucknow

## Project Scope

Drishyam aims to provide a reusable geospatial foundation for smart-city governance, disaster management and search-and-rescue, public infrastructure, environmental monitoring, agriculture, sanitation, energy planning, and strategic reconnaissance.
