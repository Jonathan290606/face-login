# FaceAuth — Sistema de Inicio de Sesión con Verificación Facial

Proyecto de visión por computadora que implementa un sistema de autenticación biométrica mediante reconocimiento facial usando **DeepFace**, **FastAPI** y **OpenCV**.

## Características
- **Registro de usuarios:** Captura una foto desde la cámara web o archivo local, valida que exista un rostro visible y lo guarda como referencia.
- **Inicio de sesión biométrico:** Compara la captura actual contra la foto de referencia con `DeepFace.verify()` (modelo `VGG-Face`) y muestra si el acceso es concedido o denegado junto con la distancia biométrica.

## Requisitos previos
- Python 3.9 o superior.

## Instalación y ejecución (Windows / PowerShell)
1. Clona este repositorio:
   ```bash
   git clone [https://github.com/Jonathan290606/face-login.git](https://github.com/Jonathan290606/face-login.git)
   cd face-login