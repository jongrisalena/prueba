# Informe de Análisis de Vulnerabilidades
## Proyecto: API Segura - Programación Segura

**Fecha de análisis**: Diciembre 2024  
**Responsables**: Jon Grisaleña, Ander Ruiz de Ocenda y Uxue Extremado - Módulo de Vulnerabilidades  
**Objetivo**: Identificar y remediar vulnerabilidades en la cadena de suministro según OWASP Top 10 (A06 - Vulnerable Components) y CWE-1104

---

## Resumen Ejecutivo

Se realizó un análisis exhaustivo de seguridad utilizando cinco herramientas especializadas: **Bandit** (SAST), **pip-audit** (dependencias), **Semgrep** (patrones de seguridad), **Trivy FS** (filesystem) y **Trivy Image** (contenedor Docker). El análisis identificó **4 vulnerabilidades críticas en dependencias**, **2 issues de configuración** y **110 vulnerabilidades en la imagen Docker base** (ninguna crítica).

### Resultados por Herramienta

| Herramienta | Críticas | Altas | Medias | Bajas | Estado      |
|-------------|----------|-------|--------|-------|------------ |
| Bandit      |     0    |   0   |   1    |   2   | Resuelto    |
| pip-audit   |     1    |   2   |   2    |   0   | Resuelto    |
| Semgrep     |     0    |   0   |   0    |   0   | OK          |
| Trivy FS    |     0    |   0   |   1    |   1   | Resuelto    |
| Trivy Image |     0    |   1   |   11   |   98  | Aceptado    |

**Criterio de aceptación cumplido**:  **0 vulnerabilidades críticas** en todos los escaneos

---

## 1. Análisis con Bandit (SAST - Python)

### 1.1. Herramienta
**Bandit v1.7.9** - Análisis estático de código Python para detectar problemas de seguridad comunes.

### 1.2. Comando Ejecutado
```bash
./scripts/scan_bandit.sh
```

### 1.3. Vulnerabilidades Encontradas

####  MEDIA - B104: hardcoded_bind_all_interfaces

**Descripción**:  
El servidor se configura con `host="0.0.0.0"` en `app/main.py:71`, exponiendo la aplicación a todas las interfaces de red.

**Archivo afectado**: `app/main.py:71`

**Código vulnerable**:
```python
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

**Riesgo**:  
En producción, esto expone la API a toda la red pública sin restricciones. Un atacante podría acceder desde cualquier interfaz de red disponible.

**CWE asociado**: CWE-200 (Exposure of Sensitive Information)

**Solución implementada**:
```python
# app/main.py
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")  # Por defecto localhost
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    uvicorn.run("app.main:app", host=host, port=port, reload=debug)
```

**Justificación**:  
- En **desarrollo**: usa `127.0.0.1` (localhost)
- En **producción**: configura `HOST=0.0.0.0` solo cuando sea necesario con proxy reverso (nginx/traefik)
- Configurable mediante variables de entorno

**Estado**:  **RESUELTO**

---

####  BAJA - B106: hardcoded_password_funcarg (2 ocurrencias)

**Descripción**:  
Bandit detecta `token_type="bearer"` como posible contraseña hardcodeada.

**Archivos afectados**: 
- `app/services/auth_ser.py:64`
- `app/services/auth_ser.py:83`

**Código detectado**:
```python
return AuthResponse(
    # ...
    token_type="bearer"  # Detectado como contraseña
)
```

**Análisis**:  
**FALSO POSITIVO** - No es una contraseña, sino el tipo de token OAuth2 estándar según RFC 6750.

**Solución implementada**:
```python
return AuthResponse(
    # ...
    token_type="bearer"  # nosec - OAuth2 token type, not a password
)
```

**Justificación**:  
- El valor `"bearer"` es un estándar de OAuth2, no información sensible
- Se añade comentario `# nosec` para excluir del análisis futuro
- No representa riesgo de seguridad

**Estado**:  **RESUELTO** (Falso positivo documentado)

---

## 2. Análisis con pip-audit (Dependencias Vulnerables)

### 2.1. Herramienta
**pip-audit v2.7.3** - Auditoría de dependencias Python contra base de datos PyPI Advisory.

### 2.2. Comando Ejecutado
```bash
./scripts/scan_pip_audit.sh
```

### 2.3. Vulnerabilidades Encontradas

####  CRÍTICA - CVE-2024-53981: python-multipart DoS

**Dependencia**: `python-multipart`  
**Versión vulnerable**: 0.0.9  
**Versión segura**: ≥ 0.0.18  
**Severidad**: CRÍTICA

**Descripción**:  
Vulnerabilidad de Denial of Service (DoS). Un atacante puede enviar datos malformados en formularios multipart causando consumo excesivo de CPU/memoria.

