# QR Reader - Resumen

## Qué se hizo

Se creó `qr_reader.py`, un script Python que:
- Abre la webcam (dispositivo 0) con OpenCV.
- Muestra el feed en vivo en una ventana.
- Detecta códigos QR en cada frame usando `cv2.QRCodeDetector`.
- Al detectar un QR: dibuja el contorno verde, muestra el texto en pantalla, copia el contenido al clipboard con `wl-copy`, y cierra.
- Se puede salir manualmente con la tecla Q.

## Decisiones técnicas

- **Se usó `cv2.QRCodeDetector` en vez de `pyzbar`**: pyzbar requiere la librería del sistema `zbar` (`zbar-libs`), que no estaba instalada y no se tenía acceso sudo para instalarla. El detector de OpenCV es built-in y no tiene dependencias externas.
- **Clipboard con `wl-copy`**: el sistema usa Wayland, así que se usa `wl-copy` (ya instalado) en vez de `xclip`.
- **WM_CLASS con `xdotool`**: OpenCV Qt5 corre sobre XWayland y no setea WM_CLASS, así que GNOME no puede asociar la ventana con el .desktop. Se resuelve con `xdotool set_window --classname/--class` después del primer `imshow`. Se probó ctypes/Xlib (segfault) y `sys.argv` (sin efecto) antes de llegar a xdotool.

## Comandos ejecutados

```bash
python3 -m venv .venv
.venv/bin/pip install opencv-python pyzbar
# pyzbar se instaló pero no funciona sin zbar del sistema
# Se descartó pyzbar y se usó cv2.QRCodeDetector
```

## Errores encontrados

1. **pyzbar: `ImportError: Unable to find zbar shared library`** - pyzbar necesita `zbar-libs` instalada a nivel sistema. No se tenía sudo disponible. Se resolvió usando `cv2.QRCodeDetector` como alternativa.
2. **Múltiples ventanas OpenCV** — `cv2.imshow` sin `cv2.namedWindow` previo creaba una ventana nueva en cada frame. Se agregó `cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)` una sola vez antes del loop para que `imshow` reutilice la misma ventana.

## Cómo correrlo

```bash
cd ~/Proyectos/qr-reader
.venv/bin/python3 qr_reader.py
```

## Dependencias

- Python 3.14 (sistema)
- opencv-python 4.13.0 (venv)
- wl-copy (sistema, Wayland)
- xdotool (sistema, para setear WM_CLASS)

## Acceso directo e ícono

Se crearon:
- **`gen_icon.py`** — Script PIL/ImageDraw que genera un ícono 256x256: QR estilizado con finders cyan, scan line horizontal, esquinas de viewfinder, sobre fondo degradado azul oscuro.
- **`~/.local/share/icons/qr-reader.png`** — Ícono generado.
- **`~/.local/share/applications/qr-reader.desktop`** — Acceso directo GNOME. Categoría: Utility. `StartupWMClass=qr-reader`. Ejecuta `.venv/bin/python3 qr_reader.py`. Validado con `desktop-file-validate` sin errores.

### Errores en generación de ícono

1. **`ValueError: x1 must be greater than or equal to x0`** en `draw.rectangle` — Las esquinas del viewfinder con dirección negativa generaban coordenadas desordenadas. Se resolvió con `sorted()` en las coordenadas.

3. **WM_CLASS no seteado por OpenCV Qt5** — La ventana OpenCV sobre XWayland no tenía WM_CLASS, así que GNOME no podía asociarla con el .desktop (sin ícono en Alt+Tab). Se probó: `sys.argv[0] = "qr-reader"` (sin efecto en Qt), ctypes Xlib directo (segfault por tipos de puntero). Se resolvió con `xdotool set_window --classname qr-reader --class qr-reader <wid>` tras el primer `imshow`+`waitKey`.

## Estado final

Script y acceso directo listos. El .desktop aparece en el launcher de GNOME como "QR Reader" con el ícono correcto, incluyendo en Alt+Tab.
