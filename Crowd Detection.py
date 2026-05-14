import cv2
import time
import threading
from datetime import datetime
from ultralytics import YOLO
from PIL import Image, ImageTk
from playsound import playsound
import customtkinter as ctk

# ==========================================
# APP SETTINGS
# ==========================================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# ==========================================
# LOAD YOLO MODEL
# ==========================================
model = YOLO("yolov8n.pt")

# ==========================================
# WINDOW SETTINGS
# Optimized for 15-inch screens
# ==========================================
app = ctk.CTk()
app.title("AI Crowd Monitoring Dashboard")
app.geometry("1366x768")
app.minsize(1280, 720)
app.configure(fg_color="#050816")

# ==========================================
# VARIABLES
# ==========================================
cap = None
running = False

MAX_PEOPLE = 5
CONFIDENCE_THRESHOLD = 0.65
NMS_THRESHOLD = 0.45

prev_time = 0

alarm_playing = False
alert_sent = False

# ==========================================
# HEADER
# ==========================================
header = ctk.CTkFrame(
    app,
    fg_color="#0b1120",
    corner_radius=20,
    height=80
)
header.pack(fill="x", padx=15, pady=10)

logo = ctk.CTkLabel(
    header,
    text="👥",
    font=("Arial", 34)
)
logo.pack(side="left", padx=20)

title_frame = ctk.CTkFrame(header, fg_color="transparent")
title_frame.pack(side="left")

main_title = ctk.CTkLabel(
    title_frame,
    text="Crowd Monitoring System",
    font=("Arial", 24, "bold"),
    text_color="white"
)
main_title.pack(anchor="w")

sub_title = ctk.CTkLabel(
    title_frame,
    text="AI Powered Real-Time Monitoring",
    font=("Arial", 14),
    text_color="#9ca3af"
)
sub_title.pack(anchor="w")

# ==========================================
# MAIN CONTAINER
# ==========================================
main_container = ctk.CTkFrame(
    app,
    fg_color="transparent"
)
main_container.pack(fill="both", expand=True, padx=15, pady=5)

# ==========================================
# LEFT PANEL
# ==========================================
left_panel = ctk.CTkFrame(
    main_container,
    fg_color="#0b1120",
    corner_radius=20
)
left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

camera_title = ctk.CTkLabel(
    left_panel,
    text="● LIVE CAMERA",
    font=("Arial", 20, "bold"),
    text_color="#39ff14"
)
camera_title.pack(anchor="w", padx=20, pady=10)

video_label = ctk.CTkLabel(
    left_panel,
    text=""
)
video_label.pack(padx=15, pady=10)

# ==========================================
# ALERT BANNER
# ==========================================
alert_banner = ctk.CTkLabel(
    left_panel,
    text="SYSTEM NORMAL",
    fg_color="#0f172a",
    text_color="white",
    font=("Arial", 20, "bold"),
    corner_radius=15,
    height=55
)
alert_banner.pack(fill="x", padx=20, pady=10)

# ==========================================
# RIGHT PANEL
# ==========================================
right_panel = ctk.CTkFrame(
    main_container,
    width=330,
    fg_color="#0b1120",
    corner_radius=20
)
right_panel.pack(side="right", fill="y", padx=5, pady=5)

# ==========================================
# PEOPLE CARD
# ==========================================
people_card = ctk.CTkFrame(
    right_panel,
    fg_color="#111827",
    corner_radius=18
)
people_card.pack(fill="x", padx=15, pady=10)

people_count_label = ctk.CTkLabel(
    people_card,
    text="0",
    font=("Arial", 46, "bold"),
    text_color="#39ff14"
)
people_count_label.pack(pady=(15, 0))

people_text = ctk.CTkLabel(
    people_card,
    text="PEOPLE DETECTED",
    font=("Arial", 16),
    text_color="#9ca3af"
)
people_text.pack()

