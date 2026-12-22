# The Pri Universe V6 — instalación

## Actualizar el perfil

1. Descomprime el ZIP. Abre el repositorio público que se llama exactamente como tu usuario:
   https://github.com/darlenepriyankaescobarhinojosa-rgb/darlenepriyankaescobarhinojosa-rgb
2. En **Add file > Upload files**, sube las carpetas `assets` y `scripts` con el `README.md` de V6. Conserva los nombres de las carpetas. Confirma los cambios. Los gráficos github-* incluidos en el ZIP son marcadores de espera; se regenerarán con datos reales.
3. **Importante:** sustituye también el archivo `.github/workflows/profile-activity.yml`. Si no se ve cuando arrastras los archivos, abre el workflow anterior en GitHub, pulsa el lápiz y reemplaza su contenido por el del ZIP. Si no existe, utiliza Add file > Create new file y escribe la ruta completa.
4. Ve a **Actions > Update Pri Universe activity > Run workflow**, selecciona la rama principal y espera a que terminen generate y publish. Actualiza el perfil.
5. La actualización queda programada diariamente, aproximadamente a las 08:17 de Perú (GitHub puede retrasarla). No hace falta dejar la computadora encendida.

Si ya instalaste V4, debes reemplazar el README, los dos scripts generate_stats.py y render_panels.py, el workflow y añadir/subir todos los SVG nuevos. Puedes conservar los banners de V3/V4 si ya te gustan. Se recomienda reemplazar todos los archivos del ZIP para mantener consistencia; ejecuta el workflow inmediatamente después.

## Qué representa cada visual
- Tu banner V3/V4 permanece. Se alterna entre avatar 3D y ASCII mediante SVG.
- Los paneles de biografía, tecnologías y proyectos son locales y editables desde scripts/render_panels.py.
- Los 100 puntos de lenguajes se distribuyen proporcionalmente por bytes de código público propio (sin forks y sin el repo de perfil). Aparecen en secuencia con animación SVG. No representan porcentajes de dominio.
- El calendario usa los días y niveles de contribución visibles mediante la API GraphQL de GitHub. La racha actual y la más larga se calculan en UTC dentro del calendario consultado. Si no hay acceso a la API, muestra un aviso, no números inventados.
- La serpiente usa Platane/snk. Si la generación externa falla, se conserva la versión anterior de la serpiente y las demás estadísticas se actualizan.
- Todo tiene modo claro y oscuro. Las animaciones dependen del soporte del navegador y del visor de GitHub; las imágenes permanecen legibles sin animación.

## Permisos
El workflow usa el GITHUB_TOKEN temporal de GitHub Actions. No necesitas un token personal. El trabajo generate tiene lectura; publish tiene escritura en el repositorio de perfil. Si GitHub bloquea ejecución o publicación, verifica Settings > Actions > General y las reglas de la rama; no desactives protecciones indiscriminadamente.

## Cambiar datos y estilo
Edita el contenido de scripts/render_panels.py para actualizar tu presentación y proyectos, luego ejecuta python scripts/render_panels.py y sube los SVG regenerados. El código fuente de los banners también está en scripts/generate_banner.py. No se han añadido enlaces no verificados a repositorios individuales; se enlaza al listado público.

El paquete está preparado para el perfil de GitHub, no para la página web del portafolio.

## Versión V6: botones y versiones en español / inglés
- Sube primero las carpetas `assets`, `scripts`, `README.md` y `README.es.md`. El README principal es inglés; el botón Español abre el documento alternativo completo en el repositorio y English vuelve al perfil principal. Esto no depende del traductor del navegador.
- Los botones de LinkedIn, Gmail, repositorios e idioma son SVG locales. Cada botón tiene un enlace funcional. Gmail abre una ventana de redacción hacia el correo confirmado por la propietaria del perfil (no envía el mensaje automáticamente).
- **El archivo del workflow no estaba presente en la raíz de tu repositorio público al revisarlo.** Por eso no aparecen las estadísticas. Después de subir todos los archivos, crea manualmente `.github/workflows/profile-activity.yml` en GitHub: Add file > Create new file, escribe esa ruta exacta, pega el contenido del archivo del ZIP y presiona Commit changes. Si ya existe, edítalo y reemplázalo. En Actions, ejecuta Update Pri Universe activity desde main.
- Ahora la automatización genera datos tanto en español como en inglés. Los marcadores iniciales de espera se reemplazan al terminar la primera ejecución exitosa.
