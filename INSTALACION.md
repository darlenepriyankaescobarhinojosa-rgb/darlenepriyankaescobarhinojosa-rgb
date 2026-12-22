# Instalar The Pri Universe en GitHub

Tu repositorio de perfil ya existe: `darlenepriyankaescobarhinojosa-rgb/darlenepriyankaescobarhinojosa-rgb`.

## Con GitHub web (sin terminal)

1. Descomprime el ZIP.
2. Abre https://github.com/darlenepriyankaescobarhinojosa-rgb/darlenepriyankaescobarhinojosa-rgb.
3. En **Add file > Upload files**, arrastra **la carpeta assets** y **la carpeta scripts**, conservando sus nombres. No subas el ZIP ni la carpeta contenedora. Haz commit.
4. Abre `README.md` en el repositorio, presiona el lápiz, reemplaza todo el código con el contenido del README de este paquete y elige **Commit changes**. Si prefieres puedes subir el README junto con las carpetas.
5. Visita tu perfil: https://github.com/darlenepriyankaescobarhinojosa-rgb. Comprueba los modos claro y oscuro.

El resultado debe tener esta estructura en la raíz:

```
README.md
assets/
    banner-dark.svg
    banner-light.svg
    footer-dark.svg
    footer-light.svg
scripts/
    generate_banner.py
    requirements.txt
```

## Actualizar desde la versión anterior

Si ya instalaste la versión anterior, solo necesitas sustituir `assets/banner-dark.svg` y `assets/banner-light.svg` por los archivos incluidos aquí; el README permanece igual.

## Utilizar únicamente el estilo ASCII

Si lo prefieres sin la imagen 3D, copia `assets/banner-ascii-dark.svg` sobre `assets/banner-dark.svg` y `assets/banner-ascii-light.svg` sobre `assets/banner-light.svg` antes de subirlos.

## Cambiar tu retrato

El banner V4 (el mismo personaje de V3) utiliza tu avatar con auriculares, cabello largo y laptop. Está recortado mediante SVG y se alterna entre el personaje visible y su versión ASCII. La imagen del avatar está embebida en los SVG.
Para sustituirlo por una fotografía más nítida, guarda esa foto localmente, fuera del repositorio.
Desde PowerShell en la carpeta del proyecto:

```powershell
python -m pip install -r scripts/requirements.txt
python scripts/generate_banner.py "C:\\Users\\TU_USUARIO\\Pictures\\mi-foto.jpg"
```

Vuelve a subir los dos SVG de banner que se regeneran en assets/.
No necesitas publicar la foto fuente. El código genera arte de caracteres y animación SVG,
sin JavaScript.

## Detalles
- Los SVG vienen listos para usar y tienen variantes claras y oscuras.
- La transición 3D/ASCII, el escaneo y el cursor están en el SVG; su reproducción depende del visor.
- El texto dinámico, los iconos y los botones utilizan servicios públicos externos.
- No se han inventado métricas de actividad ni niveles de dominio.
- Los proyectos se enumeran sin enlaces directos porque sus URL no han sido verificadas.
- Personaliza las descripciones, enlaces a repositorios públicos y tu portafolio una vez que estén listos.


## Activar estadísticas automáticas y la serpiente (V4)

1. Sube los archivos de `assets/`, `scripts/` y el README de V4, reemplazando los anteriores. Si ya instalaste V3, puedes conservar tu banner y footer: solo tienes que añadir los cuatro SVG github-* y el script generate_stats.py, además del README actualizado.
2. El archivo oculto `.github/workflows/profile-activity.yml` es imprescindible. Desde la web de GitHub, si no aparece al arrastrar, pulsa **Add file > Create new file**, escribe exactamente `.github/workflows/profile-activity.yml` como nombre, pega su contenido (desde el ZIP) y confirma.
3. En el repositorio de perfil entra en **Actions**, elige **Update Pri Universe activity**, pulsa **Run workflow** y escoge la rama principal (main o master según tu repo).
4. Espera a que terminen los trabajos generate y publish. Cuando ambos estén verdes, actualiza tu perfil. El README mostrará los cuatro archivos reales; antes de esta ejecución, muestra tarjetas que indican que falta iniciar el workflow.
5. Después se ejecuta diariamente alrededor de las 08:17 de Perú (13:17 UTC; GitHub puede retrasar ejecuciones). No hace falta tener el PC prendido. Si GitHub desactiva los workflows programados de un repositorio inactivo, reactívalo en Actions.

No necesitas generar un token personal: el flujo usa el token temporal del repositorio. El trabajo de generación tiene permisos de lectura y solo el de publicación tiene permisos de escritura sobre tu repo de perfil.
Si GitHub bloquea la ejecución, verifica en **Settings > Actions > General** que GitHub Actions y la acción Platane/snk estén autorizadas; el job publish necesita poder hacer commits a la rama principal. No desactives protecciones de rama sin comprobar qué política está bloqueando el commit.

La tarjeta suma estrellas de tus repositorios públicos personales y cuenta los seguidores. Los lenguajes se calculan por bytes de código de repositorios públicos propios que no son forks (se excluye el repositorio de perfil); no se inventa ningún valor ni se presentan porcentajes como dominio personal. Las contribuciones se consultan con Platane/snk, que usa tu calendario visible. No se muestran datos de repositorios privados a los que el token no tenga acceso.
