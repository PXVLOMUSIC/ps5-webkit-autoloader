# Port del WebKit Autoloader a PS5 14.00 - plan

## Objetivo
Atajo offline en Home que ejecute nuestra cadena de 14.00 (probe757) sin PC tras el primer setup.

## Cómo funciona hoy (resumen)
- `installer.elf` (nativo PS5, SDK) levanta un HTTP local, abre el navegador para precachear la página (AppCache) y, al completarse, crea el atajo de Home.
- La página ejecuta el motor `third_party/ps5-webkit-remote-loader` (Wobkot): WebKit + ROP nativo + **Relapse** (kernel exploit) + runtime de payloads.
- `wkrl/src/firmware.js` limita a 3.00-13.60; Relapse no soporta 14.00.

## Opción recomendada: B (reutilizar la infraestructura, usar NUESTRA página)
En vez de integrar nuestro exploit en el motor modular de Wobkot (opción A: mucho más trabajo, hay que fusionar dos cadenas), servimos y cacheamos **nuestra página probe757** con su cadena completa (WebKit + kernel + entrega por 9021).

Cambios necesarios en este repo:
1. `frontend/autoloader/index.html` -> usar nuestro `document/en/ps5/index.html` (probe757).
2. Copiar nuestros JS (`src/*.js`, `poc/payload.probe757.js`) a `frontend/autoloader/` (o dirs equivalentes).
3. Incluir en la caché el/los ELF que nuestra cadena entrega por XHR (kstuff no-TF, HEN, ShadowMount) en vez de `autoload.elf`/`elfldr.elf`.
4. `tools/gen_file_registry.py` genera `cache.appcache` automáticamente del dist -> no hay que tocarlo, solo el staging del Makefile.
5. Ajustar `Makefile` (APP_PAGE) y `payloads/` para que el dist contenga nuestros ficheros.
6. El orquestador `payloads/autoloader.js` sobra: probe757 ya hace todo (no hace falta comprobar 9021/uid ni lanzar Relapse).

## Lo que NO cambia
- El instalador (`src/main.c`, MHD, atajo de Home, `/install`) y el mecanismo de AppCache: es lo valioso de este repo y es independiente del firmware.
- El atajo es una app web de Home: no depende de kstuff para lanzarse tras reiniciar (esa es la gracia).

## Incógnitas a validar en 14.00
1. Que el WebView de 14.00 ejecute la página desde AppCache sin red (muy probable).
2. Que el atajo de Home abra la página cacheada sin jailbreak.
3. Que probe757 funcione con la página servida desde `127.0.0.1`/local (sin diferencias por origen).
4. Límites de AppCache con los ELF embebidos (kstuff 2 MB, HEN 46 MB -> mejor cargar payloads grandes desde el Payload Manager de la consola y cachear solo lo pequeño).

## Build / test
- Build del instalador: necesita SDK PS5 + microhttpd -> usar CI (Dockerfile.sdk / workflow del repo) en nuestro fork.
- Test en consola: enviar installer.elf por 9021 (necesita sesión jailbroken), reiniciar, abrir el atajo "WebKit Autoloader" y comprobar que corre la cadena sin PC.

## Estado
- [x] Análisis del repo y del motor
- [x] Fork + branch (`port-14.00`)
- [x] Staging de nuestra página (`frontend/ps5-1400/`, 14 ficheros)
- [x] Puerta de firmware del instalador ampliada a 14.00
- [x] Fallbacks de AppCache para las URLs con `?v=`/`?t=` (verificado con simulación local del manifiesto)
- [x] Build del installer en CI (requiere SDK PS5 + microhttpd)
- [ ] Prueba en consola 14.00

## Pendiente de diseño: entrega de payloads tras el exploit
Tras el hit el probe757 ya levanta elfldr en 9021, pero no hay HEN/kstuff si no se envían más ELFs.
Opciones:
1. Entregar un ELF que sea un auto-cargador (unified-autoloader) en vez del stub, para que cargue kstuff/HEN desde la consola.
2. Añadir al final del probe un paso extra que envíe ELFs cacheados al 9021 (más riesgo: toca el código del exploit).
3. Mantener el autoloader solo como "arranque del exploit" y cargar herramientas con el Payload Manager.

## Matriz de riesgos
| Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|
| El WebView 14.00 no sirve la página desde AppCache | baja | alto | Fallbacks por URL verificados; probar en consola |
| La página del exploit se ejecuta durante el cacheo y lo aborta | descartado | alto | El instalador es la entrada maestra: los ficheros se descargan como recursos, no se ejecutan |
| Query strings (`?v=`/`?t=`) rompen el modo offline | mitigado | alto | Self-fallback por cada carga dinámica; simulación 200/200 |
| Tras reiniciar no hay 9021 para entregar payloads | resuelto por diseño | medio | La cadena levanta elfldr ella misma |
| No hay HEN/kstuff tras el atajo offline | pendiente | medio | Entregar unified-autoloader en vez del stub |
| ShadowMount no registra títulos en 14.00 | externa | medio | Limitación de ShadowMount (hook ShellCore); no depende de nosotros |
| `libSceAmpr.sprx` no se puede guardar intacto (SELF→ELF al escribir) | externa | alto | Vía mmap/DMAP pendiente; o esperar tooling |
| Estabilidad de kstuff P3 | media | medio | Panic recuperable; backups hechos (partidas + PUP) |
| Exposición a PSN/actualizaciones | baja | alto | DNS bloquea dominios Sony; nunca conectar a PSN con cuenta principal |
