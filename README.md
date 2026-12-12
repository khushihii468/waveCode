# WaveCode — Gesture-Controlled VS Code Assistant

WaveCode is a computer vision-based VS Code extension that enables developers to perform common editor actions using hand gestures captured through a standard webcam.

It integrates MediaPipe hand landmark detection, gesture classification, a FastAPI WebSocket backend, and a TypeScript-based VS Code extension to enable real-time, hands-free editor interaction.

All camera processing and gesture recognition take place locally, without requiring additional hardware or cloud services.

## Motivation

Traditional developer workflows rely primarily on keyboard shortcuts and mouse interactions. WaveCode explores gesture recognition as an alternative way of interacting with development environments.

The project demonstrates how computer vision, machine learning, and real-time software integration can be combined to create an interactive system with potential applications in accessibility and customizable developer workflows.

## Key Features

- Real-time hand gesture recognition using webcam input
- Support for five predefined gestures
- Configurable gesture-to-command mappings
- Local processing for privacy
- Real-time communication using WebSockets
- Confidence-based filtering to reduce incorrect predictions
- Per-gesture cooldown to prevent unintended repeated actions
- Automatic backend startup and WebSocket reconnection
- Interactive VS Code sidebar for monitoring and configuration
- Heuristic recognition and trainable machine learning classifier modes

## Supported Gestures

| Gesture | Internal ID | Default VS Code Action |
| --- | --- | --- |
| 👍 Thumbs Up | `thumbs_up` | Save File |
| ✌️ Peace | `peace` | Toggle Terminal |
| ✊ Fist | `fist` | Open Command Palette |
| ☝️ Point | `point` | Next Editor Tab |
| 🖐️ Open Palm | `open_palm` | Toggle Sidebar |

Gesture-to-command mappings can be customized through VS Code settings.

## System Architecture

```mermaid
flowchart TD
    A[Webcam] --> B[OpenCV Camera Stream]
    B --> C[MediaPipe Hands]
    C --> D[21 Hand Landmarks]
    D --> E[Landmark Preprocessing]
    E --> F[Gesture Classifier]
    F --> G[FastAPI WebSocket Server]
    G --> H[VS Code Extension]
    H --> I[Confidence and Cooldown Filtering]
    I --> J[Execute VS Code Command]
```

### End-to-End Workflow

1. OpenCV captures video frames from the webcam.
2. MediaPipe detects the hand and extracts 21 three-dimensional landmarks.
3. Landmark coordinates are preprocessed and converted into a feature vector.
4. The gesture recognition component identifies the gesture.
5. The FastAPI backend transmits the prediction and confidence score through a WebSocket connection.
6. The VS Code extension checks the confidence threshold and cooldown period.
7. The recognized gesture is mapped to a predefined or user-configured VS Code command.
8. The corresponding action is executed through the official VS Code Extension API.

## Technology Stack

| Component | Technology |
| --- | --- |
| Programming Languages | Python, TypeScript |
| Computer Vision | OpenCV |
| Hand Landmark Detection | MediaPipe |
| Machine Learning | Scikit-learn |
| Classification Algorithm | Random Forest |
| Backend | FastAPI |
| Real-Time Communication | WebSockets |
| Editor Integration | VS Code Extension API |
| Model Serialization | Pickle |
| Extension Packaging | VSIX |

## Gesture Recognition Pipeline

### Hand Landmark Detection

MediaPipe Hands extracts 21 landmarks from a detected hand. Each landmark contains three coordinates:

- `x`: Horizontal position
- `y`: Vertical position
- `z`: Relative depth

These landmarks provide a compact representation of the hand instead of requiring classification directly on raw image pixels.

Each gesture sample contains:

```text
21 landmarks × 3 coordinates = 63 features
```

### Landmark Preprocessing

The extracted landmarks undergo preprocessing to reduce variations caused by hand position and scale:

- Wrist-relative coordinate transformation
- Scale normalization
- Flattening into a 63-dimensional feature vector

The training pipeline also uses feature standardization.

### Gesture Classification

WaveCode supports two inference modes.

