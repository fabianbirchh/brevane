# Entender Brévane

Qué empresa es, cómo trabaja, qué datos hay y qué muestran. Aquí no se propone ninguna solución.

Las cifras son de los últimos 12 meses (1/12/2025 a 30/11/2026) salvo que se diga otra cosa. Todas salen de [cifras.md](cifras.md), que se genera con `python3 analysis/cifras.py`. La empresa y sus datos son ficticios.

## 1. La empresa en un minuto

Brévane Froid & Cuisine instala, mantiene y repara frigoríficos, cámaras, hornos y lavavajillas de restaurantes, cafés, panaderías, hoteles y supermercados. Son 150 personas en dos sedes.

| Año | Qué pasó |
|---|---|
| 1994 | Se funda en Gennevilliers, al lado de París |
| 2015 | Marion Kone, hija del fundador, pasa a dirigirla |
| 2023 | Compra Rhône Froid Service, en Vénissieux (Lyon), con un préstamo de 3,2 M€. Los sistemas nunca se unen |
| 2025 | Pierde 410.000 € |
| 30/9/2026 | El banco no renueva el descubierto de 800.000 € |
| 14/10/2026 | Entra en *procédure de sauvegarde*: un tribunal congela sus deudas y vigila el gasto |
| 30/6/2027 | Fecha límite para presentar un plan creíble |

**Las ventas suben y el resultado baja.** De 2024 a 2026 pasa de 12,2 a 14,2 M€ de ventas, y de perder 180.000 € a perder 660.000 € (previsión).

### Lo que no pueden hacer
- Contratar, sustituir bajas ni coger más temporales sin permiso de la administradora judicial.
- Despedir: es un compromiso de la CEO.
- Invertir más de 10.000 € sin permiso.

Necesitan mejorar **cerca de 1 M€ al año** y tener caja en el primer semestre de 2027.

## 2. Cómo gana dinero

Facturas de los últimos 12 meses, 14,5 M€ sin IVA:

| Tipo | Importe | Parte |
|---|---|---|
| Instalaciones | 4,8 M€ | 33 % |
| Visitas: averías, segundas visitas y controles | 4,4 M€ | 30 % |
| Anticipos | 1,9 M€ | 13 % |
| Contratos de mantenimiento | 1,8 M€ | 13 % |
| Venta de equipos | 1,3 M€ | 9 % |
| Reparaciones grandes | 0,3 M€ | 2 % |

### Los contratos deciden qué se cobra

| | Sin contrato | Essentiel | Confort | Premium |
|---|---|---|---|---|
| Precio al año | – | 480 € + 60 €/equipo | 890 € + 110 €/equipo | 1.450 € + 190 €/equipo |
| Desplazamiento | Se cobra | Incluido | Incluido | Incluido |
| Mano de obra | Se cobra | Se cobra | Incluida | Incluida |
| Piezas | Se cobran | Se cobran | Se cobran | Incluidas |
| Plazo prometido | – | 48 h laborables | 24 h laborables | 4 h en urgencias P1 |
| Visitas preventivas | – | 1 al año | 2 al año | 2 al año |
| Contratos activos | – | 540 | 528 | 255 |

Tarifa sin contrato: desplazamiento 79 € en París y 69 € en Lyon; hora de trabajo 92 € y 86 €, por medias horas y con una hora mínima; control de fugas 145 € y 135 €.

### Cuatro reglas que importan
1. **Seis semanas:** una visita que no se factura en ese plazo ya no se factura nunca.
2. **Segunda visita:** el desplazamiento no se cobra nunca. La mano de obra, solo a quien no tiene contrato.
3. **Renovación:** los contratos firmados desde 2023 terminan si el cliente no firma la renovación. Los anteriores se renuevan solos.
4. **Garantía del fabricante:** hay 60 días para reclamar. Devuelve el precio de la pieza y 65 € de mano de obra.

## 3. Dos empresas en una

| | París (Gennevilliers) | Lyon (Vénissieux) |
|---|---|---|
| Técnicos en ruta | 44 | 18 |
| Clientes | Sellsy, códigos `CLI-…` | EBP, códigos `411LY…` |
| Facturas | Sage 100 | EBP |
| Partes de trabajo | App móvil desde el 2/6/2025 | Papel, copiado a Excel 9 días después de media |
| De la visita a la factura | 2 días (17,5 con papel) | 17 días |
| Planificación | App, Teams y teléfono | Excel, pizarra y WhatsApp |
| Quién ve los contratos | La gestora está aquí | "No siempre los vemos" |

El cambio de 17,5 a 2 días en París se ve justo con la llegada de la app. Lyon sigue como París antes de 2025.

## 4. Qué pasa cuando se rompe una nevera

