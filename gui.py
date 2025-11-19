import tkinter as tk
from tkinter import ttk
import cv2 as cv
from PIL import Image, ImageTk
import threading
from virtualmouse import VirtualMouseController
import time


def show_gesture_info():
    info_window = tk.Toplevel(root)
    info_window.title("Gesture Information")
    info_window.geometry("500x400")
    info_window.configure(bg="#2a3439")
    info_window.resizable(False, False)

    info_window.transient(root)
    info_window.grab_set()

    title_label = tk.Label(
        info_window,
        text="Available Gestures",
        font=("Montserrat", 18, "bold"),
        bg="#2a3439", fg="white",
        pady=20
    )
    title_label.pack()

    text_widget = tk.Text(
        info_window,
        font=("Courier", 11),
        bg="#343a40", fg="white",
        wrap=tk.WORD,
        padx=20, pady=20,
        relief="flat"
    )
    text_widget.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    text_widget.insert("1.0", gestures_text)
    text_widget.config(state="disabled")

    close_btn = tk.Button(
        info_window,
        text="Close",
        font=("Helvetica", 12, "bold"),
        fg="white", bg="#6c757d",
        activebackground="#6f757d",
        activeforeground="#e0e0e0",
        padx=20, pady=5,
        command=info_window.destroy
    )
    close_btn.pack(pady=(0, 20))


def start_virtual_mouse():
    global virtual_mouse_thread, is_running
    if not is_running:
        is_running = True
        virtual_mouse_controller.start()
        start_btn.config(state="disabled")
        stop_btn.config(state="normal")


def stop_virtual_mouse():
    global is_running
    if is_running:
        is_running = False
        virtual_mouse_controller.stop()
        start_btn.config(state="normal")
        stop_btn.config(state="disabled")


def update_video_feed():
    if virtual_mouse_controller.cap is not None and virtual_mouse_controller.cap.isOpened():
        ret, frame = virtual_mouse_controller.cap.read()
        if ret:
            # Process frame with hand detection for display
            frame = virtual_mouse_controller.detector.findHands(frame)
            lmList, _ = virtual_mouse_controller.detector.findPosition(frame,draw = False)

            if lmList:  # Only draw rectangle when a hand is detected
                cv.rectangle(
                    frame,
                    (virtual_mouse_controller.frameR, virtual_mouse_controller.frameR),
                    (virtual_mouse_controller.wCam - virtual_mouse_controller.frameR,
                     virtual_mouse_controller.hCam - virtual_mouse_controller.frameR),
                    (255, 0, 0),
                    2
                )
                x, y = lmList[8][1], lmList[8][2]  # index finger tip coordinates
                cv.circle(frame, (x, y), 10, (0, 255, 255), cv.FILLED)

                # Get current action from virtual mouse controller
            current_action = virtual_mouse_controller.get_current_action()
            if current_action:
                update_action_display(current_action)

            # Convert frame to RGB for tkinter
            frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)

            # Crop to square dimensions (center crop)
            height, width = img.size[1], img.size[0]
            min_dim = min(width, height)
            left = (width - min_dim) // 2
            top = (height - min_dim) // 2
            right = left + min_dim
            bottom = top + min_dim
            img = img.crop((left, top, right, bottom))

            # Resize to square dimensions for display
            img = img.resize((400, 400), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)

            video_label.config(image=photo, text="")
            video_label.image = photo

    # Schedule next update
    root.after(30, update_video_feed)


def update_action_display(action):
    """Update the action display with current gesture action"""
    # Update current action label only
    current_action_label.config(text=f"Current Action: {action}")


def on_closing():
    stop_virtual_mouse()
    if virtual_mouse_controller.cap is not None:
        virtual_mouse_controller.cap.release()
    cv.destroyAllWindows()
    root.quit()


# main window
root = tk.Tk()
root.title("Hand Gesture Control")
root.geometry("600x750")  # Increased height to show all buttons properly
root.configure(bg="#2a3439")
root.resizable(False, False)
root.protocol("WM_DELETE_WINDOW", on_closing)