status_label = ctk.CTkLabel(
    people_card,
    text="STOPPED",
    font=("Arial", 22, "bold"),
    text_color="orange"
)
status_label.pack(pady=10)

# ==========================================
# FPS CARD
# ==========================================
fps_card = ctk.CTkFrame(
    right_panel,
    fg_color="#111827",
    corner_radius=18
)
fps_card.pack(fill="x", padx=15, pady=10)

fps_title = ctk.CTkLabel(
    fps_card,
    text="FPS",
    font=("Arial", 16),
    text_color="#9ca3af"
)
fps_title.pack(pady=(10, 0))

fps_value = ctk.CTkLabel(
    fps_card,
    text="0",
    font=("Arial", 30, "bold"),
    text_color="white"
)
fps_value.pack(pady=(0, 10))

# ==========================================
# CLOCK CARD
# ==========================================
clock_card = ctk.CTkFrame(
    right_panel,
    fg_color="#111827",
    corner_radius=18
)
clock_card.pack(fill="x", padx=15, pady=10)

clock_label = ctk.CTkLabel(
    clock_card,
    text="00:00:00",
    font=("Arial", 24, "bold"),
    text_color="white"
)
clock_label.pack(pady=18)

# ==========================================
# SECURITY CARD
# ==========================================
security_card = ctk.CTkFrame(
    right_panel,
    fg_color="#111827",
    corner_radius=18
)
security_card.pack(fill="x", padx=15, pady=10)

security_title = ctk.CTkLabel(
    security_card,
    text="SECURITY STATUS",
    font=("Arial", 16),
    text_color="#9ca3af"
)
security_title.pack(pady=(10, 0))

security_label = ctk.CTkLabel(
    security_card,
    text="SYSTEM OFFLINE",
    font=("Arial", 20, "bold"),
    text_color="orange"
)
security_label.pack(pady=(0, 10))

# ==========================================
# FUNCTIONS
# ==========================================
def play_alarm():
    global alarm_playing

    if not alarm_playing:
        alarm_playing = True

        try:
            playsound("alarm.mp3")
        except:
            print("alarm.mp3 file not found")

        alarm_playing = False


def send_security_alert(count):
    global alert_sent

    if not alert_sent:

        print("================================")
        print(" SECURITY ALERT SENT ")
        print(f"Number of people exceeded: {count}")
        print("Traffic Police Alerted")
        print("Security Team Alerted")
        print("================================")

        security_label.configure(
            text=f"POLICE ALERTED ({count})",
            text_color="red"
        )

        alert_sent = True


def start_monitoring():
    global cap
    global running

    if running:
        return

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot access webcam")
        return

    running = True

    status_label.configure(
        text="MONITORING",
        text_color="#39ff14"
    )

    security_label.configure(
        text="NO ALERTS",
        text_color="#39ff14"
    )

    update_frame()


def stop_monitoring():
    global running
    global cap

    running = False

    if cap:
        cap.release()
        cap = None

    video_label.configure(
        image=None,
        text="MONITORING STOPPED"
    )

    people_count_label.configure(text="0")

    status_label.configure(
        text="STOPPED",
        text_color="orange"
    )

    fps_value.configure(text="0")

    security_label.configure(
        text="SYSTEM OFFLINE",
        text_color="orange"
    )

    alert_banner.configure(
        text="MONITORING STOPPED BY USER",
        fg_color="#78350f"
    )

    print("Monitoring stopped")


def capture_snapshot(frame):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"snapshot_{timestamp}.jpg"

    cv2.imwrite(filename, frame)

    print(f"Snapshot saved: {filename}")


