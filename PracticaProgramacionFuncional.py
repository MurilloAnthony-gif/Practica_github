from functools import reduce
from typing import Any, Callable, NamedTuple, Tuple

# 1. ESTRUCTURAS INMUTABLES

class Estudiante(NamedTuple):
    id_estudiante: str
    nombre: str
    carrera: str
    notas: Tuple[float, ...]  
    asistencia: float         


class ResultadoAcademico(NamedTuple):
    estudiante: Estudiante
    nota_final: float
    estado: str
    categoria: str

# 2. DATOS ORIGINALES INMUTABLES 

PONDERACIONES: Tuple[float, ...] = (0.20, 0.25, 0.25, 0.30)

IDS: Tuple[str, ...] = ("EST-01", "EST-02", "EST-03", "EST-04", "EST-05", "EST-06")
NOMBRES: Tuple[str, ...] = (
    "Ana Torres",
    "Carlos Mendoza",
    "Lucía Paredes",
    "Diego Vera",
    "Sofía Castro",
    "Mateo Zambrano",
)
CARRERAS: Tuple[str, ...] = (
    "Ingeniería en Software",
    "Ciencias de la Computación",
    "Tecnologías de la Información",
    "Ingeniería en Software",
    "Ciencias de la Computación",
    "Tecnologías de la Información",
)
NOTAS_ESTUDIANTES: Tuple[Tuple[float, ...], ...] = (
    (9.0, 9.5, 9.2, 9.4),
    (6.5, 7.0, 6.8, 7.2),
    (5.0, 5.5, 6.0, 5.8),
    (8.5, 8.0, 8.8, 9.0),
    (9.8, 9.6, 10.0, 9.7),
    (7.5, 7.2, 7.0, 6.8),
)
ASISTENCIAS: Tuple[float, ...] = (95.0, 82.0, 68.0, 90.0, 98.0, 72.0)

# 3. FUNCIONES PURAS

def construir_estudiantes(
    ids: Tuple[str, ...],
    nombres: Tuple[str, ...],
    carreras: Tuple[str, ...],
    notas: Tuple[Tuple[float, ...], ...],
    asistencias: Tuple[float, ...],
) -> Tuple[Estudiante, ...]:
    
    return tuple(
        map(
            lambda datos: Estudiante(*datos),
            zip(ids, nombres, carreras, notas, asistencias),
        )
    )


def calcular_nota_final(
    notas: Tuple[float, ...],
    ponderaciones: Tuple[float, ...],
) -> float:
    
    productos = map(lambda par: par[0] * par[1], zip(notas, ponderaciones))
    total = reduce(lambda acc, val: acc + val, productos, 0.0)
    return round(total, 2)


def determinar_estado(
    nota_final: float,
    asistencia: float,
    nota_minima: float = 7.0,
    asistencia_minima: float = 75.0,
) -> str:
    
    if nota_final >= nota_minima and asistencia >= asistencia_minima:
        return "Aprobado"
    if nota_final >= nota_minima and asistencia < asistencia_minima:
        return "Reprobado (Asistencia)"
    return "Reprobado"


def clasificar_rendimiento(nota_final: float) -> str:
    
    if nota_final >= 9.0:
        return "Excelente"
    if nota_final >= 8.0:
        return "Muy Bueno"
    if nota_final >= 7.0:
        return "Bueno"
    return "Insuficiente"


def calcular_promedio_general(resultados: Tuple[ResultadoAcademico, ...]) -> float:
    
    if not resultados:
        return 0.0
    suma = reduce(
        lambda acc, nota: acc + nota,
        map(lambda r: r.nota_final, resultados),
        0.0,
    )
    return round(suma / len(resultados), 2)


def formatear_resultado(resultado: ResultadoAcademico) -> str:
    
    est = resultado.estudiante
    return (
        f"{est.id_estudiante} | {est.nombre:<16} | {est.carrera:<30} | "
        f"Nota: {resultado.nota_final:>5.2f} | Asist.: {est.asistencia:>5.1f}% | "
        f"{resultado.categoria:<12} | {resultado.estado}"
    )


def formatear_tabla(resultados: Tuple[ResultadoAcademico, ...]) -> str:
    
    if not resultados:
        return "(Sin registros)"
    return "\n".join(map(formatear_resultado, resultados))


# 4. FUNCIONES DE ORDEN SUPERIOR

def crear_evaluador(
    ponderaciones: Tuple[float, ...],
) -> Callable[[Estudiante], ResultadoAcademico]:
   
    def evaluar(estudiante: Estudiante) -> ResultadoAcademico:
        nota_final = calcular_nota_final(estudiante.notas, ponderaciones)
        return ResultadoAcademico(
            estudiante=estudiante,
            nota_final=nota_final,
            estado=determinar_estado(nota_final, estudiante.asistencia),
            categoria=clasificar_rendimiento(nota_final),
        )
    return evaluar


