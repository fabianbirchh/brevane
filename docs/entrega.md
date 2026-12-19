# Entrega

Sábado 19 de diciembre de 2026. Normas completas en [reto/04-rules-and-submission.md](reto/04-rules-and-submission.md) y [reto/05-judging-and-scoring.md](reto/05-judging-and-scoring.md).

## Horario

| Hora | Qué |
|---|---|
| 12:30 - 13:00 | Comida |
| 17:00 | Dejar de cambiar código (recomendado) |
| **17:30** | **Cierra la entrega en BuilderBase** |
| 19:00 | Final con los 8-10 mejores: 3 min de demo y 2 de preguntas |
| 20:35 | Premios |

## Qué se entrega

- [ ] Nombre del equipo
- [ ] Repo público, con los enlaces y el diagrama al principio del `README.md`
- [ ] URL de la app, online y sin login
- [ ] Enlace a la demo, que se abra sin pedir permiso
- [ ] Diagrama de cómo hemos construido con IA: en el `README.md` y subido aparte en BuilderBase

## Cómo puntúan

| Puntos | Criterio | En la práctica |
|---|---|---|
| 35 | Demo, claridad y prueba en vivo | Que el jurado lo pruebe en un clic, con datos de Brévane |
| 30 | Valor de negocio | Que se pueda usar el lunes sin contratar a nadie |
| 25 | Creatividad | Cambiar cómo trabaja la empresa, no solo informar |
| 10 | Diagrama y arquitectura | Que coincida con el código y sepamos explicarlo los dos |

En la charla de apertura pidieron también vender el producto a la CEO durante los 3 minutos, con precio y contrato. No hemos podido leer en la diapositiva si puntúa: hay que preguntarlo.

## Qué descalifica

- Que solo funcione en localhost.
- Resultados falsos o escritos a mano que parezcan reales.
- Código escrito antes de las 10:00 de hoy.
- No saber explicar lo que hemos hecho.

## Qué suele perder, según ellos

- Un chatbot sobre los archivos.
- Un panel que solo enseña problemas.
- Pantallas de ingeniero para un técnico que conduce una furgoneta.

## Antes de construir

- [ ] Leer los dos [entender-brevane.md](entender-brevane.md)
- [ ] Clave de Claude en `.env` y en el servidor
- [ ] Los dos en el mismo equipo de BuilderBase
- [ ] Repo en GitHub, con permiso de escritura para los dos
- [ ] Decidir qué problema resolvemos y para quién
- [ ] Publicar una primera versión vacía, para no descubrir problemas a las 17:00

## Comprobación final

```bash
python3 scripts/check_submission.py --url https://LA-URL
```

Después, abrir la URL en una ventana de incógnito y en un móvil.
