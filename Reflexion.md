# GA5-AA1-EV01 · Persistencia de datos

1. **¿Qué pasó con los productos?** Al reiniciar la API de la Guía 3, la lista se volvió a inicializar con los productos de ejemplo. Los nuevos se habían agregado a una lista en la memoria del proceso. Al terminar ese proceso, se perdió esa lista modificada.
2. **¿Qué consecuencias tendría?** En un banco podrían perderse registros de transferencias y descuadrarse saldos. En una EPS podrían desaparecer citas agendadas. En una tienda podrían perderse pedidos y quedar mal registrado el inventario. En los tres casos sería difícil reconstruir lo ocurrido y atender reclamos.
3. **¿Qué deben recordar otras aplicaciones?** WhatsApp necesita conservar mensajes e historial. Google Maps guarda lugares favoritos. Una aplicación bancaria conserva movimientos y saldos entre sesiones.
4. **¿Por qué no basta un JSON o un archivo plano?** Si dos solicitudes leen y sobrescriben el mismo archivo, una puede perder la actualización de la otra. También habría que programar manualmente reglas como impedir que un producto apunte a una categoría inexistente. SQLite ofrece transacciones y llaves foráneas para manejar estos casos.