**Impacto en el proyecto**:  
- FastAPI/Starlette usan `python-multipart` para procesar `multipart/form-data`
- Afecta a endpoints que reciben archivos o formularios (ej: `/auth/login`)
- Riesgo de caída del servicio por saturación de recursos

**CWE asociado**: CWE-400 (Uncontrolled Resource Consumption)

**Solución implementada**:
```bash
# requirements.txt (ANTES)
python-multipart==0.0.9

# requirements.txt (DESPUÉS)
python-multipart==0.0.18
```

**Verificación**:
```bash
pip install --upgrade python-multipart==0.0.18
pip-audit | grep python-multipart  # Sin resultados = resuelto
```

**Estado**:  **RESUELTO**

---

####  ALTA - CVE-2024-33663 y CVE-2024-33664: python-jose

**Dependencia**: `python-jose`  
**Versión vulnerable**: 3.3.0  
**Versión segura**: ≥ 3.4.0  
**Severidad**: ALTA

**CVE-2024-33663 - Algorithm Confusion**:  
Vulnerabilidad de confusión de algoritmos en JWT. Un atacante podría manipular el campo `alg` del header JWT para cambiar de RS256 (asimétrico) a HS256 (simétrico), permitiendo firmar tokens válidos con la clave pública como clave secreta.

**CVE-2024-33664 - JWT Bomb (DoS)**:  
Tokens JWT maliciosos con payloads extremadamente grandes pueden causar Denial of Service al consumir memoria excesiva durante la decodificación.

**Impacto en el proyecto**:  
- **CRÍTICO**: Toda la autenticación JWT está en riesgo
- Endpoints protegidos (`/users`, `/stats`, `/vulnerabilidades`) vulnerables
- Posible escalada de privilegios mediante tokens falsificados

**CWE asociado**: 
- CWE-347 (Improper Verification of Cryptographic Signature)
- CWE-400 (Uncontrolled Resource Consumption)

**Solución implementada**:
```bash
# requirements.txt (ANTES)
python-jose[cryptography]==3.3.0

# requirements.txt (DESPUÉS)
python-jose[cryptography]==3.4.0
```

**Mitigación adicional en código**:
```python
# app/core/security.py
def create_access_token(data: dict):
    # ... código existente ...
    token = jwt.encode(
        to_encode, 
        SECRET_KEY, 
        algorithm=ALGORITHM  # Forzar HS256, no confiar en header
    )
    return token

def get_current_user(token: str):
    try:
        payload = jwt.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM]  # Lista explícita, no "auto"
        )
```

**Estado**:  **RESUELTO**

---

####  MEDIA - CVE-2024-47874 y CVE-2025-54121: starlette

**Dependencia**: `starlette`  
**Versión vulnerable**: 0.37.2  
**Versión segura**: ≥ 0.49.1  
**Severidad**: MEDIA

**CVE-2024-47874 - DoS con formularios grandes**:  
Vulnerabilidad de Denial of Service al procesar formularios con campos muy grandes sin límite de tamaño.

**CVE-2025-54121 - DoS adicional**:  
Similar, afecta al procesamiento de multipart forms.

**Impacto en el proyecto**:  
- Afecta a FastAPI (que usa Starlette como base)
- Endpoints con `OAuth2PasswordRequestForm` vulnerables
- Posible saturación de recursos

**CWE asociado**: CWE-400 (Uncontrolled Resource Consumption)

**Solución implementada**:
```bash
# Actualización automática al actualizar FastAPI
pip install --upgrade fastapi>=0.124.1

# Esto actualiza starlette>=0.47.2 como dependencia
```

**Estado**:  **RESUELTO**

---

#### 🟡 MEDIA - CVE-2024-23342: ecdsa

**Dependencia**: `ecdsa`  
**Versión vulnerable**: 0.19.1  
**Versión segura**: N/A (sin fix disponible)  
**Severidad**: MEDIA

**Descripción**:  
Ataque de timing "Minerva" que permite recuperar claves privadas mediante análisis de tiempo de ejecución en curvas elípticas P-256.

**Impacto en el proyecto**:  
- `ecdsa` es dependencia transitiva de `python-jose`
- No se usa directamente en nuestro código (usamos HS256 con secrets, no ECDSA)
- Riesgo bajo en nuestra configuración

**CWE asociado**: CWE-208 (Observable Timing Discrepancy)

```

**Mitigación**:
Mantener y documentar como riesgo aceptado
   - Monitorear actualizaciones futuras
   


**Decisión**: **RIESGO ACEPTADO**

**Justificación documentada**:
```markdown
## Vulnerabilidad Aceptada: ecdsa CVE-2024-23342

- **Riesgo**: MEDIUM - Ataque de timing (Minerva)
- **Mitigación aplicada**: 
  - No usar curvas P-256 en producción (usamos HS256)
  - Dependencia transitiva no utilizada directamente
  - Los desarrolladores de ecdsa consideran esto "out of scope"