```mermaid
flowchart TD
  A["El cliente llama, escribe o manda WhatsApp"] --> B["Atención al cliente busca la ficha<br>y crea el aviso (4 min)"]
  B --> C["Mira si tiene contrato<br>en varios sitios (1-2 min)"]
  C --> D["El planificador elige técnico<br>a ojo, sin reglas escritas"]
  D --> E{"¿Lo arregla?"}
  E -- "Sí: 68 %" --> F["Parte: app en París, papel en Lyon"]
  E -- "Falta una pieza o no sabe la causa" --> G["Pedir pieza y volver otro día"]
  E -- "No compensa repararlo" --> H["Pedir un presupuesto"]
  G --> F
  F --> I["La oficina aplica el contrato y factura"]
  I --> J["El cliente paga, o se le reclama"]
```

### Dónde se atasca
1. **Entrada.** Se pierde el 15 % de las llamadas, y el 33 % los lunes de 8 a 10. De las llamadas con motivo anotado, el 27 % son para saber cómo va una visita.
2. **Contrato.** No hay un sitio único donde mirarlo. En Lyon se cobró de más a clientes con contrato en 320 facturas, unos 48.000 €.
3. **Asignación.** Las urgencias Premium se atienden en 4 horas el 33 % de las veces, igual que las de quien no tiene contrato. El plazo prometido no se nota.
4. **Reparación.** 4.031 averías se pararon por falta de una pieza. El kit de las furgonetas es de 2019.
5. **Segunda visita.** Fueron 5.744, con al menos 8.900 horas. Lyon no apunta el viaje, así que son más.
6. **Parte.** En Lyon hay hojas que tardan hasta 69 días en copiarse, y la planificadora dice que algunas no vuelven nunca.
7. **Factura.** Se perdieron 131.000 € en visitas sin facturar (82.000 en Lyon). Hay otros 64.000 € a tiempo, aunque parte es el retraso normal.
8. **Piezas de Lyon.** En 382 partes el técnico escribió que cambió una pieza y no se cobró: 72.000 €.
9. **Cobro.** Hay 1,9 M€ vencidos, de los que 0,9 M€ llevan más de 90 días. Reclama una sola persona, factura a factura.

## 5. Otros problemas fuera de la avería

- **Contratos caducados.** 223 en dos años, que valían 306.000 € al año. En 138 no hay ningún correo de renovación. Cuidado: ese correo también falta en contratos que sí se renovaron.
- **Preventivas.** Se hicieron 1.568 de las 1.911 prometidas. 118 clientes con contrato no recibieron ninguna.
- **Garantías.** No se reclamaron 99 de 139 piezas: 23.000 €. Nadie tiene asignado detectarlas.
- **Presupuestos.** Tardan 8 días de media (mediana, 6). Si salen en 2 días o menos se acepta el 42 %; en 11 o más, el 26 %. Es una relación, no demuestra que el retraso sea la causa.
- **Posibles contratos nuevos.** 1.911 clientes tuvieron 3 averías o más en un año y no tienen contrato. El comercial dice que no los ve.
- **Control de fugas obligatorio.** En locales sin contrato que ya visitamos hay 3.110 equipos sin control al día. Serían 446.000 € si todos aceptaran, que no pasará. En 1.726 no consta ningún control: puede que lo haga otra empresa.
- **Conocimiento.** "No hay base de averías. Todo está en la cabeza de los veteranos." Diez técnicos se han ido en dos años.

## 6. Lo que dicen y lo que muestran los datos

| Quién | Dice | Datos | |
|---|---|---|---|
| CEO (`01`) | Se factura todo lo que se hace | 131.000 € al año sin facturar | Falso |
| Operaciones (`03`) | 80 % resuelto a la primera | 68 % | Falso |
| Planificador de París (`06`) | 9 de cada 10 a la primera | 68,5 % en París | Falso |
| Acta de septiembre | 1 de cada 5 averías necesita otra visita | Más de 1 de cada 3 | Se queda corta |
| Director de Lyon (`15`) | La mitad de segundas visitas que París | 37 % Lyon, 36 % París | Falso |
| Director de Lyon (`15`) | Lyon es más rentable | No hay costes por sede | No se puede comprobar |
| Director financiero (`02`) | Se cobra a unos 50 días | 72 días | Falso |
| Comercial (`12`) | Los presupuestos salían en 48 h | Solo el 17,5 % sale en 2 días | Ya no es cierto |
| Atención al cliente (`04`) | Los lunes se pierde 1 de cada 3 llamadas | 33 % | Cierto |
| Atención al cliente (`04`) | La mitad de las llamadas son para saber cuándo llega el técnico | 27 % de las que tienen motivo; otro 28 % está como "otro" | Sin confirmar |
| Compradora (`10`) | Se escapa la mitad de las garantías | 71 % | Se queda corta |

## 7. Las personas

