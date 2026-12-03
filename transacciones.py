from contextlib import contextmanager


@contextmanager
def transaccion(conexion):
    conexion.start_transaction()
    try:
        with conexion.cursor(dictionary=True) as cursor:
            yield cursor
        conexion.commit()
    except BaseException:
        conexion.rollback()
        raise