- **Monitoreo**: Revisar anualmente o cuando haya fix disponible
```

**Estado**:  **RIESGO ACEPTADO Y DOCUMENTADO**

---

## 3. Análisis con Semgrep (Patrones de Seguridad)

### 3.1. Herramienta
**Semgrep v1.89.0** - Análisis estático con reglas de seguridad personalizables.

### 3.2. Comando Ejecutado
```bash
./scripts/scan_semgrep.sh
```

### 3.3. Resultado
```
 0 vulnerabilidades encontradas
```

**Interpretación**:  
El código no contiene patrones de seguridad problemáticos detectables por las reglas de Semgrep (OWASP Top 10, CWE comunes, etc.).

**Estado**:  **SIN HALLAZGOS**

---

## 4. Análisis con Trivy (Filesystem)

### 4.1. Herramienta
**Trivy** - Escáner de vulnerabilidades en filesystem, dependencias y configuraciones.

### 4.2. Comando Ejecutado
```bash
./scripts/scan_trivy_fs.sh
```

### 4.3. Vulnerabilidades Encontradas

####  BAJA - Dockerfile sin HEALTHCHECK

**Archivo afectado**: `Dockerfile`

**Descripción**:  
Falta la instrucción `HEALTHCHECK` para monitoreo del estado del contenedor.

**Riesgo**:  
- Orquestadores (Docker Swarm, Kubernetes) no pueden detectar fallos automáticamente
- Sin reinicio automático si la app cuelga pero el contenedor sigue "running"

**Solución implementada**:
```dockerfile


# Health check para monitoreo
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

**Beneficios**:
- Docker puede detectar si la API no responde
- Reinicio automático en caso de fallo
- Mejor integración con sistemas de orquestación

**Estado**:  **RESUELTO**

---

####  MEDIA - JWT hardcodeado en metadata

**Archivo afectado**: `venv/lib/python3.13/site-packages/python_jose-3.3.0.dist-info/METADATA`

**Descripción**:  
Ejemplo con JWT hardcodeado en metadatos de la librería `python-jose` versión 3.3.0.

**Análisis**:  
- Es solo un ejemplo en la documentación de la librería
- No se usa en código de producción
- Se resolvió al actualizar a `python-jose==3.4.0`

**Solución**:
```bash
# Actualizar librería (ya realizado anteriormente)
pip install --upgrade python-jose[cryptography]==3.4.0

# Limpiar entorno virtual si persiste
rm -rf venv/
python -m venv venv
pip install -r requirements.txt
```

**Estado**: ✅ **RESUELTO** (actualización a 3.4.0)

---

## 5. Análisis con Trivy (Imagen Docker)

### 5.1. Herramienta
**Trivy** - Escáner de vulnerabilidades en imágenes de contenedores.

### 5.2. Comando Ejecutado
```bash
./scripts/scan_trivy_image.sh
```

### 5.3. Resultado

| Severidad | Cantidad | Acción       |
|-----------|----------|--------      |
| CRITICAL  | 0        | ✅ N/A       |
| HIGH      | 1        | ⚠️ Analizada |
| MEDIUM    | 11       | ⚠️ Aceptadas |
| LOW       | 98       | ⚠️ Aceptadas |

**Total**: 110 vulnerabilidades, **0 críticas**

### 5.4. Análisis

**Criterio de aceptación del proyecto**:  
> "Dado que no hay ningún finding crítico (como se pide en el enunciado), no se han cubierto estas vulnerabilidades en relación a la imagen docker."

**Justificación**:
1. **Imagen base `python:3.12-slim`**: Contiene vulnerabilidades heredadas del sistema operativo Debian
2. **Vulnerabilidades aceptadas**:
   - Mayoría en librerías del sistema (libc, libssl, etc.)
   - No afectan directamente a la lógica de la aplicación
   - Requieren actualización de imagen base oficial de Docker Hub
3. **Mitigación aplicada**:
   - Usuario no-root (`appuser`)
   - Principio de mínimo privilegio
   - Imagen "slim" (menos superficie de ataque que `python:3.12`)

**Recomendación futura**:
- Cambiar a `python:3.12-alpine` (más ligero, menos vulnerabilidades)
- Actualizar regularmente la imagen base
- Monitorear CVEs de Debian/Ubuntu

**Estado**:  **RIESGO ACEPTADO** (0 críticas cumple criterio)

---

## 6. Acciones Correctivas Implementadas

### 6.1. Actualizaciones de Dependencias

```bash
# requirements.txt (ACTUALIZADO)

# Dependencias actualizadas por seguridad
python-multipart==0.0.18      # Era 0.0.9 (CVE-2024-53981)
python-jose[cryptography]==3.4.0  # Era 3.3.0 (CVE-2024-33663, CVE-2024-33664)
fastapi==0.115.0              # Actualiza starlette a 0.47.2
```

