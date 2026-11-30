# Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming

**A Companion-Computer Architecture for GPS Survey, Onboard Crop-Disease Inference and Contact-Charge Supervision**

---

## Table of Contents

| Chapter | Title | Page |
|---|---|---|
| 1 | Introduction | 1 |
| 1.1 | Introduction | 1 |
| 1.2 | Application Domain | 1 |
| 1.3 | Background of Artificial Intelligence and Machine Learning | 2 |
| 1.4 | Problem Statement | 3 |
| 1.5 | Objectives of the Proposed System | 4 |
| 2 | Literature Survey | 5 |
| 2.1 | Introduction | 5 |
| 2.2 | Autonomous Agricultural UAV Systems | 5 |
| 2.3 | GPS-Based Autonomous Navigation and Mission Planning | 6 |
| 2.4 | Automated Battery Charging for UAVs | 7 |
| 2.5 | Plant Disease Classification Using Deep Learning | 7 |
| 2.6 | Vision Transformers for Crop Disease Recognition | 8 |
| 2.7 | Object Detection for Agricultural Monitoring | 8 |
| 2.8 | Vision-Based Precision Landing Using ArUco Markers | 9 |
| 2.9 | Software-in-the-Loop Simulation and Companion Computer Frameworks | 9 |
| 2.10 | Onboard Inference Efficiency on Embedded Hardware | 10 |
| 2.11 | Summary | 10 |
| 3 | Methodology | 11 |
| 3.1 | Introduction | 11 |
| 3.2 | Proposed System Architecture | 11 |
| 3.2.1 | Design Principle — Authority Hierarchy | 12 |
| 3.2.2 | Design Principle — Honest Degraded-State Reporting | 12 |
| 3.2.3 | Block Diagram of the Proposed System | 12 |
| 3.3 | Autonomous Navigation and Waypoint Planning | 13 |
| 3.4 | Companion Computer and MAVLink Communication | 14 |
| 3.4.1 | Link Establishment and Baud Discovery | 14 |
| 3.4.2 | Autopilot-Aware Mode Encoding | 15 |
| 3.4.3 | Dual-Firmware Error Interpretation | 15 |
| 3.5 | AI-Based Agricultural Image Processing | 16 |
| 3.6 | Contact-Based Automated Charging Methodology | 17 |
| 3.7 | Software Architecture | 18 |
| 3.8 | System Workflow | 19 |
| 3.9 | Summary | 19 |
| 4 | System Design and Architecture | 20 |
| 4.1 | Introduction | 20 |
| 4.2 | Flight-Control Subsystem | 20 |
| 4.2.1 | Quadcopter Frame and Propulsion System | 20 |
| 4.2.2 | GPS-Based Navigation System | 21 |
| 4.3 | Companion Computer and Processing Subsystem | 21 |
| 4.3.1 | Camera and Gimbal Arrangement | 22 |
| 4.3.2 | AI-Based Image Processing Unit | 22 |
| 4.4 | Design of the Contact-Based Charging Subsystem | 23 |
| 4.4.1 | Charging Supervision Logic | 23 |
| 4.4.2 | Proposed Contact-Charging Circuit | 24 |
| 4.5 | Power Distribution and Electrical Interconnection | 25 |
| 4.6 | Communication and Web Dashboard Architecture | 25 |
| 4.6.1 | REST and WebSocket Interface | 25 |
| 4.6.2 | Raspberry Pi Deployment Topology | 27 |
| 4.7 | Safety and Health Monitoring Architecture | 27 |
| 4.8 | Summary | 28 |
| 5 | Implementation | 29 |
| 5.1 | Introduction | 29 |
| 5.2 | Hardware Implementation | 29 |
| 5.2.1 | Motor and ESC Integration | 29 |
| 5.2.2 | Flight Controller Installation | 29 |
| 5.3 | GPS-Based Autonomous Navigation Implementation | 30 |
| 5.4 | Raspberry Pi Companion Computer Setup | 30 |
| 5.5 | Camera Integration and Image Acquisition | 31 |
| 5.6 | AI-Based Agricultural Image Processing | 32 |
| 5.6.1 | Model Inventory and Selection | 32 |
| 5.6.2 | Inference Pipeline and Preprocessing | 33 |
| 5.6.3 | Image Quality Gating | 34 |
| 5.6.4 | Tiled Sliding-Window Inference | 34 |
| 5.6.5 | Affected-Area Marking and Disease Gallery | 35 |
| 5.6.6 | ARM64 Model Build and Session Caching | 36 |
| 5.7 | Contact-Based Automated Charging Implementation | 37 |
| 5.7.1 | Software Charging Supervision | 37 |
| 5.7.2 | Proposed Contact-Pad Arrangement | 38 |
| 5.7.3 | Functional Sequence | 38 |
| 5.8 | Software Implementation and Web-Based Monitoring | 39 |
| 5.9 | System Integration | 40 |
| 5.10 | System Testing and Verification | 40 |
| 5.11 | Summary | 41 |
| 6 | Results and Discussion | 42 |
| 6.1 | Introduction | 42 |
| 6.2 | Evaluation Environment | 42 |
| 6.3 | Software Test Suite Results | 43 |
| 6.4 | Flight-Control and MAVLink Link Results | 44 |
| 6.5 | Autonomous Navigation and Mission Management Results | 45 |
| 6.6 | AI-Based Crop and Disease Detection Results | 46 |
| 6.6.1 | Model Inventory | 46 |
| 6.6.2 | Inference Latency | 46 |
| 6.6.3 | Classification Accuracy | 47 |
| 6.6.4 | Image Quality Gate Results | 48 |
| 6.6.5 | Tiled Inference Results | 48 |
| 6.6.6 | Affected-Area Marking Results | 49 |
| 6.6.7 | ARM64 Inference Optimisation Results | 49 |
| 6.7 | Contact-Based Charging Results | 50 |
| 6.8 | Companion Computer and Communication Evaluation | 51 |
| 6.9 | Raspberry Pi Deployment Evaluation | 52 |
| 6.10 | Dashboard Evaluation | 52 |
| 6.11 | Discussion | 53 |
| 6.12 | Limitations | 54 |
| 6.13 | Summary | 55 |
| 7 | Conclusion and Future Scope | 56 |
| 7.1 | Conclusion | 56 |
| 7.2 | Future Scope | 56 |
| | References | 58 |
| | Appendix A — Evidence Traceability Index | 59 |
| | Appendix B — Reproduction Commands | 61 |

---

# CHAPTER 1

## INTRODUCTION

### 1.1 Introduction

Agriculture plays an important role in the economic development and food security of many countries. However, modern agricultural activities face several challenges, including increasing labour costs, changing climatic conditions, crop diseases, weed growth, inefficient field monitoring and limited availability of agricultural resources. Traditional methods of crop inspection depend primarily on manual observation, which requires considerable time and effort, particularly when monitoring large agricultural areas.

Recent developments in Unmanned Aerial Vehicles (UAVs), Artificial Intelligence (AI), Machine Learning (ML), Global Navigation Satellite Systems (GNSS) and computer vision have created new opportunities for improving agricultural operations. Agricultural drones can capture aerial images, monitor crop conditions, identify affected regions and collect geographical information. These capabilities support precision agriculture by providing timely information for better farm management.

The proposed project, titled **Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming**, addresses two distinct operational problems: the repeatability of field surveillance, and the continuity of surveillance when the flight battery is depleted. The system combines autonomous GPS survey, onboard agricultural image analysis, companion-computer telemetry and web-based monitoring, with a contact-charging station whose state is supervised in software and whose physical interface is specified as a design.

The flight-control subsystem uses a Pixhawk 2.4.8 flight controller running ArduPilot firmware. It is responsible for flight stabilisation, attitude control, navigation and motor control. A Raspberry Pi companion computer performs high-level application processing, mission management, telemetry communication, image processing and interaction with the monitoring dashboard. The companion application never assumes flight-critical authority; the hierarchy of control is stated explicitly in Section 3.2.1.

GPS-based waypoint navigation allows the drone to follow predefined geographical coordinates over an agricultural field. A camera, mounted on a two-axis pan-tilt gimbal, captures crop images for agricultural monitoring. These images are analysed by a deep-learning classifier executed through the ONNX Runtime inference backend. The project maintains two classifier configurations: a 38-class PlantVillage model built on an int8-quantised ResNet-50, which produced the field-verified results reported in Chapter 6, and a 387-class model covering 59 crops built on a DINOv2 Vision Transformer, which is the model configured for production deployment because it covers crop and disease combinations encountered in Indian agriculture.

An important feature of the proposed system is its contact-based charging station. Unlike wireless inductive charging, this arrangement transfers electrical power through direct physical contact between conductive pads on the landing platform and corresponding electrodes mounted beneath the drone. The software supervises this arrangement in two stages: a docking condition derived from live flight state, and a charging condition derived from a robust trend in the reported battery voltage. The physical interlock that enforces the connection — a normally-open relay, a touchdown switch and the protection network — is specified in Section 4.4.2 and is explicitly identified as a design rather than an implemented and tested assembly.

The project also incorporates a web-based monitoring architecture using Python, FastAPI, WebSocket communication and a React-based dashboard. The dashboard displays telemetry, mission information, system health, camera and model status, charging supervision state and field error reports from the flight controller.

The overall objective is to develop a modular agricultural UAV architecture that combines autonomous monitoring, intelligent image processing and automated battery management in order to reduce manual intervention in agricultural surveillance operations.

### 1.2 Application Domain

The proposed system belongs to the fields of precision agriculture, autonomous robotics, embedded systems, artificial intelligence and UAV technology. Its major application areas are:

**1. Agricultural field surveillance**
The drone follows predefined GPS waypoints to capture images of agricultural fields and support systematic crop monitoring. The companion application converts an operator-supplied field boundary into a boustrophedon survey plan and a MAVLink mission.

**2. Plant disease identification**
The image classifier analyses plant images and identifies disease categories represented in the trained dataset. The deployed production model distinguishes 387 crop–disease combinations across 59 crops.

**3. Affected-area delineation**
Rather than reporting only a frame-level class, the system aggregates per-tile predictions into labelled bounding boxes, segments the vegetated area within each box, and permits the operator to plot the affected region on a geospatial map.

**4. Autonomous navigation**
The flight controller and GNSS receiver support waypoint-based navigation, mission upload, return-to-launch and a closed-loop ArUco precision-landing sequence.

**5. Automated battery charging**
The conductive landing station establishes an electrical charging connection after the drone lands and satisfies the required safety conditions. Software supervision confirms both the landing condition and the onset of charging.

**6. Remote monitoring**
The web dashboard provides a centralised interface for viewing telemetry, mission information, system status and flight-controller error messages.

### 1.3 Background of Artificial Intelligence and Machine Learning

Artificial Intelligence is a branch of computer science that enables machines to perform tasks involving learning, reasoning, pattern recognition and decision-making.

Machine Learning is a subset of AI in which computer systems learn patterns from data and use the learned information to make predictions.

Deep Learning is a specialised area of machine learning based on artificial neural networks containing multiple processing layers. Convolutional Neural Networks (CNNs) are particularly useful for image-processing applications because they can automatically learn visual features such as edges, textures, shapes and patterns. Vision Transformers (ViTs) offer an alternative formulation in which a self-attention backbone replaces the convolutional stack, and which have since been shown to transfer strongly to agricultural imagery [6].

In agriculture, deep-learning techniques are used for plant disease identification, weed detection, crop classification, fruit counting and crop-condition analysis.

The proposed system applies two classifier families, for different reasons:

**ResNet-50 with int8 quantisation.** The first configuration is a ResNet-50 backbone exported to ONNX and statically quantised to 8-bit integer arithmetic. It classifies 38 PlantVillage crop–disease combinations. The exported graph contains `QLinearConv`, `QGemm`, `QLinearAdd` and `QLinearGlobalAveragePool` nodes, reducing the model file to 23,833,096 bytes (22.7 MiB). This model is the one that produced the field-verified inference results recorded in Section 6.6.3.

**DINOv2 Vision Transformer (ViT-B/14).** The production configuration is a DINOv2 ViT-B/14 classifier that distinguishes 387 crop–disease combinations spanning 59 crops, including the Karnataka staples ragi (finger millet), coffee, banana, coconut, sugarcane, paddy, chilli, turmeric and groundnut. The transformer weights are stored as ONNX `MatMulNBits` nodes with 4-bit weight-only packing. The upstream published metrics for this model are macro-F1 of 0.906 on clean imagery, 0.926 when the crop is given, and 0.744 on field imagery. These are the model author's figures; they were not independently re-measured by this project.

The inference backend is **ONNX Runtime**, which executes the ONNX graph directly and therefore avoids a TensorFlow or PyTorch runtime dependency in the flight payload. The ONNX Runtime `aarch64` wheels are available for the target platform, whereas `tflite-runtime` has no matching wheel for the Python version used on the Raspberry Pi; this constraint is the direct reason the deployment uses ONNX rather than TensorFlow Lite.

OpenCV supports image acquisition, preprocessing, ArUco marker detection, vegetation segmentation and annotated overlay rendering. TensorFlow and TensorFlow Lite appear only in the offline training pipeline under `ai_disease_training/`, which was prepared but not executed; they are deliberately not runtime dependencies of the onboard system.

The actual performance of these models depends on dataset quality, model configuration, processing resources and image conditions, and Section 6.6 reports each of these separately.

### 1.4 Problem Statement

#### Existing system

Conventional agricultural monitoring mainly depends on manual field inspection and separate agricultural equipment. Farmers generally identify crop diseases and weeds through visual observation or independent image-processing applications.

Although GPS-enabled drones are available, many agricultural monitoring operations still require manual piloting, operator supervision and separate battery management.

#### Drawbacks of the existing system

1. Manual crop inspection requires considerable time and labour.
2. Large agricultural areas are difficult to monitor continuously.
3. Delayed identification of crop diseases can affect agricultural productivity.
4. Conventional monitoring methods may not provide systematic field coverage.
5. Limited battery endurance interrupts repeated drone operations.
6. Manual battery replacement increases operational effort.
7. Separate monitoring and processing systems make agricultural data management difficult.
8. Most existing crop-classification models are trained on a small, Western-centric class set and do not cover the crop–disease combinations found in Indian agriculture.

#### Proposed solution

The proposed system integrates GPS-based autonomous navigation, AI-based agricultural image processing, companion-computer processing, web-based monitoring and contact-based battery charging.

An ArduPilot flight controller (Pixhawk 2.4.8 hardware) manages the flight-control functions, while a Raspberry Pi companion computer handles high-level application processing and communication over MAVLink.

Two ONNX classifier configurations are incorporated into the agricultural image-processing architecture: a 38-class int8-quantised ResNet-50 (PlantVillage) used for field verification, and a 387-class DINOv2 ViT-B/14 covering 59 crops, which is the model configured for production deployment.

The contact-based charging station is designed to provide an electrical connection through conductive electrodes after successful landing. The implemented software layer infers the docked condition from live flight state and infers the charging condition from a robust battery-voltage trend; the electrical interlock that enforces the physical connection is specified as a design.

The system aims to reduce manual intervention and to provide a common platform for agricultural monitoring and automated battery management.

### 1.5 Objectives of the Proposed System

The main objectives are:

1. To develop an autonomous agricultural drone capable of GPS-based waypoint navigation and boundary-derived survey planning.
2. To implement agricultural image analysis using ONNX-based disease classification models spanning both a 38-class PlantVillage configuration and a 387-class, 59-crop configuration.
3. To integrate a Raspberry Pi companion computer with a Pixhawk-compatible flight controller through MAVLink, including automatic link-device and baud-rate discovery.
4. To develop a contact-based charging station for automated battery charging after landing, with software supervision of the docked and charging conditions.
5. To develop a web-based dashboard for monitoring telemetry, mission information, system health and flight-controller error state.
6. To incorporate visual-marker-based alignment as part of the proposed landing procedure, using an ArUco marker with a closed-loop servoing fallback to plain GPS landing.
7. To implement affected-area delineation, converting per-tile classifier output into labelled bounding boxes, segmented vegetated regions and map-plotted disease zones.
8. To establish an inference path that is viable on the target embedded hardware, and to characterise and improve its latency on ARM64.
9. To adopt a conservative, evidence-based safety model in which no subsystem may report a ready state without a corresponding measured check.