#### 1. Heuristic Recognition

When a trained model is unavailable, the backend automatically uses rule-based gesture recognition based on hand landmark positions.

This allows the application to function without requiring a custom training dataset.

#### 2. Trained Classifier

The project includes a Random Forest training pipeline for classifying the five supported gestures using landmark features.

The trained classifier mode is activated when the following model file is available:

```text
model/gesture_model.pkl
```

Random Forest provides a lightweight classification approach suitable for structured landmark features and local inference.

## Model Training

### Dataset Format

Create the following dataset:

```text
dataset/gestures.csv
```

Each row represents one gesture sample and contains:

- A `label` column identifying the gesture
- 63 numerical landmark feature columns

Example structure:

```text
label,x0,y0,z0,x1,y1,z1,...,x20,y20,z20
thumbs_up,...
peace,...
fist,...
point,...
open_palm,...
```

A recommended starting point is approximately 300 samples per gesture, with balanced classes and variations in hand position, orientation, and distance from the camera.

This is a suggested dataset collection target, not a measured dataset size.

### Training Configuration

| Parameter | Value |
| --- | --- |
| Algorithm | Random Forest |
| Number of Trees | 300 |
| Maximum Depth | 18 |
| Train-Test Split | 80:20 |
| Class Weight | Balanced |
| Random State | 42 |

### Train the Model

```bash
cd backend
source .venv/bin/activate
python train.py
```

The training script:

1. Loads the gesture dataset.
2. Separates features and labels.
3. Creates training and testing subsets.
4. Standardizes the features.
5. Trains the Random Forest classifier.
6. Evaluates the model.
7. Saves the trained model bundle.

### Evaluation Metrics

The training pipeline reports:

- Accuracy
- Precision
- Recall
- F1 score
- Classification report

Evaluation results depend on the dataset used for training. No fixed accuracy or benchmark score is claimed here.

## Real-Time Communication

The Python backend uses FastAPI WebSockets to maintain a persistent connection with the VS Code extension.

Unlike repeated HTTP polling, WebSockets allow the backend to transmit gesture predictions continuously through an established connection.

The extension receives information such as:

- Recognized gesture
- Prediction confidence
- Hand detection status
- Camera connection status
- Frame rate

Before executing a command, the extension applies:

- **Confidence threshold:** Filters predictions below the configured confidence level.
- **Gesture cooldown:** Prevents the same gesture from repeatedly triggering a command within a specified time interval.
- **Detection toggle:** Allows users to enable or disable gesture-based interaction.

## VS Code Sidebar

WaveCode includes an integrated sidebar that displays:

- Camera status
- Backend connection status
- Currently recognized gesture
- Prediction confidence
- Corresponding VS Code action
- Detection enable/disable control
- Recognition threshold control
- Recent gesture activity

Users can monitor and configure gesture recognition directly from the editor.

## Repository Structure

```text
wavecode/
├── backend/
│   ├── app.py
│   ├── camera.py
│   ├── classifier.py
│   ├── inference.py
│   ├── mediapipe_detector.py
│   ├── train.py
│   ├── websocket.py
│   └── requirements.txt
├── extension/
│   ├── media/
│   ├── src/
│   │   ├── commands.ts
│   │   ├── extension.ts
│   │   ├── settings.ts
│   │   ├── sidebar.ts
│   │   └── websocket.ts
│   ├── package.json
│   └── tsconfig.json
├── dataset/
├── model/
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Visual Studio Code
- A working webcam

### 1. Clone the Repository

```bash
git clone https://github.com/khushihii468/waveCode.git
cd waveCode
```

### 2. Set Up the Python Backend

```bash
cd backend

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

On Windows, activate the virtual environment using:

```bash
.venv\Scripts\activate
```

### 3. Set Up the VS Code Extension

```bash
cd ../extension

npm install

npm run compile
```

### 4. Launch the Extension

1. Open the `extension/` directory in VS Code.
2. Press `F5` to launch an Extension Development Host.
3. Open the WaveCode sidebar.
4. Allow webcam access if prompted.
5. Enable gesture recognition.

