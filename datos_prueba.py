import pandas as pd

meses = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

mensual = {
    "Mes": meses,
    "Ingresos": [42000, 38500, 51000, 47500, 53000, 61000,
                 58500, 62000, 55000, 67000, 72000, 85000],
    "Unidades": [280, 245, 340, 315, 355, 420,
                 390, 425, 368, 450, 490, 580],
    "Costos":   [26000, 24000, 31000, 29000, 32000, 37000,
                 35500, 38000, 33500, 41000, 44000, 52000],
}

categorias = {
    "Categoria": ["Electronica", "Ropa", "Hogar", "Deportes", "Alimentos"],
    "Ingresos":  [285000, 142000, 98000, 76000, 91500],
    "Unidades":  [1850, 2340, 980, 1120, 3170],
    "Margen":    [34.2, 28.5, 31.7, 29.8, 22.4],
}

with pd.ExcelWriter("ventas_2024.xlsx") as writer:
    pd.DataFrame(mensual).to_excel(writer, sheet_name="Mensual", index=False)
    pd.DataFrame(categorias).to_excel(writer, sheet_name="Categorias", index=False)

print("Archivo 'ventas_2024.xlsx' creado.")