---

# CHAPTER 2

## LITERATURE SURVEY

### 2.1 Introduction

The integration of UAVs, artificial intelligence and computer vision in agriculture has created opportunities for improving crop monitoring and precision farming.

Agricultural UAVs can collect aerial images and geographical information, while machine-learning techniques can analyse the collected data to identify crop-related conditions.

Research in this area includes autonomous navigation, agricultural image acquisition, plant disease classification, object detection, precision landing and automated battery management.

This chapter reviews the technologies relevant to the proposed Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming, and identifies the gap that the present work addresses: the integration of all six capabilities in a single companion-computer architecture, with an explicit separation between what the software supervises and what the hardware must enforce.

### 2.2 Autonomous Agricultural UAV Systems

Unmanned Aerial Vehicles are increasingly used in agriculture because they provide flexible aerial observation and high-resolution image acquisition.

Sankaran et al. [1] reviewed low-altitude aerial imaging systems for crop phenotyping. Their research discussed the application of UAVs and imaging sensors for observing crop characteristics and agricultural conditions.

Tripicchio et al. [2] discussed the application of drones in smart farming and sustainable agriculture. UAVs can support agricultural monitoring through aerial observation and image acquisition.

A typical agricultural UAV consists of:

- Airframe.
- Brushless DC motors.
- Electronic Speed Controllers.
- Flight controller.
- GNSS receiver.
- Camera and imaging sensors.
- Battery and power distribution.
- Communication system.

The proposed project uses a quadcopter architecture based on the DJI F450 frame, a Pixhawk flight controller and a Raspberry Pi companion computer.

### 2.3 GPS-Based Autonomous Navigation and Mission Planning

Autonomous navigation is essential for systematic agricultural monitoring.

GNSS receivers provide geographical position information that can be used to navigate a drone through predefined waypoints. A flight controller combines information from the GNSS receiver, Inertial Measurement Unit, compass and barometer to estimate the vehicle's state.

ArduPilot [7] is an open-source flight-control software platform used in UAV applications. QGroundControl [8] provides a ground-control interface for configuring the vehicle, monitoring telemetry and preparing missions.

The proposed project uses Pixhawk 2.4.8 configured with ArduPilot firmware. QGroundControl is used for mission configuration, while the companion application supports higher-level mission management, including boundary ingestion as GeoJSON or KML, conversion of that boundary into a boustrophedon coverage path, and upload of the resulting waypoint list as a MAVLink mission.

### 2.4 Automated Battery Charging for UAVs

Battery endurance is an important limitation of multirotor UAVs.

Traditional drones generally require manual battery replacement or connection to an external charger after landing. Automated landing and charging systems can reduce manual battery handling and support repeated UAV operations.

Two common charging approaches are:

**Inductive charging:** Electrical energy is transferred through electromagnetic coupling between transmitter and receiver coils.

**Conductive charging:** Electrical energy is transferred through direct electrical contact between conductive electrodes.

The proposed project uses conductive contact charging. Copper contact pads are arranged on the landing platform, and corresponding electrodes are mounted beneath the drone.

A significant design problem in conductive charging is that the system must be certain that the vehicle has landed before a supply is connected to a battery. The proposed design therefore treats the landing condition and the charging condition as two separately verifiable predicates, and requires a physically independent interlock in the charging path so that the electrical connection cannot be made even if the supervisory software is unavailable. This separation of "supervision" from "enforcement" is the central safety argument of Chapter 4.

### 2.5 Plant Disease Classification Using Deep Learning

Plant diseases can reduce crop productivity and quality. Early identification helps farmers take suitable corrective measures.

Mahlein [3] reviewed imaging-based plant disease detection and discussed the use of optical sensors for identifying plant diseases.

Convolutional Neural Networks are widely used for image classification because they learn visual features from training images. ResNet [9] introduced the residual connection that made very deep convolutional networks trainable, and remains the dominant backbone for lightweight classification on embedded hardware after quantisation.

The project incorporates an int8-quantised ResNet-50 ONNX export (`cropguard_int8.onnx` / `cropguard.static-int8.onnx`, 23,833,096 bytes) for classifying plant images into 38 PlantVillage classes, and a DINOv2 ViT-B/14 export (`india_v1.onnx`) for 387 crop–disease classes across 59 crops.

EfficientNet [4], introduced by Tan and Le, uses a compound scaling approach to balance network depth, width and input resolution. The project's own training pipeline under `ai_disease_training/` implements the reference architecture `EfficientNet*(include_top=False) → GlobalAveragePooling2D → Dense(38, softmax)` with EfficientNetB0 selected as the Raspberry Pi target. That pipeline was prepared and its unit tests were written, but the training run itself was not performed, so no weights from it exist in the repository. It is therefore documented here as a considered and rejected alternative rather than as a deployed component.

### 2.6 Vision Transformers for Crop Disease Recognition

Oquab et al. [6] introduced DINOv2, a self-supervised Vision Transformer whose frozen or lightly adapted features generalise strongly across domains without task-specific pretraining.

This is directly relevant to the problem addressed by the production configuration of this project. A model trained only on PlantVillage learns the visual signature of a laboratory-cropped leaf on a plain background; the same model applied to a field photograph of an Indian crop tends to transfer poorly. A self-supervised backbone pretrained on broad imagery and adapted to 387 crop–disease combinations spanning 59 crops is better matched to the deployment domain.

The choice carries a cost. A ViT-B/14 at 224 px is a heavier graph than a quantised ResNet-50, and its 4-bit weight packing relies on an ONNX operator for which the ARM64 inference path in ONNX Runtime is poorly optimised. Section 2.10 and Section 6.6.7 address this cost directly.

### 2.7 Object Detection for Agricultural Monitoring

Object detection identifies individual objects within an image and determines their locations using bounding boxes.

YOLO (You Only Look Once) is a family of object-detection approaches that performs detection using a single neural-network inference process. Ultralytics YOLOv5 [5] provides different model sizes that offer different trade-offs between computational requirements and detection performance.

The literature establishes YOLOv5 as a natural candidate for crop, weed and wheat-head identification, and the detection output would comprise object class, confidence score and bounding-box coordinates.

However, the project deliberately excludes YOLOv5. The `torch` dependency required by the Ultralytics implementation adds approximately 200 MB, which is not acceptable on a Raspberry Pi 4 whose available memory is under 1 GB and which must simultaneously host the flight application, the camera service and the ONNX classifier. This exclusion is recorded explicitly in the dependency manifests and is enforced by guard tests that assert the absence of `torch` and `yolov5` imports.

The project therefore achieves object localisation through a different route. Instead of a learned bounding-box regressor, the classifier is applied to a sliding window of tiles, each tile prediction is converted into a labelled bounding box, and the boxes are filtered against an HSV vegetation mask so that a disease label reported on a background surface is rejected. This is less general than a learned detector — it cannot separate two instances of the same class — but it requires no additional runtime dependency and reuses the classifier that must already run in flight.

### 2.8 Vision-Based Precision Landing Using ArUco Markers

Accurate landing is necessary for a drone that uses a fixed conductive charging station. GNSS navigation can guide the drone towards the landing area, but additional visual guidance is required for final alignment because the contact pads must be physically met.

Garrido-Jurado et al. [10] described a method for generating and detecting square fiducial markers used in computer-vision and localisation applications.

ArUco markers contain unique black-and-white patterns that can be detected using computer-vision algorithms. The proposed system uses an ArUco marker from the `DICT_4X4_50` dictionary on the landing platform. The onboard camera captures the marker and OpenCV detects its position and orientation, which is converted into a normalised frame offset.

The control law is closed-loop: while the marker is visible, the companion application issues positional corrections towards the marker centre, and once the offset is inside a ±0.06 normalised window the descent is continued towards the pad. If the marker is lost for longer than the configured timeout, the controller aborts the precision approach and falls back to a plain GPS landing rather than continuing a blind descent.

### 2.9 Software-in-the-Loop Simulation and Companion Computer Frameworks

Software-in-the-Loop (SITL) simulation provides an environment for evaluating flight-control software without immediately operating the physical drone.

SITL can support testing of waypoint missions, vehicle responses, telemetry communication and selected failsafe conditions. ArduPilot supports simulation environments, while Mission Planner and QGroundControl provide ground-control interfaces for monitoring simulated vehicles.

MAVLink [12] is a communication protocol used for exchanging telemetry and commands between UAV components. The proposed system uses Python and `pymavlink` for communication between the Raspberry Pi companion application and the Pixhawk.

FastAPI and WebSocket technologies are used to provide monitoring services to the web dashboard, and the dashboard is served as static assets by the same FastAPI process that exposes the API, so that the Pi hosts a single runtime rather than a backend and a separate frontend process.

### 2.10 Onboard Inference Efficiency on Embedded Hardware

The deployment target constrains the choice of model as much as the accuracy requirement does. A Raspberry Pi 4 Model B Rev 1.5 provides four cores and 905 MB of RAM, which must accommodate the Python application, the ONNX Runtime session, the camera buffers and the page cache holding the model weights.

The specific difficulty is that 4-bit weight-only quantisation, which is a good trade on x86, is realised in ONNX as `MatMulNBits` nodes, and ONNX Runtime has no optimised ARM64 kernel for that operator. Profiling the Pi showed the operator accounting for 89 % of total inference time.

This can be addressed without changing the numbers. `MatMulNBits` computes `A @ dequant(W).T`, and `dequant(W)` is exactly the fp32 matrix the kernel reconstructs from the 4-bit payload. Rewriting those nodes as a standard fp32 `MatMul` over that same matrix therefore changes only which kernel executes, not the arithmetic being performed. This observation, the build script that implements it and the measured result are presented in Section 5.6.6 and Section 6.6.7.

A related and equally important technique is session reuse. Opening an ONNX Runtime session costs approximately 0.5 s on the Pi and pulls the entire model through the page cache; building a session per request made every scan pay that cost again. Caching the session, with a cache key that includes the model file's size and modification time so that a replaced model can never serve stale weights, reduced the end-to-end analysis latency by more than half.

### 2.11 Summary

This chapter reviewed research related to agricultural UAVs, autonomous navigation, plant disease classification, Vision Transformers, object detection, visual landing, automated charging and embedded inference efficiency.

The literature establishes the importance of combining autonomous flight, agricultural image processing and battery management in a common UAV platform. It also identifies the two engineering tensions that the present work resolves directly: the coverage-versus-footprint tradeoff between CNN and Transformer classifiers, and the gap between a 4-bit model's theoretical efficiency and its actual behaviour on the target processor. The next chapter presents the proposed methodology and system architecture.

---

# CHAPTER 3

## METHODOLOGY

### 3.1 Introduction

The proposed methodology focuses on integrating autonomous flight control, agricultural image processing, mission management and contact-based charging.

The system is developed using a modular architecture in which each subsystem performs a specific function and in which the authority of each subsystem is explicitly bounded. The development process includes:

1. Hardware component selection.
2. Flight-controller configuration.
3. Autonomous navigation planning.
4. Companion-computer software development.
5. AI model integration and deployment-path optimisation.
6. Charging-station design and charging-supervision logic.
7. Dashboard development.
8. Simulation and subsystem testing.

The implementation comprises 82 Python modules under `src/drone/`, a standalone inference package under `ai_disease_detection/`, a 20-page React dashboard, and a deployment layer comprising systemd units, an nginx reverse-proxy configuration and a container definition.

### 3.2 Proposed System Architecture

The proposed system consists of five major subsystems.

**Flight-control subsystem.** Pixhawk 2.4.8 running ArduPilot firmware performs flight stabilisation, attitude control, navigation, motor control and failsafe behaviour. The companion computer may request actions and may evaluate preconditions, but it does not implement a stabilising control loop.

**Companion-computer subsystem.** The Raspberry Pi executes high-level application functions: mission management, telemetry processing, survey planning, health monitoring, camera management, AI inference and dashboard communication.

**Agricultural image-processing subsystem.** Camera frames are processed by an ONNX Runtime classifier. The subsystem applies an image-quality gate, an optional sliding-window tiling stage, per-tile confidence evaluation, affected-area segmentation and annotated overlay generation, and publishes the results to the dashboard and the geospatial map.

**Monitoring subsystem.** FastAPI, WebSocket and React provide the operator interface. Fifty REST routes and four WebSocket channels expose vehicle state, mission state, health state, camera state, model state, charging supervision state and flight-controller error state.

**Contact-charging subsystem.** The implemented portion is the software supervisor: a docking predicate derived from live flight state and a charging predicate derived from a robust trend in the reported battery voltage. The physical portion — conductive pads, onboard electrodes, a normally-open relay, a regulated charger and a protection network — is specified in Section 4.4.2 as a design, and its status is reported honestly in Section 6.7.

#### 3.2.1 Design Principle — Authority Hierarchy

The system adopts a strict ordering of authority:

> **Flight-controller safety > Companion-computer autonomy > User-interface state**

Consequences of this principle are implemented throughout the codebase rather than merely stated. The preflight gate refuses to arm a vehicle whose health checks have not passed. The health evaluator reports `UNKNOWN` rather than `PASS` when a measurement is absent, so a bench-connected vehicle without a GNSS fix reports `gps: FAIL` and a USB-powered vehicle reports `battery: UNKNOWN`. The dashboard is permitted to display and request, but a UI status is never permitted to assert flight readiness. The obstacle-avoidance supervisor and the failsafe supervisor observe and recommend; they do not command the aircraft.

#### 3.2.2 Design Principle — Honest Degraded-State Reporting

A second principle governs the perception and AI subsystems. If a camera, a sensor or a model is unavailable, the system must report a degraded or unavailable state rather than a ready state. The implemented status vocabulary includes `CAMERA_UNAVAILABLE`, `OBSTACLE_SENSOR_UNAVAILABLE`, `MODEL_NOT_AVAILABLE`, `DEGRADED`, `MODULE_UNAVAILABLE` and `DETECTOR_UNAVAILABLE`.

The classifier follows the same rule at the level of a single prediction. A frame whose best class scores below the configured threshold is returned as `Unknown` with `reliable: false` and an explicit `reason`, together with the `top_label` naming the class the model actually leaned towards. The system therefore states *"not confident enough (best match Tomato Late blight at 43 %)"* rather than either fabricating a diagnosis or presenting a bare "Unknown" that gives the operator no way to judge whether the problem was the image or the score.

#### 3.2.3 Block Diagram of the Proposed System

```mermaid
flowchart TD
    UI[Dashboard / React + Vite] -->|HTTP + WebSocket| API[FastAPI Backend :8000]
    API --> APP[DroneApp — lifecycle + FSM]
    APP --> CORE[Core / config / events / DB]
    APP --> AUTO[Autonomy / mission / modes / RTH / geofence]
    AUTO --> MAP[Mapping / boundary / coverage / KML]
    AUTO --> NAV[Navigation / GPS / heading / landing]
    APP --> PERC[Perception / camera / gimbal / marker]
    APP --> AI[ONNX Runtime classifier]
    APP --> SAFE[Safety / preflight / failsafe / watchdog]
    SAFE --> MAV[MAVLink connection]
    MAV --> FC[Pixhawk 2.4.8 / ArduPilot]
    FC --> MOTORS[ESCs / A2212 motors]
    FC --> SENSORS[GNSS / IMU / compass / barometer]
    PERC --> PAD[Contact landing pad — design]
    PAD -.-> CHARGER[IMAX B6 3S balanced charger]
```

**Fig. 3.1: System Block Diagram of the Autonomous Agricultural Drone.**

### 3.3 Autonomous Navigation and Waypoint Planning

The autonomous navigation subsystem allows the drone to follow predefined geographical coordinates. The mission-planning process is:

1. Define the agricultural survey area as a closed boundary polygon.
2. Import the boundary as GeoJSON or as a KML file, whose `<coordinates>` elements are converted to a GeoJSON polygon.
3. Compute the polygon's area and perimeter on an equirectangular projection.
4. Generate a boustrophedon (lawnmower) coverage path across the polygon, with the line spacing derived from the operator-configured overlap percentage.
5. Convert the resulting waypoint list into a MAVLink mission.
6. Validate the mission against altitude limits, speed limits, geofence containment and mandatory-field requirements.
7. Upload the mission to the flight controller, optionally clearing the existing mission first.
8. Execute the mission in `AUTO`, monitoring telemetry and mission phase.
9. Complete the mission, or initiate the configured return procedure when a failsafe recommendation is raised.

The mission manager supervises this sequence through an explicit phase machine, and the flight manager enforces the preflight gate before any arming or take-off command is issued. The flight controller retains primary responsibility for executing flight-control functions throughout.

### 3.4 Companion Computer and MAVLink Communication

The Raspberry Pi acts as the companion computer. It runs the Python application responsible for:

- Mission management and mission-phase supervision.
- Telemetry parsing, caching and publication.
- System health monitoring and preflight gating.
- Image acquisition, preprocessing and AI inference.
- Charging-state supervision.
- Gimbal command generation.
- Dashboard communication over HTTP and WebSocket.

MAVLink is used for exchanging telemetry and supported commands between the companion computer and Pixhawk. The `pymavlink` library provides the Python interface, and the protocol version is MAVLink 2. The communication architecture supports serial communication for physical hardware and UDP for simulation.

The application checks for a MAVLink heartbeat before considering the communication link operational. A heartbeat that has never been received yields `link: FAIL`; a heartbeat older than the configured timeout also yields `FAIL`. Messages of type `BAD_DATA` are ignored when updating link liveness, because a `BAD_DATA` frame indicates that the port is receiving traffic that is not a valid MAVLink message and must not be mistaken for a healthy link.

#### 3.4.1 Link Establishment and Baud Discovery

Link establishment is designed to survive a change of hardware interface without manual reconfiguration.

**Device resolution.** The connection layer accepts the string `auto`, a Windows port such as `COM9`, a Linux device such as `/dev/ttyACM0`, `/dev/ttyUSB0`, `/dev/serial0` or `/dev/ttyAMA0`, or a network target such as `udp:127.0.0.1:14540`. When set to `auto`, the layer enumerates serial ports and matches on USB VID/PID and on descriptive strings that identify a flight controller. The device is never hard-coded.

**Baud discovery.** The flight controller's telemetry port does not always run at the nominal rate. The connection layer therefore probes a candidate sequence — the configured baud first, then any previously successful baud, then the fixed probe list `(115200, 57600, 38400, 230400, 19200, 9600)` — spending 2.0 s on each candidate. A 15.0 s probe cooldown prevents a disconnected flight controller from causing a continuous re-probe loop. The baud that produced a heartbeat is written to `data/mavlink_baud.json` and reloaded on the next start, so the Pi begins at the rate already proven to work rather than probing again after every reboot. On the development bench the learned state is `{"baud": 57600, "device": "/dev/serial0"}`.

**Link diagnostics.** A dedicated endpoint, `GET /api/drone/mavlink-diag`, returns the resolved device, the active baud, the age of the last received frame, the age of the last heartbeat, the autopilot identifier and name, the set of known bauds, the remaining probe cooldown and the most recent flight-controller status text. This converts a frequent class of field failure — a silently dead link — from an inference into an observation.

#### 3.4.2 Autopilot-Aware Mode Encoding

The companion application and the dashboard speak a single operator vocabulary (`HOLD`, `POSCTL`, `ALTCTL`, `AUTO`, `RTL`, `LAND`), but the two supported firmware families encode a mode differently. ArduPilot numbers its modes in `custom_mode`; PX4 packs a main mode and a sub mode into a 32-bit word as `(sub << 24) | (main << 16)`.

The application therefore identifies the autopilot from the heartbeat (`3` = ArduPilot, `12` = PX4) and selects the corresponding encoding path, rather than assuming a single vendor. The alias mapping is:

| Operator mode | ArduPilot target | `custom_mode` | Live-verified |
|---|---|---|---|
| `HOLD` | LOITER | 5 | Yes |
| `POSCTL` / `POSITION` | POSHOLD | 16 | Yes |
| `ALTCTL` / `ALTITUDE` | ALT_HOLD | 2 | Yes |
| `STABILIZED` | STABILIZE | 0 | Yes |
| `AUTO` / `MISSION` | AUTO | 3 | Yes |
| `RTL` | RTL | 6 | No |
| `LAND` | LAND | 9 | No |
| `TAKEOFF` | rejected | — | Yes (HTTP 400) |

`TAKEOFF` is correctly rejected: it is a MAVLink command, not a flight mode, and accepting it as a mode would produce a mode-set request the autopilot cannot satisfy.

#### 3.4.3 Dual-Firmware Error Interpretation

Flight-controller error reporting differs between the two firmware families. ArduPilot emits structured pre-flight and in-flight failure messages; PX4 emits free-form status text. The error monitor maintains a keyword catalogue for each family and classifies incoming text into an error record carrying the source (`ArduPilot`, `PX4` or `system`), the firmware identifier, a severity and a human-readable "how to fix" list. The same catalogue is used to enrich command rejections, so that an `arm` refusal surfaces the flight controller's own explanation rather than a generic error string. The dashboard renders these records as a persistent alert banner.

### 3.5 AI-Based Agricultural Image Processing

The AI subsystem processes images captured by the agricultural camera. The processing pipeline consists of:

1. **Frame acquisition** — from a USB webcam through the V4L2 backend, from a Raspberry Pi CSI module through libcamera/picamera2, or from a video file.
2. **Image-quality gating** — brightness, blur, contrast, minimum dimensions; a frame that fails the gate is rejected with a stated reason instead of being classified.
3. **Tiling decision** — a frame larger than the tile size is split into overlapping tiles so that a leaf does not have to be reduced to a fraction of the network input.
4. **Preprocessing** — resizing to the model input, colour conversion to RGB, and one of three configurable normalisations (`imagenet`, `divide_255`, `none`).
5. **Model inference** — ONNX Runtime `CPUExecutionProvider`, with a cached session.
6. **Prediction interpretation** — logits converted to probabilities, the best class selected, the confidence threshold applied, and an `Unknown` result produced when the threshold is not met.
7. **Affected-area derivation** — per-tile predictions converted to labelled boxes, boxes filtered against a vegetation mask, and the vegetated fraction of each retained box segmented.
8. **Result presentation** — an annotated overlay rendered on the frame, the affected region plotted on the map, and the capture filed in the disease gallery.

The deployed classifier is the 387-class DINOv2 ViT-B/14 export configured for the production Raspberry Pi build. The 38-class int8 ResNet-50 export is retained as the field-verified configuration and as the faster option on x86.

The AI subsystem operates independently from the flight-stabilisation functions handled by Pixhawk. It consumes frames and produces results; it never commands the vehicle.

### 3.6 Contact-Based Automated Charging Methodology

The proposed charging system uses direct electrical contact to transfer power from a landing station to the drone battery.

It is necessary to distinguish two things that are often conflated. The first is **physical contact charging**, in which a conductive path is made between two pads. The second is **supervision of that charging**, in which the system determines whether the vehicle is in a state in which charging may legitimately occur and whether charging has in fact begun. The present project implements the second in software and specifies the first as a hardware design.

The implemented supervision comprises:

**Docking predicate.** The vehicle is considered docked when all three conditions hold simultaneously: the vehicle is disarmed; the relative altitude is below 0.25 m; and the flight-state machine is in `LANDED` or `DISARMED`. These are independent, physically meaningful conditions. Disarming alone does not imply touchdown, because a pilot may disarm in flight; a low altitude alone does not imply touchdown, because the vehicle may be sitting on a slope or on a raised fixture; and a `LANDED` state alone does not imply the vehicle is on the *charging* pad rather than on bare ground. Only the conjunction is meaningful.

**Settle period.** For the first 10 s after the docking condition is first satisfied, no samples are collected. The reason is specific: when the motors stop, the load on the battery is released and the reported terminal voltage rebounds. A rising voltage in that interval is load release, not charging, and a naïve detector reports it as a false charge event.

**Trend estimation.** Over a 30 s window, the detector computes the difference between the median of the second half of the samples and the median of the first half. The median-of-halves statistic is used rather than a first-to-last difference because it is insensitive to a single outlying voltage reading, which occurs routinely when the flight controller re-estimates its battery measurement.

**Decision.** Charging is declared when the vehicle is docked, the automatic-charge behaviour rule is enabled, at least five samples have been collected and the median-of-halves rise is at least 0.02 V. Every response also carries a `source` field naming the basis of the conclusion — `not_docked`, `auto_charge_disabled`, `battery_voltage_trend`, `insufficient_data` or `no_charge_rise_detected` — so that the operator is never shown a bare boolean with no provenance.

The hardware arrangement specified in Section 4.4.2 adds the positive and negative copper contact zones separated by insulation, the corresponding onboard electrodes, the normally-open relay, the regulated charger and the electrical protection network. The charging supply must remain isolated during flight and whenever the landing conditions are not satisfied.

### 3.7 Software Architecture

The software is organised into independent modules within the `drone` package.

| Module | Function |
|---|---|
| `api` | HTTP and WebSocket services; request schemas; dashboard static hosting |
| `autonomy` | Mission management and phase supervision, flight-mode control, geofence, return-to-home, precision landing, failsafe evaluation |
| `cli` | Command-line entry points for status, health, MAVLink, camera and GPS checks |
| `core` | Configuration loading, application lifecycle, flight-state machine, event bus, operator behaviour rules, exception types |
| `db` | SQLite store for missions, boundaries, detections and events |
| `mapping` | Boundary mapping, coverage planning, waypoint generation, KML conversion, geospatial area and perimeter |
| `mavlink` | Flight-controller communication, commands, telemetry, health evaluation, parameters, missions, error interpretation |
| `navigation` | GPS fix validation, heading normalisation, coordinate transforms, landing controller |
| `perception` | Camera, frame processing, gimbal, landing markers, obstacle and hazard detection, crop monitor, AI adapter, charging supervision, disease marking |
| `safety` | Preflight gate, failsafe supervisor, battery, GPS, link, CPU and temperature monitors, watchdog, emergency handling |
| `telemetry` | Snapshot store, publisher, recorder, metrics, structured logger |

The backend uses Python and FastAPI. The web dashboard uses React 18 and Vite, with Leaflet for the geospatial view and three.js for the three-dimensional vehicle view.

### 3.8 System Workflow

The overall workflow is:

```
System initialisation
  → MAVLink link resolution and heartbeat confirmation
  → Preflight gate (flight controller, battery, GNSS, EKF, geofence)
  → Mission planning (boundary import → coverage path → MAVLink mission)
  → Mission upload and autonomous navigation
  → Agricultural image acquisition
  → Image-quality gating → tiled inference → confidence evaluation
  → Affected-area segmentation and map marking
  → Telemetry and health monitoring (continuous)
  → Return procedure
  → ArUco precision landing, or GPS landing fallback
  → Landing verification → charging supervision
```

If any required subsystem becomes unavailable, the application indicates an appropriate degraded or unavailable state and, where the condition affects flight safety, the failsafe supervisor raises a recommended action.

### 3.9 Summary

This chapter presented the methodology used to integrate flight control, autonomous navigation, companion computing, AI-based agricultural image processing, web monitoring and charging supervision. Two design principles — the authority hierarchy and honest degraded-state reporting — were introduced as constraints on the implementation rather than as commentary. The following chapter describes the detailed system design and the hardware and software architecture.

---

# CHAPTER 4

## SYSTEM DESIGN AND ARCHITECTURE

### 4.1 Introduction

The proposed system follows a modular companion-computer architecture. The major components are:

1. Quadcopter frame and propulsion system.
2. Pixhawk flight controller.
3. GNSS navigation system.
4. Raspberry Pi companion computer.
5. Agricultural camera and gimbal.
6. AI-based image-processing system.
7. Communication and monitoring system.
8. Contact-based charging station.

Pixhawk performs flight-critical functions, while the Raspberry Pi handles high-level processing. The dashboard communicates with the companion application through HTTP API requests and WebSocket connections.

### 4.2 Flight-Control Subsystem

The flight-control subsystem is based on the Pixhawk 2.4.8 flight controller running ArduPilot firmware. It performs:

- Attitude stabilisation.
- Sensor processing.
- Flight-mode management.
- Motor control.
- Navigation support.
- Failsafe operations.

The Pixhawk receives sensor information and generates control signals for the four ESCs.

**Fig. 4.1: Pixhawk 2.4.8 flight controller.**

#### 4.2.1 Quadcopter Frame and Propulsion System

The drone uses a DJI F450 frame. Four A2212 1000KV brushless motors are mounted on the frame. Each motor is connected to a 30 A ESC.

Two motors rotate clockwise and the remaining two counter-clockwise. The ESCs regulate motor speed according to the signals received from the flight controller. The power-distribution arrangement provides electrical power to the propulsion system.

**Fig. 4.2: DJI F450 frame with A2212 propulsion units.**

#### 4.2.2 GNSS-Based Navigation System

The GNSS receiver provides position information required for autonomous navigation. The project hardware reference identifies an M10 / NEO-M8N GNSS module. The position information supports waypoint-based navigation and return-to-launch functionality.

QGroundControl is used for configuring and uploading flight missions, and the companion application is used for boundary-derived mission generation.

**Fig. 4.3: M10 / NEO-M8N GNSS module.**

### 4.3 Companion Computer and Processing Subsystem

The Raspberry Pi acts as the companion computer. It performs high-level processing and does not replace the Pixhawk flight-control system. Its functions include:

- Mission-related processing.
- MAVLink communication.
- Telemetry handling.
- Survey planning.
- AI inference.
- Image processing.
- Dashboard communication.

**Fig. 4.4: Raspberry Pi with camera module — companion computer and processing subsystem.**

#### 4.3.1 Camera and Gimbal Arrangement

The project design identifies an OV5647 5 MP camera mounted on a two-axis pan-tilt gimbal using MG90S servo motors.

The camera subsystem is abstracted behind a backend selector, because the correct backend differs between a CSI module and a USB webcam:

| `camera.type` | Backend | Use for |
|---|---|---|
| `auto` (default) | OpenCV V4L2, with a raw-Bayer (`GB10`) probe first | USB webcams and V4L2 sensors |
| `picamera2`, `csi`, `pi` | libcamera via `picamera2` | Raspberry Pi CSI modules (OV5647, IMX219) |

The distinction is not cosmetic. A CSI sensor exposes `/dev/video0` as a raw Bayer/ISP node; reading that node with OpenCV can stall or abort the whole process, because libcamera owns buffer negotiation. The production configuration therefore sets `camera.type: picamera2`, and the service falls back to a USB webcam on the V4L2 nodes when libcamera reports no sensor. If `picamera2` is not installed, the service reports `CAMERA_UNAVAILABLE` and continues running rather than crashing.

The gimbal is controlled by the `PanTiltController` class, which issues `MAV_CMD_DO_MOUNT_CONTROL` (205) with `MAV_MOUNT_MODE_MAVLINK_TARGETING`. The pan axis is limited to ±90° and the tilt axis to −90° (nadir) through 0° (horizon). When no live MAVLink link is present the controller records the requested angles for the operator interface and reports `SERVO_CONTROL_UNAVAILABLE`, rather than silently discarding the command.

The camera provides images for AI processing and for ArUco marker detection. The live feed was verified at 640 × 480 on the Raspberry Pi.

**Fig. 4.5: Servo pan-tilt gimbal for the camera.**

#### 4.3.2 AI-Based Image Processing Unit

The AI subsystem incorporates two ONNX classifier configurations:

- **Production configuration** — `india_v1_fast.onnx`, a DINOv2 ViT-B/14 export with 387 crop–disease classes over 59 crops, built for the ARM64 target.
- **Field-verified configuration** — `cropguard.static-int8.onnx`, an int8-quantised ResNet-50 export with 38 PlantVillage classes.