The extension attempts to start the Python backend automatically using the configured Python executable.

### Running the Backend Manually

The backend can also be started independently:

```bash
cd backend

source .venv/bin/activate

python app.py --host 127.0.0.1 --port 8765
```

When running the backend manually, set:

```json
{
  "wavecode.autoStartBackend": false
}
```

### Backend Health Check

```bash
curl http://127.0.0.1:8765/health
```

## Configuration

WaveCode uses the VS Code configuration system to persist user preferences.

| Setting | Description |
| --- | --- |
| `wavecode.enabled` | Enable or disable gesture recognition |
| `wavecode.recognitionThreshold` | Minimum prediction confidence |
| `wavecode.cooldownMs` | Minimum interval between repeated gesture actions |
| `wavecode.autoStartBackend` | Automatically launch the Python backend |
| `wavecode.pythonPath` | Python executable path |
| `wavecode.backendHost` | Backend server hostname |
| `wavecode.backendPort` | Backend server port |
| `wavecode.gestureMappings` | Custom gesture-to-command mappings |

### Custom Gesture Mappings

Users can assign different VS Code commands to the supported gestures.

For example, the thumbs-up gesture can be configured to run a task instead of saving a file:

```json
{
  "wavecode.gestureMappings": {
    "thumbs_up": "workbench.action.tasks.runTask",
    "peace": "workbench.action.terminal.toggleTerminal",
    "fist": "workbench.action.showCommands",
    "point": "workbench.action.nextEditor",
    "open_palm": "workbench.action.toggleSidebarVisibility"
  }
}
```

## Error Handling

WaveCode handles common runtime conditions, including:

- Camera unavailable or disconnected
- No hand detected
- Backend connection failure
- Low-confidence predictions
- Repeated gesture predictions
- WebSocket disconnection

The extension automatically attempts to reconnect when the backend connection is interrupted.

Backend logs and extension errors are available through the WaveCode output channel in VS Code.

## Performance Considerations

WaveCode is designed to support lightweight, real-time gesture recognition on a local machine.

The design includes:

- Landmark-based classification instead of raw-image classification
- Lightweight machine learning inference
- Persistent WebSocket communication
- Confidence-based filtering
- Per-gesture cooldown

### Performance Targets

| Metric | Target |
| --- | --- |
| Recognition Latency | Under 100 ms |
| Frame Rate | Above 20 FPS |
| Duplicate Command Execution | Prevented within the configured cooldown window |

These values represent design targets rather than independently measured benchmark results. Actual performance depends on the hardware, camera, and recognition mode.

## Privacy

WaveCode performs webcam processing and gesture recognition locally.

Camera frames are not transmitted to external servers, and the backend communicates with the extension through a local WebSocket connection.

The application does not require cloud-based inference services.

## Packaging and Distribution

The VS Code extension can be packaged as a VSIX file:

```bash
cd extension

npm run compile

npm run package
```

During packaging, the backend and model directories are copied into the extension bundle.

The packaged extension can be installed using VS Code's **Install from VSIX** option or through the command line:

```bash
code --install-extension <extension-file>.vsix
```

A compatible Python environment and the required backend dependencies are necessary for local inference.

## Limitations

- Recognition is currently limited to five predefined gestures.
- Recognition quality may vary with lighting, camera angle, and hand orientation.
- The heuristic recognition mode has limited generalization.
- Holding a gesture beyond the cooldown period may trigger repeated actions.
- Trained classifier performance depends on the quality and diversity of the gesture dataset.
- The application currently requires a compatible local Python environment.
- WaveCode is intended as an alternative interaction method rather than a complete replacement for keyboard shortcuts.

## Future Improvements

- Temporal smoothing for improved prediction stability
- Neutral-state detection to prevent repeated command execution
- Integrated gesture recording and dataset collection
- User-defined gesture training
- Personalized hand and camera calibration
- Two-hand and dynamic gesture recognition
- Gesture-based cursor interaction
- Support for additional development environments
- Simplified installation through a bundled backend launcher