| Persona | Qué le pesa | En sus palabras (traducido) |
|---|---|---|
| CEO | 120 correos al día y un plan que presentar | "Que me digan dónde perdemos dinero, con una cifra, y qué hago el lunes" |
| Técnico sénior, París | Volver 2 o 3 veces por semana por una pieza | "El kit son termostatos y juntas. Las averías de hoy son placas electrónicas" |
| Técnico júnior, Lyon | Papel y dudas de diagnóstico | "A veces me olvido los partes en la furgoneta" |
| Planificador, París | Encajar urgencias, 2 h al día | "Nunca sé cuándo llega la pieza" |
| Planificadora, Lyon | Recuperar partes, 3 h a la semana | "Hay partes que no vuelven nunca" |
| Atención al cliente | 30-40 llamadas al día cada persona | Busca el contrato en varios sitios |
| Cobros | Dos sedes para una persona | "A las facturas pequeñas no llego nunca" |
| Presupuestos | Peticiones en un papel o perdidas en un parte | "A veces las descubro una semana después" |

Aviso de la CEO para cualquier producto: "No quiero otra herramienta que nadie abra. Mis técnicos tienen 45 años de media y un teléfono."

## 8. Los datos

Están en `data/`. El diccionario de columnas en francés e inglés es `data/SCHEMA.json`.

| Carpeta | Contenido | Filas |
|---|---|---|
| `interventions/` | Visitas de París y Lyon | 41.277 y 12.942 |
| `interventions/interventions_planifiees.csv` | Agenda del 1 al 5 de diciembre; 43 visitas esperan una pieza | 190 |
| `interventions/pieces_utilisees.csv` | Piezas usadas en cada visita | 9.128 |
| `finance/` | Facturas de París y Lyon | 31.663 y 9.661 |
| `crm/` | Fichas de clientes de París y Lyon | 4.152 y 1.229 |
| `contrats/` | Contratos de mantenimiento | 1.675 |
| `parc/` | Equipos instalados en los clientes | 28.580 |
| `commerce/` | Presupuestos | 4.864 |
| `telephonie/` | Llamadas | 93.113 |
| `messagerie/` | Correos y mensajes de Teams | 37.462 y 10.830 |
| `stock/` | Catálogo, almacenes, furgonetas y garantías | 571, 571, 2.480 y 84 |
| `rh/` | Plantilla y calendario de técnicos | 160 y 30.817 |
| `entretiens/`, `documents/` | 15 entrevistas y 13 documentos, en francés | – |
| `context-en/` | Los mismos, en inglés | – |

### Cómo se conectan

```mermaid
flowchart LR
  CL["Cliente<br>CLI- / 411LY"] --- CT["Contrato<br>CT-"]
  CL --- EQ["Equipo<br>EQ-"]
  CT --- EQ
  EQ --- VI["Visita<br>INT-IDF- / LYyy-"]
  CL --- VI
  VI --- PI["Pieza usada"]
  VI --- FA["Factura<br>FA / LY-F"]
  VI --- GA["Garantía"]
  VI --- PR["Presupuesto"]
  CL --- LL["Llamada"]
```

El contrato que vale es el del **equipo**, no el del cliente: cubre solo los equipos que lo llevan anotado en `parc/`.

### Trampas
- **Los tres archivos de Lyon** usan punto y coma, decimales con coma y fechas mezcladas (`dd/mm/aa` y `dd/mm/aaaa`).
- **Equipos de Lyon:** casi la mitad de los partes los describe con texto, como "le frigo cuisine". Ahí no se sabe con seguridad si los cubre el contrato.
- **Facturas de Lyon sin número de parte:** 1.721. Las emparejamos por cliente, fecha e importe.
- **Iniciales repetidas:** hay dos parejas de técnicos de Lyon que firman igual, LMA y DDE.
- **Clientes duplicados:** 90 empresas tienen más de una ficha con el mismo SIRET, 37 de ellas en las dos sedes.
- **Duraciones imposibles:** 430 visitas de París duran cero minutos o menos.
- **Carga de gas sin anotar:** 1.854 equipos de Lyon. No se sabe si están obligados al control.
- **Adjuntos de los correos:** solo está el nombre del archivo.

## 9. Hasta dónde fiarse de estas cifras

- Lo que "tocaba cobrar" lo calculamos con sus tarifas y contratos. Coincide con la factura real en el 98 % de los casos en París y en el 90 % en Lyon.
- Los importes son lo que habría que facturar, no lo que seguro se cobraría.
- Las horas de segundas visitas no son dinero en caja: no van a despedir a nadie. Son horas que se podrían dedicar a otra cosa.
- **No sumes las pérdidas sin más.** Unas son anuales, otras de una sola vez y otras, ventas posibles.

## 10. Lo que no sabemos

- Cuánto gana o pierde cada sede.
- A qué hora llegará un técnico: solo hay franjas de dos horas.
- Si los 1.726 equipos sin control anotado lo pasan con otra empresa.
- Por qué no pagan los clientes: despiste, desacuerdo o falta de dinero.