# Global variables
is_running = False
virtual_mouse_controller = VirtualMouseController()

title_frame = tk.Frame(root, bg="#2a3439", height=60)
title_frame.pack(fill="x")
title_frame.pack_propagate(False)

# title label
title_label = tk.Label(
    title_frame,
    text="HAND GESTURE-BASED CONTROL SYSTEM",
    font=("Montserrat", 20, "italic"),
    bg="#2a3439", fg="white", pady=10)
title_label.pack()

video_frame = tk.Frame(root,
                       bg="#ffffff",
                       relief="flat", bd=1,
                       highlightbackground="#d3d3d3",
                       highlightthickness=2,
                       width=420, height=420)  # Square frame for square video

video_frame.pack(pady=(20, 10), padx=20, fill="none", expand=False)
video_frame.pack_propagate(False)

video_label = tk.Label(
    video_frame,
    text="Live Video Feed",
    font=("Montserrat", 16, "bold"),
    bg="#ffffff", fg="#343a40")
video_label.pack(pady=10, fill="both", expand=True)

# Action Display Frame
action_frame = tk.Frame(root, bg="#2a3439")
action_frame.pack(pady=(15, 15), padx=30, fill="x")

# Current Action Label
current_action_label = tk.Label(
    action_frame,
    text="Current Action: Ready",
    font=("Montserrat", 14, "bold"),  # Slightly smaller font
    bg="#2a3439", fg="#28a745",
    anchor="center"
)
current_action_label.pack(fill="x", pady=5)

# button frame
button_frame = tk.Frame(root, bg="#2a3439")
button_frame.pack(pady=(10, 20))  # Reduced top padding

# buttons
start_btn = tk.Button(button_frame, text="Start",
                      font=("Helvetica", 14, "bold"),
                      fg="white", bg="#28a745",
                      activebackground="#218838",
                      activeforeground="#e0e0e0",
                      bd=0,
                      padx=20, pady=5,
                      relief="flat",
                      command=start_virtual_mouse)
start_btn.grid(row=0, column=0, padx=10, pady=5)

stop_btn = tk.Button(button_frame, text="Stop",
                     font=("Helvetica", 14, "bold"),
                     fg="white", bg="#DC143C",
                     activebackground="#dc3545",
                     activeforeground="#e0e0e0",
                     padx=20, pady=5, bd=0, relief="flat",
                     command=stop_virtual_mouse,
                     state="disabled")
stop_btn.grid(row=0, column=1, padx=10, pady=5)

exit_btn = tk.Button(button_frame, text="Exit", font=("Helvetica", 14, "bold"), fg="white", bg="#6c757d",
                     activebackground="#6f757d",
                     activeforeground="#e0e0e0",
                     padx=20, pady=5, bd=0,
                     command=on_closing)
exit_btn.grid(row=0, column=2, padx=10, pady=5)

gesture_btn = tk.Button(button_frame, text="Gesture Info", font=("Helvetica", 14, "bold"),
                        fg="white", bg="#007bff",
                        activebackground="#117bff",
                        activeforeground="#e0e0e0",
                        bd=0, pady=5,
                        command=show_gesture_info)

gesture_btn.grid(row=0, column=3, padx=10, pady=5)

gestures_text = """
🖱️ MOUSE MOVEMENT
   • Move your index finger to control cursor
   • Index finger up (others down)

👆 LEFT CLICK
   • Thumb + Index finger up
   • Bring them close together to left click

👆 RIGHT CLICK
   • Index + Middle finger up
   • Bring them close together to right-click

⬆️ SCROLL UP
   • Only pinky finger up
   • Keep other fingers down

⬇️ SCROLL DOWN
   • Pinky + Index finger up
   • Keep other fingers down
        """

# Initialize camera and start video feed
virtual_mouse_controller.initialize_camera()
update_video_feed()

root.mainloop()