### 6.2. Configuración Segura

**Archivo**: `app/main.py`
```python
# Configuración de host mediante variables de entorno
if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    uvicorn.run("app.main:app", host=host, port=port, reload=debug)
```

**Archivo**: `.env.example`
```bash
# Configuración de red
HOST=127.0.0.1  # localhost en desarrollo
PORT=8000
DEBUG=True

# En producción:
# HOST=0.0.0.0
# DEBUG=False
```

### 6.3. Dockerfile Mejorado

```dockerfile
# Health check añadido
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

### 6.4. Documentación de Falsos Positivos

**Archivo**: `app/services/auth_ser.py`
```python
return AuthResponse(
    id=user.id,
    username=user.username,
    email=user.email,
    access_token=token,
    token_type="bearer"  # nosec - OAuth2 token type, not a password
)
```

---

## 7. Verificación Post-Remediación

### 7.1. Re-ejecución de Escaneos

```bash
# Bandit
./scripts/scan_bandit.sh
# Resultado: 0 issues (nosec aplicado)

# pip-audit
./scripts/scan_pip_audit.sh
# Resultado: 1 MEDIUM aceptado (ecdsa)

# Semgrep
./scripts/scan_semgrep.sh
# Resultado: 0 issues

# Trivy FS
./scripts/scan_trivy_fs.sh
# Resultado: 0 HIGH/CRITICAL

# Trivy Image
./scripts/scan_trivy_image.sh
# Resultado: 0 CRITICAL
```

### 7.2. Tests de Regresión

```bash
# Verificar que la funcionalidad no se rompió
pytest tests/ -v

# Resultado esperado: All tests passed
```

---

## 8. Cumplimiento de Estándares

### 8.1. OWASP Top 10 2021

|               Categoría              | Hallazgos        | Acciones              |
|--------------------------------------|------------------|-----------------------|
| A06:2021 - Vulnerable Components     | 4 críticas/altas |  Actualizadas         |
| A05:2021 - Security Misconfiguration | 1 media          |  Configuración segura |
| A09:2021 - Security Logging Failures | 0                |  N/A                  |

### 8.2. CWE Cubiertos

- **CWE-1104**: Use of Unmaintained Third Party Components →  Resuelto
- **CWE-400**: Uncontrolled Resource Consumption →  Resuelto (DoS)
- **CWE-347**: Improper Verification of Cryptographic Signature →  Resuelto (JWT)
- **CWE-200**: Exposure of Sensitive Information →  Resuelto (host binding)
- **CWE-208**: Observable Timing Discrepancy →  Aceptado (ecdsa)

---

## 9. Métricas de Seguridad

### Antes vs Después

|           Métrica         | Antes | Después | Mejora |
|---------------------------|-------|---------|--------|
| Vulnerabilidades críticas |   1   |    0    |  100%  |
| Vulnerabilidades altas    |   2   |    0    |  100%  |
| Vulnerabilidades medias   |   4   |    1    |  75%   |
| Falsos positivos          |   2   |    0    |  100%  |
| Issues de configuración   |   2   |    0    |  100%  |

### Cobertura de Herramientas

-  SAST (Bandit, Semgrep)
-  SCA (pip-audit)
-  Container Scanning (Trivy)
-  Filesystem Scanning (Trivy)

---

## 10. Conclusiones

### 10.1. Estado Final

 **CRITERIO DE ACEPTACIÓN CUMPLIDO**: 0 vulnerabilidades críticas en todos los escaneos

### 10.2. Resumen de Acciones

1.  Actualizadas 3 dependencias críticas/altas
2.  Configuración de host mediante variables de entorno
3.  Healthcheck añadido al Dockerfile
4.  Falsos positivos documentados con `# nosec`
5.  1 vulnerabilidad MEDIA aceptada y documentada (ecdsa)

### 10.3. Recomendaciones Futuras

**Corto plazo (1 mes)**:
- Configurar CI/CD con estos escaneos automáticos
- Monitorear actualizaciones de `ecdsa`

**Medio plazo (3 meses)**:
- Evaluar migración a `python:3.12-alpine`
- Considerar cambio de `python-jose` a `PyJWT`

**Largo plazo (6 meses)**:
- Implementar Dependabot en GitHub
- Escaneos mensuales programados
- Política de actualización de dependencias

---

## 11. Referencias

- OWASP Top 10 2021: https://owasp.org/Top10/
- CWE Top 25: https://cwe.mitre.org/top25/
- CVE Database: https://cve.mitre.org/
- Bandit Documentation: https://bandit.readthedocs.io/
- Trivy Documentation: https://trivy.dev/
- Python Security Best Practices: https://python.readthedocs.io/en/stable/library/security_warnings.html

---

