# MHGU Mods

Índice no oficial de mods de **Monster Hunter Generations Ultimate** reunidos en una sola página, con buscador y filtros.

**Ver la página:** https://47tho.github.io/mhgu-mods/

## Qué incluye

- **GameBanana:** todos los envíos de la sección de MHGU (mods, herramientas, tutoriales y proyectos en desarrollo).
- **Nexus Mods:** mods que llevan contenido de MHGU a Rise, World y Wilds. Nexus no tiene sección propia de MHGU.
- **Otras fuentes:** repositorios de GitHub, Bilibili, 5ch, foros coreanos, GBAtemp y otros sitios, recopilados en una investigación manual (diciembre de 2026).

Filtros: PC Recomp, Frontier (estilos extremos, Tonfa, Magnet Spike), World/Rise/Wilds, favoritos e instalados (se guardan en tu navegador).

Todos los mods pertenecen a sus autores. Esta página solo enlaza a las páginas originales; las descargas se hacen siempre desde la web de cada autor.

## Actualizar los datos

```
python actualizar.py
```

Vuelve a descargar GameBanana (API pública v11) y Nexus (API GraphQL pública) y combina el resultado con `externos.json`. Genera `mods.json` y `data.js`.

`importar_investigacion.py` regenera `externos.json` a partir de las tablas de las notas de investigación.
