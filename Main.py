import sys
import subprocess
import threading
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStatusBar, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QPixmap, QPalette, QBrush
import os
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants - CORRECTED PATH
RESOURCES_DIR = "image"  # Changed from "misc" to "image"
DATA_FILE = "data.csv"
MODEL_FILE = "mlp_behavior_clone.pth"
BG_IMAGE = os.path.join(RESOURCES_DIR, "bg.jpg")  # Now points to image/bg.jpg


class TrainingSignals(QObject):
    epoch_update = pyqtSignal(str)
    training_complete = pyqtSignal(str, bool)
    progress_update = pyqtSignal(int)


class MainMenu(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.training_signals = TrainingSignals()
        self.training_signals.epoch_update.connect(self.update_epoch_info)
        self.training_signals.training_complete.connect(self.update_status)
        self.training_signals.progress_update.connect(self.update_progress)
        
        self.setWindowTitle("RACING AI LAB")
        self.setWindowState(Qt.WindowState.WindowMaximized)
        
        # Set background image
        self.set_background_image()
        
        self.setup_ui()
        self.show()

    def set_background_image(self):
        """Set background image"""
        if os.path.exists(BG_IMAGE):
            print(f"Loading background from: {BG_IMAGE}")  # Debug print
            pixmap = QPixmap(BG_IMAGE)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )
                palette = QPalette()
                palette.setBrush(QPalette.ColorRole.Window, QBrush(scaled_pixmap))
                self.setPalette(palette)
                logger.info("Background image loaded")
            else:
                print("Failed to load pixmap")  # Debug print
                self.set_default_background()
        else:
            print(f"Background image not found at: {BG_IMAGE}")  # Debug print
            self.set_default_background()
    
    def set_default_background(self):
        """Fallback dark gradient background"""
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 #0a0a0a, stop:1 #1a1a2e);
            }
        """)

    def resizeEvent(self, event):
        """Handle window resize to rescale background image"""
        super().resizeEvent(event)
        if os.path.exists(BG_IMAGE):
            pixmap = QPixmap(BG_IMAGE)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )
                palette = QPalette()
                palette.setBrush(QPalette.ColorRole.Window, QBrush(scaled_pixmap))
                self.setPalette(palette)

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Make central widget transparent to show background
        central_widget.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        central_widget.setStyleSheet("background: transparent;")
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(50, 40, 50, 40)
        main_layout.setSpacing(0)
        
        # ========== TOP BAR: AFTER + VERSION ==========
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(0, 0, 0, 0)
        
        after_label = QLabel("AFTER")
        after_label.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #ffffff;
            background: transparent;
        """)
        top_bar.addWidget(after_label)
        
        top_bar.addStretch()
        
        version_label = QLabel("V1.2.4")
        version_label.setStyleSheet("""
            font-size: 14px;
            color: #cccccc;
            background: transparent;
        """)
        top_bar.addWidget(version_label)
        
        main_layout.addLayout(top_bar)
        
        # Add flexible space before title
        main_layout.addStretch()
        
        # ========== MAIN TITLE ==========
        title = QLabel("SKORECERY")
        title.setStyleSheet("""
            font-size: 72px;
            font-weight: bold;
            color: #ffffff;
            letter-spacing: 4px;
            background: transparent;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # Space between title and buttons
        main_layout.addSpacing(60)
        
        # ========== BUTTONS ==========
        # CLASSIC DRIVE button
        self.classic_btn = QPushButton("CLASSIC DRIVE")
        self.classic_btn.setFixedSize(350, 60)
        self.classic_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 150);
                color: #ffffff;
                font-size: 22px;
                font-weight: normal;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 10px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(255, 102, 0, 180);
                border: 1px solid #ff6600;
                color: #ffffff;
            }
        """)
        self.classic_btn.clicked.connect(self.play_classic_game)
        main_layout.addWidget(self.classic_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addSpacing(5)
        
        # AI MODE button
        self.ai_btn = QPushButton("AI MODE")
        self.ai_btn.setFixedSize(350, 60)
        self.ai_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 150);
                color: #ffffff;
                font-size: 22px;
                font-weight: normal;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 10px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(255, 102, 0, 180);
                border: 1px solid #ff6600;
                color: #ffffff;
            }
        """)
        self.ai_btn.clicked.connect(self.play_ai_game)
        main_layout.addWidget(self.ai_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addSpacing(5)
        
        # TRAIN AI MODEL button
        self.train_btn = QPushButton("TRAIN AI MODEL")
        self.train_btn.setFixedSize(350, 60)
        self.train_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 150);
                color: #ffffff;
                font-size: 22px;
                font-weight: normal;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 10px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(255, 102, 0, 180);
                border: 1px solid #ff6600;
                color: #ffffff;
            }
        """)
        self.train_btn.clicked.connect(self.start_training)
        main_layout.addWidget(self.train_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addSpacing(5)
        
        # EXIT button
        self.exit_btn = QPushButton("EXIT")
        self.exit_btn.setFixedSize(350, 60)
        self.exit_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 150);
                color: #ffffff;
                font-size: 22px;
                font-weight: normal;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 10px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: rgba(255, 102, 0, 180);
                border: 1px solid #ff6600;
                color: #ffffff;
            }
        """)
        self.exit_btn.clicked.connect(self.close)
        main_layout.addWidget(self.exit_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Add flexible space after buttons
        main_layout.addStretch()
        
        # ========== TRAINING INFO (hidden by default) ==========
        self.training_frame = QWidget()
        self.training_frame.setVisible(False)
        self.training_frame.setStyleSheet("background: rgba(0, 0, 0, 150); border-radius: 15px;")
        training_layout = QVBoxLayout(self.training_frame)
        training_layout.setContentsMargins(30, 20, 30, 20)
        training_layout.setSpacing(10)
        
        self.epoch_label = QLabel("")
        self.epoch_label.setStyleSheet("""
            font-size: 13px;
            color: #ffaa44;
            background: transparent;
        """)
        self.epoch_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        training_layout.addWidget(self.epoch_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedWidth(400)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #333333;
                border-radius: 10px;
                background: #1a1a1a;
                height: 6px;
            }
            QProgressBar::chunk {
                background: #ff6600;
                border-radius: 9px;
            }
        """)
        self.progress_bar.setTextVisible(False)
        training_layout.addWidget(self.progress_bar, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addWidget(self.training_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addSpacing(20)
        
        # ========== STATUS BAR ==========
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("""
            QStatusBar {
                color: #aaaaaa;
                background: rgba(0, 0, 0, 100);
                font-size: 11px;
            }
        """)
        self.status_bar.showMessage("READY")
        
        # Training state
        self.training_active = False
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_training_indicator)

    def play_classic_game(self):
        try:
            game_file = 'FINAL_GAME.py'
            if os.path.exists(game_file):
                subprocess.Popen([sys.executable, game_file])
                self.status_bar.showMessage("STARTING CLASSIC DRIVE...", 2000)
                logger.info("Launched Classic Game")
            else:
                self.status_bar.showMessage("Game file not found!", 3000)
        except Exception as e:
            self.status_bar.showMessage(f"Error: {e}", 3000)

    def play_ai_game(self):
        try:
            game_file = 'AI_Game.py'
            if not os.path.exists(game_file):
                self.status_bar.showMessage("Game file not found!", 3000)
                return
            if not os.path.exists(MODEL_FILE):
                self.status_bar.showMessage("AI MODEL NOT FOUND. TRAIN FIRST.", 3000)
                return
            subprocess.Popen([sys.executable, game_file])
            self.status_bar.showMessage("STARTING AI MODE...", 2000)
            logger.info("Launched AI Game")
        except Exception as e:
            self.status_bar.showMessage(f"Error: {e}", 3000)

    def start_training(self):
        if self.training_active:
            return
        if not os.path.exists(DATA_FILE):
            self.status_bar.showMessage("No training data found! Play Classic Drive first.", 4000)
            return
        
        self.training_active = True
        self.classic_btn.setEnabled(False)
        self.ai_btn.setEnabled(False)
        self.train_btn.setEnabled(False)
        self.exit_btn.setEnabled(False)
        
        self.training_frame.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_bar.showMessage("TRAINING IN PROGRESS...")
        self.timer.start(500)
        
        threading.Thread(target=self.run_training, daemon=True).start()
        logger.info("Started model training")

    def run_training(self):
        try:
            import pandas as pd
            import numpy as np
            import torch
            import torch.nn as nn
            import torch.optim as optim
            from sklearn.model_selection import train_test_split

            self.training_signals.epoch_update.emit("LOADING DATA...")
            data = pd.read_csv(DATA_FILE)
            
            X = data[['x', 'z', 'heading']].values.astype(np.float32)
            y = data[['w', 'a', 's', 'd']].values.astype(np.float32)
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            torch_X_train = torch.tensor(X_train)
            torch_y_train = torch.tensor(y_train)
            torch_X_test = torch.tensor(X_test)
            torch_y_test = torch.tensor(y_test)
            
            class MLP(nn.Module):
                def __init__(self, input_dim=3, output_dim=4):
                    super().__init__()
                    self.net = nn.Sequential(
                        nn.Linear(input_dim, 32), nn.ReLU(),
                        nn.Linear(32, 32), nn.ReLU(),
                        nn.Linear(32, output_dim)
                    )
                def forward(self, x): return self.net(x)

            model = MLP()
            criterion = nn.BCEWithLogitsLoss()
            optimizer = optim.Adam(model.parameters(), lr=0.001)
            batch_size = 64
            epochs = 100
            
            for epoch in range(epochs):
                perm = torch.randperm(torch_X_train.size()[0])
                epoch_loss = 0
                for i in range(0, torch_X_train.size()[0], batch_size):
                    idx = perm[i:i+batch_size]
                    batch_x, batch_y = torch_X_train[idx], torch_y_train[idx]
                    optimizer.zero_grad()
                    outputs = model(batch_x)
                    loss = criterion(outputs, batch_y)
                    loss.backward()
                    optimizer.step()
                    epoch_loss += loss.item()
                    progress = int(((epoch * batch_size + i) / (epochs * torch_X_train.size()[0])) * 100)
                    self.training_signals.progress_update.emit(min(progress, 100))
                
                self.training_signals.epoch_update.emit(f"EPOCH {epoch+1}/{epochs} - LOSS: {epoch_loss:.4f}")
                
            with torch.no_grad():
                outputs = model(torch_X_test)
                preds = torch.sigmoid(outputs) > 0.5
                accuracy = (preds == torch_y_test.bool()).float().mean()
                
            torch.save(model.state_dict(), MODEL_FILE)
            self.training_signals.training_complete.emit(f"✓ TRAINING COMPLETE! ACCURACY: {accuracy.item():.1%}", True)
            
        except Exception as e:
            logger.error(f"Training failed: {str(e)}", exc_info=True)
            self.training_signals.training_complete.emit(f"✗ TRAINING FAILED: {str(e)}", False)

    def update_training_indicator(self):
        if not self.training_active:
            self.timer.stop()
            return
        dots = '.' * ((self.status_bar.currentMessage().count('.') % 3) + 1)
        self.status_bar.showMessage(f"TRAINING IN PROGRESS{dots}")

    def update_epoch_info(self, text):
        self.epoch_label.setText(text)
        
    def update_progress(self, value):
        self.progress_bar.setValue(value)
        
    def update_status(self, message, success=True):
        self.training_active = False
        self.classic_btn.setEnabled(True)
        self.ai_btn.setEnabled(True)
        self.train_btn.setEnabled(True)
        self.exit_btn.setEnabled(True)
        self.timer.stop()
        
        QTimer.singleShot(3000, lambda: self.training_frame.setVisible(False))
        
        self.status_bar.showMessage(message)
        color = "#55ff55" if success else "#ff5555"
        self.status_bar.setStyleSheet(f"""
            QStatusBar {{
                color: {color};
                background: rgba(0, 0, 0, 100);
                font-size: 11px;
            }}
        """)
        QTimer.singleShot(4000, lambda: self.status_bar.setStyleSheet("""
            QStatusBar {
                color: #aaaaaa;
                background: rgba(0, 0, 0, 100);
                font-size: 11px;
            }
        """))
        logger.info(f"Training completed: {message}")


def check_dependencies():
    missing = []
    try: import torch
    except: missing.append("torch")
    try: import pandas
    except: missing.append("pandas")
    try: import numpy
    except: missing.append("numpy")
    try: import sklearn
    except: missing.append("scikit-learn")
    if missing:
        print(f"Missing: {', '.join(missing)}")
        print(f"Install: pip install {' '.join(missing)}")
        return False
    return True


if __name__ == '__main__':
    if not check_dependencies():
        sys.exit(1)
    os.makedirs(RESOURCES_DIR, exist_ok=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainMenu()
    sys.exit(app.exec())