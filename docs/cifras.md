# Cifras calculadas

Generado con `python3 analysis/cifras.py`. No lo edites a mano.

Periodo: del 1/12/2025 al 30/11/2026, salvo que se indique otra cosa. Importes sin IVA, salvo en cobros. Lo no facturado se mide en los 12 meses anteriores al plazo de 6 semanas.

## Fiabilidad

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Facturas de visita que nuestro cálculo clava, IDF | 98,3 % de 28.347 | diferencia de 1 € o menos, 24 meses |
| Facturas de visita que nuestro cálculo clava, LYON | 90,1 % de 6.902 | diferencia de 1 € o menos, 24 meses |
| Facturas de Lyon sin número de parte | 1.721 | emparejadas por cliente, fecha e importe |
| Visitas de París con duración cero o negativa | 430 | error de los datos |

## Ingresos

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Facturas de tipo installation | 4.819.867 € | 33,3 % de 14.488.984 € |
| Facturas de tipo intervention | 4.372.000 € | 30,2 % de 14.488.984 € |
| Facturas de tipo acompte | 1.868.703 € | 12,9 % de 14.488.984 € |
| Facturas de tipo contrat | 1.824.430 € | 12,6 % de 14.488.984 € |
| Facturas de tipo vente_materiel | 1.306.027 € | 9,0 % de 14.488.984 € |
| Facturas de tipo reparation | 297.957 € | 2,1 % de 14.488.984 € |

## Reparaciones

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Averías atendidas, IDF | 12.425 | visitas terminadas |
| Resueltas a la primera, IDF | 68,5 % | resultado resolu |
| Segundas visitas por avería, IDF | 35,8 % | 4.442 segundas visitas, anuladas incluidas |
| Averías paradas por falta de pieza, IDF | 3.064 | resultado piece_a_commander |
| Averías atendidas, LYON | 3.827 | visitas terminadas |
| Resueltas a la primera, LYON | 67,7 % | resultado resolu |
| Segundas visitas por avería, LYON | 37,1 % | 1.418 segundas visitas, anuladas incluidas |
| Averías paradas por falta de pieza, LYON | 967 | resultado piece_a_commander |
| Horas en segundas visitas | 8.876 | 5.744 visitas no anuladas; Lyon no apunta el viaje, así que es un mínimo |
| Urgencias P1 atendidas en 4 h, Premium, IDF | 32,8 % | 241 urgencias; Premium promete 4 h |
| Urgencias P1 atendidas en 4 h, sin contrato, IDF | 33,2 % | 2.516 urgencias; Premium promete 4 h |

## Facturación

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Perdido en 12 meses sin facturar, IDF | 48.704 € | 238 visitas de más de 6 semanas |
| Sin facturar, pero aún a tiempo, IDF | 26.644 € | 108 visitas; parte es el retraso normal |
| Perdido en 12 meses sin facturar, LYON | 82.087 € | 391 visitas de más de 6 semanas |
| Sin facturar, pero aún a tiempo, LYON | 37.640 € | 197 visitas; parte es el retraso normal |
| Piezas cambiadas en Lyon y no cobradas | 72.210 € | 382 partes: la pieza está en el texto, no en el registro ni en la factura |
| Cobrado de más a clientes con contrato, LYON | 47.697 € | 320 facturas |
| Días de la visita a la factura, IDF con papel | 17,5 | media |
| Días de la visita a la factura, IDF con app | 2,0 | media |
| Días de la visita a la factura, LYON | 17,3 | media |
| Días hasta copiar un parte de Lyon a Excel | 9 | mediana 7, máximo 69 |

## Cobros

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Pendiente de cobro | 3.440.530 € | con IVA; las cuentas dicen 3.470 k€ |
| Ya vencido | 1.909.856 € | 2.309 facturas |
| Vencido hace más de 90 días | 872.563 € | con IVA |
| Días de cobro (DSO) | 72 | pendiente / ventas con IVA de 12 meses × 365 |

## Contratos

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Contratos activos | 1.323 | Essentiel: 540, Confort: 528, Premium: 255 |
| Valor anual de los activos | 1.824.430 € | precio anual sin IVA |
| Caducados sin renovar, 24 meses | 223 | 306.260 € al año |
| De ellos, sin ningún correo de renovación | 138 | 187.910 € al año; pudo avisarse por otra vía: también falta el correo en contratos que sí se renovaron |
| Visitas preventivas prometidas y hechas | 1.568 de 1.911 | 118 clientes de 1.202 no recibieron ninguna |
| Clientes con 3 averías o más al año y sin contrato | 1.911 | de 4.573 clientes con alguna avería |

## Garantías

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Piezas en garantía sin reclamar | 99 de 139 | 22.622 €: precio de compra más 65 € de mano de obra |

## Presupuestos

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Días hasta enviar un presupuesto | 8,1 | mediana 6; en 2 días o menos, 17,5 % |
| Aceptados si se envían en 2 días o menos | 42,2 % | 813 presupuestos en 24 meses; es una relación, no prueba la causa |
| Aceptados si se envían en 11 días o más | 26,1 % | 1.192 presupuestos en 24 meses; es una relación, no prueba la causa |

## Teléfono

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Llamadas perdidas | 15,0 % | de 47.329 |
| Perdidas los lunes de 8 a 10 | 33,0 % | de 2.096 |
| Llamadas de seguimiento de una visita | 27,1 % | de las 32.973 con motivo; otro 28 % está como 'autre' |

## Control de fugas

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Equipos sin contrato obligados a control | 4.112 | 5 t de CO2 equivalente o más |
| Sin control al día en locales que ya visitamos | 3.110 | 445.940 € si todos aceptaran; en 1.726 no consta ningún control |
| Equipos con gas y sin carga anotada, LYON | 1.854 | no se puede saber si están obligados |

## Clientes

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Empresas con más de una ficha (mismo SIRET) | 90 | 37 están en París y en Lyon; con nombre parecido habrá más |

## Agenda 1-5 dic

| Dato | Valor | Cómo se calcula |
|---|---|---|
| Visitas previstas | 190 | revisite: 95, depannage: 50, preventive: 45 |
| Esperando una pieza | 43 | statut en_attente_piece |