# ==========================================
# UPDATE VIDEO
# ==========================================
def update_frame():

    global prev_time
    global alert_sent

    if not running:
        return

    ret, frame = cap.read()

    if not ret:
        return

    # Resize for 15-inch screens
    frame = cv2.resize(frame, (780, 500))

    # ==========================================
    # YOLO DETECTION
    # ==========================================
    results = model(
        frame,
        conf=CONFIDENCE_THRESHOLD,
        iou=NMS_THRESHOLD,
        verbose=False
    )

    people_count = 0

    for result in results:

        boxes = result.boxes

        for box in boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            # PERSON CLASS
            if cls == 0 and conf > CONFIDENCE_THRESHOLD:

                people_count += 1

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                color = (57, 255, 20)

                if people_count > MAX_PEOPLE:
                    color = (0, 0, 255)

                # BOX
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                # LABEL
                cv2.putText(
                    frame,
                    f"Person {conf:.2f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )

    # ==========================================
    # OVERCROWD ALERT
    # ==========================================
    if people_count > MAX_PEOPLE:

        status_label.configure(
            text=f"LIMIT EXCEEDED ({people_count})",
            text_color="red"
        )

        alert_banner.configure(
            text=f"⚠ NUMBER OF PEOPLE EXCEEDED: {people_count}",
            fg_color="#7f1d1d"
        )

        # RED ALERT BAR
        cv2.rectangle(
            frame,
            (0, 440),
            (780, 500),
            (0, 0, 255),
            -1
        )

        cv2.putText(
            frame,
            f"NUMBER OF PEOPLE EXCEEDED: {people_count}",
            (90, 475),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 255, 255),
            3
        )

        threading.Thread(target=play_alarm).start()

        send_security_alert(people_count)

        capture_snapshot(frame)

    else:

        alert_sent = False

        status_label.configure(
            text="NORMAL",
            text_color="#39ff14"
        )

        security_label.configure(
            text="NO ALERTS",
            text_color="#39ff14"
        )

        alert_banner.configure(
            text="SYSTEM NORMAL",
            fg_color="#0f172a"
        )

    # ==========================================
    # FPS
    # ==========================================
    current_time = time.time()

    fps = 1 / (current_time - prev_time) if prev_time != 0 else 0

    prev_time = current_time

    # ==========================================
    # UPDATE DASHBOARD
    # ==========================================
    people_count_label.configure(
        text=str(people_count)
    )

    fps_value.configure(
        text=str(int(fps))
    )

    current_clock = datetime.now().strftime("%H:%M:%S")

    clock_label.configure(
        text=current_clock
    )

    # ==========================================
    # DISPLAY FRAME
    # ==========================================
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    img = Image.fromarray(rgb)

    img_tk = ImageTk.PhotoImage(img)

    video_label.configure(image=img_tk)

    video_label.image = img_tk

    app.after(10, update_frame)

# ==========================================
# BUTTON FRAME
# ==========================================
button_frame = ctk.CTkFrame(
    right_panel,
    fg_color="transparent"
)
button_frame.pack(fill="x", padx=15, pady=10)

# START BUTTON
start_btn = ctk.CTkButton(
    button_frame,
    text="▶ START MONITORING",
    height=42,
    corner_radius=14,
    font=("Arial", 15, "bold"),
    fg_color="#16a34a",
    hover_color="#15803d",
    command=start_monitoring
)
start_btn.pack(fill="x", pady=6)

# STOP BUTTON
stop_btn = ctk.CTkButton(
    button_frame,
    text="⏹ STOP MONITORING",
    height=42,
    corner_radius=14,
    font=("Arial", 15, "bold"),
    fg_color="#dc2626",
    hover_color="#b91c1c",
    command=stop_monitoring
)
stop_btn.pack(fill="x", pady=6)

# EXIT BUTTON
exit_btn = ctk.CTkButton(
    button_frame,
    text="✕ EXIT",
    height=42,
    corner_radius=14,
    font=("Arial", 15, "bold"),
    fg_color="#7f1d1d",
    hover_color="#991b1b",
    command=app.destroy
)
exit_btn.pack(fill="x", pady=6)

# ==========================================
# RUN APP
# ==========================================
app.mainloop()