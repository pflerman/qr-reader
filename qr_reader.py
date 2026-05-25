#!/usr/bin/env python3
"""Lee QR desde la webcam, copia el contenido al clipboard y cierra."""

import subprocess
import sys

import cv2

WINDOW_NAME = "QR Reader - Presioná Q para salir"
WM_CLASS = "qr-reader"


def set_wm_class(window_title: str, wm_class: str):
    result = subprocess.run(
        ["xdotool", "search", "--name", window_title],
        capture_output=True, text=True,
    )
    for wid in result.stdout.strip().split("\n"):
        if wid:
            subprocess.run(["xdotool", "set_window", "--classname", wm_class, "--class", wm_class, wid])


def copy_to_clipboard(text: str) -> bool:
    try:
        subprocess.run(
            ["wl-copy", text],
            check=True,
            timeout=5,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: no se pudo abrir la webcam")
        sys.exit(1)

    detector = cv2.QRCodeDetector()

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)

    ret, frame = cap.read()
    if ret:
        cv2.imshow(WINDOW_NAME, frame)
        cv2.waitKey(100)
        set_wm_class(WINDOW_NAME, WM_CLASS)

    print("Apuntá la cámara a un código QR...")
    print("Presioná Q para salir sin leer.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        data, points, _ = detector.detectAndDecode(frame)

        if points is not None and data:
            pts = points[0].astype(int)
            for i in range(len(pts)):
                cv2.line(frame, tuple(pts[i]), tuple(pts[(i + 1) % len(pts)]), (0, 255, 0), 3)

            cv2.putText(
                frame, data[:80], (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2,
            )

            cv2.imshow(WINDOW_NAME, frame)
            cv2.waitKey(500)

            copied = copy_to_clipboard(data)
            status = "copiado al clipboard" if copied else "NO se pudo copiar (wl-copy no disponible?)"
            print(f"\nQR detectado: {data}")
            print(f"Estado: {status}")
            break

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("Salida manual.")
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