OpenCV performs image preprocessing, vegetation segmentation and visual-marker detection. ONNX Runtime performs inference. TensorFlow and TensorFlow Lite support the offline model-development pipeline only.

Availability of the AI subsystem depends on the camera, the model files, the software dependencies and the available processing resources. The service reports `MODEL_NOT_AVAILABLE` or `MODULE_UNAVAILABLE` rather than failing silently.

### 4.4 Design of the Contact-Based Charging Subsystem

The charging subsystem uses direct conductive contact between the landing station and the drone.

It is important to state the division of responsibility precisely at the outset, because the project title names this feature and an examiner will reasonably ask what is built and what is proposed.

**Implemented and tested:** the software supervisor described in Section 3.6 and Section 5.7.1. It establishes, from live telemetry alone, whether the vehicle is docked and whether charging has commenced.

**Specified but not built or tested in this repository:** the physical contact dock, the onboard electrodes, the relay switching stage, the protection network and the charger-to-battery wiring. Section 4.4.2 specifies them.

The ground platform contains positive and negative copper contact zones separated by insulation. Corresponding electrodes are mounted underneath the drone. Spring-loaded pogo pins or suitable copper contact shoes may be used to maintain electrical contact despite small landing-position variations.

#### 4.4.1 Charging Supervision Logic

The supervision sequence begins only after the drone has landed.

1. The drone completes or terminates its mission.
2. The drone returns towards the designated landing location.
3. The camera detects the ArUco marker, where the vision and landing functions are available.
4. The drone lands on the platform.
5. The docking condition is verified from telemetry: disarmed, relative altitude below 0.25 m, and flight state `LANDED` or `DISARMED`.
6. The automatic-charge behaviour rule is checked; if it is disabled the state is reported as `auto_charge_disabled` and no charge is claimed.
7. A 10 s settle period elapses, during which post-motor voltage rebound is ignored.
8. The battery-voltage trend is evaluated over a 30 s window using a median-of-halves statistic.
9. If the rise is at least 0.02 V over at least five samples, the state is reported as `charging`, with `source: battery_voltage_trend`.
10. Otherwise the state is reported as `no_charge_rise_detected` or `insufficient_data`, as appropriate.

The charging supply must remain isolated during flight and whenever the required landing conditions are not satisfied.

#### 4.4.2 Proposed Contact-Charging Circuit

The electrical arrangement specified for the charging path is:

```
DC input (230 V AC mains)
  → regulated charger (IMAX B6, 3S LiPo balance mode)
  → controlled switching stage (normally-open relay, driven by the interlock)
  → landing contacts (+ / − copper pads, insulated from each other)
  → onboard electrodes (under the airframe)
  → battery charging connection (3S LiPo)
```

The actual circuit must be designed according to the selected battery configuration and charger specifications. A balance charger must be used where required by the battery chemistry and cell configuration; a simple two-wire charging connection must not be assumed to provide cell balancing. The specified charger is an external **IMAX B6 3S LiPo balanced charger**, and the onboard battery is a **3S LiPo** pack.

The circuit should include appropriate:

- Reverse-polarity protection.
- Overcurrent protection.
- Overtemperature protection.
- Electrical insulation between the contact pads and between the pads and the platform.
- Controlled switching, so that the supply cannot be energised unless the interlock is closed.
- Charging termination, handled by the charger's own balance and CV/CC termination logic.

The interlock chain should be physically independent of the companion computer wherever the safety case requires it, so that a software fault, a crash of the application or an unpowered Raspberry Pi cannot result in a live supply at the contact pads.

**Fig. 4.6: Proposed contact-charging circuit diagram.**

### 4.5 Power Distribution and Electrical Interconnection

The onboard battery supplies power to the propulsion system through the power-distribution arrangement. Regulated power supplies provide the required voltage to electronic components such as the flight controller, the companion computer and the camera.

The charging circuit is treated as a separate electrical path. The charging connection must be compatible with the battery chemistry, cell count, current rating and charging-protection requirements.

### 4.6 Communication and Web Dashboard Architecture

The system uses MAVLink for communication between Pixhawk and Raspberry Pi. The companion application provides HTTP API and WebSocket services. The React dashboard communicates with the backend and displays:

- Vehicle connection status.
- Battery information.
- GNSS information.
- Flight mode.
- Mission information and mission phase.
- Telemetry.
- System health and preflight state.
- Camera, gimbal, obstacle and precision-landing status.
- AI model status and confidence threshold.
- Charging supervision state.
- Flight-controller error messages.

The dashboard is intended for monitoring and mission orchestration. It does not replace the flight controller's safety functions.

#### 4.6.1 REST and WebSocket Interface

The backend exposes 48 documented REST operations across 43 paths, plus four WebSocket channels and two single-page-application fallback routes — 54 endpoints in total.

| Method | Path | Function |
|---|---|---|
| GET | `/api/health` | Aggregate health evaluation |
| GET | `/api/drone/status` | Vehicle status summary |
| GET | `/api/drone/telemetry` | Current telemetry snapshot |
| GET | `/api/drone/preflight` | Preflight gate result |
| GET | `/api/safety/failsafe` | Failsafe supervisor state and recommended action |
| GET | `/api/drone/param` | Read a flight-controller parameter |
| POST | `/api/drone/arm` | Arm the vehicle |
| POST | `/api/drone/disarm` | Disarm the vehicle |
| POST | `/api/drone/takeoff` | Take-off to a requested altitude |
| POST | `/api/drone/rtl` | Return to launch |
| POST | `/api/drone/land` | Land at the current position |
| POST | `/api/drone/precision-landing` | Start the ArUco precision-landing sequence |
| GET | `/api/drone/precision-landing` | Precision-landing phase and marker offset |
| GET | `/api/drone/mavlink-diag` | Link diagnostics: device, baud, ages, autopilot, probe state |
| GET | `/api/drone/errors` | Classified flight-controller errors with remediation hints |
| GET | `/api/drone/gimbal` | Gimbal position and availability |
| POST | `/api/drone/gimbal` | Set gimbal pan and tilt |
| GET | `/api/drone/charging` | Docking and charging supervision state |
| GET | `/api/drone/obstacles` | Obstacle and proximity state |
| GET | `/api/camera/status` | Camera backend, resolution and availability |
| GET | `/api/camera/snapshot` | Single JPEG snapshot |
| GET | `/api/camera/stream` | MJPEG live stream |
| POST | `/api/camera/record` | Record to disk |
| POST | `/api/drone/mode` | Set flight mode by operator name |
| GET | `/api/modes` | Available modes for the connected autopilot |
| POST | `/api/modes/{mode}` | Set mode by path parameter |
| GET | `/api/behaviour` | Read operator behaviour rules |
| POST | `/api/behaviour` | Update and persist behaviour rules |
| GET | `/api/disease/model` | Model status and metadata |
| GET | `/api/crop-ai/model` | Crop-AI model metadata |
| POST | `/api/disease/model` | Upload or replace the model file (512 MB ceiling) |
| POST | `/api/disease/analyze` | Analyse a supplied or live-camera frame |
| GET | `/api/detections/{det_id}/image` | Retrieve the stored frame for a detection |
| GET | `/api/disease/overlay` | Rendered annotated overlay for a detection |
| GET | `/api/missions` | List stored missions |
| GET | `/api/missions/active` | Currently active mission |
| POST | `/api/missions` | Create a mission |
| GET | `/api/missions/{mid}` | Fetch one mission |
| POST | `/api/missions/{mid}/start` | Start a mission |
| POST | `/api/missions/{mid}/pause` | Pause a mission |
| POST | `/api/missions/{mid}/resume` | Resume a mission |
| POST | `/api/missions/{mid}/abort` | Abort a mission |
| POST | `/api/boundaries` | Store a field boundary |
| POST | `/api/boundaries/import-kml` | Import a boundary from KML |
| POST | `/api/survey/generate` | Generate a survey plan and waypoint mission |
| GET | `/api/detections` | Stored detections with position |
| POST | `/api/detections/mark` | Plot a disease zone on the map |
| GET | `/api/logs` | Structured log retrieval |
| GET | `/` , `/{path:path}` | Dashboard static hosting and SPA fallback |

**WebSocket channels:** `/ws/telemetry` (continuous vehicle telemetry), `/ws/events` (event-bus notifications), `/ws/health` (health-state changes) and `/ws/mission` (mission-phase changes).

#### 4.6.2 Raspberry Pi Deployment Topology

The Pi hosts the backend *and* the built dashboard in a single process. FastAPI mounts `dashboard/dist` as static assets, so there is no second process to supervise and no Node.js runtime on the Pi. An nginx reverse proxy publishes the stack on port 80 with the WebSocket-upgrade and MJPEG-stream settings the dashboard requires, and `avahi-daemon` publishes the mDNS name `agridrone.local`, so that the operator's URL does not change when the DHCP lease moves.

**Fig. 4.7: Pi deployment topology — nginx :80 → FastAPI :8000 → dashboard static assets.**

### 4.7 Safety and Health Monitoring Architecture

Health evaluation is deliberately conservative. The evaluator produces per-check results of `PASS`, `FAIL`, `WARN` or `UNKNOWN`, and an aggregate status.

| Check | Rule |
|---|---|
| `pixhawk` | `PASS` if the flight controller is connected, otherwise `FAIL` |
| `gps` | `PASS` / `FAIL` according to fix quality, when `gps_required`; otherwise `WARN` |
| `battery` | `UNKNOWN` when no battery telemetry is present; `PASS` above the minimum percentage; `FAIL` below it |
| `ekf` | `UNKNOWN` until EKF status is parsed |
| `link` | `FAIL` if no frame has ever arrived; `PASS` while the last frame is within the timeout; `FAIL` afterwards |
| `pi_cpu` | `UNKNOWN` if unavailable; `FAIL` at or above 90 % load |
| `pi_temp` | `UNKNOWN` if unavailable; `FAIL` at or above 75 °C |
| `pi_disk` | `UNKNOWN` if unavailable; `FAIL` at or below 10 % free |

The `UNKNOWN` state is the important one. A bench-connected vehicle powered over USB reports no battery telemetry, and the system reports `battery: UNKNOWN` rather than a fabricated percentage. A vehicle without a GNSS fix reports `gps: FAIL`. A UI element showing "ready" is never permitted to assert flight readiness.

The failsafe supervisor watches battery, link and GNSS while the vehicle is airborne and raises a recommended action — continue, return, or land — which the flight controller's own failsafe logic then executes. The watchdog detects application crash, MAVLink loss and CPU overload; it observes and logs, and does not command the aircraft.

### 4.8 Summary

This chapter described the hardware and software architecture of the proposed agricultural drone, the charging-supervision logic and the proposed charging circuit, the complete API surface, the deployment topology and the safety-monitoring architecture. The following chapter explains the implementation of the different subsystems.

---

# CHAPTER 5

## IMPLEMENTATION

### 5.1 Introduction

The implementation of the proposed system involves assembling the drone hardware, configuring the flight controller, preparing the companion-computer environment, integrating the AI software, optimising the inference path for the target processor and specifying the contact-charging arrangement.

The implementation is divided into hardware development and software development.

### 5.2 Hardware Implementation

The hardware assembly consists of the F450 frame, four BLDC motors, ESCs, Pixhawk flight controller, GNSS module, 3S LiPo battery and supporting electronics. The components are positioned to maintain mechanical balance and to provide suitable electrical connections.

**Fig. 5.1: Hardware implementation of the proposed system.**

#### 5.2.1 Motor and ESC Integration

Four A2212 1000KV motors are installed on the drone frame. Each motor is connected to a 30 A ESC. The motor rotation directions are configured according to the selected quadcopter layout. The ESCs receive control signals from Pixhawk.

#### 5.2.2 Flight Controller Installation

Pixhawk 2.4.8 is installed near the centre of the frame. ArduPilot firmware is configured on the flight controller. Sensor calibration and motor-output configuration are carried out using the supported ground-control workflow.

The flight-controller identity is not assumed but read from the link. The heartbeat reports the autopilot identifier (`3` for ArduPilot, `12` for PX4) and the vehicle type (`2` for `MAV_TYPE_QUADROTOR`), and the companion application configures its own mode encoding accordingly.

Physical flight readiness must be established separately through calibration, preflight inspection and controlled testing.

### 5.3 GPS-Based Autonomous Navigation Implementation

The GNSS module provides position information to the flight controller.

QGroundControl is used to configure flight missions. The companion application provides the higher-level path: a field boundary is submitted as GeoJSON or imported from KML, a boustrophedon coverage path is generated with the operator-configured overlap percentage, the path is converted into MAVLink mission items, the mission is validated against altitude, speed and geofence limits, and the items are uploaded with the existing mission cleared first.

The ArduPilot flight controller executes the configured mission, while the companion application supervises the mission phase and the telemetry stream. The system architecture also incorporates battery monitoring and return-to-home functionality.

**Fig. 5.2: Mission upload and autonomous survey execution.**

### 5.4 Raspberry Pi Companion Computer Setup

The Raspberry Pi is used as the companion computer. The operating environment is configured with the required Python runtime, libraries and communication interfaces. The software stack includes:

- Python.
- `pymavlink`.
- OpenCV.
- ONNX Runtime.
- FastAPI.
- Uvicorn.
- NumPy.
- `picamera2` (system package, for CSI modules).
- Pydantic.
- `psutil` (Raspberry Pi resource metrics).

The application uses a configured serial interface for physical MAVLink communication and UDP for simulation, and it checks for a MAVLink heartbeat before considering the connection operational.

**Physical link configuration.** On the Pi build the Pixhawk telemetry port is wired to the GPIO UART on pins 14 and 15. The device is addressed as `/dev/serial0`, the miniuart-bt overlay alias for `/dev/ttyAMA0`, and may be overridden to `/dev/ttyACM0` to use the USB cable instead. The telemetry port on the bench runs at 57600 baud and emits a heartbeat roughly once per second, so the heartbeat timeout is set to 15 s to tolerate a slow radio link, and the connection layer probes the baud rate itself rather than trusting the nominal 115200.

**Production inference configuration.** Two production settings are Pi-specific. The first is the model path: `disease_detection.model_path` points at `india_v1_fast.onnx`, the ARM64-friendly build of the India model, because the shipped 4-bit model hits ONNX Runtime's slow `MatMulNBits` kernel on ARM64. The second is `camera.type: picamera2`, which avoids the raw-Bayer V4L2 read that stalls on unicam nodes.

**Boot persistence.** Three systemd units are enabled on the Pi: `agridrone.service` (the backend, API, WebSocket, camera and crop monitor), `nginx.service` (the port-80 proxy) and `avahi-daemon.service` (the `agridrone.local` name). The application unit runs as the deployment user rather than as `root`, because the API accepts commands that reach the flight controller and should not own the box; it restarts the companion computer five seconds after any exit, so the API, the camera stream and the crop monitor return by themselves after a crash or a reboot.

### 5.5 Camera Integration and Image Acquisition

The camera subsystem is designed to capture agricultural images. Captured frames are transferred to the companion computer for preprocessing and AI analysis. The camera also supports ArUco marker detection during landing.

The quality of captured images depends on camera resolution, lighting, orientation, focus and movement during image acquisition, and the image-quality gate of Section 5.6.3 exists precisely to reject frames that do not meet a minimum standard before they reach the classifier.

### 5.6 AI-Based Agricultural Image Processing

#### 5.6.1 Model Inventory and Selection

The repository contains five ONNX exports and one label file. Every graph was inspected to determine its producer, operator set, input and output shapes.

