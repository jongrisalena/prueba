import logging # Importa el módulo estándar de logging de Python
import sys # Importa el módulo sys para acceso a streams del sistema
import os # Importa el módulo os para operaciones del sistema

''' Configuración del sistema centralizado de logging, guarda los logs en un archivo y los muestra en la terminal'''

def setup_logging():
    
    """
    Configura el sistema de logging de la aplicación.
    
    Esta función:
    1. Crea un formato para los mensajes de log
    2. Configura un handler para consola (stdout)
    3. Configura un handler para archivo (en /tmp/app.log)
    4. Establece el nivel de log a INFO
    5. Inicializa el sistema con un mensaje informativo
    
    Returns:
        None
    """
    
    # Define el formato de los mensajes de log
    # %(asctime)s: Marca de tiempo
    # %(levelname)s: Nivel del log (INFO, ERROR, etc.)
    # %(message)s: Mensaje del log
    formato=logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    console=logging.StreamHandler(sys.stdout) # Crea un handler para mostrar logs en la consola (stdout)
    console.setFormatter(formato) # Aplica el formato definido al handler de consola
    
    # Crea un handler para guardar logs en un archivo, /tmp es un directorio temporal con permisos de escritura universal
    archivo=logging.FileHandler('/tmp/app.log', encoding='utf-8') # Encoding para caracteres especiales
    archivo.setFormatter(formato) # Aplica el mismo formato al handler de archivo
    
    logger=logging.getLogger() # Obtiene el logger raíz (principal) de la aplicación
    logger.setLevel(logging.INFO)  # Establece el nivel mínimo de severidad para los logs, muestra mensajes INFO, WARNING, ERROR y CRITICAL
    
    # Añade los handlers configurados al logger
    logger.addHandler(console) # Los logs se mostrarán en consola
    logger.addHandler(archivo) # Los logs se guardarán en archivo
    
    # Registra un mensaje inicial diciendo que el sistema de logging ha comenzado
    logging.info("Sistema de logging iniciado")
