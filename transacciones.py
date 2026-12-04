from contextlib import contextmanager


# El decorador se encarga de coordinar el código antes, durante y después del bloque `with` mediante las instrucciones `yield`, commit y rollback.
@contextmanager
def transaccion(conexion):
    # Comienza una nueva transacción en la conexión a la base de datos.
    conexion.start_transaction()
    try:
        # Crea un cursor que devuelve cada fila como un diccionario. Por eso, una fila puede leerse, por ejemplo, como fila["nombre"]. El `with` también se ocupa de cerrar el cursor al terminar el bloque.
        
        with conexion.cursor(dictionary=True) as cursor:
            # Entrega el cursor al código que está dentro del bloque `with`. La función queda pausada aquí hasta que ese bloque termina.
            yield cursor

        # Si el bloque terminó sin errores, confirma definitivamente los cambios realizados en la base de datos.
        conexion.commit()
    except BaseException:
        
        # Si ocurre cualquier excepción, deshace todos los cambios de esta transacción para evitar dejar la base de datos en un estado parcial.
        
        conexion.rollback()

        # Vuelve a lanzar el mismo error para que el código que llamó a la función pueda detectarlo o mostrarlo.
        raise