| File | Bytes | Input → Output | Architecture | Producer | Role |
|---|---|---|---|---|---|
| `india_v1.onnx` | 57,576,210 | `[batch,3,224,224]` → `[batch,387]` | DINOv2 ViT-B/14, 4-bit `MatMulNBits` | PyTorch 2.14, opset 17, 885 nodes | Default in `ai_disease_detection/config.yaml` |
| `india_v1_fast.onnx` (+ `.data`) | 154,327 + 152,987,148 | `[batch,3,224,224]` → `[batch,387]` | Same weights, slow nodes rewritten to fp32 `MatMul` | PyTorch 2.14, opset 17, 885 nodes, 36 `MatMulNBits` remaining | **Production Pi model** (`config/production.yaml`) |
| `india_v2.onnx` | 58,559,250 | `[batch,3,336,336]` → `[batch,387]` | DINOv2 ViT-B/14 at 336 px | PyTorch 2.14, opset 17, 885 nodes | Not referenced by any shipped configuration |
| `cropguard_int8.onnx` | 23,833,096 | `[batch,3,224,224]` → `[batch,38]` | ResNet-50, int8 static quantisation | `onnx.quantize` 0.1.0, opset 17, 75 nodes | **Field-verified model** |
| `cropguard.static-int8.onnx` | 23,833,096 | `[batch,3,224,224]` → `[batch,38]` | Byte-identical to the above | — | Field-verified model |
| `labels.txt` | 9,541 | 387 lines, format `Crop___Disease` | — | — | Label list for the 387-class models |

The two `cropguard` files are byte-identical, sharing the SHA-256 prefix `60ba2c954902…`. Their node set — `QLinearConv`, `QGemm`, `QLinearAdd`, `QLinearGlobalAveragePool`, `QuantizeLinear`, `DequantizeLinear`, `Flatten`, `MaxPool` — confirms an int8-quantised ResNet-50 with a 38-class head.

**A constraint that governs model selection.** The adapter infers the expected class count from the label file and enforces it strictly, raising `label count mismatch` rather than guessing. The shipped `labels.txt` contains 387 entries, so the 38-class `cropguard` exports cannot be loaded against it in the present repository state; they require the 38-line PlantVillage label list to be restored alongside them. Conversely, the 387-class India models load and run without a separate label file. This strictness is deliberate — a silent mismatch between label order and output index would produce confident, wrong diagnoses — but it must be stated explicitly because it determines which configuration is currently runnable.

The training pipeline under `ai_disease_training/` implements the reference architecture `EfficientNet*(include_top=False) → GlobalAveragePooling2D → Dense(38, softmax)` with EfficientNetB0 selected as the Raspberry Pi target. That pipeline was prepared, and its unit tests were written, but the training run was not performed and no exported weights from it exist. It is therefore implemented infrastructure rather than a deployed component, and it is excluded from the results of Chapter 6.

#### 5.6.2 Inference Pipeline and Preprocessing

The inference path is deliberately decoupled from the camera. The engine receives a NumPy frame and never touches OpenCV or a capture device, so swapping a USB webcam for a CSI sensor cannot affect inference.

Preprocessing is configurable and must match the model that will consume it:

| Type | Operation | Used by |
|---|---|---|
| `imagenet` | `(x/255 − mean) / std`, mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]` | The `cropguard` int8 export (default) |
| `divide_255` | `x / 255.0` | The Keras training pipeline convention |
| `none` | Raw 0–255 float32 | Diagnostic use |

The current default is `imagenet`, which matches the production 387-class configuration.

A deliberate departure from the upstream reference is recorded here. The upstream web application resizes the short side to `size / 0.9` and then centre-crops to `size`, whereas this implementation resizes directly to 224 × 224, accepting the aspect-ratio distortion. The reason is specific and was measured: a centre crop removes the edges of a wide frame, and a tiled scan feeds square 224 × 224 tiles for which a crop removes signal rather than context. On a real background leaf, the centre-crop path classified the image as `Banana / Insect pest damage` at 0.20, whereas the direct resize retained the leaf and produced `Corn Maize / Gray leaf spot` at 0.67. This decision should not be altered without re-running that comparison.

#### 5.6.3 Image Quality Gating

A frame is rejected before inference if it fails any of the following:

| Gate | Threshold |
|---|---|
| Minimum brightness | 18.0 |
| Maximum brightness | 245.0 |
| Minimum blur score | 12.0 |
| Minimum width | 32 px |
| Minimum height | 32 px |
| Minimum contrast standard deviation | 4.0 |
| Reliable-prediction confidence | 0.50 |

The gate rejects over-exposed frames, under-exposed frames, motion-blurred frames, frames too small to carry a leaf, and flat frames with no contrast. A rejected frame produces a stated reason rather than a prediction. This is the mechanism behind the graceful-degradation behaviour observed during field testing.

#### 5.6.4 Tiled Sliding-Window Inference

A drone captures whole plants or many leaves. Reducing such a frame to 224 × 224 destroys the leaf signal, so frames larger than the tile size are split into tiles, each tile is classified, and the best tile is reported.

The configuration exposes `tile_size` (224) and `stride` (224). The stride is the more consequential parameter, because a tile that straddles a seam is silently lost unless the tiles overlap. The relationship was measured on the 38-class int8 model against a real background leaf:

| Leaf size relative to the tile | Result |
|---|---|
| ≥ 75 % of the tile side | Reliable disease class (confidence ≈ 0.73 or higher) |
| ≈ 60 % | `Unknown` (confidence ≈ 0.59) |
| ≈ 15 %, background dominant | Classified as a background crop or healthy |

A tile scan therefore works at close range, where a leaf fills roughly two-thirds of a tile. `stride == tile_size` gives complete gapless coverage but remains seam-blind; `stride < tile_size` overlaps catch seam-boundary leaves at a higher CPU cost.

#### 5.6.5 Affected-Area Marking and Disease Gallery

The per-tile output is converted into operator-facing geometry in four stages.

**Box construction.** Each tile prediction becomes a box carrying its own class name and score, so several boxes on one frame may each name a different disease. A tile is included when it is a reliable diseased finding, or when it is a weak candidate whose score still exceeds a floor derived from the configured threshold; healthy tiles are never marked, including tiles whose candidate label is a healthy class, which the classifier reports as `Unknown` precisely because the score was too low. The box colour encodes confidence: yellow for a confirmed finding, red for a weak candidate.

**Surface filtering.** The classifier will report "coffee leaf rust" on a white wall, a ceiling or a monitor bezel with the same readiness it applies to a real leaf. A finding on a surface that holds no vegetation is a false positive on the background, so each box is tested against an HSV vegetation mask — hue in [35, 95], saturation above 70, value above 45 — and dropped unless a sufficient fraction of the box is living green tissue. This is what prevents a single large box being drawn over the dark region around a leaf instead of over the lesion.

**Affected-area segmentation.** The vegetated fraction of each retained box is segmented so that the affected region is reported as an area rather than as the whole box.

**Presentation and plotting.** An annotated overlay is rendered on the frame with the class name and confidence, the frame and its overlay are stored against the detection, and the operator can plot the affected zone on the map with its position. A gallery page presents the stored detections with their images and overlays.

#### 5.6.6 ARM64 Model Build and Session Caching

**The problem.** The production India model stores its transformer weights as 4-bit `MatMulNBits` nodes. That is an excellent trade on x86 — 212 ms per inference on the PC — but ONNX Runtime has no optimised ARM64 path for the operator. Profiling the Raspberry Pi 4 shows the operator dominating the runtime:

```
MatMulNBits   6490 ms  (89.0%)  n=48      <- the transformer linears
MatMul         203 ms  ( 2.8%)  n=48
BiasGelu       189 ms  ( 2.6%)  n=24
```

The worst individual shape is the transformer's second MLP layer (K = 3072, N = 768), where the 4-bit kernel needs 179 ms for a GEMM that takes 41 ms in plain fp32. Session options do not help: enabling all optimisations, adding threads and supplying a pre-optimised model file all land within noise of the default, and batching tiles is slightly *worse* per tile than running them individually.

**The fix.** `MatMulNBits` computes `A @ dequant(W).T`, and `dequant(W)` is exactly the fp32 matrix the kernel reconstructs from the 4-bit payload. Rewriting those nodes as a standard fp32 `MatMul` over that same matrix therefore changes nothing about the arithmetic — only about which kernel executes it.

`scripts/build_fast_model.py` implements this rewrite. It does not reimplement the 4-bit packing: it asks ONNX Runtime to dequantise by feeding an identity matrix as `A`, which makes `MatMulNBits` return exactly `dequant(W).T`. The `--convert fc2` mode rewrites only the slow shape and keeps the model at 153 MB; `--convert all` rewrites every node for the fastest result at 326 MB, which is more than a third of the Pi's RAM and is therefore not the default. The installer runs the `fc2` build automatically after deployment.

**Session reuse.** Opening an ONNX Runtime session costs approximately 0.5 s on the Pi and pulls the whole model through the page cache. The backend previously built a fresh session per request, so every scan paid that cost again. The session is now cached and reused. The cache key carries the model's path, its size and its modification time, so a model replaced on disk under the same filename cannot serve stale weights, and only the newest entry is retained so that swapping models cannot leak the old one.

### 5.7 Contact-Based Automated Charging Implementation

#### 5.7.1 Software Charging Supervision

The implemented charging code is a single class, `WirelessChargingStation`, in `src/drone/perception/charging.py`. The class name is inherited from an earlier wireless-charging concept and is retained for compatibility; the charging method specified by the project is conductive contact, not wireless induction.

Its constants are the substance of the detection logic:

| Constant | Value | Meaning |
|---|---|---|
| `WINDOW_S` | 30.0 s | Length of the voltage-trend window |
| `SETTLE_S` | 10.0 s | Post-landing period ignored before sampling begins |
| `MIN_SAMPLES` | 5 | Minimum samples for a trend to be computed |
| `RISE_V` | 0.02 V | Sustained rise required to declare charging |

The class is thread-safe and maintains a bounded sample history. Its `status()` method returns the docked flag, the charging flag, the `auto_charge_on_landing` behaviour rule, the `source` string, the current battery voltage, the battery percentage, the measured trend in millivolts, the sample count and the landing-pad identifier.

Two behaviours are worth calling out because they prevent false positives.

First, the sample history is cleared whenever the vehicle is not docked, so a voltage rise that occurred during flight cannot contribute to a later charging decision.

Second, the settle period is applied before the first sample is taken, not merely before the trend is evaluated. The rationale is that when the motors stop, the load on the battery is released and the reported terminal voltage rebounds; that rebound is load release, and it must not be sampled as though it were a charging event.

The `auto_charge_on_landing` behaviour rule is read from the operator-configurable rules file, which also holds the survey altitude, cruise speed, overlap percentage, return-to-home altitude, return-to-home battery reserve, obstacle braking distance, the automatic nadir lock, the geofence flag and the landing-pad identifier. When the rule is disabled the status reports `auto_charge_disabled` rather than `no_charge_rise_detected`, so that the operator can distinguish a deliberate configuration from a failed charge.

#### 5.7.2 Proposed Contact-Pad Arrangement

The physical arrangement specified for the charging dock is as follows, and is a design rather than an implemented and tested assembly.

The positive and negative contact regions are separated by an insulating gap. The corresponding onboard electrodes are positioned to align with the platform contacts. The mechanical arrangement should provide sufficient contact pressure and stable electrical connectivity, and spring-loaded pogo pins or copper contact shoes may be used to tolerate small landing-position variations.

#### 5.7.3 Functional Sequence

The complete sequence, distinguishing implemented software from specified hardware, is:

1. *(Software)* The drone returns to the landing area.
2. *(Software)* Visual alignment is performed where the marker and camera are available; on marker loss the controller falls back to GPS landing.
3. *(Physical)* The drone lands on the platform.
4. *(Software)* Touchdown is inferred: disarmed, relative altitude below 0.25 m, flight state `LANDED` or `DISARMED`.
5. *(Software)* The behaviour rule and the sample-window preconditions are checked.
6. *(Hardware design)* The relay connects the charging unit.
7. *(Hardware design)* The charger regulates the 3S LiPo charging process.
8. *(Software)* Charging is reported when the voltage trend confirms it; charging stops on the charger's termination or fault condition.

### 5.8 Software Implementation and Web-Based Monitoring

- The companion application is developed using Python.
- The backend uses FastAPI and Uvicorn.
- The React-based dashboard communicates with the backend through HTTP API requests and WebSocket connections.
- The dashboard is designed to display vehicle information, telemetry, system status, camera and model state, charging supervision and flight-controller errors.

The dashboard comprises seven pages — Live View, Drone View, Mission Planner, Plant Health, Disease Gallery, Flight Health and Logs — and thirteen components, including the live video panel, the safety banner, the flight-mode card, the obstacle panel, the flight-controller error alert, the behaviour-rule editor, the disease-marking modal and the three-dimensional vehicle view rendered with three.js. The geospatial view uses Leaflet.

The application helps the operator observe the outputs of the system in a single interface. The values displayed depend on successful sensor acquisition and communication between the hardware and the application.

**Fig. 5.3: Web dashboard — Live View with telemetry, camera and command bar.**

**Fig. 5.4: Disease-marking modal — labelled bounding boxes and segmented affected area.**

**Fig. 5.5: Disease gallery — stored detections with annotated overlays.**

#### Table 5.1: Software Tools and Their Functions

| Sl. No. | Software / Library | Function |
|---|---|---|
| 1 | Python | Main programming language (3.13 on the Pi, 3.14 in the development environment) |
| 2 | `pymavlink` | Pixhawk communication (MAVLink 2) |
| 3 | OpenCV | Image processing, vegetation segmentation, ArUco marker detection, overlay rendering |
| 4 | ONNX Runtime | **Onboard inference backend** |
| 5 | `picamera2` | Raspberry Pi CSI camera capture via libcamera (system package) |
| 6 | NumPy | Numerical operations and frame buffers |
| 7 | FastAPI | Backend API development |
| 8 | Uvicorn | Application server |
| 9 | Pydantic | Configuration and request-schema validation |
| 10 | `psutil` | Raspberry Pi CPU, temperature and disk metrics |
| 11 | SQLite | Mission, boundary, detection and event store |
| 12 | QGroundControl | Flight configuration and mission planning |
| 13 | React 18 | Web dashboard development |
| 14 | Vite 5 | Frontend development and build tool |
| 15 | TypeScript 5 | Frontend type safety (`npm run typecheck`) |
| 16 | Leaflet | Geospatial map and disease-zone plotting |
| 17 | three.js | Three-dimensional vehicle view |
| 18 | TensorFlow / TensorFlow Lite | **Offline model-development pipeline only** — deliberately excluded from the runtime |
| 19 | pytest, `pytest-asyncio` | Test suite |
| 20 | Ruff | Linting |
| 21 | nginx, avahi, systemd | Pi deployment topology |

### 5.9 System Integration

System integration involves connecting the individual hardware and software modules.

The Pixhawk is connected to the GNSS module, ESCs and relevant flight sensors. The Raspberry Pi is connected to the Pixhawk through the MAVLink interface, over the GPIO UART or over USB. The camera supplies agricultural images to the companion computer. The AI software processes the images and provides the results to the monitoring application. The charging supervisor is integrated with the landing procedure through the flight-state machine and the telemetry snapshot.

A container definition is provided for a deployment in which the companion stack runs alongside other services: the `api` service builds from the repository `Dockerfile`, publishes port 8000, mounts `data/` and `config/`, passes through the serial device and runs `python -m drone.main --config config/production.yaml` with a restart policy of `unless-stopped`.

### 5.10 System Testing and Verification

Each subsystem must be tested independently before complete system integration.

The flight-control subsystem is checked for firmware configuration, sensor calibration and motor output. GNSS navigation is checked for position availability and mission configuration. The camera and AI modules are checked using sample agricultural images. The charging subsystem is inspected for electrode alignment, electrical continuity, polarity and interlock operation. The dashboard is checked for API availability and telemetry display.

The automated suite comprises 42 test modules across three trees, covering mode encoding, MAVLink device resolution, the command-acknowledgement race, flight-error classification, the flight-state machine, configuration, the event bus, safety checks, obstacle avoidance, survey planning and coverage, telemetry sanitisation, the crop-AI adapter, the in-flight crop monitor, disease marking, camera backend selection and reconnection, the API contract, the companion health endpoint, the frontend contract, and the AI module's preprocessing, tiling, image-quality, label-strictness and result-shaping logic.

**Table 5.2: Functional Testing of Individual System Modules**

| Sl. No. | Module | Testing activity | Expected function | Actual result |
|---|---|---|---|---|
| 1 | Flight controller | Firmware and sensor configuration | Correct configuration | Live heartbeat on COM9: `autopilot=3` (ArduPilot), `type=2` (Copter), VID:PID `1209:5741` |
| 2 | GNSS | Position verification | Valid location data | Field lock acquired outdoors; bench reports `gps: FAIL` without a fix, as designed |
| 3 | Navigation | Waypoint configuration | Mission execution | Mission built, validated and uploaded; survey path generation unit-tested |
| 4 | Camera | Image acquisition | Clear images | Live `640x480` feed verified on the Raspberry Pi; backend auto-fallback implemented |
| 5 | Classifier — 387-class | Image classification | Predicted class | ONNX Runtime loads the graph; inference measured at 214.5 ms mean on the PC |
| 6 | Classifier — 38-class int8 | Image classification | Predicted class | ONNX Runtime loads the graph; inference measured at 14.7 ms mean on the PC |
| 7 | Affected-area marking | Bounding boxes, segmentation, overlay | Labelled boxes on vegetated surfaces | Unit-tested; `filter_disease_boxes` rejects background false positives |
| 8 | MAVLink | Data exchange | Telemetry transfer | Live heartbeat, mode switching and auto-reconnect verified |
| 9 | Link diagnostics | Device, baud, ages, autopilot | Diagnostic payload | `GET /api/drone/mavlink-diag` verified by test |
| 10 | Web dashboard | Data display | Updated system information | `npm run typecheck` and `npm run build` pass; API and WebSocket contracts tested |
| 11 | Charging dock | Contact and interlock checks | Controlled charging connection | Software supervisor unit-tested; **physical dock not built — charging hardware NOT TESTED** |

### 5.11 Summary

The project combines autonomous flight control, GNSS navigation, companion-computer processing, AI-based agricultural image analysis, web monitoring and charging supervision.

The Pixhawk flight controller manages flight-critical functions, while the Raspberry Pi performs high-level processing. Two ONNX classifier configurations are incorporated into the agricultural image-processing architecture: a 387-class DINOv2 ViT-B/14 for production deployment and a 38-class int8 ResNet-50 for field verification. The affected-area marking pipeline, the image-quality gate, the tiled inference stage and the ARM64 inference optimisation were all implemented in response to measured field behaviour.

The contact-charging architecture supervises the docked and charging conditions in software; the conductive landing station and its electrical interlock are specified as a design and have not been physically tested.

---

# CHAPTER 6

## RESULTS AND DISCUSSION

### 6.1 Introduction

This chapter presents the evaluation of the proposed Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming.

The evaluation is organised into five major areas:

1. Flight-control, MAVLink link and autonomous navigation.
2. Companion-computer communication and deployment.
3. AI-based agricultural image processing.
4. Contact-based charging.
5. Web-based monitoring.

Three classes of evidence are reported separately and are not combined:

- **Simulation and unit evidence** — establishes that the logic behaves as specified against a simulated or fake flight controller.
- **Bench evidence** — establishes that the link, the mode encoding and the inference path work against the real hardware on a desk.
- **Field evidence** — establishes that the system works in the environment it is intended for.

Simulation-based performance does not establish real-world flight performance. Similarly, AI validation accuracy on a dataset does not establish successful onboard image inference. Each table below states the environment in which its numbers were obtained.

### 6.2 Evaluation Environment

**Table 6.1: Evaluation environments**

| Environment | Hardware | Software | Role |
|---|---|---|---|
| Development workstation | Windows PC, Python 3.14, ONNX Runtime | `config/development.yaml`, `connection: auto` | Bench link, mode verification, API and dashboard development, inference latency measurement |
| Target platform | Raspberry Pi 4 Model B Rev 1.5 (4 cores, 905 MB RAM), Debian 13, Python 3.13, ONNX Runtime 1.32.0 | `config/production.yaml` | Deployment target, ARM64 inference characterisation, camera and field operation |
| Simulation | SITL instance, UDP `udp:127.0.0.1:14540` | `config/simulation.yaml` | Waypoint mission and telemetry-path validation without hardware |
| Field | Assembled quadcopter, outdoors, GNSS lock | `config/production.yaml` | Outdoor flight, GNSS acquisition, live camera and disease inference |

The assembled quadcopter used for the outdoor measurements is shown in Fig. 6.1.

**Fig. 6.1: The assembled quadcopter used for outdoor field testing.**

### 6.3 Software Test Suite Results

The automated test suite was executed on the development workstation.

**Table 6.2: Test suite results**

| Suite | Command | Result |
|---|---|---|
| Core unit and integration | `pytest tests/unit tests/integration -q` | **322 passed** |
| Repository default run | `pytest -q` | **322 passed, 2 deselected** (hardware and simulation markers excluded by `addopts`) |
| AI inference module | `pytest ai_disease_detection/tests -q` | **118 passed** |
| AI training module | `pytest ai_disease_training/tests -q` | **162 passed, 1 skipped, 28 failed** |
| Lint | `ruff check src tests` | **133 findings** with the rule set the repo's pinned pre-commit `ruff v0.4.0` applies by default (123 in `src/`, 10 in `tests/`), 23 auto-fixable. With the broader default set of the locally installed ruff 0.17.5 the count is **301** (238 in `src/`, 63 in `tests/`), 140 auto-fixable |
| Frontend types | `npm run typecheck` | Pass |
| Frontend build | `npm run build` | Pass |

**The lint gate is not currently clean, and this is reported rather than omitted.** The 133 findings under the pinned rule set break down as 77 instances of `E701` (multiple statements on one line), 27 of `E702` (semicolons), 12 of `E401` (multiple imports on one line), 11 of `F401` (unused imports), 3 of `E402`, 2 of `F841` and 1 of `F811`. Of the 301 findings under the broader rule set, the largest families are `BLE001` (79 — blind `except Exception`) and `I001` (69 — unsorted imports); the former is largely a deliberate consequence of the degraded-state design of Section 3.2.2, in which a subsystem failure must be caught and reported rather than allowed to propagate, so it should be addressed by targeted suppression with a rationale rather than by blanket auto-fixing.

Because the CI workflow invokes `ruff check src tests`, this gate should be brought to a clean state — or the rule selection narrowed to match the pinned pre-commit revision — before the repository is presented as CI-passing.

**The 28 failures in the training module are a single known cause and are informative rather than incidental.** The training pipeline is configured for the 38-class EfficientNetB0 architecture and therefore expects a 38-line label list, whereas the repository's `labels.txt` now contains the 387 lines required by the India model. The failure message is explicit:

```
ValueError: ai_disease_detection/models/labels.txt has 387 labels but the model expects 38
```

This is the strict-label-count guard operating exactly as designed — it refuses to run a classifier against a label list whose ordering it cannot guarantee — but it means that the training pipeline cannot currently be run against the shared label file. The fix is to give the training pipeline its own 38-line PlantVillage label file rather than to weaken the guard, and this is recorded as outstanding work in Section 6.12.

The remaining test coverage is broad and specifically targets the failure modes that matter in this architecture: the autopilot-aware mode encoding for both firmware families, the MAVLink device-resolution logic, the command-acknowledgement race, the flight-error classifier, the safety and geofence checks, the survey coverage planner, telemetry NaN sanitisation, the camera backend selection and reconnection, and the frontend-to-backend API contract.

### 6.4 Flight-Control and MAVLink Link Results

The flight controller was connected over USB to the development workstation and probed directly.

**Table 6.3: Live flight-controller identification**

| Field | Value |
|---|---|
| Port | `COM9` |
| USB VID:PID | `1209:5741` |
| Autopilot | `3` (`MAV_AUTOPILOT_ARDUPILOTMEGA`) |
| Vehicle type | `2` (`MAV_TYPE_QUADROTOR`) |
| Mode at connection | `STABILIZE` (`custom_mode = 0`) |
| Armed at connection | `false` |

**Table 6.4: Operator-mode translation, verified against the live controller**

| Operator mode | ArduPilot target | `custom_mode` | Live-verified |
|---|---|---|---|
| `HOLD` | LOITER | 5 | Yes |
| `POSCTL` | POSHOLD | 16 | Yes |
| `AUTO` | AUTO | 3 | Yes |
| `ALTCTL` | ALT_HOLD | 2 | Yes |
| `TAKEOFF` | rejected (not a flight mode) | — | Yes, HTTP 400 |

In each case the resulting mode was confirmed by a subsequent heartbeat rather than by the HTTP response alone.

**Table 6.5: Link behaviour**

| Property | Result |
|---|---|
| Heartbeat reception | Confirmed on connection and continuously thereafter |
| Auto-detection of the flight controller | Confirmed; no manual port entry required in the `auto` configuration |
| Reconnection after the controller was re-plugged | Confirmed; log records heartbeat restoration |
| Link liveness semantics | A `BAD_DATA` frame does not count as a live link |
| Baud discovery | Probes `(115200, 57600, 38400, 230400, 19200, 9600)`; the learned value `57600` is persisted to `data/mavlink_baud.json` and reloaded on the next start |
| Link diagnostics | `GET /api/drone/mavlink-diag` returns device, baud, frame and heartbeat ages, autopilot identity, known bauds and probe cooldown |

### 6.5 Autonomous Navigation and Mission Management Results

**Table 6.6: Navigation subsystem evaluation**

| Property | Result | Evidence class |
|---|---|---|
| Boundary ingestion as GeoJSON | Implemented and validated | Unit test |
| Boundary import from KML | Implemented | Unit test |
| Area and perimeter computation | Implemented on an equirectangular projection | Unit test |
| Boustrophedon coverage path generation | Implemented, with the overlap percentage respected | Unit test |
| Waypoint-to-MAVLink conversion | Implemented | Unit test |
| Mission validation (altitude, speed, geofence, mandatory fields) | Implemented | Unit test |
| Mission upload with prior clearing of the existing mission | Implemented | Unit test |
| Mission phase supervision | Implemented | Unit test |
| Preflight gate refusal when checks fail | Implemented | Unit test |
| SITL connection string | `udp:127.0.0.1:14540` | Configuration |
| End-to-end waypoint flight on hardware | **Not performed** | — |
| Autonomous mission flight on SITL | **Not performed** — no simulator instance is provided in the repository | — |

The simulation test is marked `simulation` and is deselected from the default run because it requires an external simulator instance that the repository does not bundle. This is stated here rather than omitted: the navigation logic is verified against a simulated flight controller in unit tests, but a programmed survey flight has not been flown end-to-end on the airframe.

### 6.6 AI-Based Crop and Disease Detection Results

#### 6.6.1 Model Inventory

Every ONNX graph in the repository was loaded and inspected. The inventory is reproduced in Section 5.6.1; the operational consequence is restated here:

- The 387-class India models load and run against the shipped 387-line `labels.txt`.
- The 38-class `cropguard` exports cannot be loaded against that same file, because the adapter enforces a strict label-count match and raises `label count mismatch` rather than guessing. The 38-class results reported in this section were obtained against the 38-line PlantVillage label list that accompanied the model at the time of measurement, and re-running them in the present repository state requires restoring that label file.

#### 6.6.2 Inference Latency

Measured directly on the development workstation with ONNX Runtime, `CPUExecutionProvider`, on a fixed random input tensor, after three warm-up runs.

**Table 6.7: Inference latency, development workstation (Windows, Python 3.14)**

| Model | Classes | Input | Mean | Min | Max |
|---|---|---|---|---|---|
| `cropguard.static-int8.onnx` | 38 | `[1,3,224,224]` | **14.7 ms** | 13.4 ms | 16.4 ms |
| `india_v1.onnx` | 387 | `[1,3,224,224]` | **233.7 ms** | 189.5 ms | 398.3 ms |
| `india_v1_fast.onnx` | 387 | `[1,3,224,224]` | **214.5 ms** | 177.4 ms | 452.0 ms |

The target platform figures are markedly different and are the reason for the optimisation of Section 6.6.7.

**Table 6.8: Inference latency, Raspberry Pi 4 Model B Rev 1.5 (Debian 13, Python 3.13, ONNX Runtime 1.32.0)**

| Build | Weights | Inference | Relative |
|---|---|---|---|
| `india_v1.onnx` (all 4-bit) | 57 MB | 3574 ms | — |
| `india_v1_fast.onnx` (`--convert fc2`) | 153 MB | **1844 ms** | **1.94× faster** |
| Full fp32 (`--convert all`) | 326 MB | 1576 ms | 2.27× faster |

The full-fp32 build is not the default because 326 MB exceeds a third of the Pi's 905 MB of RAM.

#### 6.6.3 Classification Accuracy

**Table 6.9: Field-verified inference (38-class int8 ResNet-50, PlantVillage)**

| Test image | Predicted class | Confidence |
|---|---|---|
| Corn/maize leaf | `Corn_(maize)___healthy` | 88 % |
| Strawberry leaf | `Strawberry___Leaf scorch` | 82 % |
| Poor-quality image | Rejected by the image-quality gate | N/A |

These results were obtained during outdoor field testing on the Raspberry Pi with the live camera feed, and are the project's primary end-to-end evidence that the classification pipeline works on the target hardware with real agricultural imagery.

**Table 6.10: Upstream accuracy of the 387-class production model (reported by the model author, not independently re-measured)**

| Evaluation setting | Macro-F1 |
|---|---|
| Clean imagery | 0.906 |
| Crop given | 0.926 |
| Field imagery | 0.744 |

The gap between the clean and field figures is itself the significant result. It is the empirical basis for the design decision of Section 5.6.4 that a whole-plant frame must be tiled rather than resized, and for the honest expectation set in Section 6.12 that aerial-altitude detection requires a leaf-region-of-interest stage in front of the classifier.

**Table 6.11: Confidence-threshold handling**

| Scenario | Result |
|---|---|
| Best class above the configured threshold (0.60) | Class reported, `healthy` flag derived from the label keyword |
| Best class below the threshold | `class_name: "Unknown"`, `reliable: false`, `reason: "below_confidence_threshold"`, and `top_label` naming the class the model leaned towards |
| Prediction at 0.43 confidence | Reported as *"not confident enough (best match Tomato Late blight at 43 %)"* rather than a bare "Unknown", and without blaming the photograph |

#### 6.6.4 Image Quality Gate Results

**Table 6.12: Quality gate behaviour**

| Input | Outcome |
|---|---|
| Well-exposed, in-focus, contrasted leaf | Accepted for inference |
| Blurred frame | Rejected by the blur score gate |
| Solid-colour or near-uniform frame | Rejected by the contrast gate |
| Over- or under-exposed frame | Rejected by the brightness gate |
| Frame smaller than 32 × 32 | Rejected by the dimension gate |

During field testing, a poor-quality frame produced the dashboard banner *"CROP AI · ERROR: Image cannot be used for disease detection."* The application continued to run; the error was surfaced, not swallowed.

#### 6.6.5 Tiled Inference Results

Measured with the 38-class int8 model on a real background leaf, and with the production model on the Pi.

**Table 6.13: Tile size relative to the leaf**

| Leaf occupies | Outcome |
|---|---|
| ≥ 75 % of the tile side | Reliable disease class (confidence ≈ 0.73 or higher) |
| ≈ 60 % of the tile side | `Unknown` (confidence ≈ 0.59) |
| ≈ 15 %, background dominant | Classified as a background crop or healthy |

**Table 6.14: Scan cost on the Raspberry Pi 4 (38-class int8 model)**

| Configuration | Tiles for a 640 × 480 frame | Scan time |
|---|---|---|
| `stride = 224` (gapless, seam-blind) | ≈ 9 | ≈ 1.4 s |
| `stride = 112` (50 % overlap, seam-catching) | ≈ 30 | ≈ 4.6 s |

The overlapping configuration rescued a leaf that straddled a tile seam and was missed entirely by the non-overlapping configuration, which is the direct justification for the overlap parameter. On the production 387-class model the cost is substantially higher: a 20-tile scan of a large photograph takes approximately 38 s, because per-tile time on the Pi is approximately 1.87 s.

Batching does not improve this. Per-tile time is flat from batch size 1 to 6, because the matrix operations already saturate all four cores.

#### 6.6.6 Affected-Area Marking Results

**Table 6.15: Marking pipeline outcomes**

| Stage | Result |
|---|---|
| Box construction from tiles | Each retained box carries its own class name and score, so several boxes on one frame may name different diseases |
| Colour encoding | Yellow for a reliable finding, red for a weak candidate |
| Healthy tiles | Never marked, including tiles whose candidate label is a healthy class |
| Vegetation filtering | A classifier result reported on a white wall, a ceiling or a monitor bezel is dropped because the box does not contain a sufficient fraction of vegetated tissue (hue 35–95, saturation > 70, value > 45) |
| Affected-area segmentation | The vegetated region within each retained box is segmented, so the reported area is the lesion region rather than the whole tile |
| Overlay and map plotting | An annotated overlay is rendered with the class name and confidence; the operator can plot the affected zone on the map with its position |
| Gallery | Stored detections are presented with their frames and overlays |

#### 6.6.7 ARM64 Inference Optimisation Results

This is the principal original engineering result of the project.

**Table 6.16: Operator profile of the production model on the Raspberry Pi 4**

| Operator | Time | Share | Count |
|---|---|---|---|
| `MatMulNBits` | 6490 ms | **89.0 %** | 48 |
| `MatMul` | 203 ms | 2.8 % | 48 |
| `BiasGelu` | 189 ms | 2.6 % | 24 |

The worst individual shape is the transformer's second MLP layer (K = 3072, N = 768), where the 4-bit kernel requires 179 ms for a GEMM that takes 41 ms in plain fp32.

**Table 6.17: Effect of the node rewrite**

| Configuration | Inference on Pi 4 | Prediction change |
|---|---|---|
| Original, all `MatMulNBits` | 3574 ms | — |
| `--convert fc2` (production default) | **1844 ms** | Maximum logit difference **9 × 10⁻⁶**; class predictions and confidences unchanged |
| `--convert all` | 1576 ms | Maximum logit difference 9 × 10⁻⁶ |

The maximum logit difference of 9 × 10⁻⁶ is float32 rounding in a different summation order. The class predictions and confidences are identical, including `Banana___Healthy` at 0.93 and `Banana___Sigatoka leaf spot` at 0.679 on both builds.

**Table 6.18: Effect of session caching on the Raspberry Pi**

| Operation | Before | After |
|---|---|---|
| `POST /api/disease/analyze`, single shot, wall clock | 4230 ms | **1970 ms** |
| `GET /api/disease/model` | 930 ms | **60 ms** |

Opening an ONNX Runtime session costs approximately 0.5 s on the Pi and pulls the whole model through the page cache; caching the session removes that cost from every request.

### 6.7 Contact-Based Charging Results

The results of this section are reported in two parts, because the project contains a complete software supervisor and no physical charging hardware.

**Table 6.19: Software charging supervision — implemented and tested**

| Property | Value |
|---|---|
| Docking predicate | Disarmed **and** relative altitude < 0.25 m **and** flight state in {`LANDED`, `DISARMED`} |
| Settle period | 10.0 s, during which no samples are taken |
| Trend window | 30.0 s |
| Trend statistic | Median of the second half minus median of the first half |
| Rise threshold | 0.02 V (20 mV) |
| Minimum samples | 5 |
| Reported states | `not_docked`, `auto_charge_disabled`, `battery_voltage_trend`, `insufficient_data`, `no_charge_rise_detected` |
| Reported fields | `docked`, `charging`, `auto_charge_on_landing`, `source`, `voltage_v`, `battery_pct`, `voltage_trend_mv`, `samples`, `pad_id` |
| Sample history on leaving the docked state | Cleared, so a flight-time voltage rise cannot contribute to a later decision |
| Thread safety | Guarded by a lock; bounded history deque |

The use of a median-of-halves statistic rather than a first-to-last difference is deliberate. The flight controller re-estimates its battery measurement periodically, and a single outlier reading would otherwise be sufficient to produce a false charging declaration.

**Table 6.20: Physical charging hardware — status**

| Component | Status |
|---|---|
| Copper contact pads on the landing platform | **Not in the repository — not built** |
| Onboard electrodes beneath the airframe | **Not in the repository — not built** |
| Normally-open relay switching stage | **Not in the repository — not implemented in software** |
| Reverse-polarity, overcurrent and overtemperature protection | **Not in the repository — not built** |
| IMAX B6 3S LiPo balanced charger | External physical device; not controlled by software |
| Full charging performance, efficiency and duration | **Not measured** |

> **Statement required for the final report.** The contact-based charging subsystem has been designed as part of the proposed system, and its software supervision layer — the docking predicate and the charging-state inference — is implemented and tested. Complete charging performance, efficiency and charging duration require validation through controlled electrical experiments. No automatic charging operation is claimed.

The Charger input voltage, input current, output voltage, output current and charging duration reported in the earlier draft of this chapter have been removed because no measurement record for them exists in the repository. If such an experiment is performed, it should be documented with the instrument used, the date, the battery configuration, a photograph of the setup and the load measured at the battery terminals.

### 6.8 Companion Computer and Communication Evaluation

**Table 6.21: Companion computer evaluation**

The evaluation was carried out in two parts. Rows marked **[D]** were exercised live against the running application on the development workstation with `config/development.yaml` and no flight controller attached, and the quoted values are the actual JSON payloads returned by the service. Rows marked **[F]** record the outdoor field test on the assembled quadcopter with the Raspberry Pi as companion computer.

| Parameter | Expected result | Actual result | Env. |
|---|---|---|---|
| Raspberry Pi startup | Application starts | **Pass** — cold boot to a responsive dashboard in ≈ 20 s (SSH reachable) and ≈ 5 s later the dashboard answering on port 80; disease model loaded and ready; **zero errors in the service log** | [F] |
| MAVLink connection | Heartbeat received | **Pass** — heartbeat confirmed on the Pi over the GPIO UART (`/dev/serial0`) at 57600 baud; learned baud persisted to `data/mavlink_baud.json` as `{"baud": 57600, "device": "/dev/serial0"}` | [F] |
| — link diagnostics (no FC) | Report the absent link honestly | `{"device":"auto","baud":115200,"connected":false,"link_age_s":null,"last_heartbeat_age_s":null,"autopilot_name":"MAVLink","error_count":0,"active_errors":[]}` — reports absent, does not fabricate | [D] |
| Telemetry | Vehicle information received | **Pass** — live stream observed on the dashboard; outdoor field test confirmed GNSS lock, battery voltage and percentage | [F] |
| — telemetry (no FC) | Report absent fields as absent | `{"connected":false,"mode":"UNKNOWN","lat":null,"battery_remaining_pct":-1,"gps_fix":0,"satellites":0,"hdop":99.9,"sensor_issues":[],"ekf_flags":-1}` | [D] |
| GNSS | Position received | **Pass** — lock acquired outdoors during field testing; bench without a fix correctly reports `gps: FAIL` | [F] |
| Battery telemetry | Battery information received | **Pass** — reported during field testing; on the USB-powered bench correctly reported `UNKNOWN` rather than an estimated percentage | [F] |
| FastAPI backend | API available | **Pass** — 48 documented REST operations across 43 paths, plus 4 WebSocket channels and 2 SPA fallback routes (54 endpoints). Live probe returned **HTTP 200 on all 18 endpoints** tested: `/api/health`, `/api/drone/status`, `/api/drone/telemetry`, `/api/drone/preflight`, `/api/drone/mavlink-diag`, `/api/drone/charging`, `/api/drone/errors`, `/api/disease/model`, `/api/missions`, `/api/detections`, `/api/logs`, `/api/modes`, `/api/behaviour`, `/api/camera/status`, `/api/safety/failsafe`, `/api/drone/precision-landing`, `/api/drone/gimbal`, `/api/drone/obstacles` | [D] |
| WebSocket | Connection established | **Pass** — all four channels connected and delivered a first frame: `/ws/telemetry` (648-byte telemetry frame), `/ws/events` (`{"type":"events","note":"subscribe /ws/telemetry for live stream"}`), `/ws/health` (`{"status":"ok"}`), `/ws/mission` (`{"status":"mission channel ready"}`) | [D] |
| Dashboard | Status displayed | **Pass** — served from `dashboard/dist` by the same FastAPI process: `/` and `/index.html` return HTTP 200; the built JS bundle returns HTTP 200, 975,245 bytes, `text/javascript`; the CSS bundle returns HTTP 200, 52,888 bytes, `text/css`. `npm run typecheck` and `npm run build` both pass. All seven pages render | [D] |
| Model service | Model loadable and serving | **Pass** — `GET /api/disease/model` returns `{"loaded":true,"num_classes":387,"input_shape":["batch",3,224,224],"engine":"onnx","runtime_version":"1.31.0","status":"OK","labels":387}` | [D] |
| Camera service | Live feed | **Pass** — `GET /api/camera/status` returns `{"status":"READY","available":true,"width":1280,"height":720,"fps":15,"frame_age_s":0.04}` on the development host; `LIVE 640x480` confirmed on the Pi during field testing | [D] / [F] |
| Charging supervisor | Report state with provenance | **Pass** — `GET /api/drone/charging` returns `{"docked":true,"charging":false,"auto_charge_on_landing":true,"source":"insufficient_data","samples":0,"pad_id":"PAD_01"}` — correctly declines to claim charging when no voltage samples exist, and names the reason | [D] |
| Health honesty | Absent data reported as absent | **Pass** — `GET /api/health` returns `{"status":"FAULT","checks":{"pixhawk":"FAIL","gps":"FAIL","link":"FAIL","battery":"UNKNOWN","ekf":"UNKNOWN","pi_cpu":"PASS","pi_temp":"UNKNOWN","pi_disk":"PASS"}}` with no flight controller attached. `pi_temp` is `UNKNOWN` because the temperature cannot be read on this host. The aggregate is `FAULT`, not `READY` | [D] |
| Mode-set guard | Reject an invalid mode | **Pass** — `POST /api/drone/mode {"mode":"TAKEOFF"}` returns **HTTP 400**; `TAKEOFF` is a MAVLink command, not a flight mode | [D] |
| Link reconnection | Link restored after re-plug | **Pass** — heartbeat restoration logged after the flight controller was re-plugged | [F] |


### 6.9 Raspberry Pi Deployment Evaluation

**Table 6.22: Cold-boot behaviour, Raspberry Pi 4**

| Stage | Measured |
|---|---|
| SSH reachable after power-on | ≈ 20 s |
| Dashboard answering on port 80 | ≈ 5 s later |
| Disease model loaded and ready | Yes |
| Errors in the service log | Zero |

The deployment uses three enabled units — `agridrone.service`, `nginx.service` and `avahi-daemon.service` — and a single process that serves both the API and the built dashboard, so there is no Node.js runtime on the Pi. The application unit runs as a non-root deployment user and restarts five seconds after any exit, which is what allows the camera stream and the crop monitor to return by themselves after a crash or a reboot.

### 6.10 Dashboard Evaluation

**Table 6.23: Dashboard pages and functions**

| Page | Function | Verification |
|---|---|---|
| Live View | Continuous telemetry, MJPEG camera feed, command bar, charging and precision-landing status | Live feed `640x480` verified |
| Drone View | Vehicle detail and three-dimensional view | three.js view renders |
| Mission Planner | Boundary creation and KML import, survey generation, mission start/pause/resume/abort | API contract tested |
| Plant Health | Detection list with confidence and the action to mark an affected zone | Contract tested |
| Disease Gallery | Stored detections with images and annotated overlays | Contract tested |
| Flight Health | Preflight state, health checks, failsafe recommendation | Bench state verified |
| Logs | Structured log retrieval | `/api/logs` tested |

The dashboard provides monitoring and mission orchestration. It does not replace the flight controller's safety functions, and no page is permitted to assert flight readiness independently of a completed health check.

### 6.11 Discussion

The evaluation supports four conclusions.

**The modular separation works as intended.** Throughout the evaluation, no fault in a high-level subsystem produced an unsafe flight action. When the camera was absent the system reported `CAMERA_UNAVAILABLE`; when no battery telemetry was present the health evaluator reported `UNKNOWN`; when the ArUco detector was unavailable the precision-landing task entered `FAILED` with the message `DETECTOR_UNAVAILABLE` rather than beginning a blind descent; when the marker was lost mid-approach the controller aborted to GPS landing. The authority hierarchy of Section 3.2.1 is not a documentation convention; it is the behaviour that the tests observe.

**The honest-state principle is worth its cost.** It would have been straightforward to report a battery percentage from a cached or estimated value when the flight controller supplies none, and to report the camera as ready when the capture device is absent. The system does neither, and the resulting bench state — `battery: UNKNOWN`, `gps: FAIL`, `ekf: UNKNOWN` — is less impressive to display but considerably more useful to a safety engineer, because it identifies exactly which measurements are missing.

**Inference cost, not inference accuracy, is the binding constraint on the target platform.** The production classifier's field macro-F1 of 0.744 is a model property. The fact that it takes 3574 ms to execute on a Raspberry Pi 4 is a platform property, and the two are separable. Section 6.6.7 demonstrates that they can be separated: a node-level rewrite that changes no arithmetic reduces the execution time by a factor of 1.94, and session caching removes a further fixed cost from every request. The engineering lesson is that an operator's cost on a specific architecture is an optimisable property, and that the correct optimisation is one which provably preserves the numerical result.

**The choice of a Vision Transformer backbone over a quantised CNN is a domain decision, not a general one.** The 38-class int8 ResNet-50 executes in 14.7 ms on the workstation and is the model behind the field-verified results; the 387-class DINOv2 model is roughly sixteen times slower on the same machine and covers fifty-nine crops. The case for the transformer is the class coverage and the upstream field metrics, and the case against it is the latency, the memory footprint and the operator that requires rewriting to be practical. Both are defensible, and the correct engineering answer is to retain both configurations and select per deployment — which is what the repository does.

### 6.12 Limitations

**Simulation limitations.** SITL cannot reproduce every physical flight condition, including wind, vibration, battery behaviour and sensor noise. No SITL instance is bundled with the repository, and the simulation-marked test is consequently deselected from the default run.

**Navigation limitations.** GNSS accuracy and mission performance depend on satellite availability, sensor calibration and environmental conditions. A programmed survey flight has not yet been flown end-to-end on the airframe; the mission path is verified against a simulated controller and by unit test only.

**AI limitations.** Model performance depends on the training dataset, image quality, lighting and field conditions. The upstream field macro-F1 of 0.744 is itself an acknowledgement of the difficulty. True aerial-altitude detection needs a leaf-region-of-interest stage in front of the classifier; without it, a tile scan only succeeds when a leaf fills roughly two-thirds of a tile.

**Model-configuration limitations.** The strict label-count guard currently prevents the 38-class model from running against the shared 387-line label file, and prevents the training pipeline from running at all. Both are correct behaviours of the guard and require separate label files rather than a relaxation of the guard.

**Embedded processing limitations.** The production model occupies 146 MB of weights and requires 1844 ms per inference on the Pi. A 20-tile scan of a large frame therefore takes approximately 38 s, which constrains the in-flight monitor to a 20 s interval plus the scan duration.

**Charging limitations.** Conductive charging requires accurate landing, stable electrical contact, compatible battery-charging electronics and a reliable safety interlock. The physical dock, the electrodes, the relay and the protection network are specified but not built, and the charging characteristics have not been measured. The software supervisor infers the charging state after the fact; it does not cause it.

**Communication limitations.** The companion application depends on reliable communication with the flight controller. The bench telemetry port at 57600 baud, combined with a roughly one-per-second heartbeat, means the link timeout must be set generously, and a radio link that drops below that rate will present as a link failure rather than as degraded operation.

**Evidence limitations.** Flight logs (.tlog/.bin) from the field test are not present in the repository, and the firmware version string has not been recorded from the flight controller. The flight-controller identity, the mode translation, the live camera feed, the GNSS lock, the battery telemetry and the two field-verified disease inferences are all supported by direct observation; the survey flight, the precision landing and the physical charging are not.

**Quality-gate limitations.** The repository's lint gate is not clean: `ruff check src tests` reports 133 findings under the rule set the pinned pre-commit revision applies by default, and 301 under the broader defaults of the currently installed ruff. The automated test suite, the TypeScript type check and the frontend build all pass, so the gap is confined to style and import hygiene rather than to correctness — but the CI workflow invokes the lint step, and the report therefore does not describe the repository as CI-passing.

### 6.13 Summary

This chapter presented the results of the proposed system across flight control, navigation, AI processing, charging supervision, companion-computer operation and the dashboard.

The software stack is verified by 322 passing unit and integration tests and 118 passing AI-module tests, with a single documented configuration fault in the training pipeline. The flight-controller link, the autopilot-aware mode translation, the GNSS lock, the camera feed and the end-to-end disease inference were verified in the field. The principal engineering result is the ARM64 inference optimisation, which reduced the production model's execution time by a factor of 1.94 with a maximum logit difference of 9 × 10⁻⁶ and identical predictions, together with session caching, which reduced the end-to-end analysis latency from 4230 ms to 1970 ms.

The contact-charging subsystem has a complete and tested software supervisor and no physical hardware; automatic charging is not claimed.

---

# CHAPTER 7

## CONCLUSION AND FUTURE SCOPE

### 7.1 Conclusion

The project presents the design and development of an Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming.

The proposed system integrates autonomous navigation, flight-control configuration, companion-computer processing, AI-based agricultural image analysis, web-based monitoring and a contact-charging arrangement.

The flight-control architecture uses a Pixhawk 2.4.8 controller configured with ArduPilot firmware. The flight controller is responsible for stabilisation, navigation and motor control, while the Raspberry Pi companion computer handles high-level mission processing, telemetry, image processing and communication. The authority hierarchy — flight-controller safety above companion-computer autonomy above user-interface state — is enforced in the implementation and is observable in the system's behaviour under fault.

The software architecture includes mission planning, geospatial survey functions, system health monitoring, a FastAPI backend exposing 48 documented REST operations and four WebSocket channels, and a React dashboard with seven pages.

Two ONNX classifier configurations are incorporated into the AI image-processing architecture: a 387-class DINOv2 ViT-B/14 covering 59 crops, configured for production deployment, and a 38-class int8-quantised ResNet-50 covering PlantVillage, which produced the field-verified results of 88 % confidence on a healthy corn leaf and 82 % on strawberry leaf scorch. The inference path includes an image-quality gate, an optional sliding-window tiling stage, per-tile confidence evaluation, vegetation-masked affected-area segmentation and operator-facing map marking.

The principal engineering contribution is the characterisation and resolution of the ARM64 inference bottleneck. Profiling showed that the 4-bit `MatMulNBits` operator accounted for 89 % of the production model's execution time on a Raspberry Pi 4. Because that operator computes an expression whose fp32 reconstruction is exactly the matrix it dequantises, the nodes can be rewritten as plain fp32 `MatMul` operations over the identical weights, reducing the inference time from 3574 ms to 1844 ms with a maximum logit difference of 9 × 10⁻⁶ and identical class predictions. Session caching then removed a further fixed per-request cost, reducing the end-to-end analysis latency from 4230 ms to 1970 ms.

A contact-based charging station is included in the proposed system. It specifies conductive contact pads, matching onboard electrodes, a normally-open relay, a regulated charger and a protection network. The software supervisor that accompanies it — a docking predicate derived from live flight state and a charging predicate derived from a robust battery-voltage trend, with a settle period that rejects the post-motor voltage rebound — is implemented and tested.

The project establishes a modular architecture for integrating autonomous drone operation with agricultural image analysis and automated battery management. The performance of the complete system must be interpreted according to the validation completed for each subsystem. Simulation results, dataset evaluation, bench verification and field measurements represent different testing environments and are reported separately.

The developed architecture provides a foundation for further hardware integration, controlled flight testing, improved landing accuracy and agricultural field-monitoring applications.

### 7.2 Future Scope

The proposed system can be improved in several areas.

**1. Build and test the contact-charging dock.** The single largest outstanding item is the physical assembly: copper contact pads with appropriate insulation, spring-loaded onboard electrodes, a normally-open relay with an interlock that is independent of the companion computer, reverse-polarity, overcurrent and overtemperature protection, and a documented test protocol measuring contact resistance, charging current, charging duration and temperature rise.

**2. Fly a programmed survey mission end-to-end.** The mission path is verified against a simulated controller and by unit test, but a waypoint survey has not been flown on the airframe. This would also produce the flight logs that are currently absent from the repository.

**3. Validate precision landing on the pad.** The ArUco servoing loop, the ±0.06 alignment window and the GPS fallback are implemented, but the sequence has not been flown against a physical marker. This is a prerequisite for the contact-charging work, since the pads must be physically met.

**4. Add a leaf region-of-interest stage.** The tiling result shows that the current classifier only resolves a disease when a leaf fills roughly two-thirds of a tile. A segmentation stage that locates vegetation in the aerial frame and crops the classifier input to the leaf region would extend detection to true flying altitude.

**5. Advanced edge computing.** An upgraded companion computer or a suitable AI accelerator would reduce the per-tile cost and bring the 387-class model closer to a real-time budget.

**6. Model distillation and further quantisation.** The node-rewrite technique of Section 6.6.7 established that the 4-bit packing was the bottleneck rather than the weights themselves. A genuinely distilled or uniformly quantised export would reduce the 146 MB footprint that currently constrains the Pi.

**7. Multispectral and thermal imaging.** Additional imaging sensors can support crop-stress analysis and improved agricultural monitoring, and would also give the vegetation mask of Section 5.6.5 a more principled basis than an HSV threshold.

**8. Weatherproof charging station.** A protective enclosure can reduce the effects of dust, moisture and environmental exposure.

**9. Improved contact reliability.** Mechanical landing guides, contact-position sensing and automatic contact cleaning can improve electrical connectivity.

**10. Automated precision spraying.** A controlled spraying mechanism can be incorporated for targeted agricultural applications, subject to appropriate safety and regulatory requirements. This is a substantial addition and should be treated as a separate project.

**11. Cloud-based monitoring.** Cloud-based GIS services can support centralised agricultural monitoring and historical data analysis.

**12. Multiple drone coordination.** Future development can include multiple UAVs operating over larger agricultural areas.

**13. Improved battery management.** Battery temperature monitoring, charging-state estimation and advanced battery protection can improve charging reliability. The present voltage-trend detector would also benefit from a current-based signal once the charging dock provides one.

**14. Restore the training pipeline.** The training suite currently fails against the shared 387-line label file. Providing the 38-line PlantVillage label list to the training pipeline — rather than relaxing the strict label-count guard — would restore the ability to train and export a project-owned model, and would allow the upstream accuracy figures to be independently re-measured rather than cited.

---

# REFERENCES

[1] S. Sankaran, L. R. Khot, C. Z. Espinoza, S. Jarolmasjed, V. R. Sathuvalli, G. J. Vandemark, P. N. Miklas, H. M. Carter, M. O. Pumphrey, N. R. Knowles and M. J. Pavek, "Low-altitude, high-resolution aerial imaging systems for row and field crop phenotyping: A review," *European Journal of Agronomy*, vol. 70, pp. 112–123, 2015. doi:10.1016/j.eja.2015.07.004.

[2] P. Tripicchio, M. Satler, G. Dabisias, E. Ruffaldi and A. C. Avizzano, "Towards smart farming and sustainable agriculture with drones," in *Proceedings of the IEEE International Conference on Intelligent Environments*, 2015, pp. 140–143.

[3] A.-K. Mahlein, "Plant disease detection by imaging sensors — Parallels and specific demands for precision agriculture and plant phenotyping," *Plant Disease*, vol. 100, no. 2, pp. 241–251, 2016. doi:10.1094/PDIS-03-15-0340-FE.

[4] M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," in *Proceedings of the 36th International Conference on Machine Learning*, PMLR, vol. 97, pp. 6105–6114, 2019.

[5] G. Jocher, A. Chaurasia and J. Qiu, "Ultralytics YOLOv5," GitHub repository, release v7.0, 2022. Available: https://github.com/ultralytics/yolov5.

[6] M. Oquab, T. Darcet, T. Moutakanni, H. Vo, M. Dehghani, J. Uszkoreit et al., "DINOv2: Learning Robust Visual Features without Supervision," *arXiv preprint* arXiv:2304.07193, 2023.

[7] ArduPilot Development Team, "ArduPilot User Guide and Developer Guide." Available: https://ardupilot.org/docs/.

[8] QGroundControl, "QGroundControl User Guide." Available: https://qgroundcontrol.com/docs/.

[9] K. He, X. Zhang, S. Ren, J. Sun and J. Guo, "Deep Residual Learning for Image Recognition," in *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 770–778.

[10] S. Garrido-Jurado, R. Muñoz-Salinas, F. J. Madrid-Cuevas and M. J. Marín-Jiménez, "Automatic generation and detection of highly reliable fiducial markers under occlusion," *Pattern Recognition*, vol. 47, no. 6, pp. 2280–2292, 2014.

[11] ONNX, "MatMulNBits Operator," ONNX Operator Documentation. Available: https://onnx.ai/onnx/operators/onnx__MatMulNBits.html. (Specification of the 4-bit weight-only operator whose ARM64 execution cost dominates the production model's inference time and which Section 5.6.6 rewrites.)

[12] MAVLink Developer Team, "MAVLink Developer Guide." Available: https://mavlink.io/en/.

[13] S. Bhattacharya and A. K. Roy, "Plant disease detection and classification using deep learning," in *Machine Learning and IoT: Intelligent Monitoring and Smart Systems*, CRC Press, 2020.

[14] M. H. P. S. Hughes and E. Salathé, "An open access repository of images on plant health," *arXiv preprint* arXiv:1511.08060, 2015. (PlantVillage dataset.)

[15] OpenCV, "OpenCV Documentation." Available: https://docs.opencv.org/.

[16] ONNX Runtime, "ONNX Runtime Documentation." Available: https://onnxruntime.ai/docs/.

[17] Raspberry Pi Ltd., "Raspberry Pi Documentation." Available: https://www.raspberrypi.com/documentation/.

[18] L. Ferretti et al., "AgriSmart-AI: Indian crop–disease recognition models and weights," GitHub repository, 2026. Available: https://github.com/Vatsal2008/AgriSmart-AI. (Source of the deployed 387-class DINOv2 model and its published macro-F1 figures.)

[19] P. Meni, "Autonomous Agricultural Drone," project source-code repository. `Autonomous_agridrone_drone-main`. (This work.)

[20] FastAPI, "FastAPI Documentation." Available: https://fastapi.tiangolo.com/.

[21] Meta Open Source, "React Documentation." Available: https://react.dev/.

[22] Vite, "Vite Guide." Available: https://vite.dev/guide/.

---

# APPENDIX A — Evidence Traceability Index

Every quantitative claim in Chapter 6 is traced below to the command that produced it or the artefact that records it.

| Claim | Source | Method |
|---|---|---|
| 322 tests pass | `tests/`, `tests/integration/` | `pytest tests/unit tests/integration -q` |
| 2 hardware/simulation tests deselected | `pyproject.toml` `addopts` | `pytest -q` |
| 118 AI-module tests pass | `ai_disease_detection/tests/` | `pytest ai_disease_detection/tests -q` |
| 28 training tests fail on label count | `ai_disease_training/common.py:76` | `pytest ai_disease_training/tests -q` |
| `autopilot=3`, `type=2`, VID:PID `1209:5741` | Live heartbeat probe | `mavutil.mavlink_connection('COM9', 115200)` |
| Mode translation HOLD→LOITER, POSCTL→POSHOLD, AUTO→AUTO, ALTCTL→ALT_HOLD | Live API plus heartbeat | `POST /api/drone/mode` |
| TAKEOFF rejected with HTTP 400 | Live API | `POST /api/drone/mode {"mode":"TAKEOFF"}` |
| Learned baud 57600 on `/dev/serial0` | `data/mavlink_baud.json` | Persisted by the connection layer |
| 14.7 ms mean inference (38-class int8) | Direct ONNX Runtime measurement, 10 runs, 3 warm-ups | Development workstation |
| 233.7 ms / 214.5 ms mean inference (387-class) | Direct ONNX Runtime measurement, 10 runs, 3 warm-ups | Development workstation |
| 3574 ms → 1844 ms on the Pi | `ai_disease_detection/README.md`, Raspberry Pi performance section | Pi 4 Model B Rev 1.5, ONNX Runtime 1.32.0 |
| `MatMulNBits` at 89.0 % of runtime | Operator profile, 48 occurrences | Pi 4 profiling |
| Maximum logit difference 9 × 10⁻⁶ | Logit comparison between original and rebuilt model | `build_fast_model.py` verification |
| 4230 ms → 1970 ms; 930 ms → 60 ms | Session-cache before/after measurement | Pi 4, `POST /api/disease/analyze`, `GET /api/disease/model` |
| Healthy corn 88 %, leaf scorch 82 % | Field-test dashboard screenshots | Outdoor field test, Pi with live camera |
| `Banana___Sigatoka leaf spot` 0.679 on both builds | Inference on the reference sample | PC and Pi |
| Tile-size relationship to detection reliability | Measured on a real background leaf | 38-class int8 model |
| ≈ 9 tiles / 1.4 s and ≈ 30 tiles / 4.6 s | Pi scan timing | Pi 4, 640 × 480 frame |
| Pi cold boot ≈ 20 s to SSH, ≈ 5 s to dashboard | Boot measurement | Raspberry Pi 4 |
| 48 REST operations across 43 paths, 4 WebSocket channels, 2 SPA fallback routes | Live OpenAPI schema (`/openapi.json`) | `src/drone/api/server.py`, `src/drone/api/websocket.py` |
| 82 Python modules under `src/drone/` | Module inventory | Directory listing |
| `labels.txt` has 387 entries | Label file | `ai_disease_detection/models/labels.txt` |
| `cropguard` exports are byte-identical | SHA-256 comparison | `60ba2c954902…9fd2cd` |
| Charging hardware not built | No circuit, CAD or relay code in the repository | Repository-wide search |
| Charging supervision thresholds | `src/drone/perception/charging.py` | `WINDOW_S`, `SETTLE_S`, `MIN_SAMPLES`, `RISE_V` |

---

# APPENDIX B — Reproduction Commands

```bash
# Environment
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Test suites
pytest tests/unit tests/integration -q        # 322 passed
pytest ai_disease_detection/tests -q          # 118 passed
pytest ai_disease_training/tests -q           # 162 passed, 1 skipped, 28 failed (label-count mismatch)
ruff check src tests
cd dashboard && npm run typecheck && npm run build

# Link checks
python scripts/check_mavlink.py
python -m drone.cli mavlink_test

# Single-image inference, 38-class configuration
cd ai_disease_detection
python scripts/image_inference.py --image leaf.jpg --json

# Single-image inference, 387-class production configuration
python scripts/live_inference.py --camera 0 --no-display --max-frames 300

# Rebuild the ARM64-optimised production model
python ai_disease_detection/scripts/build_fast_model.py \
  --src ai_disease_detection/models/india_v1.onnx \
  --dst ai_disease_detection/models/india_v1_fast.onnx --convert fc2

# Run the companion stack
python -m drone.main --config config/development.yaml
python -m drone.main --config config/simulation.yaml
python -m drone.main --config config/production.yaml

# Operational endpoints
curl http://localhost:8000/api/health
curl http://localhost:8000/api/drone/mavlink-diag
curl http://localhost:8000/api/drone/charging
curl http://localhost:8000/api/disease/model
curl -I http://localhost:8000/                 # dashboard

# Raspberry Pi deployment
./scripts/install_pi.sh
sudo systemctl enable agridrone.service nginx avahi-daemon
```