def crear_filtro_nota_minima(
    minimo: float,
) -> Callable[[ResultadoAcademico], bool]:
   
    return lambda resultado: resultado.nota_final >= minimo


def aplicar_pipeline(datos: Any, *operaciones: Callable[[Any], Any]) -> Any:
    
    return reduce(lambda acumulado, funcion: funcion(acumulado), operaciones, datos)


def obtener_extremo(
    resultados: Tuple[ResultadoAcademico, ...],
    comparador: Callable[[ResultadoAcademico, ResultadoAcademico], ResultadoAcademico],
) -> ResultadoAcademico:
    
    if not resultados:
        raise ValueError("La tupla de resultados no puede estar vacía.")
    return reduce(comparador, resultados)


def formatear_metricas(
    resultados: Tuple[ResultadoAcademico, ...],
    metricas: Tuple[Tuple[str, Callable[[Tuple[ResultadoAcademico, ...]], Any]], ...],
) -> str:
    
    lineas = map(lambda item: f"- {item[0]}: {item[1](resultados)}", metricas)
    return "\n".join(lineas)

# 5. FUNCIONES DE PRIMERA CLASE

mayor_nota: Callable[[ResultadoAcademico, ResultadoAcademico], ResultadoAcademico] = (
    lambda a, b: a if a.nota_final >= b.nota_final else b
)

menor_nota: Callable[[ResultadoAcademico, ResultadoAcademico], ResultadoAcademico] = (
    lambda a, b: a if a.nota_final <= b.nota_final else b
)

filtrar_aprobados: Callable[
    [Tuple[ResultadoAcademico, ...]], Tuple[ResultadoAcademico, ...]
] = lambda resultados: tuple(filter(lambda r: r.estado == "Aprobado", resultados))

filtrar_reprobados: Callable[
    [Tuple[ResultadoAcademico, ...]], Tuple[ResultadoAcademico, ...]
] = lambda resultados: tuple(filter(lambda r: r.estado != "Aprobado", resultados))

ordenar_por_nota_desc: Callable[
    [Tuple[ResultadoAcademico, ...]], Tuple[ResultadoAcademico, ...]
] = lambda resultados: tuple(
    sorted(resultados, key=lambda r: r.nota_final, reverse=True)
)

METRICAS_ACADEMICAS: Tuple[
    Tuple[str, Callable[[Tuple[ResultadoAcademico, ...]], Any]], ...
] = (
    ("Total de estudiantes", len),
    ("Promedio general", calcular_promedio_general),
    ("Estudiantes aprobados", lambda res: len(filtrar_aprobados(res))),
    ("Estudiantes reprobados", lambda res: len(filtrar_reprobados(res))),
    (
        "Mejor calificación",
        lambda res: (
            f"{obtener_extremo(res, mayor_nota).estudiante.nombre} "
            f"({obtener_extremo(res, mayor_nota).nota_final:.2f})"
        ),
    ),
    (
        "Menor calificación",
        lambda res: (
            f"{obtener_extremo(res, menor_nota).estudiante.nombre} "
            f"({obtener_extremo(res, menor_nota).nota_final:.2f})"
        ),
    ),
)

# 6. PUNTO DE ENTRADA 

def main() -> None:
    
    estudiantes = construir_estudiantes(
        IDS, NOMBRES, CARRERAS, NOTAS_ESTUDIANTES, ASISTENCIAS
    )

    
    evaluar = crear_evaluador(PONDERACIONES)
    resultados = tuple(map(evaluar, estudiantes))

    
    ranking_aprobados = aplicar_pipeline(
        resultados,
        filtrar_aprobados,
        ordenar_por_nota_desc,
    )

    es_excelente = crear_filtro_nota_minima(9.0)
    cuadro_honor = aplicar_pipeline(
        resultados,
        filtrar_aprobados,
        lambda res: tuple(filter(es_excelente, res)),
        ordenar_por_nota_desc,
    )

    reprobados = aplicar_pipeline(
        resultados,
        filtrar_reprobados,
        ordenar_por_nota_desc,
    )

    assert estudiantes == construir_estudiantes(
        IDS, NOMBRES, CARRERAS, NOTAS_ESTUDIANTES, ASISTENCIAS
    )

    print(" REPORTE GENERAL DE CALIFICACIONES DE LA FCI ")
    print(formatear_tabla(resultados))
    print("\n ESTADÍSTICAS DEL GRUPO ")
    print(formatear_metricas(resultados, METRICAS_ACADEMICAS))
    print("\n RANKING DE APROBADOS ")
    print(formatear_tabla(ranking_aprobados))
    print("\n CUADRO DE HONOR (NOTA >= 9.0) ")
    print(formatear_tabla(cuadro_honor))
    print("\n ESTUDIANTES REPROBADOS ")
    print(formatear_tabla(reprobados))


if __name__ == "__main__":
    main()