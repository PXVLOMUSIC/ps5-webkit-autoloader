<p align="center">
 <img src="./assets/icon.svg" width="128" />
</p>
<h1 align="center">NEBULA Loader</h1>
&nbsp;
<p align="center">Carga autom&aacute;tica del exploit WebKit y de tus payloads ELF, totalmente offline.<br>Port propio del <i>WebKit Autoloader</i> a <b>PS5 14.00</b>.</p>

<p align="center">
    <b>Cadenas relacionadas:</b><br>
    <a href="https://github.com/itsPLK/ps5-webkit-autoloader">WebKit Autoloader (upstream)</a> |
    <a href="https://github.com/itsPLK/ps5-y2jb-autoloader">Y2JB</a> |
    <a href="https://github.com/itsPLK/ps5-bdjb-autoloader">BD-JB</a> |
    <a href="https://github.com/itsPLK/ps5-lua-autoloader">Lua</a>
</p>

## Qu&eacute; es

NEBULA Loader es nuestro fork del autoloader de WebKit, adaptado a la cadena de **PS5 14.00** (probe757). Instalas una vez un atajo en la pantalla de inicio y, a partir de entonces, el exploit y tus payloads se sirven desde la propia consola, sin PC y sin DNS de terceros.

- **100% offline**: la p&aacute;gina se cachea en la consola (AppCache) y el atajo la abre sin red.
- **Cadena de 14.00 propia**: WebKit + kernel exploit + entrega por TCP 9021 (elfldr).
- **Payloads**: `tiny_autoload` reproduce `/data/ps5_autoloader/autoload.txt` (kstuff, HEN, ftpsrv, ShadowMount, ...) o se usa el Payload Manager si no hay config.

## Instalaci&oacute;n

1. Con la consola ya con jailbreak, env&iacute;a `webkit-autoloader-installer_vX.Y.Z.elf` por `elfldr` (puerto 9021).
2. El instalador abre el navegador para cachear la p&aacute;gina, crea el atajo **NEBULA Loader** en la pantalla de inicio y termina.
3. Reinicia una vez y abre el atajo desde el inicio: la cadena completa corre offline.

## Configuraci&oacute;n de payloads

- `autoload.txt` en `/data/ps5_autoloader/` (uno por l&iacute;nea, `!1000` para esperas).
- Sin `autoload.txt`, se abre el Payload Manager.

## Estado del port 14.00

| Paso | Estado |
| :--- | :--- |
| An&aacute;lisis del repo y motor | hecho |
| Staging de la p&aacute;gina 14.00 | hecho |
| Puerta de firmware del instalador ampliada a 14.00 | hecho |
| Fallbacks de AppCache | hecho |
| Prueba real en consola tras reiniciar (offline) | pendiente |

## Build

`./build_release.sh` (requiere Docker) o el workflow de CI del repo. `make test` para las comprobaciones locales.

## Cr&eacute;ditos

- **[PLK](https://github.com/itsPLK)** - WebKit Autoloader original, del que esto es un fork.
- **[ufm42](https://github.com/ufm42)** - [Wobkot](https://github.com/ufm42/wobkot), userland/ROP/Relapse base.
- **[soniciso1](https://github.com/soniciso1)**, **[ntfargo](https://github.com/ntfargo)** & contributors - [Relapse](https://github.com/soniciso1/relapse).
- **[john-tornblom](https://github.com/john-tornblom)** - [ps5-payload-sdk](https://github.com/ps5-payload-dev/sdk/) y [elfldr](https://github.com/ps5-payload-dev/elfldr).
- Comunidad homebrew de PS5.

## Licencia

GPL-3.0 (heredada del proyecto original).
