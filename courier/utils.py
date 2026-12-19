from datetime import datetime

SEDES = ["Lima", "Arequipa", "Cusco", "Piura", "Trujillo"]

def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
