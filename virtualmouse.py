import cv2 as cv
import autopy, pyautogui
import time
import numpy as np
import threading
import HGM


class VirtualMouseController:
    def __init__(self):
        # Camera settings
        self.wCam = 640
        self.hCam = 480
        self.cap = None

        # Virtual mouse settings
        self.detector = HGM.handDetector(maxHands=1, detectionCon=0.5)
        self.wScr, self.hScr = autopy.screen.size()
        self.frameR = 140
        self.smoothening = 3
        self.plocX, self.plocY = 0, 0
        self.clocX, self.clocY = 0, 0

        # Threading
        self.is_running = False
        self.thread = None

        # Action tracking
        self.current_action = "Ready"
        self.last_action_time = 0
        self.action_cooldown = 0.2

    def initialize_camera(self):
        """Initialize the camera"""
        self.cap = cv.VideoCapture(0)
        self.cap.set(cv.CAP_PROP_FRAME_WIDTH, self.wCam)
        self.cap.set(cv.CAP_PROP_FRAME_HEIGHT, self.hCam)
        if not self.cap.isOpened():
            print("Error: Could not open webcam")
            self.cap = None
            return False
        return True

    def start(self):
        """Start the virtual mouse in a separate thread"""
        if not self.is_running and self.cap is not None:
            self.is_running = True
            self.thread = threading.Thread(target=self._run_virtual_mouse)
            self.thread.daemon = True
            self.thread.start()

    def get_current_action(self):
        """Get the current action being performed"""
        return self.current_action

    def set_action(self, action):
        """Set the current action with cooldown"""
        current_time = time.time()
        if action != self.current_action or (current_time - self.last_action_time) > self.action_cooldown:
            self.current_action = action
            self.last_action_time = current_time
            print(f"Action: {action}")
            return True
        return False

    def _run_virtual_mouse(self):
        """Main virtual mouse loop running in separate thread"""
        self.set_action("🔴 Virtual Mouse Started")

        while self.is_running and self.cap is not None and self.cap.isOpened():
            try:
                isTrue, img = self.cap.read()
                if not isTrue:
                    print("Warning: Failed to read frame")
                    continue

                img = self.detector.findHands(img, draw=False)
                lmList, bbox = self.detector.findPosition(img, draw=False)

                if len(lmList) != 0:
                    x2, y2 = lmList[8][1:]  # Index Finger coordinates
                    fingers = self.detector.fingerUp()
                    print(f"Fingers up: {fingers}")


                    # Mouse Movement - Only index finger up
                    if fingers[1] == 1 and fingers[0] == 0 and all(f == 0 for f in fingers[2:5]):
                        x3 = np.interp(x2, (self.frameR, self.wCam - self.frameR), (0, self.wScr))
                        y3 = np.interp(y2, (self.frameR, self.hCam - self.frameR), (0, self.hScr))
                        self.clocX = self.plocX + (x3 - self.plocX) / self.smoothening
                        self.clocY = self.plocY + (y3 - self.plocY) / self.smoothening
                        try:
                            autopy.mouse.move(self.clocX, self.clocY)
                            print(f"Moving mouse to: ({self.clocX}, {self.clocY})")
                        except Exception as e:
                            print(f"Mouse move error: {e}")
                            pyautogui.moveTo(self.clocX, self.clocY)
                        self.plocX, self.plocY = self.clocX, self.clocY
                        self.set_action("🖱️ Moving Mouse")

                    # Scroll Up - Only pinky finger up
                    elif fingers[4] == 1 and all(f == 0 for f in fingers[0:4]):
                        pyautogui.scroll(300)
                        if self.set_action("⬆️ Scrolling Up"):
                            time.sleep(0.1)

                    # Scroll Down - Pinky and index fingers up
                    elif fingers[4] == 1 and fingers[1] == 1 and fingers[0] == 0 and all(f == 0 for f in fingers[2:4]):
                        pyautogui.scroll(-300)
                        if self.set_action("⬇️ Scrolling Down"):
                            time.sleep(0.1)

                    # Left Click - Thumb and index finger up
                    elif fingers[1] == 1 and fingers[0] == 1:
                        length, _, _ = self.detector.findDistance(4, 6, img, draw=False)
                        print(f"Left click distance: {length}")
                        if length < 40:
                            try:
                                autopy.mouse.click()
                            except:
                                pyautogui.click()
                            if self.set_action("👆 Left Click"):
                                time.sleep(0.2)
                        else:
                            self.set_action("👆 Ready to Left Click")

                    # Right Click - Index and middle finger up
                    elif fingers[1] == 1 and fingers[2] == 1:
                        length1, _, _ = self.detector.findDistance(8, 12, img, draw=False)
                        print(f"Right click distance: {length1}")
                        if length1 < 30:
                            try:
                                autopy.mouse.click(autopy.mouse.Button.RIGHT)
                            except:
                                pyautogui.click(button='right')
                            if self.set_action("👆 Right Click"):
                                time.sleep(0.2)
                        else:
                            self.set_action("👆 Ready to Right Click")

                    # Other gestures
                    else:
                        finger_count = sum(fingers)
                        if finger_count == 0:
                            self.set_action("✊ Closed Fist")
                        elif finger_count == 5:
                            self.set_action("✋ Open Hand")
                        else:
                            self.set_action(f"🖐️ {finger_count} Fingers Up")

                else:
                    self.set_action("👋 No Hand Detected")

                time.sleep(0.01)

            except Exception as e:
                print(f"Error in virtual mouse: {e}")
                self.set_action("❌ Error Occurred")
                time.sleep(1)

    def stop(self):
        """Stop the virtual mouse"""
        self.is_running = False
        if self.thread is not None:
            self.thread.join()
        if self.cap is not None:
            self.cap.release()
        self.set_action("🛑 Virtual Mouse Stopped")


def main():
    controller = VirtualMouseController()
    if not controller.initialize_camera():
        print("Failed to initialize camera. Exiting.")
        return

    controller.start()

    pTime = 0

    try:
        while True:
            if controller.cap is not None and controller.cap.isOpened():
                isTrue, img = controller.cap.read()
                if isTrue:
                    img = controller.detector.findHands(img)

                    # Frame Rate
                    cTime = time.time()
                    fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
                    pTime = cTime
                    cv.putText(img, f"FPS: {int(fps)}", (16, 70), cv.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
                    cv.rectangle(img, (controller.frameR, controller.frameR),
                                 (controller.wCam - controller.frameR, controller.hCam - controller.frameR),
                                 (255, 0, 0), 2)
                    cv.imshow('Mouse', img)

                if cv.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                print("Camera not available. Stopping.")
                break

    except KeyboardInterrupt:
        print("Stopped by user")
    except Exception as e:
        print(f"Error in main loop: {e}")
    finally:
        controller.stop()
        if controller.cap is not None:
            controller.cap.release()
        cv.destroyAllWindows()
        print("Video is ended")


if __name__ == '__main__':
    main()