from datetime import datetime


class Medicamento:
    """
    Catalogo + inventario unificados (ver sugerencias sobre el ER: la tabla
    INVENTARIO del diagrama se fusiona aqui para simplificar el control de stock).
    RN-24/RN-25/RN-26: stock nunca negativo y alerta al llegar al minimo.
    """

    def __init__(self, nombre_comercial: str, nombre_generico: str, presentacion: str,
                 stock: int, stock_minimo: int, precio_compra: float, precio_venta: float,
                 id: int = None):
        if not nombre_comercial or not nombre_generico:
            raise ValueError("El medicamento requiere nombre comercial y generico.")
        if stock < 0 or stock_minimo < 0:
            raise ValueError("El stock y el stock minimo no pueden ser negativos.")
        self.id = id
        self.nombre_comercial = nombre_comercial
        self.nombre_generico = nombre_generico
        self.presentacion = presentacion
        self.stock = stock
        self.stock_minimo = stock_minimo
        self.precio_compra = precio_compra
        self.precio_venta = precio_venta
        self.fecha_actualizacion = datetime.now()

    def hay_stock_suficiente(self, cantidad: int) -> bool:
        return cantidad <= self.stock

    def descontar_stock(self, cantidad: int) -> None:
        """RN-23/RN-24/RN-25: descuenta al emitir una receta; nunca queda negativo."""
        if cantidad <= 0:
            raise ValueError("La cantidad a descontar debe ser mayor a cero.")
        if not self.hay_stock_suficiente(cantidad):
            raise ValueError(
                f"Stock insuficiente de {self.nombre_comercial}: disponible {self.stock}, solicitado {cantidad}."
            )
        self.stock -= cantidad
        self.fecha_actualizacion = datetime.now()

    def reponer_stock(self, cantidad: int) -> None:
        if cantidad <= 0:
            raise ValueError("La cantidad a reponer debe ser mayor a cero.")
        self.stock += cantidad
        self.fecha_actualizacion = datetime.now()

    def requiere_alerta_abastecimiento(self) -> bool:
        # RN-26
        return self.stock <= self.stock_minimo

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre_comercial": self.nombre_comercial,
            "nombre_generico": self.nombre_generico,
            "presentacion": self.presentacion,
            "stock": self.stock,
            "stock_minimo": self.stock_minimo,
            "precio_compra": self.precio_compra,
            "precio_venta": self.precio_venta,
            "fecha_actualizacion": self.fecha_actualizacion.isoformat(),
            "alerta_abastecimiento": self.requiere_alerta_abastecimiento(),
        }
